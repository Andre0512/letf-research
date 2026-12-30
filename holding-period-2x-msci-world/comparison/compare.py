"""Compare calculators with the oracle and with each other (plan.md section 8). Never shown to a calculator.

Usage: python3 -I comparison/compare.py oracle OUTPUT_ROOT            folders o1 ... o20
       python3 -I comparison/compare.py snapshot FIRST SECOND         two folders with prepared series
       python3 -I comparison/compare.py runs FIRST SECOND [RUN ...]   roots with one folder per run

Messages name only the place of a deviation, never its size or sign. Exit 0: equal, 1: deviation, 2: missing file.
"""

import csv
import json
import math
import sys
from pathlib import Path

STUDY = Path(__file__).resolve().parent.parent
RATIO_TOL = 1e-6
RUNS = [
    "main",
    "cost_low",
    "cost_high",
    "index_no_fee",
    "fixed_starts",
    "raw_values",
    "rate_indexed",
    "usd",
    "fx_frankfurt",
    "cash_mro",
    "tax",
    "us_call_money",
    "us_rate_bridge",
    "us_cp_1937",
    "us_cpi_alt",
    "us_closure_split",
]
ORACLE_RUN = {19: "rate_indexed", 20: "tax"}
SERIES = [
    "msci_world_net",
    "spx_gross",
    "us_equity_1885",
    "fed_funds",
    "usd_dem_h10",
    "usd_dem_frankfurt",
    "eur_usd_ecb",
    "money_frankfurt",
    "ecb_deposit_rate",
    "ecb_main_refi_rate",
    "pre_estr",
    "estr",
    "cpi_west_germany",
    "cpi_germany",
    "cpi_us",
    "cpi_us_before_1913",
    "commercial_paper",
    "call_money",
    "tbill_3m_issue",
    "tbill_3m_secondary",
]
Table = dict[str, dict[str, str]]


def detail_name(run: str) -> str:
    return "detail.csv" if run == "main" else f"detail_{run}.csv"


def table(path: Path, key: str = "label") -> Table:
    with path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    out = {row[key]: row for row in rows}
    if len(out) != len(rows):
        raise ValueError(f"{path.name}: duplicate {key}")
    return out


def number(text: str) -> float | None:
    try:
        value = float(text)
    except ValueError:
        return None
    return value if math.isfinite(value) else None


def oracle(root: Path) -> list[str]:
    bad: list[str] = []
    checked = 0
    for n in range(1, 21):
        spec = json.loads((STUDY / "oracle" / f"o{n}" / "expected.json").read_text(encoding="utf-8"))
        wanted = {**spec["metrics"], **{k: eval(f, {"__builtins__": {}}) for k, f in spec["formulas"].items()}}
        folder = root / f"o{n}"
        if not (folder / "metrics.json").exists():
            print(f"o{n}: not run")
            continue
        metrics = json.loads((folder / "metrics.json").read_text(encoding="utf-8"))
        rows = table(folder / detail_name(ORACLE_RUN.get(n, "main")))
        with (folder / "windows.csv").open(encoding="utf-8", newline="") as handle:
            windows = {(r["label"], r["start"]): r["q"] for r in csv.DictReader(handle)}
        for key, want in wanted.items():
            checked += 1
            label, _, column = key.partition(".")
            if not column:
                got = metrics.get(key)
            elif column.startswith("q_"):
                got = number(windows.get((label, column[2:]), ""))
            else:
                got = number(rows.get(label, {}).get(column, ""))
            is_ratio = column == "worst_ratio" or column.startswith("q_") or "savings_worst_" in key
            exact = isinstance(want, int) and not is_ratio
            if got is None or (got != want if exact else abs(got - want) > spec["tolerance_abs"]):
                bad.append(f"o{n}: {key}")
    if not checked:
        raise ValueError("no oracle case was run")
    print(f"oracle: {checked} values checked")
    return bad


def snapshot(first: Path, second: Path) -> list[str]:
    bad: list[str] = []
    for name in SERIES:
        a, b = (list(csv.reader((p / f"{name}.csv").open(encoding="utf-8", newline=""))) for p in (first, second))
        if a[0] != b[0]:
            bad.append(f"{name}: header")
        left, right = ({r[0]: [number(v) for v in r[1:]] for r in rows[1:]} for rows in (a, b))
        left, right = ({k: v for k, v in s.items() if any(x is not None for x in v)} for s in (left, right))
        only = sorted(left.keys() ^ right.keys())
        if only:
            bad.append(f"{name}: {len(only)} dates in one snapshot only, first {only[0]}, last {only[-1]}")
        differ = [k for k in sorted(left.keys() & right.keys()) if left[k] != right[k]]
        if differ:
            bad.append(f"{name}: {len(differ)} values differ, first at {differ[0]}")
        print(f"{name}: {len(left)} and {len(right)} values, {min(left)} to {max(left)}")
    a, b = (list(csv.DictReader((p / "corrections.csv").open(encoding="utf-8", newline=""))) for p in (first, second))
    left, right = ({(r["date"], r["series"], r["action"]): number(r["value"]) for r in rows} for rows in (a, b))
    bad += [f"corrections: {' '.join(k)} in one snapshot only" for k in sorted(left.keys() ^ right.keys())]
    for key in sorted(left.keys() & right.keys()):
        x, y = left[key], right[key]
        if (x is None) != (y is None) or (x is not None and y is not None and abs(x / y - 1) > 1e-9):
            bad.append(f"corrections: {' '.join(key)}: value")
    print(f"corrections: {len(left)} and {len(right)} entries")
    return bad


def runs(first: Path, second: Path, names: list[str]) -> list[str]:
    bad: list[str] = []
    for run in names:
        a, b = (json.loads((p / run / "metrics.json").read_text(encoding="utf-8")) for p in (first, second))
        for key in sorted(a.keys() | b.keys()):
            if key not in a or key not in b:
                bad.append(f"{run}: {key} only on one side")
                continue
            x, y = a[key], b[key]
            if "_worst_" in key and x is not None and y is not None:
                if not abs(x - y) <= RATIO_TOL:
                    bad.append(f"{run}: {key} outside the tolerance")
            elif x != y:
                bad.append(f"{run}: {key} outside the tolerance")
        left, right = (table(p / run / detail_name(run)) for p in (first, second))
        bad += [f"{run}: row {k} only on one side" for k in sorted(left.keys() ^ right.keys())]
        for label in sorted(left.keys() & right.keys()):
            x, y = left[label], right[label]
            for column in ("starts", "misses", "worst_start"):
                if x[column] != y[column]:
                    bad.append(f"{run}: {label}.{column} outside the tolerance")
            p, q = number(x["worst_ratio"]), number(y["worst_ratio"])
            if (p is None) != (q is None) or (p is not None and q is not None and not abs(p - q) <= RATIO_TOL):
                bad.append(f"{run}: {label}.worst_ratio outside the tolerance")
        print(f"{run}: {len(a)} metrics, {len(left)} rows")
    return bad


def main(argv: list[str]) -> int:
    try:
        if argv[:1] == ["oracle"] and len(argv) == 2:
            bad = oracle(Path(argv[1]))
        elif argv[:1] == ["snapshot"] and len(argv) == 3:
            bad = snapshot(Path(argv[1]), Path(argv[2]))
        elif argv[:1] == ["runs"] and len(argv) >= 3:
            bad = runs(Path(argv[1]), Path(argv[2]), argv[3:] or RUNS)
        else:
            print(__doc__, file=sys.stderr)
            return 2
    except (OSError, ValueError, KeyError) as error:
        print(f"error: {type(error).__name__}: {error}", file=sys.stderr)
        return 2
    print("\n".join(bad) or "equal")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
