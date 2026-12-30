"""Additional runs for the MSCI World study, using the corresponding run.py.

Usage: python3 -I extra.py INPUT_DIR RUN OUTPUT_DIR

Loading, daily calculation and evaluation come from run.py wherever a run leaves them unchanged. Own code covers only
what a run changes: other purchase days, durations in months, funding in euro, a money market compounded daily.
The published runs and their assumptions are described in report.md and comparison/INTERFACE.md.
"""

from __future__ import annotations

import csv
import math
import os
import sys
from bisect import bisect_left
from collections.abc import Callable
from dataclasses import dataclass, replace
from datetime import date
from itertools import pairwise

sys.dont_write_bytecode = True  # nothing but the output folder is written
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import run as base  # noqa: E402

DataError = base.DataError
Entries = list[tuple[int, float]]  # start month, q

SAVINGS = base.make_rows(("main",), "savings", "2x", base.HURDLES)
LUMP = base.make_rows(("main",), "lump", "2x", base.HURDLES)
LUMP_MID = base.make_rows(("main",), "lumpmid", "2x", base.HURDLES)
CASH_ONLY = [("main", "savings", "2x", "cash"), ("main", "lump", "2x", "cash")]
YEARS = range(1, base.MAX_YEARS + 1)

LATER_FIRST_START = base.month_const("1972-08")
MID_DAY = 15
MONTH_DURATIONS = range(12, 361)
CAPS = (20, 25, 30)
CRISIS_NAME = "2007-12_2009-12"
CRISIS_FIRST = base.month_const("2007-12")
CRISIS_LAST = base.month_const("2009-12")
FED_FUNDS_LAST = base.day_const("2021-07-31")
EONIA_FIRST = base.day_const("1999-01-04")
EONIA_LAST = base.day_const("2021-12-31")
GROSS_LAST = base.day_const("1998-12-31")
MAX_AGE_CASH_DAILY = 10

RUN_FEES = {
    "x_no_spread": replace(base.BASE_FEES, spread=0.0),
    "x_no_cost": base.Fees(fee_2x=0.0, fee_1x=0.0, spread=0.0),
    "x_cost_low": base.RUN_FEES["cost_low"],
    "x_cost_high": base.RUN_FEES["cost_high"],
}


# --- output -----------------------------------------------------------------------------------------------------


def detail_text(table: dict[str, Entries]) -> str:
    """detail.csv for labels run.py cannot build; same columns, tie rule and order as run.detail_lines."""
    lines = ["label,starts,misses,worst_ratio,worst_start"]
    for label in sorted(table):
        entries = table[label]
        worst = base.smallest(entries)
        if worst is None:
            lines.append(f"{label},0,0,,")
            continue
        limit = worst * (1 + base.TIE_TOLERANCE)
        worst_start = min(start for start, q in entries if q <= limit)
        lines.append(f"{label},{len(entries)},{base.misses(entries)},{worst!r},{base.month_text(worst_start, '')}")
    return "\n".join(lines) + "\n"


def output(metrics: base.Metrics, detail: str) -> dict[str, str]:
    return {"metrics.json": base.json_text(metrics), "detail.csv": detail}


def standard_output(windows: base.Windows, rows: list[base.Row]) -> dict[str, str]:
    return output(base.year_metrics(windows, rows), "\n".join(base.detail_lines(windows)) + "\n")


def reached_position(durations: list[Entries], empty_is_miss: bool) -> int:
    """Position after the longest duration with a miss in an ascending list; 0 without any miss."""
    for position in range(len(durations) - 1, -1, -1):
        entries = durations[position]
        if base.misses(entries) > 0 or (empty_is_miss and not entries):
            return position + 1
    return 0


# --- values per calendar month and windows of any length --------------------------------------------------------


@dataclass(frozen=True)
class MonthGrid:
    """Purchase day of every calendar month and the values on it (the end day of windows ending there)."""

    first_start: int
    has_day: list[bool]
    buy: list[int]
    value_2x: list[float]
    value_1x: list[float]
    value_cash: list[float]
    price: list[float]


def month_grid(part: base.PartInput, paths: base.Paths, mode: str, convert_2x: bool = True) -> MonthGrid:
    """mode is last, first or mid; convert_2x is False when level_2x is already in euro."""
    chosen: dict[int, int] = {}
    traded: set[int] = set()
    for index, day in enumerate(part.days):
        month = base.month_of(day)
        traded.add(month)
        if mode == "last":
            chosen[month] = index
        elif mode == "first" or (mode == "mid" and date.fromordinal(day).day >= MID_DAY):
            chosen.setdefault(month, index)

    has_day: list[bool] = []
    buy: list[int] = []
    value_2x: list[float] = []
    value_1x: list[float] = []
    value_cash: list[float] = []
    price: list[float] = []
    for month in range(part.first_start, part.end_month + 1):
        if month in traded and month not in chosen:
            raise DataError(f"Aktienreihe: kein Kauftag im {base.month_text(month)}")
        has_day.append(month in chosen)
        # Without a trading day the instalment is bought on the first trading day afterwards.
        index = chosen[month] if month in chosen else bisect_left(part.days, base.first_of_month(month))
        if index == len(part.days):
            raise DataError(f"Aktienreihe: kein Handelstag ab {base.month_text(month)}")
        day = part.days[index]
        rate = part.fx(day) if part.fx is not None else 1.0
        buy.append(index)
        value_2x.append(paths.level_2x[index] * (rate if convert_2x else 1.0))
        value_1x.append(paths.level_1x[index] * rate)
        value_cash.append(paths.level_cash[index])
        price.append(part.price(base.month_of(day)))
    return MonthGrid(part.first_start, has_day, buy, value_2x, value_1x, value_cash, price)


def savings_ratios(grid: MonthGrid, paths: base.Paths, durations: range) -> dict[tuple[str, int], Entries]:
    """q of the savings plan by hurdle and duration in months; as many instalments as months."""
    count = len(grid.buy)
    units_2x = [1.0 / value for value in grid.value_2x]
    units_1x = [1.0 / value for value in grid.value_1x]
    units_cash = [1.0 / value for value in grid.value_cash]
    units_price = [1.0 / value for value in grid.price]
    result: dict[tuple[str, int], Entries] = {(hurdle, months): [] for hurdle in base.HURDLES for months in durations}
    for a in range(count):
        if not grid.has_day[a]:
            continue
        start = grid.first_start + a
        for months in durations:
            e = a + months
            if e >= count:
                break
            if not grid.has_day[e]:
                continue
            # Purchases before the last total loss are worth zero; purchase days never decrease.
            alive_2x = bisect_left(grid.buy, paths.ruin_2x[grid.buy[e]], a, e)
            alive_1x = bisect_left(grid.buy, paths.ruin_1x[grid.buy[e]], a, e)
            end_2x = grid.value_2x[e] * math.fsum(units_2x[alive_2x:e])
            end_1x = grid.value_1x[e] * math.fsum(units_1x[alive_1x:e])
            denominators = {
                "deposit": float(months),
                "inflation": grid.price[e] * math.fsum(units_price[a:e]),
                "cash": grid.value_cash[e] * math.fsum(units_cash[a:e]),
                "unlevered": end_1x,
            }
            for hurdle in base.HURDLES:
                result[(hurdle, months)].append((start, base.quotient(end_2x, denominators[hurdle], start)))
    return result


def lump_ratios(grid: MonthGrid, paths: base.Paths, middle: bool) -> dict[tuple[str, int], Entries]:
    """q of the lump sum by hurdle and years; with middle it is bought with instalment 6 * years + 1."""
    count = len(grid.buy)
    result: dict[tuple[str, int], Entries] = {(hurdle, years): [] for hurdle in base.HURDLES for years in YEARS}
    for a in range(count):
        if not grid.has_day[a]:
            continue
        start = grid.first_start + a
        for years in YEARS:
            e = a + 12 * years
            if e >= count:
                break
            if not grid.has_day[e]:
                continue
            k = a + 6 * years if middle else a  # instalment j lies j - 1 months after the start month
            alive_2x = grid.buy[k] >= paths.ruin_2x[grid.buy[e]]
            alive_1x = grid.buy[k] >= paths.ruin_1x[grid.buy[e]]
            growth_2x = grid.value_2x[e] / grid.value_2x[k] if alive_2x else 0.0
            growth_1x = grid.value_1x[e] / grid.value_1x[k] if alive_1x else 0.0
            denominators = {
                "deposit": 1.0,
                "inflation": grid.price[e] / grid.price[k],
                "cash": grid.value_cash[e] / grid.value_cash[k],
                "unlevered": growth_1x,
            }
            for hurdle in base.HURDLES:
                result[(hurdle, years)].append((start, base.quotient(growth_2x, denominators[hurdle], start)))
    return result


def grid_output(grid: MonthGrid, paths: base.Paths) -> dict[str, str]:
    """Savings plan and lump sum, all hurdles, 1 to 25 years, on the purchase days of the grid."""
    savings = savings_ratios(grid, paths, range(12, 12 * base.MAX_YEARS + 1, 12))
    lump = lump_ratios(grid, paths, middle=False)
    windows: base.Windows = {}
    for hurdle in base.HURDLES:
        for years in YEARS:
            windows[("main", "savings", "2x", hurdle, years)] = savings[(hurdle, 12 * years)]
            windows[("main", "lump", "2x", hurdle, years)] = lump[(hurdle, years)]
    return standard_output(windows, [*SAVINGS, *LUMP])


# --- changed inputs ---------------------------------------------------------------------------------------------


def daily_money_chain(folder: str) -> base.RateFunction:
    """Money market 1 to 4 with the gap rule of the daily compounding runs."""
    return base.chain(
        [
            (base.day_const("2012-05-31"), base.daily_rate(folder, "money_frankfurt.csv", MAX_AGE_CASH_DAILY)),
            (base.day_const("2017-03-14"), base.daily_rate(folder, "ecb_deposit_rate.csv", None)),
            (base.day_const("2019-09-30"), base.daily_rate(folder, "pre_estr.csv", MAX_AGE_CASH_DAILY)),
            (base.FOREVER, base.daily_rate(folder, "estr.csv", MAX_AGE_CASH_DAILY)),
        ]
    )


def eonia_money_chain(folder: str) -> base.RateFunction:
    return base.chain(
        [
            (EONIA_FIRST - 1, base.daily_rate(folder, "money_frankfurt.csv")),
            (EONIA_LAST, base.daily_rate(folder, "eonia.csv")),
            (base.FOREVER, base.daily_rate(folder, "estr.csv")),
        ]
    )


def sofr_chain(folder: str) -> base.RateFunction:
    return base.chain(
        [
            (FED_FUNDS_LAST, base.daily_rate(folder, "fed_funds.csv")),
            (base.FOREVER, base.daily_rate(folder, "sofr.csv")),
        ]
    )


def cash_levels(days: list[int], rate: base.RateFunction, day30_last: int | None) -> list[float]:
    """Money market compounded on every calendar day; levels on the trading days."""
    level = 1.0
    levels = [level]
    for previous, today in pairwise(days):
        for before in range(previous, today):  # the calendar day u is before + 1
            thirty = day30_last is not None and before <= day30_last
            interest_days = base.position_30(before + 1) - base.position_30(before) if thirty else 1
            factor = 1 + rate(before) / 100 * interest_days / 360
            if factor <= 0:
                raise DataError(f"Geldmarkt: Faktor nicht groesser als null am {base.iso(before + 1)}")
            level *= factor
        levels.append(level)
    return levels


def euro_funded_paths(part: base.PartInput) -> base.Paths:
    """1x and money market of the main run; 2x on euro returns, funded at the euro money market plus spread."""
    if part.fx is None:
        raise DataError("x_eur_funding: Wechselkurs fehlt")
    paths = base.daily_paths(part)
    levels = [1.0]
    ruins = [-1]
    fees = part.fees
    for index in range(1, len(part.days)):
        previous, today = part.days[index - 1], part.days[index]
        days = today - previous
        thirty = part.day30_last is not None and previous <= part.day30_last
        interest_days = base.position_30(today) - base.position_30(previous) if thirty else days
        change = (1 + part.returns[index]) * part.fx(today) / part.fx(previous) - 1
        financing = part.cash_rate(previous) / 100 * interest_days / 360 + fees.spread * days / 360
        base.extend(levels, ruins, 1 + 2 * change - financing - fees.fee_2x * days / 365, index)
    paths.level_2x = levels
    paths.ruin_2x = ruins
    return paths


def with_gross_returns(folder: str, part: base.PartInput, last_day: int) -> base.PartInput:
    """Replace the returns up to and including last_day by gross ones on the trading days of the net series."""
    name = "world_gross.csv"
    levels = base.positive_days(folder, name, "close")
    used = {day for day in part.days if day <= last_day}
    for day in sorted(used):
        if day not in levels:
            raise DataError(f"{name}: kein Wert am {base.iso(day)}")
    # A dropped net day is no trading day here either. A replaced net level has no rule for the gross series.
    rows = base.read_rows(folder, "corrections.csv")
    for row in rows[1:]:
        record = dict(zip(rows[0], row, strict=True))
        if record["series"] == "msci_world_net" and record["action"] == "replace":
            day = base.parse_day(record["date"], "corrections.csv")
            if day in used:
                raise DataError(f"{name}: keine Regel fuer den ersetzten Netto-Stand am {base.iso(day)}")
    returns = list(part.returns)
    for index in range(1, len(part.days)):
        if part.days[index] > last_day:
            break
        returns[index] = levels[part.days[index]] / levels[part.days[index - 1]] - 1
    return replace(part, returns=returns)


def lagged(series: base.MonthlySeries, first_month: int) -> base.RateFunction:
    """Value of the previous month; the first month of the series keeps its own value."""

    def rate(day: int) -> float:
        month = base.month_of(day)
        return series.month(month if month == first_month else month - 1)

    return rate


# --- runs -------------------------------------------------------------------------------------------------------


def run_plain(part: base.PartInput, rows: list[base.Row]) -> dict[str, str]:
    return standard_output(base.compute_windows(part, base.daily_paths(part), rows), rows)


def run_fees(folder: str, run: str) -> dict[str, str]:
    return run_plain(replace(base.load_main(folder, "main"), fees=RUN_FEES[run]), [*SAVINGS, *LUMP])


def run_usd_cost_low(folder: str, run: str) -> dict[str, str]:
    part = replace(base.load_main(folder, "usd", world_only=True), fees=base.RUN_FEES["cost_low"])
    return run_plain(part, [*SAVINGS, *LUMP])


def run_sofr(folder: str, run: str) -> dict[str, str]:
    return run_plain(replace(base.load_main(folder, "main"), usd_rate=sofr_chain(folder)), [*SAVINGS, *LUMP])


def run_cash_eonia(folder: str, run: str) -> dict[str, str]:
    return run_plain(replace(base.load_main(folder, "main"), cash_rate=eonia_money_chain(folder)), CASH_ONLY)


def run_gross(folder: str, run: str) -> dict[str, str]:
    last_day = GROSS_LAST if run == "x_gross_1998" else base.DATA_END
    return run_plain(with_gross_returns(folder, base.load_main(folder, "main"), last_day), [*SAVINGS, *LUMP])


def run_cash_daily(folder: str, run: str) -> dict[str, str]:
    part = replace(base.load_main(folder, "main"), cash_rate=daily_money_chain(folder))
    paths = base.daily_paths(part)
    paths.level_cash = cash_levels(part.days, part.cash_rate, base.DAY30_LAST if run == "x_cash_daily_30" else None)
    return standard_output(base.compute_windows(part, paths, CASH_ONLY), CASH_ONLY)


def run_eur_funding(folder: str, run: str) -> dict[str, str]:
    part = base.load_main(folder, "main")
    paths = euro_funded_paths(part)
    return grid_output(month_grid(part, paths, "last", convert_2x=False), paths)


def run_other_day(folder: str, run: str) -> dict[str, str]:
    part = replace(base.load_main(folder, "main"), first_start=LATER_FIRST_START)
    paths = base.daily_paths(part)
    return grid_output(month_grid(part, paths, "first" if run == "x_first_day" else "mid"), paths)


def run_lump_mid(folder: str, run: str) -> dict[str, str]:
    part = base.load_main(folder, "main")
    paths = base.daily_paths(part)
    ratios = lump_ratios(month_grid(part, paths, "last"), paths, middle=True)
    windows: base.Windows = {
        ("main", "lumpmid", "2x", hurdle, years): entries for (hurdle, years), entries in ratios.items()
    }
    return standard_output(windows, LUMP_MID)


def run_end_year(folder: str, run: str) -> dict[str, str]:
    part = base.load_main(folder, "main")
    windows = base.compute_windows(part, base.daily_paths(part), SAVINGS)
    end_years = {
        (start + 12 * years) // 12 for years in YEARS for start, _ in windows[("main", "savings", "2x", "deposit", years)]
    }
    # Name and first and last end month left out.
    exclusions = [(f"{year:04d}", 12 * year, 12 * year + 11) for year in sorted(end_years)]
    exclusions.append((CRISIS_NAME, CRISIS_FIRST, CRISIS_LAST))
    metrics: base.Metrics = {}
    table: dict[str, Entries] = {}
    for name, first, last in exclusions:
        for hurdle in base.HURDLES:
            kept = [
                [
                    (start, q)
                    for start, q in windows[("main", "savings", "2x", hurdle, years)]
                    if not first <= start + 12 * years <= last
                ]
                for years in YEARS
            ]
            metrics[f"{name}_{hurdle}"] = reached_position(kept, empty_is_miss=False) + 1
            metrics[f"{name}_empty"] = sum(1 for entries in kept if not entries)  # the same for every hurdle
            table[f"{name}_{hurdle}_{base.MAX_YEARS}"] = kept[-1]
    return output(metrics, detail_text(table))


def disjoint_windows(starts: list[int], months: int) -> int:
    """Largest number of windows of equal length where each starts no earlier than the previous end month."""
    number = 0
    free_from: int | None = None
    for start in sorted(starts):
        if free_from is None or start >= free_from:
            number += 1
            free_from = start + months
    return number


def run_months(folder: str, run: str) -> dict[str, str]:
    part = base.load_main(folder, "main")
    paths = base.daily_paths(part)
    ratios = savings_ratios(month_grid(part, paths, "last"), paths, MONTH_DURATIONS)
    # Whole years up to 25 must be exactly the windows of run.py.
    reference = base.compute_windows(part, paths, SAVINGS)
    for hurdle in base.HURDLES:
        for years in YEARS:
            if ratios[(hurdle, 12 * years)] != reference[("main", "savings", "2x", hurdle, years)]:
                raise DataError(f"x_months: ganze Jahre weichen von run.py ab, Huerde {hurdle}, {years} Jahre")
    metrics: base.Metrics = {}
    for cap in CAPS:
        for hurdle in base.HURDLES:
            by_year = [ratios[(hurdle, 12 * years)] for years in range(1, cap + 1)]
            by_month = [ratios[(hurdle, months)] for months in range(MONTH_DURATIONS.start, 12 * cap + 1)]
            metrics[f"years_{hurdle}_cap{cap}"] = 1 + reached_position(by_year, empty_is_miss=True)
            metrics[f"months_{hurdle}_cap{cap}"] = MONTH_DURATIONS.start + reached_position(
                by_month, empty_is_miss=True
            )
        starts = [start for start, _ in ratios[("deposit", 12 * cap)]]
        metrics[f"disjoint_{cap}"] = disjoint_windows(starts, 12 * cap)
        metrics[f"starts_{cap}"] = len(starts)
    table = {f"main_savings_2x_{hurdle}_m{months:03d}": entries for (hurdle, months), entries in ratios.items()}
    return output(metrics, detail_text(table))


def run_us_rate_lag(folder: str, run: str) -> dict[str, str]:
    paper = base.monthly_rate(folder, "commercial_paper.csv")
    issue = base.monthly_rate(folder, "tbill_3m_issue.csv")
    secondary = base.monthly_rate(folder, "tbill_3m_secondary.csv")
    rate = base.chain(
        [
            (base.day_const("1930-12-31"), lagged(paper, base.month_const("1885-02"))),
            (base.day_const("1933-12-31"), lagged(issue, base.month_const("1931-01"))),
            (base.day_const("1954-06-30"), lagged(secondary, base.month_const("1934-01"))),
            (base.FOREVER, base.daily_rate(folder, "fed_funds.csv")),
        ]
    )
    part = replace(base.load_us(folder, "main", {}), usd_rate=rate, cash_rate=rate)
    windows = base.compute_windows(part, base.daily_paths(part), base.US_SAVINGS)
    metrics = base.year_metrics(windows, base.US_SAVINGS)
    # The comparison with the main part needs its durations; this run does not change them.
    main_part = base.load_main(folder, "main")
    main_windows = base.compute_windows(main_part, base.daily_paths(main_part), SAVINGS)
    main_years = {row[3]: base.reached_from(main_windows, row) for row in SAVINGS}
    for regime in base.US_PARTS:
        metrics[f"savings_hurdles_later_{regime}"] = sum(
            1
            for hurdle, years in main_years.items()
            if years <= base.MAX_YEARS and base.reached_from(windows, (regime, "savings", "2x", hurdle)) > years
        )
    metrics["min_starts_us"] = base.fewest_starts(windows, base.US_PARTS)
    return output(metrics, "\n".join(base.detail_lines(windows)) + "\n")


RUNS: dict[str, Callable[[str, str], dict[str, str]]] = {
    "x_end_year": run_end_year,
    "x_months": run_months,
    "x_first_day": run_other_day,
    "x_mid_month": run_other_day,
    "x_usd_cost_low": run_usd_cost_low,
    "x_no_spread": run_fees,
    "x_no_cost": run_fees,
    "x_cost_low": run_fees,
    "x_cost_high": run_fees,
    "x_eur_funding": run_eur_funding,
    "x_sofr": run_sofr,
    "x_cash_daily": run_cash_daily,
    "x_cash_daily_30": run_cash_daily,
    "x_cash_eonia": run_cash_eonia,
    "x_gross": run_gross,
    "x_gross_1998": run_gross,
    "x_lump_mid": run_lump_mid,
    "x_us_rate_lag": run_us_rate_lag,
}


def main(arguments: list[str]) -> int:
    if len(arguments) != 3:
        print("Aufruf: extra.py EINGABEORDNER LAUF AUSGABEORDNER", file=sys.stderr)
        return 1
    folder, run, target = arguments
    try:
        if run not in RUNS:
            raise DataError(f"unbekannter Lauf {run!r}")
        if os.path.exists(os.path.join(folder, "case.json")):
            raise DataError("case.json: Zusatzlaeufe gibt es nur fuer Eingabe A")
        files = RUNS[run](folder, run)
        for name, text in files.items():
            with open(os.path.join(target, name), "w", encoding="utf-8", newline="\n") as handle:
                handle.write(text)
    except (DataError, OSError, UnicodeDecodeError, csv.Error, ArithmeticError) as error:
        print(f"Abbruch: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
