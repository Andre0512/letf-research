"""Study lev2-holding-period-hurdles: compute every metric of one run.

Usage: python3 -I run.py INPUT_DIR RUN OUTPUT_DIR

The public method is described in plan.md, the file formats in comparison/INTERFACE.md.
Real runs and test cases share the same kernel; only loading differs.
"""

from __future__ import annotations

import csv
import json
import math
import os
import re
import sys
from bisect import bisect_left, bisect_right
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import date

MAX_YEARS = 25
MISS_LIMIT = 1 - 0.000000001
TIE_TOLERANCE = 1e-12
DEM_PER_EUR = 1.95583
MAX_AGE_RATE = 6
MAX_AGE_FX = 5
SPLIT_MIN_DAYS = 7
TAX_CASH = 0.26375
TAX_FUND = 0.184625

NUMBER = re.compile(r"[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?")
DAY = re.compile(r"\d{4}-\d{2}-\d{2}")
MONTH = re.compile(r"\d{4}-\d{2}")
YEAR = re.compile(r"\d{4}")

HURDLES = ("deposit", "inflation", "cash", "unlevered")
HURDLES_1X = ("deposit", "inflation", "cash")

RateFunction = Callable[[int], float]  # day ordinal -> rate in percent per year
PriceFunction = Callable[[int], float]  # month number -> price level
Row = tuple[str, str, str, str]  # part label, form, asset, hurdle
Windows = dict[tuple[str, str, str, str, int], list[tuple[int, float]]]


class DataError(Exception):
    """A data error or a case the rules do not cover."""


# --- dates ------------------------------------------------------------------------------------------------------


def month_number(year: int, month: int) -> int:
    return year * 12 + month - 1


def month_of(day: int) -> int:
    value = date.fromordinal(day)
    return month_number(value.year, value.month)


def first_of_month(month: int) -> int:
    return date(month // 12, month % 12 + 1, 1).toordinal()


def iso(day: int) -> str:
    return date.fromordinal(day).isoformat()


def month_text(month: int, separator: str = "-") -> str:
    return f"{month // 12:04d}{separator}{month % 12 + 1:02d}"


def parse_day(text: str, where: str) -> int:
    if not DAY.fullmatch(text):
        raise DataError(f"{where}: ungueltiges Datum {text!r}")
    try:
        return date.fromisoformat(text).toordinal()
    except ValueError as error:
        raise DataError(f"{where}: ungueltiges Datum {text!r}") from error


def parse_month(text: str, where: str) -> int:
    if not MONTH.fullmatch(text) or not 1 <= int(text[5:]) <= 12:
        raise DataError(f"{where}: ungueltiger Monat {text!r}")
    return month_number(int(text[:4]), int(text[5:]))


def parse_year(text: str, where: str) -> int:
    if not YEAR.fullmatch(text):
        raise DataError(f"{where}: ungueltiges Jahr {text!r}")
    return int(text)


KEY_PARSERS: dict[str, Callable[[str, str], int]] = {"date": parse_day, "month": parse_month, "year": parse_year}


def day_const(text: str) -> int:
    return parse_day(text, "Programm")


def month_const(text: str) -> int:
    return parse_month(text, "Programm")


# --- reading ----------------------------------------------------------------------------------------------------


def parse_number(text: str) -> float | None:
    """Return the number, or None when the field is not a number (no value on that day)."""
    stripped = text.strip()
    if not NUMBER.fullmatch(stripped):
        return None
    value = float(stripped)
    return value if math.isfinite(value) else None


def read_rows(folder: str, name: str) -> list[list[str]]:
    with open(os.path.join(folder, name), encoding="utf-8", newline="") as handle:
        rows = list(csv.reader(handle))
    if not rows or not rows[0]:
        raise DataError(f"{name}: keine Kopfzeile")
    for number, row in enumerate(rows[1:], start=2):
        if len(row) != len(rows[0]):
            raise DataError(f"{name}: Zeile {number} hat eine falsche Zahl von Feldern")
    return rows


def read_series(folder: str, name: str, key: str, column: str | None) -> dict[int, float | None]:
    """Read one value column by key. Without a column name the file must have exactly two columns."""
    rows = read_rows(folder, name)
    header = rows[0]
    if header[0] != key:
        raise DataError(f"{name}: erste Spalte ist nicht {key}")
    if column is None:
        if len(header) != 2:
            raise DataError(f"{name}: genau zwei Spalten erwartet")
        position = 1
    elif column in header:
        position = header.index(column)
    else:
        raise DataError(f"{name}: Spalte {column} fehlt")
    series: dict[int, float | None] = {}
    last: int | None = None
    for row in rows[1:]:
        current = KEY_PARSERS[key](row[0], name)
        if last is not None and current <= last:
            raise DataError(f"{name}: nicht aufsteigend sortiert bei {row[0]}")
        last = current
        series[current] = parse_number(row[position])
    return series


def only_numbers(series: dict[int, float | None]) -> dict[int, float]:
    return {key: value for key, value in series.items() if value is not None}


def positive_days(folder: str, name: str, column: str | None) -> dict[int, float]:
    values = only_numbers(read_series(folder, name, "date", column))
    for day, value in values.items():
        if value <= 0:
            raise DataError(f"{name}: Wert nicht groesser als null am {iso(day)}")
    return values


class DailySeries:
    """Value of a day, or the last earlier one of the same series up to a maximum age in calendar days."""

    def __init__(self, name: str, values: dict[int, float], max_age: int | None) -> None:
        self.name = name
        self.days = sorted(values)
        self.values = [values[day] for day in self.days]
        self.max_age = max_age

    def __call__(self, day: int) -> float:
        position = bisect_right(self.days, day) - 1
        if position < 0:
            raise DataError(f"{self.name}: kein Wert am oder vor dem {iso(day)}")
        if self.max_age is not None and day - self.days[position] > self.max_age:
            raise DataError(f"{self.name}: letzter Wert vor dem {iso(day)} ist zu alt ({iso(self.days[position])})")
        return self.values[position]


class MonthlySeries:
    """Value of a month; a missing month stops the run."""

    def __init__(self, name: str, values: dict[int, float]) -> None:
        self.name = name
        self.values = values

    def month(self, month: int) -> float:
        if month not in self.values:
            raise DataError(f"{self.name}: kein Wert fuer {month_text(month)}")
        return self.values[month]

    def __call__(self, day: int) -> float:
        return self.month(month_of(day))


def daily_rate(folder: str, name: str, max_age: int | None = MAX_AGE_RATE) -> DailySeries:
    return DailySeries(name, only_numbers(read_series(folder, name, "date", "rate_pct")), max_age)


def monthly_rate(folder: str, name: str) -> MonthlySeries:
    return MonthlySeries(name, only_numbers(read_series(folder, name, "month", "rate_pct")))


def monthly_prices(folder: str, name: str) -> MonthlySeries:
    values = only_numbers(read_series(folder, name, "month", "index"))
    for month, value in values.items():
        if value <= 0:
            raise DataError(f"{name}: Index nicht groesser als null im {month_text(month)}")
    return MonthlySeries(name, values)


def chain(segments: list[tuple[int, RateFunction]]) -> RateFunction:
    """Join rate series; each segment holds up to and including its last day, decided by the day itself."""

    def rate(day: int) -> float:
        for last_day, function in segments:
            if day <= last_day:
                return function(day)
        raise DataError(f"Zinskette: kein Abschnitt fuer {iso(day)}")

    return rate


# --- inputs of the kernel ---------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Fees:
    fee_2x: float
    fee_1x: float
    spread: float


@dataclass(frozen=True)
class PartInput:
    """Everything the kernel needs for one part (main or US)."""

    days: list[int]
    returns: list[float]  # returns[0] belongs to the base day and is never used
    usd_rate: RateFunction
    cash_rate: RateFunction
    fees: Fees
    fx: Callable[[int], float] | None
    price: PriceFunction
    first_start: int
    end_month: int
    groups: list[tuple[str, int, int]]  # label, first and last start month
    day30_last: int | None = None
    split: bool = False
    tax: bool = False
    indexed: bool = False


@dataclass
class Paths:
    """Cumulative growth per trading day; a total loss is recorded and its factor left out."""

    level_2x: list[float] = field(default_factory=lambda: [1.0])
    level_1x: list[float] = field(default_factory=lambda: [1.0])
    level_cash: list[float] = field(default_factory=lambda: [1.0])
    ruin_2x: list[int] = field(default_factory=lambda: [-1])  # index of the last total loss up to this day
    ruin_1x: list[int] = field(default_factory=lambda: [-1])
    split_steps: list[list[str]] = field(default_factory=list)


# --- kernel: daily calculation (section 5) ----------------------------------------------------------------------


def position_30(day: int) -> int:
    value = date.fromordinal(day)
    return 360 * value.year + 30 * value.month + min(value.day, 30)


def month_firsts_between(start: int, end: int) -> list[int]:
    """Firsts of a month strictly after start and strictly before end."""
    firsts = []
    month = month_of(start) + 1
    while first_of_month(month) < end:
        firsts.append(first_of_month(month))
        month += 1
    return firsts


def extend(levels: list[float], ruins: list[int], factor: float, index: int) -> None:
    if factor > 0:
        levels.append(levels[-1] * factor)
        ruins.append(ruins[-1])
    else:
        levels.append(levels[-1])
        ruins.append(index)


def daily_paths(part: PartInput) -> Paths:
    paths = Paths()
    fees = part.fees
    for index in range(1, len(part.days)):
        previous, today = part.days[index - 1], part.days[index]
        days = today - previous
        bounds = [previous, today]
        if part.split and days > SPLIT_MIN_DAYS:
            firsts = month_firsts_between(previous, today)
            if firsts:
                bounds = [previous, *firsts, today]
                paths.split_steps.append([iso(previous), iso(today)])
        thirty = part.day30_last is not None and previous <= part.day30_last
        financing = 0.0
        cash_factor = 1.0
        for begin, end in zip(bounds, bounds[1:], strict=False):
            financing += (part.usd_rate(begin) / 100 + fees.spread) * (end - begin) / 360
            cash = part.cash_rate(begin) / 100
            if part.tax and cash > 0:
                cash *= 1 - TAX_CASH
            interest_days = position_30(end) - position_30(begin) if thirty else end - begin
            cash_factor *= 1 + cash * interest_days / 360
        if cash_factor <= 0:
            raise DataError(f"Geldmarkt: Faktor nicht groesser als null am {iso(today)}")
        change = part.returns[index]
        extend(paths.level_2x, paths.ruin_2x, 1 + 2 * change - financing - fees.fee_2x * days / 365, index)
        extend(paths.level_1x, paths.ruin_1x, 1 + change - fees.fee_1x * days / 365, index)
        paths.level_cash.append(paths.level_cash[-1] * cash_factor)
    return paths


# --- kernel: windows and hurdles (section 5) --------------------------------------------------------------------


def quotient(numerator: float, denominator: float, start: int) -> float:
    if numerator == 0:
        return 0.0
    if not denominator > 0:
        raise DataError(f"Nenner einer Huerde nicht groesser als null, Startmonat {month_text(start)}")
    value = numerator / denominator
    if not math.isfinite(value):
        raise DataError(f"Verhaeltnis ist keine endliche Zahl, Startmonat {month_text(start)}")
    return value


def group_of(part: PartInput, month: int) -> str | None:
    for label, first, last in part.groups:
        if first <= month <= last:
            return label
    return None


def compute_windows(part: PartInput, paths: Paths, rows: list[Row]) -> Windows:
    count = part.end_month - part.first_start + 1
    last_index: dict[int, int] = {}
    for index, day in enumerate(part.days):
        last_index[month_of(day)] = index

    # Per calendar month: purchase day, i.e. the last trading day or, without one, the first trading day afterwards.
    has_day = [part.first_start + offset in last_index for offset in range(count)]
    missing = len(part.days)
    buy = [missing] * count
    for offset in range(count):
        month = part.first_start + offset
        buy[offset] = last_index[month] if has_day[offset] else bisect_left(part.days, first_of_month(month))

    # Values on the purchase day. In a month with a trading day it is also the end day of windows ending there.
    value_2x = [math.nan] * count
    value_1x = [math.nan] * count
    value_cash = [math.nan] * count
    price = [math.nan] * count
    for offset, index in enumerate(buy):
        if index == missing:
            continue  # no later trading day; such a month cannot lie in any window
        day = part.days[index]
        rate = part.fx(day) if part.fx is not None else 1.0
        value_2x[offset] = paths.level_2x[index] * rate
        value_1x[offset] = paths.level_1x[index] * rate
        value_cash[offset] = paths.level_cash[index]
        price[offset] = part.price(month_of(day))

    # Units bought per instalment. With indexed instalments the weight is P(k_j); P(k_1) is divided out per window.
    weight = list(price) if part.indexed else [1.0] * count
    units_2x = [w / v for w, v in zip(weight, value_2x, strict=True)]
    units_1x = [w / v for w, v in zip(weight, value_1x, strict=True)]
    units_cash = [w / v for w, v in zip(weight, value_cash, strict=True)]
    units_price = [w / p for w, p in zip(weight, price, strict=True)]

    windows: Windows = {(*row, years): [] for row in rows for years in range(1, MAX_YEARS + 1)}
    wanted: dict[tuple[str, str], list[tuple[str, str]]] = {}
    for label, form, asset, hurdle in rows:
        wanted.setdefault((label, form), []).append((asset, hurdle))

    for a in range(count):
        start = part.first_start + a
        label_of_start = group_of(part, start)
        if not has_day[a] or label_of_start is None:
            continue
        savings = wanted.get((label_of_start, "savings"), [])
        lump = wanted.get((label_of_start, "lump"), [])
        for years in range(1, MAX_YEARS + 1):
            e = a + 12 * years
            if e >= count:
                break
            if not has_day[e]:
                continue
            ruin_2x = paths.ruin_2x[buy[e]]
            ruin_1x = paths.ruin_1x[buy[e]]
            if savings:
                # Purchases before the last total loss are worth zero; purchase days never decrease.
                alive_2x = bisect_left(buy, ruin_2x, a, e)
                alive_1x = bisect_left(buy, ruin_1x, a, e)
                base = weight[a]
                paid = math.fsum(weight[a:e]) / base
                end_2x = value_2x[e] * math.fsum(units_2x[alive_2x:e]) / base
                end_1x = value_1x[e] * math.fsum(units_1x[alive_1x:e]) / base
                if part.tax:
                    end_2x -= TAX_FUND * max(0.0, end_2x - paid)
                numerators = {"2x": end_2x, "1x": end_1x}
                denominators = {
                    "deposit": paid,
                    "inflation": price[e] * math.fsum(units_price[a:e]) / base,
                    "cash": value_cash[e] * math.fsum(units_cash[a:e]) / base,
                    "unlevered": end_1x,
                }
                for asset, hurdle in savings:
                    q = quotient(numerators[asset], denominators[hurdle], start)
                    windows[(label_of_start, "savings", asset, hurdle, years)].append((start, q))
            if lump:
                growth_2x = value_2x[e] / value_2x[a] if buy[a] >= ruin_2x else 0.0
                growth_1x = value_1x[e] / value_1x[a] if buy[a] >= ruin_1x else 0.0
                numerators = {"2x": growth_2x, "1x": growth_1x}
                denominators = {
                    "deposit": 1.0,
                    "inflation": price[e] / price[a],
                    "cash": value_cash[e] / value_cash[a],
                    "unlevered": growth_1x,
                }
                for asset, hurdle in lump:
                    q = quotient(numerators[asset], denominators[hurdle], start)
                    windows[(label_of_start, "lump", asset, hurdle, years)].append((start, q))
    return windows


# --- evaluation (sections 5 and 6) ------------------------------------------------------------------------------


def misses(entries: list[tuple[int, float]]) -> int:
    return sum(1 for _, q in entries if q < MISS_LIMIT)


def reached_from(windows: Windows, row: Row) -> int:
    """Longest duration with a miss (or without any window) plus one; 1 without a miss, 26 when 25 misses."""
    for years in range(MAX_YEARS, 0, -1):
        entries = windows[(*row, years)]
        if not entries or misses(entries) > 0:
            return years + 1
    return 1


def smallest(entries: list[tuple[int, float]]) -> float | None:
    return min((q for _, q in entries), default=None)


def row_label(row: Row, years: int) -> str:
    return f"{'_'.join(row)}_{years:02d}"


def detail_lines(windows: Windows) -> list[str]:
    lines = []
    for (part, form, asset, hurdle, years), entries in windows.items():
        label = row_label((part, form, asset, hurdle), years)
        worst = smallest(entries)
        if worst is None:
            lines.append((label, f"{label},0,0,,"))
            continue
        limit = worst * (1 + TIE_TOLERANCE)
        worst_start = min(start for start, q in entries if q <= limit)
        lines.append(
            (label, f"{label},{len(entries)},{misses(entries)},{worst!r},{month_text(worst_start, '')}"),
        )
    return ["label,starts,misses,worst_ratio,worst_start", *(line for _, line in sorted(lines))]


def window_lines(windows: Windows) -> list[str]:
    lines = []
    for (part, form, asset, hurdle, years), entries in windows.items():
        label = row_label((part, form, asset, hurdle), years)
        lines.extend((label, start, f"{label},{month_text(start, '')},{q!r}") for start, q in entries)
    return ["label,start,q", *(line for _, _, line in sorted(lines))]


Metrics = dict[str, float | int | None]


def year_metrics(windows: Windows, rows: list[Row]) -> Metrics:
    result: Metrics = {}
    for row in rows:
        part, form, asset, hurdle = row
        suffix = "" if part == "main" else f"_{part}"
        result[f"{form}_years_{hurdle}_{asset}{suffix}"] = reached_from(windows, row)
    return result


def fewest_starts(windows: Windows, parts: tuple[str, ...]) -> int:
    return min(
        len(windows[(part, "savings", "2x", "deposit", years)]) for part in parts for years in range(1, MAX_YEARS + 1)
    )


def main_metrics(windows: Windows, rows: list[Row], months_total: int, with_us: bool) -> Metrics:
    # In the US part the lump sum only appears in detail.csv.
    result = year_metrics(windows, [row for row in rows if row[0] == "main" or row[1] == "savings"])
    savings = {hurdle: reached_from(windows, ("main", "savings", "2x", hurdle)) for hurdle in HURDLES}
    lump = {hurdle: reached_from(windows, ("main", "lump", "2x", hurdle)) for hurdle in HURDLES}
    result["savings_years_all_2x"] = max(savings.values())
    for hurdle in HURDLES:
        years = min(savings[hurdle], MAX_YEARS)
        result[f"savings_starts_{hurdle}_2x"] = len(windows[("main", "savings", "2x", hurdle, years)])
        result[f"savings_windows_{hurdle}_2x"] = months_total // (12 * years)
        for span in (5, 15, 25):
            result[f"savings_worst_{hurdle}_{span}y"] = smallest(windows[("main", "savings", "2x", hurdle, span)])
    result["hurdles_savings_later"] = sum(1 for hurdle in HURDLES if savings[hurdle] > lump[hurdle])
    result["hurdles_savings_earlier"] = sum(1 for hurdle in HURDLES if savings[hurdle] < lump[hurdle])
    result["min_starts_main"] = fewest_starts(windows, ("main",))
    if with_us:
        for part in ("us_pre", "us_post"):
            result[f"savings_hurdles_later_{part}"] = sum(
                1
                for hurdle in HURDLES
                if savings[hurdle] <= MAX_YEARS
                and reached_from(windows, (part, "savings", "2x", hurdle)) > savings[hurdle]
            )
        result["min_starts_us"] = fewest_starts(windows, ("us_pre", "us_post"))
    return result


# --- runs (section 7) -------------------------------------------------------------------------------------------


def make_rows(parts: tuple[str, ...], form: str, asset: str, hurdles: tuple[str, ...]) -> list[Row]:
    return [(part, form, asset, hurdle) for part in parts for hurdle in hurdles]


US_PARTS = ("us_pre", "us_post")
ALL_PARTS = ("main", *US_PARTS)
US_SAVINGS = make_rows(US_PARTS, "savings", "2x", HURDLES)
MAIN_SAVINGS = make_rows(("main",), "savings", "2x", HURDLES)
ALL_SAVINGS = make_rows(ALL_PARTS, "savings", "2x", HURDLES)

RUN_ROWS: dict[str, list[Row]] = {
    "main": [
        *ALL_SAVINGS,
        *make_rows(ALL_PARTS, "lump", "2x", HURDLES),
        *make_rows(("main",), "savings", "1x", HURDLES_1X),
        *make_rows(("main",), "lump", "1x", HURDLES_1X),
    ],
    "cost_low": ALL_SAVINGS,
    "cost_high": ALL_SAVINGS,
    "index_no_fee": [("main", "savings", "2x", "unlevered"), ("main", "lump", "2x", "unlevered")],
    "fixed_starts": make_rows(("main", "us_post"), "savings", "2x", HURDLES),
    "raw_values": ALL_SAVINGS,
    "rate_indexed": MAIN_SAVINGS,
    "usd": [*MAIN_SAVINGS, *make_rows(("main",), "lump", "2x", HURDLES_1X)],
    "fx_frankfurt": MAIN_SAVINGS,
    "cash_mro": [("main", "savings", "2x", "cash")],
    "tax": [("main", "savings", "2x", "inflation"), ("main", "savings", "2x", "cash")],
    "us_call_money": US_SAVINGS,
    "us_rate_bridge": US_SAVINGS,
    "us_cp_1937": US_SAVINGS,
    "us_cpi_alt": [("us_pre", "savings", "2x", "inflation")],
    "us_closure_split": US_SAVINGS,
}
CASE_RUNS = ("main", "rate_indexed", "tax")

RUN_FEES: dict[str, Fees] = {
    "cost_low": Fees(fee_2x=0.005, fee_1x=0.002, spread=0.0002963),
    "cost_high": Fees(fee_2x=0.006, fee_1x=0.002, spread=0.015),
    "index_no_fee": Fees(fee_2x=0.006, fee_1x=0.0, spread=0.005),
}
BASE_FEES = Fees(fee_2x=0.006, fee_1x=0.002, spread=0.005)


# --- shared price and currency rules ----------------------------------------------------------------------------


def yearly_to_month(name: str, yearly: dict[int, float], month: int, scale: float) -> float:
    """Spread yearly values that hold for the middle of the year over months, geometrically."""
    year, number = month // 12, month % 12 + 1
    if number <= 6:
        first, second, share = year - 1, year, (number + 5.5) / 12
    else:
        first, second, share = year, year + 1, (number - 6.5) / 12
    for needed in (first, second):
        if needed not in yearly:
            raise DataError(f"{name}: kein Wert fuer {needed}")
    return float(yearly[first] ** (1 - share) * yearly[second] ** share * scale)


def yearly_values(folder: str, name: str, column: str) -> dict[int, float]:
    values = only_numbers(read_series(folder, name, "year", column))
    for year, value in values.items():
        if value <= 0:
            raise DataError(f"{name}: Index nicht groesser als null im Jahr {year}")
    return values


def euro_per_dollar(name: str, dem: dict[int, float], euro: dict[int, float], dem_last: int) -> DailySeries:
    """D-Mark quotes up to dem_last, ECB quotes afterwards; gaps take the last earlier rate of the joined series."""
    joined = {day: value / DEM_PER_EUR for day, value in dem.items() if day <= dem_last}
    joined.update({day: 1 / value for day, value in euro.items() if day > dem_last})
    return DailySeries(name, joined, MAX_AGE_FX)


# --- loading A: real series -------------------------------------------------------------------------------------

DATA_END = day_const("2026-11-30")
END_MONTH = month_const("2026-11")
MAIN_FIRST_DAY = day_const("1972-07-31")
US_BASE_DAY = day_const("1885-02-16")
US_FIRST_ROW = day_const("1885-02-17")
US_JOIN_DAY = day_const("1927-12-30")
US_SECOND_REGIME = month_const("1914-11")
FIXED_LAST_START = month_const("2001-11")
DEM_LAST_DAY = day_const("1998-12-31")
DAY30_LAST = day_const("1990-06-30")
FOREVER = date.max.toordinal()


def corrected_levels(folder: str, series: str, run: str) -> dict[int, float]:
    """Index levels with the correction list applied, except in run raw_values."""
    levels = positive_days(folder, f"{series}.csv", "close")
    if run == "raw_values":
        return levels
    name = "corrections.csv"
    rows = read_rows(folder, name)
    header = rows[0]
    for column in ("date", "series", "action", "value"):
        if column not in header:
            raise DataError(f"{name}: Spalte {column} fehlt")
    seen: set[int] = set()
    for row in rows[1:]:
        record = dict(zip(header, row, strict=True))
        day = parse_day(record["date"], name)
        if record["series"] not in ("spx_gross", "msci_world_net"):
            raise DataError(f"{name}: unbekannte Reihe am {iso(day)}")
        if record["action"] not in ("replace", "drop"):
            raise DataError(f"{name}: unbekannter Eingriff am {iso(day)}")
        if record["series"] != series:
            continue
        if day in seen:
            raise DataError(f"{name}: zwei Eingriffe in {series} am {iso(day)}")
        seen.add(day)
        if day not in levels:
            raise DataError(f"{name}: {series} hat keinen Wert am {iso(day)}")
        if record["action"] == "drop":
            del levels[day]
            continue
        value = parse_number(record["value"])
        if value is None or value <= 0:
            raise DataError(f"{name}: ungueltiger Ersatzwert am {iso(day)}")
        levels[day] = value
    return levels


def level_returns(name: str, levels: dict[int, float], first: int) -> tuple[list[int], list[float]]:
    days = sorted(day for day in levels if first <= day <= DATA_END)
    if not days or days[0] != first:
        raise DataError(f"{name}: kein Wert am {iso(first)}")
    if days[-1] != DATA_END:
        raise DataError(f"{name}: kein Wert am {iso(DATA_END)}")
    returns = [0.0]
    returns.extend(levels[today] / levels[previous] - 1 for previous, today in zip(days, days[1:], strict=False))
    return days, returns


def german_prices(folder: str) -> PriceFunction:
    west = monthly_prices(folder, "cpi_west_germany.csv")
    germany = monthly_prices(folder, "cpi_germany.csv")
    link = month_const("1991-01")
    ratio = west.month(link) / germany.month(link)

    def price(month: int) -> float:
        return west.month(month) if month < link else germany.month(month) * ratio

    return price


def us_prices(folder: str, column: str, early: bool = True) -> PriceFunction:
    bls = monthly_prices(folder, "cpi_us.csv")
    link = month_const("1913-01")
    gap = month_const("2025-10")
    if early:
        before_name = "cpi_us_before_1913.csv"
        yearly = yearly_values(folder, before_name, column)
        if 1913 not in yearly:
            raise DataError(f"{before_name}: kein Wert fuer 1913")
        scale = math.fsum(bls.month(link + offset) for offset in range(12)) / 12 / yearly[1913]

    def price(month: int) -> float:
        if month < link and early:
            return yearly_to_month(before_name, yearly, month, scale)
        if month == gap:
            return math.sqrt(bls.month(gap - 1) * bls.month(gap + 1))
        return bls.month(month)

    return price


def load_main(folder: str, run: str, world_only: bool = False) -> PartInput:
    name = "msci_world_net"
    days, returns = level_returns(f"{name}.csv", corrected_levels(folder, name, run), MAIN_FIRST_DAY)
    first_start = month_const("1972-07")
    last_start = FIXED_LAST_START if run == "fixed_starts" else END_MONTH
    fed_funds = daily_rate(folder, "fed_funds.csv")
    fees = RUN_FEES.get(run, BASE_FEES)
    groups = [("main", first_start, last_start)]
    if run == "usd":
        prices = us_prices(folder, "e135", early=not world_only)
        return PartInput(days, returns, fed_funds, fed_funds, fees, None, prices, first_start, END_MONTH, groups)
    policy_name = "ecb_main_refi_rate.csv" if run == "cash_mro" else "ecb_deposit_rate.csv"
    cash = chain(
        [
            (day_const("2012-05-31"), daily_rate(folder, "money_frankfurt.csv")),
            (day_const("2017-03-14"), daily_rate(folder, policy_name, None)),
            (day_const("2019-09-30"), daily_rate(folder, "pre_estr.csv")),
            (FOREVER, daily_rate(folder, "estr.csv")),
        ]
    )
    dem_name = "usd_dem_frankfurt.csv" if run == "fx_frankfurt" else "usd_dem_h10.csv"
    euro_name = "eur_usd_ecb.csv"
    fx = euro_per_dollar(
        f"{dem_name}/{euro_name}",
        positive_days(folder, dem_name, "dem_per_usd"),
        positive_days(folder, euro_name, "usd_per_eur"),
        DEM_LAST_DAY,
    )
    return PartInput(
        days,
        returns,
        fed_funds,
        cash,
        fees,
        fx,
        german_prices(folder),
        first_start,
        END_MONTH,
        groups,
        day30_last=DAY30_LAST,
        tax=run == "tax",
        indexed=run == "rate_indexed",
    )


def us_equity(folder: str, run: str) -> tuple[list[int], list[float]]:
    name = "us_equity_1885.csv"
    series = read_series(folder, name, "date", "total_return")
    early = {day: value for day, value in series.items() if day <= US_JOIN_DAY}
    if not early or min(early) != US_FIRST_ROW:
        raise DataError(f"{name}: erste Zeile ist nicht {iso(US_FIRST_ROW)}")
    if US_JOIN_DAY not in early:
        raise DataError(f"{name}: kein Wert am {iso(US_JOIN_DAY)}")
    days = [US_BASE_DAY]
    returns = [0.0]
    for day in sorted(early):
        value = early[day]
        # Returns are decimals; an absolute value of 1 or more means a wrong unit or a broken row.
        if value is None or abs(value) >= 1:
            raise DataError(f"{name}: ungueltige Rendite am {iso(day)}")
        days.append(day)
        returns.append(value)
    later_days, later_returns = level_returns("spx_gross.csv", corrected_levels(folder, "spx_gross", run), US_JOIN_DAY)
    return days + later_days[1:], returns + later_returns[1:]


def bridge_constant(paper: MonthlySeries, issue: MonthlySeries, secondary: MonthlySeries) -> float:
    """Unweighted mean of the 84 monthly differences 1931-01 to 1937-12, in percentage points."""
    first, change, last = month_const("1931-01"), month_const("1934-01"), month_const("1937-12")
    differences = [
        paper.month(month) - (issue if month < change else secondary).month(month) for month in range(first, last + 1)
    ]
    return math.fsum(differences) / len(differences)


def load_us(folder: str, run: str, info: dict[str, object]) -> PartInput:
    days, returns = us_equity(folder, run)
    paper = monthly_rate(folder, "commercial_paper.csv")
    issue = monthly_rate(folder, "tbill_3m_issue.csv")
    secondary = monthly_rate(folder, "tbill_3m_secondary.csv")
    fed_funds = daily_rate(folder, "fed_funds.csv")
    first_cash: RateFunction = paper
    if run == "us_rate_bridge":
        constant = bridge_constant(paper, issue, secondary)
        info["bridge_pct"] = constant

        def bridged(day: int) -> float:
            return paper(day) - constant

        first_cash = bridged
    first_usd: RateFunction = monthly_rate(folder, "call_money.csv") if run == "us_call_money" else first_cash
    later: list[tuple[int, RateFunction]] = [
        (day_const("1933-12-31"), issue),
        (day_const("1954-06-30"), secondary),
        (FOREVER, fed_funds),
    ]
    first_last_day = day_const("1937-12-31") if run == "us_cp_1937" else day_const("1930-12-31")
    first_start = month_const("1885-02")
    last_start = FIXED_LAST_START if run == "fixed_starts" else END_MONTH
    return PartInput(
        days,
        returns,
        chain([(first_last_day, first_usd), *later]),
        chain([(day_const("1930-12-31"), first_cash), *later]),
        RUN_FEES.get(run, BASE_FEES),
        None,
        us_prices(folder, "e183" if run == "us_cpi_alt" else "e135"),
        first_start,
        END_MONTH,
        [("us_pre", first_start, US_SECOND_REGIME - 1), ("us_post", US_SECOND_REGIME, last_start)],
        split=run == "us_closure_split",
    )


# --- loading B: artificial test cases ---------------------------------------------------------------------------


def case_field(case: dict[str, object], name: str) -> object:
    if name not in case:
        raise DataError(f"case.json: Feld {name} fehlt")
    return case[name]


def case_text(case: dict[str, object], name: str) -> str:
    value = case_field(case, name)
    if not isinstance(value, str):
        raise DataError(f"case.json: Feld {name} ist kein Text")
    return value


def case_number(case: dict[str, object], name: str) -> float:
    value = case_field(case, name)
    if isinstance(value, bool) or not isinstance(value, int | float) or not math.isfinite(value):
        raise DataError(f"case.json: Feld {name} ist keine Zahl")
    return float(value)


def case_equity(folder: str, name: str, end_month: int) -> tuple[list[int], list[float]]:
    after_end = first_of_month(end_month + 1)
    series = {day: value for day, value in read_series(folder, name, "date", "total_return").items() if day < after_end}
    if not series:
        raise DataError(f"{name}: keine Handelstage")
    days = sorted(series)
    returns = [0.0]
    for day in days[1:]:
        value = series[day]
        if value is None:
            raise DataError(f"{name}: keine Rendite am {iso(day)}")
        returns.append(value)
    return days, returns


def case_rate(folder: str, name: str) -> RateFunction:
    if read_rows(folder, name)[0][0] == "month":
        return monthly_rate(folder, name)
    return daily_rate(folder, name)


def case_prices(folder: str) -> PriceFunction:
    monthly_name, yearly_name = "prices.csv", "prices_yearly.csv"
    has_monthly = os.path.exists(os.path.join(folder, monthly_name))
    has_yearly = os.path.exists(os.path.join(folder, yearly_name))
    if has_monthly == has_yearly:
        raise DataError(f"genau eine der Dateien {monthly_name} und {yearly_name} erwartet")
    if has_monthly:
        return monthly_prices(folder, monthly_name).month
    yearly = yearly_values(folder, yearly_name, "index")
    return lambda month: yearly_to_month(yearly_name, yearly, month, 1.0)


def load_case(folder: str, run: str) -> tuple[PartInput, PartInput | None]:
    with open(os.path.join(folder, "case.json"), encoding="utf-8") as handle:
        case = json.load(handle)
    if not isinstance(case, dict):
        raise DataError("case.json: kein Objekt")
    where = "case.json"
    end_month = parse_month(case_text(case, "end"), where)
    first_main = parse_month(case_text(case, "start_main"), where)
    dem_last = parse_day(case_text(case, "dem_last_day"), where)
    day30_last = parse_day(case_text(case, "day30_last"), where)
    split_main = case_field(case, "split_main")
    if not isinstance(split_main, bool):
        raise DataError("case.json: Feld split_main ist kein Wahrheitswert")
    fees = Fees(case_number(case, "fee_2x"), case_number(case, "fee_1x"), case_number(case, "spread"))
    usd_rate = case_rate(folder, "rate_usd.csv")
    prices = case_prices(folder)
    days, returns = case_equity(folder, "equity.csv", end_month)
    fx = euro_per_dollar(
        "dem_per_usd.csv/usd_per_eur.csv",
        positive_days(folder, "dem_per_usd.csv", None),
        positive_days(folder, "usd_per_eur.csv", None),
        dem_last,
    )
    main_part = PartInput(
        days,
        returns,
        usd_rate,
        case_rate(folder, "rate_cash.csv"),
        fees,
        fx,
        prices,
        first_main,
        end_month,
        [("main", first_main, end_month)],
        day30_last=day30_last,
        split=split_main,
        tax=run == "tax",
        indexed=run == "rate_indexed",
    )
    if not os.path.exists(os.path.join(folder, "equity_us.csv")):
        return main_part, None
    first_us = parse_month(case_text(case, "start_us"), where)
    second = parse_month(case_text(case, "us_second_regime"), where)
    us_days, us_returns = case_equity(folder, "equity_us.csv", end_month)
    us_part = PartInput(
        us_days,
        us_returns,
        usd_rate,
        usd_rate,
        fees,
        None,
        prices,
        first_us,
        end_month,
        [("us_pre", first_us, second - 1), ("us_post", second, end_month)],
    )
    return main_part, us_part


# --- program ----------------------------------------------------------------------------------------------------


def json_text(value: object) -> str:
    return json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n"


def calculate(folder: str, run: str, world_only: bool = False) -> dict[str, str]:
    """Return the content of every output file by name."""
    if run not in RUN_ROWS:
        raise DataError(f"unbekannter Lauf {run!r}")
    is_case = os.path.exists(os.path.join(folder, "case.json"))
    rows = RUN_ROWS[run]
    if world_only:
        if is_case:
            raise DataError("--world-only ist nur fuer echte Reihen vorgesehen")
        rows = [row for row in rows if row[0] == "main"]
        if not rows:
            raise DataError("Lauf enthaelt keinen MSCI World")
    info: dict[str, object] = {}
    main_part: PartInput | None = None
    us_part: PartInput | None = None
    if is_case:
        if run not in CASE_RUNS:
            raise DataError(f"case.json: Lauf {run} ist fuer Testfaelle nicht vorgesehen")
        main_part, us_part = load_case(folder, run)
        if us_part is None:
            rows = [row for row in rows if row[0] == "main"]
    else:
        if any(row[0] == "main" for row in rows):
            main_part = load_main(folder, run, world_only)
        if any(row[0] != "main" for row in rows):
            us_part = load_us(folder, run, info)

    windows: Windows = {}
    main_rows = [row for row in rows if row[0] == "main"]
    us_rows = [row for row in rows if row[0] != "main"]
    if main_part is not None and main_rows:
        windows.update(compute_windows(main_part, daily_paths(main_part), main_rows))
    if us_part is not None and us_rows:
        us_paths = daily_paths(us_part)
        windows.update(compute_windows(us_part, us_paths, us_rows))
        if run == "us_closure_split":
            info["split_steps"] = us_paths.split_steps

    if run == "main":
        if main_part is None:
            raise DataError("Hauptteil fehlt")
        months_total = main_part.end_month - main_part.first_start
        metrics = main_metrics(windows, rows, months_total, bool(us_rows))
    else:
        metrics = year_metrics(windows, rows)

    detail_name = "detail.csv" if run == "main" else f"detail_{run}.csv"
    files = {
        "metrics.json": json_text(metrics),
        detail_name: "\n".join(detail_lines(windows)) + "\n",
        "info.json": json_text(info),
    }
    if is_case:
        files["windows.csv"] = "\n".join(window_lines(windows)) + "\n"
    return files


def main(arguments: list[str]) -> int:
    world_only = arguments[:1] == ["--world-only"]
    if world_only:
        arguments = arguments[1:]
    if len(arguments) != 3:
        print("Aufruf: run.py [--world-only] EINGABEORDNER LAUF AUSGABEORDNER", file=sys.stderr)
        return 1
    folder, run, target = arguments
    try:
        files = calculate(folder, run, world_only)
        for name, text in files.items():
            with open(os.path.join(target, name), "w", encoding="utf-8", newline="\n") as handle:
                handle.write(text)
    except (DataError, OSError, UnicodeDecodeError, csv.Error, json.JSONDecodeError) as error:
        print(f"Abbruch: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
