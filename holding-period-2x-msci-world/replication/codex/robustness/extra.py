#!/usr/bin/env python3
"""Zusatzläufe zur MSCI-World-Studie, ausschließlich mit Eingabe A."""
from bisect import bisect_right
from datetime import date, timedelta
import csv
import math
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import run as base


RUNS = (
    'x_end_year', 'x_months', 'x_first_day', 'x_mid_month', 'x_usd_cost_low',
    'x_no_spread', 'x_no_cost', 'x_cost_low', 'x_cost_high', 'x_eur_funding',
    'x_sofr', 'x_cash_daily', 'x_cash_daily_30', 'x_cash_eonia', 'x_gross',
    'x_gross_1998', 'x_lump_mid', 'x_us_rate_lag',
)
HURDLES = base.HURDLES
DAY = timedelta(days=1)


class Input(base.Input):
    def series(self, name, key, column=None, first=None, last=None, positive=False):
        # Also validate the calendar and row order when the observation is missing.
        fields, rows = self.table(name)
        if key not in fields or (column is not None and column not in fields):
            base.fail(name, '-', 'Spalte fehlt')
        if len(set(fields)) != len(fields):
            base.fail(name, '-', 'doppelte Spalte')
        previous = None
        for row in rows:
            stamp = row[key]
            if not isinstance(stamp, str) or None in row or None in row.values():
                base.fail(name, stamp or '-', 'ungültige Zeile')
            try:
                if key == 'date':
                    if date.fromisoformat(stamp).isoformat() != stamp:
                        raise ValueError(stamp)
                elif key == 'month':
                    if base.month_text(base.month_id(stamp)) != stamp:
                        raise ValueError(stamp)
                elif len(stamp) != 4 or f'{int(stamp):04d}' != stamp:
                    raise ValueError(stamp)
            except ValueError:
                base.fail(name, stamp, 'ungültiges Datum')
            if previous is not None and stamp <= previous:
                base.fail(name, stamp, 'Datum doppelt oder nicht aufsteigend')
            previous = stamp
        return super().series(name, key, column, first, last, positive)

    def corrections(self, levels, name):
        fields, rows = self.table('corrections.csv')
        if not {'date', 'series', 'action', 'value', 'rule', 'evidence'} <= set(fields):
            base.fail('corrections.csv', '-', 'Spalte fehlt')
        for row in rows:
            if row['series'] != name:
                continue
            stamp = row['date']
            try:
                if date.fromisoformat(stamp).isoformat() != stamp:
                    raise ValueError(stamp)
            except (TypeError, ValueError):
                base.fail('corrections.csv', stamp or '-', 'ungültiges Datum')
            if None in row or None in row.values():
                base.fail('corrections.csv', stamp, 'ungültige Zeile')
        super().corrections(levels, name)


def configure(config, name):
    if name in ('x_cost_low', 'x_usd_cost_low'):
        config.fee_2x, config.spread = .005, .0002963
    elif name == 'x_cost_high':
        config.spread = .015
    elif name in ('x_no_spread', 'x_no_cost'):
        config.spread = 0.0
        if name == 'x_no_cost':
            config.fee_1x = config.fee_2x = 0.0
    elif name in ('x_first_day', 'x_mid_month'):
        config.start_main = base.month_id('1972-08')


def main_equity(data, name):
    net = base.real_equity(data, False, 'main')
    if net[0][0] != date(1972, 7, 31):
        base.fail('msci_world_net.csv', '1972-07-31', 'korrigierter Basisstand fehlt')
    if name not in ('x_gross', 'x_gross_1998'):
        return net
    last = '1998-12-31' if name == 'x_gross_1998' else '2026-11-30'
    gross = data.series('world_gross.csv', 'date', 'close', first='1972-07-31',
                        last=last, positive=True)
    cutoff = date.fromisoformat(last)
    relevant = [t for t, _ in net if t <= cutoff]
    for t in relevant:
        if t not in gross:
            base.fail('world_gross.csv', t, 'Bruttostand am Netto-Handelstag fehlt')
    returns = base.level_returns({t: gross[t] for t in relevant}, 'world_gross.csv')
    return returns + [(t, r) for t, r in net if t > cutoff]


def main_fx(data, config):
    dem_name, usd_name = 'usd_dem_h10.csv', 'eur_usd_ecb.csv'
    dem = data.series(dem_name, 'date', 'dem_per_usd', first='1972-07-31',
                      last='1998-12-31', positive=True)
    usd = data.series(usd_name, 'date', 'usd_per_eur', first='1999-01-04',
                      last='2026-11-30', positive=True)
    return base.FX(dem, usd, config.dem_last_day, dem_name, usd_name)


class CalendarRate(base.Rate):
    """Täglicher Marktzins mit der Zehntagesregel der Kalenderläufe."""
    def __call__(self, day):
        pos = bisect_right(self.keys, day) - 1
        if pos < 0 or (day - self.keys[pos]).days > 10:
            base.fail(self.name, day, 'kein Zins innerhalb von zehn Tagen')
        return self.values[self.keys[pos]] / 100


def calendar_rate(data, name):
    return CalendarRate(name, data.series(name, 'date', 'rate_pct'), 'daily')


def main_rates(data, name):
    if name == 'x_usd_cost_low':
        return base.real_main_rates(data, 'usd')
    if name == 'x_cash_eonia':
        cash = base.chain(('1972-07-31', base.load_rate(data, 'money_frankfurt.csv')),
                          ('1999-01-04', base.load_rate(data, 'eonia.csv')),
                          ('2022-01-01', base.load_rate(data, 'estr.csv')))
    else:
        load_daily = calendar_rate if name in ('x_cash_daily', 'x_cash_daily_30') else base.load_rate
        cash = base.chain(('1972-07-31', load_daily(data, 'money_frankfurt.csv')),
                          ('2012-06-01', base.load_rate(data, 'ecb_deposit_rate.csv', 'step')),
                          ('2017-03-15', load_daily(data, 'pre_estr.csv')),
                          ('2019-10-01', load_daily(data, 'estr.csv')))
    if name == 'x_eur_funding':
        financing = cash
    else:
        financing = base.load_rate(data, 'fed_funds.csv')
        if name == 'x_sofr':
            financing = base.chain(('1972-07-31', financing),
                                   ('2021-08-01', base.load_rate(data, 'sofr.csv')))
    return financing, cash


class LaggedRate(base.Rate):
    def __init__(self, data, name):
        values = data.series(name, 'month', 'rate_pct')
        _, rows = data.table(name)
        if not rows:
            base.fail(name, '-', 'keine Monatszinsen')
        self.first_month = base.month_id(rows[0]['month'])
        super().__init__(name, values, 'month')

    def __call__(self, day):
        month = base.month_of(day)
        key = month if month == self.first_month else month - 1
        if key not in self.values:
            base.fail(self.name, base.month_text(key), 'verzögerter Monatszins fehlt')
        return self.values[key] / 100


def lagged_us_rates(data):
    rates = base.chain(('1885-02-01', LaggedRate(data, 'commercial_paper.csv')),
                       ('1931-01-01', LaggedRate(data, 'tbill_3m_issue.csv')),
                       ('1934-01-01', LaggedRate(data, 'tbill_3m_secondary.csv')),
                       ('1954-07-01', base.load_rate(data, 'fed_funds.csv')))
    return rates, rates


def cash_calendar_factor(a, b, cash, config, name):
    factor = 1.0
    while a < b:
        u = a + DAY
        z = (base.day_position(u) - base.day_position(a)
             if name == 'x_cash_daily_30' and a <= config.day30_last else 1)
        factor *= 1 + cash(a) * z / 360
        a = u
    return factor


def factors(a, b, r, financing, cash, exchange, config, name, us):
    if name == 'x_eur_funding':
        d = (b - a).days
        z = base.day_position(b) - base.day_position(a) if a <= config.day30_last else d
        rate = cash(a)
        r_e = (1 + r) * exchange(b) / exchange(a) - 1
        l = 1 + 2 * r_e - (rate * z / 360 + config.spread * d / 360) - config.fee_2x * d / 365
        u = 1 + r - config.fee_1x * d / 365
        money = 1 + rate * z / 360
        result = (max(0.0, l), max(0.0, u), money)
        if not all(math.isfinite(x) for x in (l, u, money)):
            base.fail('Aktien/Zinsen', b, 'nicht endlicher Tagesfaktor')
    elif name in ('x_cash_daily', 'x_cash_daily_30'):
        l, u, _ = base.daily_factors(a, b, r, financing, lambda _: 0.0,
                                     config, 'main', False, False, {})
        result = (l, u, cash_calendar_factor(a, b, cash, config, name))
    else:
        result = base.daily_factors(a, b, r, financing, cash, config, 'main',
                                    not us and name != 'x_usd_cost_low', False, {})
    if not all(math.isfinite(x) for x in result):
        base.fail('Aktien/Zinsen', b, 'nicht endlicher Tagesfaktor')
    return result


def month_anchors(daily, config, name, us, filename):
    first = config.start_us if us else config.start_main
    first_day, chosen = {}, {}
    for t, _ in daily:
        m = base.month_of(t)
        first_day.setdefault(m, t)
        if name == 'x_first_day':
            chosen.setdefault(m, t)
        elif name == 'x_mid_month':
            if t.day >= 15:
                chosen.setdefault(m, t)
        else:
            chosen[m] = t
    for m in first_day:
        if m not in chosen:
            base.fail(filename, base.month_text(m), 'kein Handelstag ab dem 15.')
    buy = {}
    next_day = None
    for m in range(config.end, first - 1, -1):
        if m in chosen:
            next_day = first_day[m]
            buy[m] = chosen[m]
        elif next_day is not None:
            buy[m] = next_day
    return chosen, buy


def groups_for(name):
    if name == 'x_us_rate_lag':
        return [(part, 'savings', '2x', h) for part in ('us_pre', 'us_post') for h in HURDLES]
    if name in ('x_end_year', 'x_months'):
        forms = ('savings',)
    elif name == 'x_lump_mid':
        forms = ('lumpmid',)
    else:
        forms = ('savings', 'lump')
    hurdles = ('cash',) if name in ('x_cash_daily', 'x_cash_daily_30', 'x_cash_eonia') else HURDLES
    return [('main', form, '2x', h) for form in forms for h in hurdles]


def calc_windows(daily, financing, cash, price, exchange, config, name, us,
                 groups, durations, filename):
    first = config.start_us if us else config.start_main
    daily = [(t, r) for t, r in daily if first <= base.month_of(t) <= config.end]
    if not daily:
        base.fail(filename, base.month_text(first), 'keine Handelstage')
    chosen, buy = month_anchors(daily, config, name, us, filename)
    anchors = sorted(set(buy.values()))
    locations = {t: j for j, t in enumerate(anchors)}
    p = [price(t) for t in anchors] if price is not None else None
    fx = [exchange(t) for t in anchors]
    segments = [(1.0, 1.0, 1.0)] * len(anchors)
    cumulative = (1.0, 1.0, 1.0)
    for (a, _), (b, r) in zip(daily, daily[1:]):
        if b > anchors[-1]:
            break
        step = factors(a, b, r, financing, cash, exchange, config, name, us)
        cumulative = tuple(x * y for x, y in zip(cumulative, step))
        if not all(math.isfinite(x) for x in cumulative):
            base.fail(filename, b, 'nicht endliches Intervallprodukt')
        if b in locations:
            segments[locations[b]] = cumulative
            cumulative = (1.0, 1.0, 1.0)
    windows = {(group, n): [] for group in groups for n in durations}
    groups_by_part = {part: [g for g in groups if g[0] == part]
                      for part in ('main', 'us_pre', 'us_post')}
    for end in sorted(chosen):
        beginnings = [end - n for n in durations if end - n in chosen]
        if not beginnings:
            continue
        earliest = min(beginnings)
        b = locations[chosen[end]]
        a = locations[chosen[earliest]]
        growth = [(1.0, 1.0, 1.0)] * (b - a + 1)
        l, u, money = 1.0, 1.0, 1.0
        # All growth factors ending on the same day share the interval products.
        for k in range(b - 1, a - 1, -1):
            segment = segments[k + 1]
            l *= segment[0]
            u *= segment[1]
            money *= segment[2]
            factor = fx[b] / fx[k]
            growth[k - a] = (l if name == 'x_eur_funding' else l * factor, u * factor, money)
            if not all(math.isfinite(x) for x in growth[k - a]):
                base.fail(filename, chosen[end], 'nicht endlicher Wachstumsfaktor')
        rate_locations = [locations[buy[m]] for m in range(earliest, end)]
        values = [growth[k - a] for k in rate_locations]
        inflation = [p[b] / p[k] for k in rate_locations] if p is not None else None
        # fsum preserves the calculation and summation order of the main run.
        for start in beginnings:
            part = ('us_pre' if start < config.us_second_regime else 'us_post') if us else 'main'
            n = end - start
            offset = start - earliest
            wanted = groups_by_part[part]
            available = {}
            for form in dict.fromkeys(g[1] for g in wanted):
                if form == 'savings':
                    lv, uv, mv = (math.fsum(v[j] for v in values[offset:]) for j in range(3))
                    infl = math.fsum(inflation[offset:]) if inflation is not None else None
                    invested = n
                else:
                    index = offset + n // 2 if form == 'lumpmid' else offset
                    lv, uv, mv = values[index]
                    infl = inflation[index] if inflation is not None else None
                    invested = 1.0
                available[form] = (lv, {'deposit': invested, 'inflation': infl,
                                         'cash': mv, 'unlevered': uv})
            for group in wanted:
                _, form, _, hurdle = group
                numerator, denominators = available[form]
                denominator = denominators[hurdle]
                if not math.isfinite(denominator):
                    base.fail(filename, chosen[end], 'nicht endlicher Hürdenwert')
                q = base.quotient(numerator, denominator, chosen[end], filename)
                windows[group, n].append((start, q))
    return windows


def compute(data, config, name, groups, durations):
    us = name == 'x_us_rate_lag'
    if us:
        filename = 'us_equity_1885.csv/spx_gross.csv'
        daily = base.real_equity(data, True, 'main')
        financing, cash = lagged_us_rates(data)
        price = base.us_prices(data, early=True)
        exchange = base.constant_fx
    else:
        filename = 'world_gross.csv' if name.startswith('x_gross') else 'msci_world_net.csv'
        daily = main_equity(data, name)
        financing, cash = main_rates(data, name)
        if name == 'x_usd_cost_low':
            price = base.us_prices(data)
            exchange = base.constant_fx
        else:
            price = base.german_prices(data) if any(g[3] == 'inflation' for g in groups) else None
            exchange = main_fx(data, config)
    return calc_windows(daily, financing, cash, price, exchange, config, name, us,
                        groups, durations, filename)


def stats(pairs):
    if not pairs:
        return (0, 0, None, '')
    minimum = min(q for _, q in pairs)
    worst = min(start for start, q in pairs if q == minimum or q <= minimum * (1 + 1e-12))
    return (len(pairs), sum(q < base.MISS for _, q in pairs), minimum,
            base.month_text(worst).replace('-', ''))


def failed(row, empty_fails=True):
    return row[1] > 0 or (empty_fails and row[0] == 0)


def threshold(rows, durations, minimum, step, empty_fails=True):
    last_failure = max((n for n in durations if failed(rows[n], empty_fails)),
                       default=minimum - step)
    return last_failure + step


def regular_output(windows, groups, durations):
    rows, metrics = {}, {}
    for group in groups:
        part, form, _, hurdle = group
        yearly = {n // 12: stats(windows[group, n]) for n in durations}
        for year, row in yearly.items():
            rows[base.label(group, year)] = row
        key = f'{form}_years_{hurdle}_2x'
        if part != 'main':
            key += '_' + part
        metrics[key] = threshold(yearly, sorted(yearly), 1, 1)
    return rows, metrics


def end_year_output(windows, groups, durations):
    reference = groups[0]
    years = sorted({(start + n) // 12 for n in durations for start, _ in windows[reference, n]})
    exclusions = [(str(y), 12 * y, 12 * y + 11) for y in years]
    exclusions.append(('2007-12_2009-12', base.month_id('2007-12'), base.month_id('2009-12')))
    rows, metrics = {}, {}
    for label, low, high in exclusions:
        for group in groups:
            hurdle = group[3]
            yearly = {n // 12: stats([(start, q) for start, q in windows[group, n]
                                      if not low <= start + n <= high]) for n in durations}
            rows[f'{label}_{hurdle}_25'] = yearly[25]
            metrics[f'{label}_{hurdle}'] = threshold(yearly, sorted(yearly), 1, 1, False)
            if group == reference:
                metrics[f'{label}_empty'] = sum(row[0] == 0 for row in yearly.values())
    return rows, metrics


def disjoint(pairs, n):
    count = 0
    last_end = None
    for start, _ in sorted(pairs):
        if last_end is None or start >= last_end:
            count += 1
            last_end = start + n
    return count


def months_output(windows, groups, durations):
    rows, metrics = {}, {}
    for group in groups:
        hurdle = group[3]
        monthly = {n: stats(windows[group, n]) for n in durations}
        for n, row in monthly.items():
            rows[f'main_savings_2x_{hurdle}_m{n:03d}'] = row
        yearly = {n // 12: monthly[n] for n in durations if n % 12 == 0}
        for cap in (20, 25, 30):
            metrics[f'years_{hurdle}_cap{cap}'] = threshold(yearly, range(1, cap + 1), 1, 1)
            metrics[f'months_{hurdle}_cap{cap}'] = threshold(monthly, range(12, 12 * cap + 1), 12, 1)
            if group == groups[0]:
                pairs = windows[group, 12 * cap]
                metrics[f'disjoint_{cap}'] = disjoint(pairs, 12 * cap)
                metrics[f'starts_{cap}'] = len(pairs)
    return rows, metrics


def main():
    if len(sys.argv) != 4:
        print('Aufruf: extra.py EINGABEORDNER LAUF AUSGABEORDNER', file=sys.stderr)
        return 1
    try:
        data = Input(Path(sys.argv[1]))
        name, out = sys.argv[2], Path(sys.argv[3])
        if name not in RUNS:
            base.fail('LAUF', '-', 'unbekannter Zusatzlauf')
        if (data.path / 'case.json').is_file():
            base.fail('case.json', '-', 'nur Eingabe A erlaubt')
        config = base.Config.real()
        configure(config, name)
        durations = range(12, 361) if name == 'x_months' else range(12, 301, 12)
        groups = groups_for(name)
        windows = compute(data, config, name, groups, durations)
        if name == 'x_end_year':
            rows, metrics = end_year_output(windows, groups, durations)
        elif name == 'x_months':
            rows, metrics = months_output(windows, groups, durations)
        else:
            rows, metrics = regular_output(windows, groups, durations)
        base.write_json(out / 'metrics.json', metrics)
        base.csv_output(out / 'detail.csv', ('label', 'starts', 'misses', 'worst_ratio', 'worst_start'),
                        ((label, *rows[label]) for label in sorted(rows)))
    except (OSError, ValueError, KeyError, TypeError, IndexError, ArithmeticError, csv.Error) as exc:
        print(f'Datenfehler: {exc}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
