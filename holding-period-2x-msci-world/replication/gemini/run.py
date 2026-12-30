#!/usr/bin/env python3
"""Calculation kernel for lev2-holding-period-hurdles (run 'main')."""

from __future__ import annotations

import bisect
import csv
from datetime import date, timedelta
import json
import math
from pathlib import Path
import sys


HURDLES = ("deposit", "inflation", "cash", "unlevered")
HURDLES_1X = ("deposit", "inflation", "cash")
MISS_THRESHOLD = 1.0 - 1e-9
WORST_REL_TOL = 1e-12
DEM_EUR_FIXED = 1.95583
MAX_YEARS = 25


class DataError(Exception):
    """Raised on any data error or unregulated case."""


def parse_date(s: str, filename: str) -> date:
    if len(s) != 10:
        raise DataError(f"{filename}: invalid date '{s}'")
    try:
        return date.fromisoformat(s)
    except ValueError as exc:
        raise DataError(f"{filename}: invalid date '{s}'") from exc


def parse_ym(s: str, filename: str) -> int:
    if len(s) != 7 or s[4] != "-":
        raise DataError(f"{filename}: invalid month '{s}'")
    try:
        year = int(s[:4])
        month = int(s[5:7])
        if not (1 <= month <= 12):
            raise ValueError
    except ValueError as exc:
        raise DataError(f"{filename}: invalid month '{s}'") from exc
    return year * 12 + (month - 1)


def ym_to_jjjjmm(ym: int) -> str:
    year, month0 = divmod(ym, 12)
    return f"{year:04d}{month0 + 1:02d}"


def date_to_ym(d: date) -> int:
    return d.year * 12 + (d.month - 1)


def last_calendar_day_of_ym(ym: int) -> date:
    year, month0 = divmod(ym, 12)
    month = month0 + 1
    if month == 12:
        return date(year, 12, 31)
    return date(year, month + 1, 1) - timedelta(days=1)


def day_count_30_360(d1: date, d2: date) -> int:
    day1 = 30 if d1.day == 31 else d1.day
    day2 = 30 if d2.day == 31 else d2.day
    pos1 = 360 * d1.year + 30 * d1.month + day1
    pos2 = 360 * d2.year + 30 * d2.month + day2
    return pos2 - pos1


def parse_float(s: str) -> float | None:
    s = s.strip()
    if not s:
        return None
    try:
        val = float(s)
    except ValueError:
        return None
    if not math.isfinite(val):
        return None
    return val


def read_csv_rows(path: Path, expected_cols: int) -> tuple[list[str], list[list[str]]]:
    if not path.is_file():
        raise DataError(f"{path.name}: missing file")
    with path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        try:
            header = next(reader)
        except StopIteration as exc:
            raise DataError(f"{path.name}: empty file") from exc
        if len(header) != expected_cols:
            raise DataError(f"{path.name}: expected {expected_cols} columns, got {len(header)}")
        rows = []
        for row in reader:
            if not row:
                continue
            if len(row) != expected_cols:
                raise DataError(f"{path.name}: malformed row")
            rows.append(row)
    return header, rows


def read_daily_series(path: Path) -> list[tuple[date, float | None]]:
    _, rows = read_csv_rows(path, 2)
    out: list[tuple[date, float | None]] = []
    prev_d: date | None = None
    for row in rows:
        d = parse_date(row[0], path.name)
        if prev_d is not None and d <= prev_d:
            raise DataError(f"{path.name}: dates not strictly ascending at {d}")
        prev_d = d
        out.append((d, parse_float(row[1])))
    return out


def read_monthly_series(path: Path) -> dict[int, float]:
    _, rows = read_csv_rows(path, 2)
    out: dict[int, float] = {}
    prev_ym: int | None = None
    for row in rows:
        ym = parse_ym(row[0], path.name)
        if prev_ym is not None and ym <= prev_ym:
            raise DataError(f"{path.name}: months not strictly ascending at {row[0]}")
        prev_ym = ym
        val = parse_float(row[1])
        if val is not None:
            out[ym] = val
    return out


class DailyLookup:
    """Lookup for daily series with optional max calendar day gap."""

    def __init__(self, entries: list[tuple[date, float | None]], filename: str, max_gap: int | None, scale: float = 1.0):
        self.filename = filename
        self.max_gap = max_gap
        self.dates: list[date] = []
        self.values: list[float] = []
        for d, v in entries:
            if v is not None:
                self.dates.append(d)
                self.values.append(v * scale)

    def get(self, target: date) -> float:
        idx = bisect.bisect_right(self.dates, target)
        if idx == 0:
            raise DataError(f"{self.filename}: no value on or before {target}")
        found_d = self.dates[idx - 1]
        if self.max_gap is not None and (target - found_d).days > self.max_gap:
            raise DataError(f"{self.filename}: gap > {self.max_gap} days at {target} (last {found_d})")
        return self.values[idx - 1]


class MonthlyLookup:
    """Lookup for monthly series."""

    def __init__(self, mapping: dict[int, float], filename: str, scale: float = 1.0):
        self.filename = filename
        self.mapping = {k: v * scale for k, v in mapping.items()}

    def get(self, target: date) -> float:
        ym = date_to_ym(target)
        val = self.mapping.get(ym)
        if val is None:
            raise DataError(f"{self.filename}: missing month for {target}")
        return val


def build_yearly_prices(
    yearly: dict[int, float],
    start_year: int,
    end_year: int,
    chain_factor: float,
    filename: str,
) -> dict[int, float]:
    prices: dict[int, float] = {}
    for y in range(start_year, end_year + 1):
        if y not in yearly:
            raise DataError(f"{filename}: missing year {y}")
        if y - 1 not in yearly:
            raise DataError(f"{filename}: missing year {y - 1}")
        if y + 1 not in yearly:
            raise DataError(f"{filename}: missing year {y + 1}")
        e_prev = yearly[y - 1]
        e_curr = yearly[y]
        e_next = yearly[y + 1]
        if e_prev <= 0.0 or e_curr <= 0.0 or e_next <= 0.0:
            raise DataError(f"{filename}: non-positive price around year {y}")
        for m in range(1, 13):
            if m <= 6:
                w = (m + 5.5) / 12.0
                val = (e_prev ** (1.0 - w)) * (e_curr ** w)
            else:
                w = (m - 6.5) / 12.0
                val = (e_curr ** (1.0 - w)) * (e_next ** w)
            ym = y * 12 + (m - 1)
            prices[ym] = val * chain_factor
    return prices


def apply_corrections(
    series: dict[date, float],
    corrections_path: Path,
    target_series_name: str,
) -> dict[date, float]:
    _, rows = read_csv_rows(corrections_path, 6)
    result = dict(series)
    for row in rows:
        d_str, ser, action, val_str, _, _ = row
        if ser != target_series_name:
            continue
        d = parse_date(d_str, corrections_path.name)
        if d not in result:
            raise DataError(f"{corrections_path.name}: date {d} not found in {target_series_name}")
        if action == "drop":
            del result[d]
        elif action == "replace":
            val = parse_float(val_str)
            if val is None or val <= 0.0:
                raise DataError(f"{corrections_path.name}: invalid replacement value at {d}")
            result[d] = val
        else:
            raise DataError(f"{corrections_path.name}: unknown action '{action}' at {d}")
    return result


def simulate_part(
    dates: list[date],
    returns: list[float],
    get_i_usd,
    get_i_cash,
    get_fx,
    prices: dict[int, float],
    prices_filename: str,
    c2: float,
    c1: float,
    s: float,
    day30_last: date | None,
    split_long: bool,
    first_start_ym: int,
    last_end_ym: int,
    regimes: list[tuple[str, int, int]],
    include_1x: bool,
) -> tuple[dict[str, dict[int, tuple[int, int, float | None, str | None, list[tuple[str, float]]]]], dict[str, int]]:
    """Simulate daily factors and compute all windows for each regime."""
    n_days = len(dates)
    if n_days < 2:
        raise DataError("equity series: fewer than 2 trading days")

    f_2x = [1.0] * n_days
    f_1x = [1.0] * n_days
    f_cash = [1.0] * n_days

    for idx in range(1, n_days):
        t_prev = dates[idx - 1]
        t_curr = dates[idx]
        d = (t_curr - t_prev).days
        r = returns[idx]

        split_points: list[date] = []
        if split_long and d > 7:
            # All 1st-of-month dates strictly between t_prev and t_curr
            ym_start = date_to_ym(t_prev) + 1
            ym_end = date_to_ym(t_curr)
            for ym in range(ym_start, ym_end + 1):
                y, m0 = divmod(ym, 12)
                m1 = date(y, m0 + 1, 1)
                if t_prev < m1 < t_curr:
                    split_points.append(m1)

        if split_points:
            pts = [t_prev] + split_points + [t_curr]
            fin_terms: list[float] = []
            cash_prod = 1.0
            for j in range(len(pts) - 1):
                u_j = pts[j]
                u_next = pts[j + 1]
                d_j = (u_next - u_j).days
                z_j = day_count_30_360(u_j, u_next) if (day30_last is not None and u_j <= day30_last) else d_j
                i_u = get_i_usd(u_j)
                i_c = get_i_cash(u_j)
                fin_terms.append((i_u + s) * d_j / 360.0)
                cash_prod *= 1.0 + i_c * z_j / 360.0
            val_2x = 1.0 + 2.0 * r - math.fsum(fin_terms) - c2 * d / 365.0
            val_1x = 1.0 + r - c1 * d / 365.0
            val_cash = cash_prod
        else:
            z = day_count_30_360(t_prev, t_curr) if (day30_last is not None and t_prev <= day30_last) else d
            i_u = get_i_usd(t_prev)
            i_c = get_i_cash(t_prev)
            val_2x = 1.0 + 2.0 * r - (i_u + s) * d / 360.0 - c2 * d / 365.0
            val_1x = 1.0 + r - c1 * d / 365.0
            val_cash = 1.0 + i_c * z / 360.0

        f_2x[idx] = val_2x if val_2x > 0.0 else 0.0
        f_1x[idx] = val_1x if val_1x > 0.0 else 0.0
        f_cash[idx] = val_cash

    # Map calendar months to trading day indices
    month_first: dict[int, int] = {}
    month_last: dict[int, int] = {}
    for idx, dt in enumerate(dates):
        ym = date_to_ym(dt)
        if ym not in month_first:
            month_first[ym] = idx
        month_last[ym] = idx

    # For any month m in [first_start_ym, last_end_ym], find purchase day index if valid
    # Also collect all event day indices (purchase days and end days)
    event_set: set[int] = set()
    for ym in range(first_start_ym, last_end_ym + 1):
        if ym in month_last:
            event_set.add(month_last[ym])
            event_set.add(month_first[ym])

    event_indices = sorted(event_set)
    ev_pos = {day_idx: pos for pos, day_idx in enumerate(event_indices)}
    n_ev = len(event_indices)

    seg_2x = [1.0] * n_ev
    seg_1x = [1.0] * n_ev
    seg_cash = [1.0] * n_ev
    for pos in range(1, n_ev):
        p_2x = 1.0
        p_1x = 1.0
        p_cash = 1.0
        for idx in range(event_indices[pos - 1] + 1, event_indices[pos] + 1):
            p_2x *= f_2x[idx]
            p_1x *= f_1x[idx]
            p_cash *= f_cash[idx]
        seg_2x[pos] = p_2x
        seg_1x[pos] = p_1x
        seg_cash[pos] = p_cash

    # Cache fx and prices for event days
    fx_ev: dict[int, float] = {}
    price_ev: dict[int, float] = {}
    for day_idx in event_indices:
        dt = dates[day_idx]
        fx_ev[day_idx] = get_fx(dt) if get_fx is not None else 1.0
        ym = date_to_ym(dt)
        p = prices.get(ym)
        if p is None or p <= 0.0:
            raise DataError(f"{prices_filename}: missing or non-positive price for {dt}")
        price_ev[day_idx] = p

    # Precompute purchase day for each month m (if a trading day exists at or after m's end)
    # Specifically, if m has trading days -> month_last[m]; else first trading day with date > last_calendar_day_of_ym(m)
    purchase_day_for_month: dict[int, int] = {}
    for ym in range(first_start_ym, last_end_ym + 1):
        if ym in month_last:
            purchase_day_for_month[ym] = month_last[ym]
        else:
            cutoff = last_calendar_day_of_ym(ym)
            idx = bisect.bisect_right(dates, cutoff)
            if idx < n_days:
                purchase_day_for_month[ym] = idx

    # Results storage: key -> N -> list of (start_ym, q)
    # Keys: (teil, form, anlage, hurdle)
    raw_windows: dict[tuple[str, str, str, str], dict[int, list[tuple[int, float]]]] = {}
    starts_count: dict[tuple[str, int], int] = {}

    for teil, r_start, r_end in regimes:
        for n_years in range(1, MAX_YEARS + 1):
            starts_count[(teil, n_years)] = 0
            for form in ("savings", "lump"):
                for h in HURDLES:
                    raw_windows[(teil, form, "2x", h)] = raw_windows.get((teil, form, "2x", h), {})
                    raw_windows[(teil, form, "2x", h)][n_years] = []
                if include_1x:
                    for h in HURDLES_1X:
                        raw_windows[(teil, form, "1x", h)] = raw_windows.get((teil, form, "1x", h), {})
                        raw_windows[(teil, form, "1x", h)][n_years] = []

    # Iterate over all possible end months e_ym
    for e_ym in range(first_start_ym + 12, last_end_ym + 1):
        if e_ym not in month_last:
            continue
        b_idx = month_last[e_ym]
        b_ev = ev_pos[b_idx]
        fx_b = fx_ev[b_idx]
        p_b = price_ev[b_idx]

        # Earliest possible start month for this e_ym
        min_s_ym = max(first_start_ym, e_ym - 12 * MAX_YEARS)
        # Find earliest event day needed (purchase day for min_s_ym)
        earliest_k_idx = purchase_day_for_month.get(min_s_ym, b_idx)
        earliest_ev = ev_pos[earliest_k_idx]

        # Walk backwards from b_ev to earliest_ev to compute G(k, b)
        g2_usd: dict[int, float] = {b_idx: 1.0}
        g1_usd: dict[int, float] = {b_idx: 1.0}
        gm_map: dict[int, float] = {b_idx: 1.0}
        cur_2 = 1.0
        cur_1 = 1.0
        cur_m = 1.0
        for pos in range(b_ev, earliest_ev, -1):
            cur_2 *= seg_2x[pos]
            cur_1 *= seg_1x[pos]
            cur_m *= seg_cash[pos]
            d_idx = event_indices[pos - 1]
            g2_usd[d_idx] = cur_2
            g1_usd[d_idx] = cur_1
            gm_map[d_idx] = cur_m

        # Precompute monthly contribution terms backwards from e_ym - 1 down to min_s_ym
        # Only if min_s_ym <= e_ym - 12
        if min_s_ym > e_ym - 12:
            continue

        terms_2x: list[float] = []
        terms_1x: list[float] = []
        terms_m: list[float] = []
        terms_p: list[float] = []

        for m in range(e_ym - 1, min_s_ym - 1, -1):
            k_idx = purchase_day_for_month[m]
            fx_ratio = fx_b / fx_ev[k_idx] if get_fx is not None else 1.0
            terms_2x.append(g2_usd[k_idx] * fx_ratio)
            terms_1x.append(g1_usd[k_idx] * fx_ratio)
            terms_m.append(gm_map[k_idx])
            terms_p.append(p_b / price_ev[k_idx])

        for n_years in range(1, MAX_YEARS + 1):
            n_months = 12 * n_years
            s_ym = e_ym - n_months
            if s_ym < first_start_ym or s_ym not in month_last:
                continue

            # Determine regime(s) for s_ym
            matching_regimes = [teil for teil, r_s, r_e in regimes if r_s <= s_ym <= r_e]
            if not matching_regimes:
                continue

            # Savings plan sums
            sum_l = math.fsum(terms_2x[:n_months])
            sum_u = math.fsum(terms_1x[:n_months])
            sum_m = math.fsum(terms_m[:n_months])
            sum_p = math.fsum(terms_p[:n_months])

            sav_2x = {
                "deposit": sum_l / n_months,
                "inflation": 0.0 if sum_l == 0.0 else sum_l / sum_p,
                "cash": 0.0 if sum_l == 0.0 else sum_l / sum_m,
                "unlevered": 0.0 if sum_l == 0.0 else sum_l / sum_u,
            }
            if include_1x:
                sav_1x = {
                    "deposit": sum_u / n_months,
                    "inflation": 0.0 if sum_u == 0.0 else sum_u / sum_p,
                    "cash": 0.0 if sum_u == 0.0 else sum_u / sum_m,
                }

            # Lump sum
            a_idx = month_last[s_ym]
            fx_ratio_a = fx_b / fx_ev[a_idx] if get_fx is not None else 1.0
            gl_a = g2_usd[a_idx] * fx_ratio_a
            gu_a = g1_usd[a_idx] * fx_ratio_a
            gm_a = gm_map[a_idx]
            gp_a = p_b / price_ev[a_idx]

            lump_2x = {
                "deposit": gl_a,
                "inflation": 0.0 if gl_a == 0.0 else gl_a / gp_a,
                "cash": 0.0 if gl_a == 0.0 else gl_a / gm_a,
                "unlevered": 0.0 if gl_a == 0.0 else gl_a / gu_a,
            }
            if include_1x:
                lump_1x = {
                    "deposit": gu_a,
                    "inflation": 0.0 if gu_a == 0.0 else gu_a / gp_a,
                    "cash": 0.0 if gu_a == 0.0 else gu_a / gm_a,
                }

            for teil in matching_regimes:
                starts_count[(teil, n_years)] += 1
                for h in HURDLES:
                    raw_windows[(teil, "savings", "2x", h)][n_years].append((s_ym, sav_2x[h]))
                    raw_windows[(teil, "lump", "2x", h)][n_years].append((s_ym, lump_2x[h]))
                if include_1x:
                    for h in HURDLES_1X:
                        raw_windows[(teil, "savings", "1x", h)][n_years].append((s_ym, sav_1x[h]))
                        raw_windows[(teil, "lump", "1x", h)][n_years].append((s_ym, lump_1x[h]))

    # Aggregate statistics per label
    summary: dict[str, dict[int, tuple[int, int, float | None, str | None, list[tuple[str, float]]]]] = {}
    min_starts_by_teil: dict[str, int] = {}

    for teil, _, _ in regimes:
        min_starts_by_teil[teil] = min(starts_count[(teil, n_y)] for n_y in range(1, MAX_YEARS + 1))

    for (teil, form, anlage, h), by_n in raw_windows.items():
        base_key = f"{teil}_{form}_{anlage}_{h}"
        summary[base_key] = {}
        for n_years in range(1, MAX_YEARS + 1):
            wins = by_n[n_years]
            wins.sort(key=lambda x: x[0])
            starts = len(wins)
            if starts == 0:
                summary[base_key][n_years] = (0, 0, None, None, [])
                continue
            misses = sum(1 for _, q in wins if q < MISS_THRESHOLD)
            worst_q = min(q for _, q in wins)
            tol_limit = worst_q * (1.0 + WORST_REL_TOL)
            worst_ym = next(s_ym for s_ym, q in wins if q <= tol_limit)
            win_rows = [(ym_to_jjjjmm(s_ym), q) for s_ym, q in wins]
            summary[base_key][n_years] = (starts, misses, worst_q, ym_to_jjjjmm(worst_ym), win_rows)

    return summary, min_starts_by_teil


def calc_years_reached(by_n: dict[int, tuple[int, int, float | None, str | None, list[tuple[str, float]]]]) -> int:
    for n_years in range(MAX_YEARS, 0, -1):
        starts, misses, _, _, _ = by_n[n_years]
        if starts == 0 or misses > 0:
            return n_years + 1
    return 1


def run_real_series(input_dir: Path, world_only: bool = False):
    c2 = 0.006
    c1 = 0.002
    s = 0.005

    # --- Hauptteil ---
    msci_raw = read_daily_series(input_dir / "msci_world_net.csv")
    msci_map = {d: v for d, v in msci_raw if v is not None}
    for d, v in msci_map.items():
        if v <= 0.0:
            raise DataError(f"msci_world_net.csv: non-positive value at {d}")
    msci_corr = apply_corrections(msci_map, input_dir / "corrections.csv", "msci_world_net")

    main_start = date(1972, 7, 31)
    data_end = date(2026, 11, 30)
    main_dates = sorted(d for d in msci_corr if main_start <= d <= data_end)
    if not main_dates or main_dates[0] != main_start:
        raise DataError("msci_world_net.csv: missing start date 1972-07-31")
    main_returns = [0.0]
    for i in range(1, len(main_dates)):
        main_returns.append(msci_corr[main_dates[i]] / msci_corr[main_dates[i - 1]] - 1.0)

    fed_funds = DailyLookup(read_daily_series(input_dir / "fed_funds.csv"), "fed_funds.csv", max_gap=6, scale=0.01)
    gm1 = DailyLookup(read_daily_series(input_dir / "money_frankfurt.csv"), "money_frankfurt.csv", max_gap=6, scale=0.01)
    gm2 = DailyLookup(read_daily_series(input_dir / "ecb_deposit_rate.csv"), "ecb_deposit_rate.csv", max_gap=None, scale=0.01)
    gm3 = DailyLookup(read_daily_series(input_dir / "pre_estr.csv"), "pre_estr.csv", max_gap=6, scale=0.01)
    gm4 = DailyLookup(read_daily_series(input_dir / "estr.csv"), "estr.csv", max_gap=6, scale=0.01)

    d_gm1_end = date(2012, 5, 31)
    d_gm2_end = date(2017, 3, 14)
    d_gm3_end = date(2019, 9, 30)

    def get_main_cash(d: date) -> float:
        if d <= d_gm1_end:
            return gm1.get(d)
        if d <= d_gm2_end:
            return gm2.get(d)
        if d <= d_gm3_end:
            return gm3.get(d)
        return gm4.get(d)

    dem_h10 = DailyLookup(read_daily_series(input_dir / "usd_dem_h10.csv"), "usd_dem_h10.csv", max_gap=5)
    eur_ecb = DailyLookup(read_daily_series(input_dir / "eur_usd_ecb.csv"), "eur_usd_ecb.csv", max_gap=5)
    d_dem_end = date(1998, 12, 31)
    d_ecb_start = date(1999, 1, 4)

    def get_main_fx(d: date) -> float:
        if d <= d_dem_end:
            val = dem_h10.get(d)
            if val <= 0.0:
                raise DataError(f"usd_dem_h10.csv: non-positive fx at {d}")
            return val / DEM_EUR_FIXED
        if d < d_ecb_start:
            # 1999-01-01 to 1999-01-03: last DEM rate, checked with 5-day gap from d
            val = dem_h10.get(d)
            if val <= 0.0:
                raise DataError(f"usd_dem_h10.csv: non-positive fx at {d}")
            return val / DEM_EUR_FIXED
        val = eur_ecb.get(d)
        if val <= 0.0:
            raise DataError(f"eur_usd_ecb.csv: non-positive fx at {d}")
        return 1.0 / val

    cpi_west = read_monthly_series(input_dir / "cpi_west_germany.csv")
    cpi_de = read_monthly_series(input_dir / "cpi_germany.csv")
    ym_1991_01 = 1991 * 12 + 0
    if ym_1991_01 not in cpi_west or ym_1991_01 not in cpi_de:
        raise DataError("cpi_germany.csv: missing 1991-01 for chaining")
    if cpi_de[ym_1991_01] <= 0.0 or cpi_west[ym_1991_01] <= 0.0:
        raise DataError("cpi_germany.csv: non-positive 1991-01")
    de_chain = cpi_west[ym_1991_01] / cpi_de[ym_1991_01]
    main_prices: dict[int, float] = {}
    for ym, v in cpi_west.items():
        if ym < ym_1991_01:
            main_prices[ym] = v
    for ym, v in cpi_de.items():
        if ym >= ym_1991_01:
            main_prices[ym] = v * de_chain

    first_start_main_ym = 1972 * 12 + 6  # 1972-07
    last_end_ym = 2026 * 12 + 10  # 2026-11

    main_summary, main_min_starts = simulate_part(
        dates=main_dates,
        returns=main_returns,
        get_i_usd=fed_funds.get,
        get_i_cash=get_main_cash,
        get_fx=get_main_fx,
        prices=main_prices,
        prices_filename="cpi_germany.csv",
        c2=c2,
        c1=c1,
        s=s,
        day30_last=date(1990, 6, 30),
        split_long=False,
        first_start_ym=first_start_main_ym,
        last_end_ym=last_end_ym,
        regimes=[("main", first_start_main_ym, last_end_ym)],
        include_1x=True,
    )

    if world_only:
        return main_summary, main_min_starts, first_start_main_ym, last_end_ym, None, None, False

    # --- Härtetest: US-Aktien ---
    us_1885_raw = read_daily_series(input_dir / "us_equity_1885.csv")
    us_base = date(1885, 2, 16)
    us_switch = date(1927, 12, 30)

    spx_raw = read_daily_series(input_dir / "spx_gross.csv")
    spx_map = {d: v for d, v in spx_raw if v is not None}
    for d, v in spx_map.items():
        if v <= 0.0:
            raise DataError(f"spx_gross.csv: non-positive value at {d}")
    spx_corr = apply_corrections(spx_map, input_dir / "corrections.csv", "spx_gross")

    if us_switch not in spx_corr:
        raise DataError("spx_gross.csv: missing 1927-12-30")

    us_dates: list[date] = [us_base]
    us_returns: list[float] = [0.0]
    for d, r in us_1885_raw:
        if r is None:
            continue
        if d <= us_base:
            continue
        if d > us_switch:
            break
        us_dates.append(d)
        us_returns.append(r)

    spx_post_dates = sorted(d for d in spx_corr if us_switch < d <= data_end)
    prev_spx = spx_corr[us_switch]
    for d in spx_post_dates:
        us_dates.append(d)
        curr_spx = spx_corr[d]
        us_returns.append(curr_spx / prev_spx - 1.0)
        prev_spx = curr_spx

    cp_rate = MonthlyLookup(read_monthly_series(input_dir / "commercial_paper.csv"), "commercial_paper.csv", scale=0.01)
    tbill_issue = MonthlyLookup(read_monthly_series(input_dir / "tbill_3m_issue.csv"), "tbill_3m_issue.csv", scale=0.01)
    tbill_sec = MonthlyLookup(read_monthly_series(input_dir / "tbill_3m_secondary.csv"), "tbill_3m_secondary.csv", scale=0.01)

    d_z1_end = date(1930, 12, 31)
    d_z2_end = date(1933, 12, 31)
    d_z3_end = date(1954, 6, 30)

    def get_us_rate(d: date) -> float:
        if d <= d_z1_end:
            return cp_rate.get(d)
        if d <= d_z2_end:
            return tbill_issue.get(d)
        if d <= d_z3_end:
            return tbill_sec.get(d)
        return fed_funds.get(d)

    cpi_us = read_monthly_series(input_dir / "cpi_us.csv")
    ym_2025_09 = 2025 * 12 + 8
    ym_2025_10 = 2025 * 12 + 9
    ym_2025_11 = 2025 * 12 + 10
    if ym_2025_10 not in cpi_us:
        if ym_2025_09 not in cpi_us or ym_2025_11 not in cpi_us:
            raise DataError("cpi_us.csv: cannot interpolate 2025-10")
        p_sep = cpi_us[ym_2025_09]
        p_nov = cpi_us[ym_2025_11]
        if p_sep <= 0.0 or p_nov <= 0.0:
            raise DataError("cpi_us.csv: non-positive value around 2025-10")
        cpi_us[ym_2025_10] = math.sqrt(p_sep * p_nov)

    # Read cpi_us_before_1913.csv (year,e135,e183)
    _, pre1913_rows = read_csv_rows(input_dir / "cpi_us_before_1913.csv", 3)
    e135: dict[int, float] = {}
    prev_y: int | None = None
    for row in pre1913_rows:
        try:
            y = int(row[0])
        except ValueError as exc:
            raise DataError(f"cpi_us_before_1913.csv: invalid year '{row[0]}'") from exc
        if prev_y is not None and y <= prev_y:
            raise DataError(f"cpi_us_before_1913.csv: years not strictly ascending at {y}")
        prev_y = y
        val = parse_float(row[1])
        if val is not None:
            e135[y] = val

    bls_1913_vals = []
    for m in range(1, 13):
        ym = 1913 * 12 + (m - 1)
        if ym not in cpi_us:
            raise DataError(f"cpi_us.csv: missing 1913-{m:02d}")
        bls_1913_vals.append(cpi_us[ym])
    if 1913 not in e135 or e135[1913] <= 0.0:
        raise DataError("cpi_us_before_1913.csv: missing or non-positive e135 for 1913")
    us_chain = (math.fsum(bls_1913_vals) / 12.0) / e135[1913]
    us_prices = build_yearly_prices(e135, 1885, 1912, us_chain, "cpi_us_before_1913.csv")
    ym_1913_01 = 1913 * 12 + 0
    for ym, v in cpi_us.items():
        if ym >= ym_1913_01:
            us_prices[ym] = v

    first_start_us_ym = 1885 * 12 + 1  # 1885-02
    ym_1914_10 = 1914 * 12 + 9
    ym_1914_11 = 1914 * 12 + 10

    us_summary, us_min_starts = simulate_part(
        dates=us_dates,
        returns=us_returns,
        get_i_usd=get_us_rate,
        get_i_cash=get_us_rate,
        get_fx=None,
        prices=us_prices,
        prices_filename="cpi_us.csv",
        c2=c2,
        c1=c1,
        s=s,
        day30_last=None,
        split_long=False,
        first_start_ym=first_start_us_ym,
        last_end_ym=last_end_ym,
        regimes=[
            ("us_pre", first_start_us_ym, ym_1914_10),
            ("us_post", ym_1914_11, last_end_ym),
        ],
        include_1x=False,
    )

    return main_summary, main_min_starts, first_start_main_ym, last_end_ym, us_summary, us_min_starts, False


def run_test_case(input_dir: Path):
    with (input_dir / "case.json").open("r", encoding="utf-8") as f:
        case = json.load(f)

    first_start_main_ym = parse_ym(case["start_main"], "case.json")
    first_start_us_ym = parse_ym(case["start_us"], "case.json")
    last_end_ym = parse_ym(case["end"], "case.json")
    us_second_ym = parse_ym(case["us_second_regime"], "case.json")
    dem_last_day = parse_date(case["dem_last_day"], "case.json")
    day30_last = parse_date(case["day30_last"], "case.json")
    c2 = float(case["fee_2x"])
    c1 = float(case["fee_1x"])
    s = float(case["spread"])
    split_main = bool(case["split_main"])

    # Read rate_usd.csv and rate_cash.csv (daily or monthly)
    def load_flex_rate(filename: str):
        path = input_dir / filename
        header, _ = read_csv_rows(path, 2)
        if header[0] == "date":
            return DailyLookup(read_daily_series(path), filename, max_gap=6, scale=0.01).get
        if header[0] == "month":
            return MonthlyLookup(read_monthly_series(path), filename, scale=0.01).get
        raise DataError(f"{filename}: expected 'date' or 'month' header, got '{header[0]}'")

    get_rate_usd = load_flex_rate("rate_usd.csv")
    get_rate_cash = load_flex_rate("rate_cash.csv")

    dem_fx = DailyLookup(read_daily_series(input_dir / "dem_per_usd.csv"), "dem_per_usd.csv", max_gap=5)
    eur_fx = DailyLookup(read_daily_series(input_dir / "usd_per_eur.csv"), "usd_per_eur.csv", max_gap=5)

    def get_fx(d: date) -> float:
        if d <= dem_last_day:
            val = dem_fx.get(d)
            if val <= 0.0:
                raise DataError(f"dem_per_usd.csv: non-positive fx at {d}")
            return val / DEM_EUR_FIXED
        val = eur_fx.get(d)
        if val <= 0.0:
            raise DataError(f"usd_per_eur.csv: non-positive fx at {d}")
        return 1.0 / val

    prices_path = input_dir / "prices.csv"
    prices_yearly_path = input_dir / "prices_yearly.csv"
    if prices_path.is_file():
        prices = read_monthly_series(prices_path)
        prices_filename = "prices.csv"
    elif prices_yearly_path.is_file():
        _, y_rows = read_csv_rows(prices_yearly_path, 2)
        yearly: dict[int, float] = {}
        prev_y: int | None = None
        for row in y_rows:
            try:
                y = int(row[0])
            except ValueError as exc:
                raise DataError(f"prices_yearly.csv: invalid year '{row[0]}'") from exc
            if prev_y is not None and y <= prev_y:
                raise DataError(f"prices_yearly.csv: years not strictly ascending at {y}")
            prev_y = y
            val = parse_float(row[1])
            if val is not None:
                yearly[y] = val
        min_y = min(first_start_main_ym, first_start_us_ym) // 12
        max_y = last_end_ym // 12
        prices = build_yearly_prices(yearly, min_y, max_y, 1.0, "prices_yearly.csv")
        prices_filename = "prices_yearly.csv"
    else:
        raise DataError("prices.csv / prices_yearly.csv: missing price file")

    def load_equity_returns(filename: str) -> tuple[list[date], list[float]]:
        entries = read_daily_series(input_dir / filename)
        dates: list[date] = []
        returns: list[float] = []
        for idx, (d, r) in enumerate(entries):
            if idx == 0:
                dates.append(d)
                returns.append(0.0)
            else:
                if r is None:
                    continue
                dates.append(d)
                returns.append(r)
        return dates, returns

    main_dates, main_returns = load_equity_returns("equity.csv")
    main_summary, main_min_starts = simulate_part(
        dates=main_dates,
        returns=main_returns,
        get_i_usd=get_rate_usd,
        get_i_cash=get_rate_cash,
        get_fx=get_fx,
        prices=prices,
        prices_filename=prices_filename,
        c2=c2,
        c1=c1,
        s=s,
        day30_last=day30_last,
        split_long=split_main,
        first_start_ym=first_start_main_ym,
        last_end_ym=last_end_ym,
        regimes=[("main", first_start_main_ym, last_end_ym)],
        include_1x=True,
    )

    us_summary = None
    us_min_starts = None
    equity_us_path = input_dir / "equity_us.csv"
    if equity_us_path.is_file():
        us_dates, us_returns = load_equity_returns("equity_us.csv")
        us_summary, us_min_starts = simulate_part(
            dates=us_dates,
            returns=us_returns,
            get_i_usd=get_rate_usd,
            get_i_cash=get_rate_usd,
            get_fx=None,
            prices=prices,
            prices_filename=prices_filename,
            c2=c2,
            c1=c1,
            s=s,
            day30_last=None,
            split_long=False,
            first_start_ym=first_start_us_ym,
            last_end_ym=last_end_ym,
            regimes=[
                ("us_pre", first_start_us_ym, us_second_ym - 1),
                ("us_post", us_second_ym, last_end_ym),
            ],
            include_1x=False,
        )

    return main_summary, main_min_starts, first_start_main_ym, last_end_ym, us_summary, us_min_starts, True


def write_outputs(
    output_dir: Path,
    main_summary: dict,
    main_min_starts: dict[str, int],
    first_start_main_ym: int,
    last_end_ym: int,
    us_summary: dict | None,
    us_min_starts: dict[str, int] | None,
    is_test_case: bool,
) -> None:
    metrics: dict[str, int | float | None] = {}
    t_months = last_end_ym - first_start_main_ym

    for h in HURDLES:
        y_2x = calc_years_reached(main_summary[f"main_savings_2x_{h}"])
        metrics[f"savings_years_{h}_2x"] = y_2x
        n_ref = min(y_2x, MAX_YEARS)
        metrics[f"savings_starts_{h}_2x"] = main_summary[f"main_savings_2x_{h}"][n_ref][0]
        metrics[f"savings_windows_{h}_2x"] = t_months // (12 * n_ref)
        for y_w in (5, 15, 25):
            metrics[f"savings_worst_{h}_{y_w}y"] = main_summary[f"main_savings_2x_{h}"][y_w][2]
        metrics[f"lump_years_{h}_2x"] = calc_years_reached(main_summary[f"main_lump_2x_{h}"])

    metrics["savings_years_all_2x"] = max(metrics[f"savings_years_{h}_2x"] for h in HURDLES)

    for h in HURDLES_1X:
        metrics[f"savings_years_{h}_1x"] = calc_years_reached(main_summary[f"main_savings_1x_{h}"])
        metrics[f"lump_years_{h}_1x"] = calc_years_reached(main_summary[f"main_lump_1x_{h}"])

    metrics["hurdles_savings_later"] = sum(
        1 for h in HURDLES if metrics[f"savings_years_{h}_2x"] > metrics[f"lump_years_{h}_2x"]
    )
    metrics["hurdles_savings_earlier"] = sum(
        1 for h in HURDLES if metrics[f"savings_years_{h}_2x"] < metrics[f"lump_years_{h}_2x"]
    )
    metrics["min_starts_main"] = main_min_starts["main"]

    if us_summary is not None and us_min_starts is not None:
        later_pre = 0
        later_post = 0
        for h in HURDLES:
            y_pre = calc_years_reached(us_summary[f"us_pre_savings_2x_{h}"])
            y_post = calc_years_reached(us_summary[f"us_post_savings_2x_{h}"])
            metrics[f"savings_years_{h}_2x_us_pre"] = y_pre
            metrics[f"savings_years_{h}_2x_us_post"] = y_post
            y_main = metrics[f"savings_years_{h}_2x"]
            if y_main <= MAX_YEARS:
                if y_pre > y_main:
                    later_pre += 1
                if y_post > y_main:
                    later_post += 1
        metrics["savings_hurdles_later_us_pre"] = later_pre
        metrics["savings_hurdles_later_us_post"] = later_post
        metrics["min_starts_us"] = min(us_min_starts["us_pre"], us_min_starts["us_post"])

    with (output_dir / "metrics.json").open("w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(metrics, indent=2, sort_keys=True))
        f.write("\n")

    with (output_dir / "info.json").open("w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps({}, indent=2, sort_keys=True))
        f.write("\n")

    # Build detail.csv and optionally windows.csv
    combined_summary = dict(main_summary)
    if us_summary is not None:
        combined_summary.update(us_summary)

    detail_rows: list[tuple[str, int, int, str, str]] = []
    window_rows: list[tuple[str, str, str]] = []

    for base_key, by_n in combined_summary.items():
        for n_years in range(1, MAX_YEARS + 1):
            label = f"{base_key}_{n_years:02d}"
            starts, misses, worst_q, worst_start, win_list = by_n[n_years]
            if starts == 0:
                detail_rows.append((label, 0, 0, "", ""))
            else:
                detail_rows.append((label, starts, misses, repr(worst_q), worst_start or ""))
                if is_test_case:
                    for s_jjjjmm, q in win_list:
                        window_rows.append((label, s_jjjjmm, repr(q)))

    detail_rows.sort(key=lambda r: r[0])
    with (output_dir / "detail.csv").open("w", encoding="utf-8", newline="\n") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["label", "starts", "misses", "worst_ratio", "worst_start"])
        writer.writerows(detail_rows)

    if is_test_case:
        window_rows.sort(key=lambda r: (r[0], r[1]))
        with (output_dir / "windows.csv").open("w", encoding="utf-8", newline="\n") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(["label", "start", "q"])
            writer.writerows(window_rows)


def main() -> int:
    arguments = sys.argv[1:]
    world_only = arguments[:1] == ["--world-only"]
    if world_only:
        arguments = arguments[1:]
    if len(arguments) != 3:
        sys.stderr.write("Usage: run.py [--world-only] EINGABEORDNER LAUF AUSGABEORDNER\n")
        return 1

    input_dir = Path(arguments[0])
    run_name = arguments[1]
    output_dir = Path(arguments[2])

    if run_name != "main":
        sys.stderr.write(f"Unsupported run: {run_name}\n")
        return 1

    try:
        if (input_dir / "case.json").is_file():
            if world_only:
                raise DataError("--world-only requires real series")
            res = run_test_case(input_dir)
        else:
            res = run_real_series(input_dir, world_only)
        write_outputs(output_dir, *res)
    except DataError as exc:
        sys.stderr.write(f"Data error: {exc}\n")
        return 1
    except Exception as exc:
        sys.stderr.write(f"Unexpected error: {exc}\n")
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
