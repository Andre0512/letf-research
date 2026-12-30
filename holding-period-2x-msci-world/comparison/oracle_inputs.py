"""Write the synthetic input folders of the oracle cases (plan.md section 8). Contains no expected values.

Usage: python3 -I comparison/oracle_inputs.py OUTPUT_FOLDER
"""

import json
import sys
from collections.abc import Callable
from datetime import date, timedelta
from pathlib import Path

DAYS = [date(2001, 1, 1) + timedelta(i) for i in range((date(2030, 12, 31) - date(2001, 1, 1)).days + 1)]
MONTHS = [(y, m) for y in range(2001, 2031) for m in range(1, 13)]
RUNS = {19: "rate_indexed", 20: "tax"}
STEP = date(2010, 6, 30)
HIT, RISE = (1.01**-90 - 1) / 2, (1.01**90 - 1) / 2
FEES = {"fee_2x": 0.006, "fee_1x": 0.002, "spread": 0.005}
Daily = Callable[[date], float]


def on_first(value: float, special: dict[date, float] | None = None) -> Daily:
    return lambda d: (special or {}).get(d, value if d.day == 1 else 0.0)


def june(d: date) -> float:
    if (d.month, d.day) == (6, 15):
        return HIT if d.year % 2 == 0 else RISE
    return 0.005 if d.day == 1 else 0.0


def gap(first: date, last: date) -> Callable[[date], bool]:
    return lambda d: first <= d <= last


AUTUMN = gap(date(2010, 8, 1), date(2010, 11, 30))
EARLY = on_first(0.005, {date(2001, 2, 15): -0.25})
CASES: dict[int, dict] = {
    1: {},
    2: {"r": lambda d: {1: 0.1, 2: -0.1}.get(d.day, 0.0)},
    3: {"usd": lambda d: 3.6, "case": FEES},
    4: {"r": on_first(0.005, {date(2010, 6, 15): HIT})},
    5: {"usd": lambda d: 3.6, "case": FEES, "skip": AUTUMN},
    6: {"dem": 3.91166, "price": lambda y, m: 1.0 if y < 2010 else 2.0},
    7: {"r": june},
    8: {"usd": lambda d: 0.0 if d <= STEP else 3.6},
    9: {"yearly": lambda y: 1.0 if y < 2010 else 2.0},
    10: {"r_us": on_first(0.005, {date(2004, 6, 15): HIT})},
    11: {"r": lambda d: -0.6 if d == date(2010, 6, 15) else 0.0},
    12: {"cash": lambda d: 3.6, "case": {"day30_last": "2010-06-30"}},
    13: {
        "usd_month": lambda y, m: {(2010, 9): 3.6, (2010, 10): 7.2, (2010, 11): 3.6}.get((y, m), 0.0),
        "skip": gap(date(2010, 8, 16), date(2010, 11, 14)),
        "case": {"split_main": True},
    },
    14: {"r": on_first(0.01), "price": lambda y, m: 1.01 ** ((y - 2001) * 12 + m - 1)},
    15: {"r": on_first(0.005, {date(2030, 12, 15): -0.25})},
    16: {"r": EARLY},
    17: {
        "r": lambda d: {date(2010, 12, 1): 0.25, date(2010, 12, 15): 0.5}.get(d, 0.0),
        "cash": lambda d: 3600.0 if d == date(2010, 12, 20) else 0.0,
        "price": lambda y, m: 1.0 if (y, m) < (2010, 12) else 2.0,
        "skip": AUTUMN,
    },
    18: {"r": lambda d: 0.25 if d == date(2009, 10, 15) else 0.0, "dem": 3.91166},
    19: {"r": on_first(0.01), "price": lambda y, m: 1.01 ** ((y - 2001) * 12 + m - 1)},
    20: {"r": EARLY, "cash": lambda d: 3600.0 if d == date(2001, 12, 20) else 0.0},
}


def zero(day: date) -> float:
    return 0.0


def write(path: Path, header: str, rows: list[tuple[str, float]]) -> None:
    path.write_text(header + "\n" + "".join(f"{a},{b!r}\n" for a, b in rows), encoding="utf-8")


def build(folder: Path, spec: dict) -> None:
    folder.mkdir(parents=True)
    skip = spec.get("skip", lambda d: False)
    days = [d for d in DAYS if not skip(d)]
    write(folder / "equity.csv", "date,total_return", [(d.isoformat(), spec.get("r", zero)(d)) for d in days])
    if "r_us" in spec:
        write(folder / "equity_us.csv", "date,total_return", [(d.isoformat(), spec["r_us"](d)) for d in days])
    if "usd_month" in spec:
        rows = [(f"{y}-{m:02d}", spec["usd_month"](y, m)) for y, m in MONTHS]
        write(folder / "rate_usd.csv", "month,rate_pct", rows)
        write(folder / "rate_cash.csv", "month,rate_pct", rows)
    else:
        usd = spec.get("usd", zero)
        write(folder / "rate_usd.csv", "date,rate_pct", [(d.isoformat(), usd(d)) for d in DAYS])
        write(folder / "rate_cash.csv", "date,rate_pct", [(d.isoformat(), spec.get("cash", usd)(d)) for d in DAYS])
    dem = spec.get("dem", 1.95583)
    write(folder / "dem_per_usd.csv", "date,dem_per_usd", [(d.isoformat(), dem) for d in DAYS if d.year < 2010])
    write(folder / "usd_per_eur.csv", "date,usd_per_eur", [(d.isoformat(), 1.0) for d in DAYS if d.year >= 2010])
    if "yearly" in spec:
        write(folder / "prices_yearly.csv", "year,index", [(str(y), spec["yearly"](y)) for y in range(2000, 2032)])
    else:
        price = spec.get("price", lambda y, m: 1.0)
        write(folder / "prices.csv", "month,index", [(f"{y}-{m:02d}", price(y, m)) for y, m in MONTHS])
    case = {
        "start_main": "2001-01",
        "start_us": "2001-01",
        "end": "2030-12",
        "us_second_regime": "2004-06",
        "dem_last_day": "2009-12-31",
        "day30_last": "1990-06-30",
        "fee_2x": 0.0,
        "fee_1x": 0.0,
        "spread": 0.0,
        "split_main": False,
        **spec.get("case", {}),
    }
    (folder / "case.json").write_text(json.dumps(case, indent=2, sort_keys=True) + "\n", encoding="utf-8")


if __name__ == "__main__":
    for number, spec in CASES.items():
        build(Path(sys.argv[1]) / f"o{number}", spec)
