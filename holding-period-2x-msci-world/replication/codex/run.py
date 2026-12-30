#!/usr/bin/env python3
"""Independent calculation of daily reset investments and the study windows."""
from bisect import bisect_right
import csv
from dataclasses import dataclass
from datetime import date
import json
import math
from pathlib import Path
import sys

HURDLES = ('deposit', 'inflation', 'cash', 'unlevered')
RUNS = ('main', 'cost_low', 'cost_high', 'index_no_fee', 'fixed_starts', 'raw_values',
        'rate_indexed', 'usd', 'fx_frankfurt', 'cash_mro', 'tax', 'us_call_money',
        'us_rate_bridge', 'us_cp_1937', 'us_cpi_alt', 'us_closure_split')
MISS = 1 - 1e-9


class DataError(ValueError):
    pass


def fail(filename, key, reason):
    raise DataError(f'{filename}: {key}: {reason}')


def month_id(key):
    year, month = map(int, key[:7].split('-'))
    if not 1 <= month <= 12:
        raise ValueError(f'ungültiger Monat {key}')
    return year * 12 + month - 1


def month_text(key):
    year, month = divmod(key, 12)
    return f'{year:04d}-{month + 1:02d}'


def month_date(key):
    return date.fromisoformat(month_text(key) + '-01')


def month_of(day):
    return day.year * 12 + day.month - 1


def numeric(value):
    try:
        result = float(value)
    except (ValueError, TypeError):
        return None
    if math.isfinite(result):
        return result
    return None


class Input:
    def __init__(self, path):
        self.path = path

    def table(self, name):
        try:
            with (self.path / name).open(encoding='utf-8', newline='') as stream:
                reader = csv.DictReader(stream, strict=True)
                if not reader.fieldnames:
                    fail(name, '-', 'Kopfzeile fehlt')
                return reader.fieldnames, list(reader)
        except (OSError, UnicodeError, csv.Error) as exc:
            fail(name, '-', str(exc))

    def series(self, name, key, column=None, first=None, last=None, positive=False):
        fields, rows = self.table(name)
        if column is None:
            if len(fields) != 2 or fields[0] != key:
                fail(name, '-', 'ungültige Spalten')
            column = fields[1]
        if key not in fields or column not in fields:
            fail(name, '-', 'Spalte fehlt')
        result = {}
        for row in rows:
            stamp = row[key]
            if not isinstance(stamp, str):
                fail(name, '-', 'Datum fehlt')
            if (first and stamp < first) or (last and stamp > last):
                continue
            try:
                if key == 'date':
                    parsed = date.fromisoformat(stamp)
                    if parsed.isoformat() != stamp:
                        raise ValueError(stamp)
                elif key == 'month':
                    parsed = month_id(stamp)
                    if month_text(parsed) != stamp:
                        raise ValueError(stamp)
                else:
                    parsed = int(stamp)
            except (TypeError, ValueError):
                fail(name, stamp, 'ungültiges Datum')
            value = numeric(row[column])
            if value is None:
                continue
            if parsed in result:
                fail(name, stamp, 'doppelter Wert')
            if positive and value <= 0:
                fail(name, stamp, 'Stand muss positiv sein')
            result[parsed] = value
        return result

    def test_equity(self, name):
        fields, rows = self.table(name)
        if 'date' not in fields or 'total_return' not in fields or not rows:
            fail(name, '-', 'keine Basiszeile')
        # The first listed date is explicitly a trading day, regardless of its return field.
        values = self.series(name, 'date', 'total_return')
        values[date.fromisoformat(rows[0]['date'])] = 0.0
        return sorted(values.items())

    def corrections(self, levels, name):
        _, rows = self.table('corrections.csv')
        seen = set()
        first = date(1927, 12, 30) if name == 'spx_gross' else date(1972, 7, 31)
        for row in rows:
            if row['series'] != name:
                continue
            day = date.fromisoformat(row['date'])
            if day < first or day > date(2026, 11, 30):
                continue
            if day not in levels or day in seen:
                fail('corrections.csv', day, 'Eingriff ohne eindeutigen Stand')
            seen.add(day)
            if row['action'] == 'drop':
                del levels[day]
            elif row['action'] == 'replace':
                x = numeric(row['value'])
                if x is None or x <= 0:
                    fail('corrections.csv', day, 'ungültiger Ersatzstand')
                levels[day] = x
            else:
                fail('corrections.csv', day, 'unbekannter Eingriff')


class Rate:
    """One interest-rate series, with its own observation and validity rules."""
    def __init__(self, name, values, kind, adjustment=0.0):
        self.name = name
        self.values = values
        self.kind = kind
        self.keys = sorted(values)
        self.adjustment = adjustment

    def __call__(self, day):
        if self.kind == 'month':
            key = month_of(day)
        else:
            pos = bisect_right(self.keys, day) - 1
            if pos < 0:
                fail(self.name, day, 'kein vorheriger Satz')
            key = self.keys[pos]
            if self.kind == 'daily' and (day - key).days > 6:
                fail(self.name, day, 'Satz älter als sechs Tage')
        if key not in self.values:
            fail(self.name, day, 'Monatszins fehlt')
        return (self.values[key] - self.adjustment) / 100


def chain(*parts):
    boundaries = [date.fromisoformat(first) for first, _ in parts]
    def rate(day):
        index = bisect_right(boundaries, day) - 1
        if index < 0:
            fail(parts[0][1].name, day, 'vor Beginn der Zinsreihe')
        return parts[index][1](day)
    return rate


def load_rate(data, name, kind='daily', adjustment=0):
    column = 'month' if kind == 'month' else 'date'
    values = data.series(name, column, 'rate_pct')
    return Rate(name, values, kind, adjustment)


def fake_rate(data, name):
    fields, _ = data.table(name)
    return load_rate(data, name, 'month' if fields[0] == 'month' else 'daily')


class FX:
    def __init__(self, dem, usd, last_dem, dem_name, usd_name):
        values = {k: v / 1.95583 for k, v in dem.items() if k <= last_dem}
        values.update({k: 1 / v for k, v in usd.items() if k > last_dem})
        self.values = values
        self.keys = sorted(values)
        self.last_dem = last_dem
        self.dem_name = dem_name
        self.usd_name = usd_name

    def __call__(self, day):
        pos = bisect_right(self.keys, day) - 1
        name = self.dem_name if day <= self.last_dem else self.usd_name
        if pos < 0 or (day - self.keys[pos]).days > 5:
            fail(name, day, 'kein Wechselkurs innerhalb von fünf Tagen')
        return self.values[self.keys[pos]]


def constant_fx(day):
    return 1.0


def require(values, key, filename):
    if key not in values:
        fail(filename, month_text(key), 'Monatswert fehlt')
    return values[key]


def yearly_price(values, key, filename):
    year, m0 = divmod(key, 12)
    month = m0 + 1
    if month <= 6:
        a, b, weight = year - 1, year, (month + 5.5) / 12
    else:
        a, b, weight = year, year + 1, (month - 6.5) / 12
    if a not in values or b not in values:
        fail(filename, month_text(key), 'Jahreswert fehlt')
    return values[a] ** (1 - weight) * values[b] ** weight


def german_prices(data):
    west = data.series('cpi_west_germany.csv', 'month', 'index', positive=True,
                       first='1972-07', last='1991-01')
    germany = data.series('cpi_germany.csv', 'month', 'index', positive=True, first='1991-01', last='2026-11')
    seam = month_id('1991-01')
    scale = require(west, seam, 'cpi_west_germany.csv') / require(germany, seam, 'cpi_germany.csv')
    def price(day):
        key = month_of(day)
        if key < seam:
            return require(west, key, 'cpi_west_germany.csv')
        return require(germany, key, 'cpi_germany.csv') * scale
    return price


def us_prices(data, early=False, alt=False):
    bls = data.series('cpi_us.csv', 'month', 'index', positive=True, first='1913-01', last='2026-11')
    missing = month_id('2025-10')
    if missing not in bls:
        bls[missing] = math.sqrt(require(bls, missing - 1, 'cpi_us.csv') * require(bls, missing + 1, 'cpi_us.csv'))
    seam = month_id('1913-01')
    if early:
        name = 'cpi_us_before_1913.csv'
        yearly = data.series(name, 'year', 'e183' if alt else 'e135', positive=True, first='1884', last='1913')
        if 1913 not in yearly:
            fail(name, '1913', 'Jahreswert fehlt')
        scale = (math.fsum(require(bls, k, 'cpi_us.csv') for k in range(seam, seam + 12)) / 12) / yearly[1913]
    def price(day):
        key = month_of(day)
        if early and key < seam:
            return yearly_price(yearly, key, name) * scale
        return require(bls, key, 'cpi_us.csv')
    return price


def fake_prices(data):
    if (data.path / 'prices_yearly.csv').is_file():
        name = 'prices_yearly.csv'
        values = data.series(name, 'year', 'index', positive=True)
        return lambda day: yearly_price(values, month_of(day), name)
    values = data.series('prices.csv', 'month', 'index', positive=True)
    return lambda day: require(values, month_of(day), 'prices.csv')


def level_returns(levels, name):
    days = sorted(levels)
    if not days:
        fail(name, '-', 'keine Aktienwerte')
    return [(days[0], 0.0)] + [(b, levels[b] / levels[a] - 1) for a, b in zip(days, days[1:])]


def real_equity(data, us, run):
    name = 'spx_gross' if us else 'msci_world_net'
    first = '1927-12-30' if us else '1972-07-31'
    levels = data.series(name + '.csv', 'date', 'close', first=first, last='2026-11-30', positive=True)
    if date.fromisoformat(first) not in levels:
        fail(name + '.csv', first, 'Basisstand fehlt')
    if run != 'raw_values':
        data.corrections(levels, name)
    daily = level_returns(levels, name + '.csv')
    if us:
        name = 'us_equity_1885.csv'
        early = data.series(name, 'date', 'total_return', first='1885-02-17', last='1927-12-30')
        seam = date(1927, 12, 30)
        if seam not in early or daily[0][0] != seam:
            fail(name, seam, 'Nahtstand fehlt')
        return [(date(1885, 2, 16), 0.0)] + sorted(early.items()) + daily[1:]
    return daily


def real_us_rates(data, run, info):
    cp = load_rate(data, 'commercial_paper.csv', 'month')
    issue = load_rate(data, 'tbill_3m_issue.csv', 'month')
    secondary = load_rate(data, 'tbill_3m_secondary.csv', 'month')
    fed = load_rate(data, 'fed_funds.csv')
    if run == 'us_rate_bridge':
        differences = []
        for key in range(month_id('1931-01'), month_id('1938-01')):
            t = month_date(key)
            other = issue if t < date(1934, 1, 1) else secondary
            if key not in cp.values or key not in other.values:
                fail(cp.name if key not in cp.values else other.name, t, 'Monat für Zinsbrücke fehlt')
            differences.append(cp.values[key] - other.values[key])
        cp.adjustment = math.fsum(differences) / 84
        info['bridge_pct'] = cp.adjustment
    cash = chain(('1885-02-01', cp), ('1931-01-01', issue), ('1934-01-01', secondary), ('1954-07-01', fed))
    if run == 'us_call_money':
        call = load_rate(data, 'call_money.csv', 'month')
        financing = chain(('1885-02-01', call), ('1931-01-01', issue), ('1934-01-01', secondary), ('1954-07-01', fed))
    elif run == 'us_cp_1937':
        financing = chain(('1885-02-01', cp), ('1938-01-01', secondary), ('1954-07-01', fed))
    else:
        financing = cash
    return financing, cash


def real_main_rates(data, run):
    financing = load_rate(data, 'fed_funds.csv')
    if run == 'usd':
        return financing, financing
    second = 'ecb_main_refi_rate.csv' if run == 'cash_mro' else 'ecb_deposit_rate.csv'
    cash = chain(('1972-07-31', load_rate(data, 'money_frankfurt.csv')),
                 ('2012-06-01', load_rate(data, second, 'step')),
                 ('2017-03-15', load_rate(data, 'pre_estr.csv')),
                 ('2019-10-01', load_rate(data, 'estr.csv')))
    return financing, cash


@dataclass
class Config:
    start_main: int
    start_us: int
    end: int
    us_second_regime: int
    dem_last_day: date
    day30_last: date
    fee_2x: float
    fee_1x: float
    spread: float
    split_main: bool

    @classmethod
    def real(cls):
        return cls(month_id('1972-07'), month_id('1885-02'), month_id('2026-11'), month_id('1914-11'),
                   date(1999, 1, 3), date(1990, 6, 30), .006, .002, .005, False)

    @classmethod
    def fake(cls, data):
        obj = json.loads((data.path / 'case.json').read_text(encoding='utf-8'))
        return cls(*(month_id(obj[key]) for key in ('start_main', 'start_us', 'end', 'us_second_regime')),
                   *(date.fromisoformat(obj[key]) for key in ('dem_last_day', 'day30_last')),
                   *(float(obj[key]) for key in ('fee_2x', 'fee_1x', 'spread')), obj['split_main'])


def day_position(t):
    return 360 * t.year + 30 * t.month + min(t.day, 30)


def daily_factors(a, b, r, financing, cash, config, run, use_30, split, info):
    d = (b - a).days
    points = [a]
    if split and d > 7:
        key = month_of(a) + 1
        while (cut := month_date(key)) < b:
            points.append(cut)
            key += 1
    if len(points) > 1:
        if run == 'us_closure_split':
            info.setdefault('split_steps', []).append([a.isoformat(), b.isoformat()])
        intervals = [(u, (v - u).days) for u, v in zip(points, points[1:] + [b])]
        finance_cost = math.fsum((financing(u) + config.spread) * days / 360 for u, days in intervals)
        cash_rates = [(cash(u), days) for u, days in intervals]
        if run == 'tax':
            cash_rates = [(rate * (1 - .26375) if rate > 0 else rate, days) for rate, days in cash_rates]
        cash_factor = math.prod(1 + rate * days / 360 for rate, days in cash_rates)
    else:
        finance_cost = (financing(a) + config.spread) * d / 360
        rate = cash(a)
        if run == 'tax' and rate > 0:
            rate *= 1 - .26375
        z = day_position(b) - day_position(a) if use_30 and a <= config.day30_last else d
        cash_factor = 1 + rate * z / 360
    l = 1 + 2 * r - finance_cost - config.fee_2x * d / 365
    u = 1 + r - config.fee_1x * d / 365
    if not all(math.isfinite(x) for x in (l, u, cash_factor)):
        fail('Aktien/Zinsen', b, 'nicht endlicher Tagesfaktor')
    return max(0.0, l), max(0.0, u), cash_factor


def selected_groups(run, has_us):
    """Exactly the combinations of part, investment form, and hurdle to emit."""
    groups = set()
    def add(part, hurdles=HURDLES, forms=('savings',), investment='2x'):
        if part == 'main' or has_us:
            for form in forms:
                for h in hurdles:
                    groups.add((part, form, investment, h))
    if run == 'main':
        add('main', forms=('savings', 'lump'))
        add('main', HURDLES[:3], ('savings', 'lump'), '1x')
        for part in ('us_pre', 'us_post'):
            add(part, forms=('savings', 'lump'))
    elif run in ('cost_low', 'cost_high', 'raw_values'):
        for part in ('main', 'us_pre', 'us_post'):
            add(part)
    elif run == 'fixed_starts':
        add('main')
        add('us_post')
    elif run == 'index_no_fee':
        add('main', ('unlevered',), ('savings', 'lump'))
    elif run == 'usd':
        add('main')
        add('main', HURDLES[:3], ('lump',))
    elif run in ('rate_indexed', 'fx_frankfurt'):
        add('main')
    elif run == 'cash_mro':
        add('main', ('cash',))
    elif run == 'tax':
        add('main', ('inflation', 'cash'))
    elif run == 'us_cpi_alt':
        add('us_pre', ('inflation',))
    else:
        for part in ('us_pre', 'us_post'):
            add(part)
    return sorted(groups)


def quotient(numerator, denominator, end, filename):
    if numerator == 0:
        return 0.0
    if denominator == 0:
        fail(filename, end, 'Verhältnis mit Nenner null')
    q = numerator / denominator
    if not math.isfinite(q):
        fail(filename, end, 'nicht endlicher Quotient')
    return q


def calc_windows(daily, financing, cash, price, exchange, config, run, us, groups, windows, info, filename):
    first = config.start_us if us else config.start_main
    daily = [(t, r) for t, r in daily if first <= month_of(t) <= config.end]
    if not daily:
        fail(filename, month_text(first), 'keine Handelstage')
    # First and last trading day per month; future first days also receive deferred rates.
    first_day, last_day = {}, {}
    for t, _ in daily:
        m = month_of(t)
        first_day.setdefault(m, t)
        last_day[m] = t
    buy = {}
    next_day = None
    for m in range(config.end, first - 1, -1):
        if m in first_day:
            next_day = first_day[m]
            buy[m] = last_day[m]
        elif next_day is not None:
            buy[m] = next_day
    anchors = sorted(set(buy.values()))
    locations = {t: j for j, t in enumerate(anchors)}
    p = [price(t) for t in anchors]
    fx = [exchange(t) for t in anchors]
    # Compound daily factors only between consecutive purchase/valuation dates.
    # A zero factor wipes out all earlier purchases, including in the same interval.
    segments = [(1.0, 1.0, 1.0)] * len(anchors)
    cumulative = (1.0, 1.0, 1.0)
    for (a, _), (b, r) in zip(daily, daily[1:]):
        factors = daily_factors(a, b, r, financing, cash, config, run,
                                not us and run != 'usd', (us and run == 'us_closure_split') or (not us and config.split_main), info)
        cumulative = tuple(x * y for x, y in zip(cumulative, factors))
        if b in locations:
            segments[locations[b]] = cumulative
            cumulative = (1.0, 1.0, 1.0)
    months = sorted(last_day)
    indexed = run == 'rate_indexed'
    for end in months:
        beginnings = [end - 12 * n for n in range(1, 26) if end - 12 * n in last_day]
        if run == 'fixed_starts':
            beginnings = [m for m in beginnings if m <= config.end - 300]
        if not beginnings:
            continue
        b = locations[last_day[end]]
        a = locations[last_day[min(beginnings)]]
        # For this end date, work back through the interval products once.
        growth = [(1.0, 1.0, 1.0)] * (b - a + 1)
        l, u, money = 1.0, 1.0, 1.0
        for k in range(b - 1, a - 1, -1):
            segment = segments[k + 1]
            l *= segment[0]
            u *= segment[1]
            money *= segment[2]
            factor = fx[b] / fx[k]
            growth[k - a] = (l * factor, u * factor, money)
        # The arrays have one entry per calendar rate, even for coincident purchases.
        rate_locations = [locations[buy[m]] for m in range(min(beginnings), end)]
        values = [growth[k - a] for k in rate_locations]
        inflation = [p[b] / p[k] for k in rate_locations]
        prices = [p[k] for k in rate_locations]
        for start in beginnings:
            part = ('us_pre' if start < config.us_second_regime else 'us_post') if us else 'main'
            wanted = [g for g in groups if g[0] == part]
            if not wanted:
                continue
            n = (end - start) // 12
            offset = start - min(beginnings)
            lv, uv, mv = values[offset]
            lump = (lv, uv, mv, inflation[offset], 1.0)
            if indexed:
                weights = [x / prices[offset] for x in prices[offset:]]
                sv = [math.fsum(w * v[j] for w, v in zip(weights, values[offset:])) for j in range(3)]
                total_price = math.fsum(w * x for w, x in zip(weights, inflation[offset:]))
                deposit = math.fsum(weights)
            else:
                sv = [math.fsum(v[j] for v in values[offset:]) for j in range(3)]
                total_price = math.fsum(inflation[offset:])
                deposit = end - start
            if run == 'tax':
                sv[0] -= .184625 * max(0.0, sv[0] - deposit)
            savings = (*sv, total_price, deposit)
            for group in wanted:
                _, form, investment, hurdle = group
                l, u, m, infl, invested = savings if form == 'savings' else lump
                numerator = l if investment == '2x' else u
                denom = {'deposit': invested, 'inflation': infl, 'cash': m, 'unlevered': u}[hurdle]
                q = quotient(numerator, denom, last_day[end], filename)
                windows[group, n].append((start, q))


def compute(data, config, run, fake, groups, info):
    if run == 'cost_low':
        config.fee_2x, config.spread = .005, .0002963
    elif run == 'cost_high':
        config.spread = .015
    elif run == 'index_no_fee':
        config.fee_1x = 0.0
    windows = {(group, n): [] for group in groups for n in range(1, 26)}
    if run == 'us_closure_split':
        info['split_steps'] = []
    for us in (False, True):
        if not any((g[0] != 'main') == us for g in groups):
            continue
        if fake:
            name = 'equity_us.csv' if us else 'equity.csv'
            daily = data.test_equity(name)
            financing = fake_rate(data, 'rate_usd.csv')
            cash = financing if us else fake_rate(data, 'rate_cash.csv')
            price = fake_prices(data)
        else:
            name = 'us_equity_1885.csv/spx_gross.csv' if us else 'msci_world_net.csv'
            daily = real_equity(data, us, run)
            if us:
                financing, cash = real_us_rates(data, run, info)
                price = us_prices(data, True, run == 'us_cpi_alt')
            else:
                financing, cash = real_main_rates(data, run)
                price = us_prices(data) if run == 'usd' else german_prices(data)
        if us or run == 'usd':
            exchange = constant_fx
        else:
            if fake:
                dem_name, usd_name = 'dem_per_usd.csv', 'usd_per_eur.csv'
                # A test calendar may lie entirely on one side of the currency seam.
                dem = data.series(dem_name, 'date', positive=True) if (data.path / dem_name).is_file() else {}
                usd = data.series(usd_name, 'date', positive=True) if (data.path / usd_name).is_file() else {}
            else:
                dem_name = 'usd_dem_frankfurt.csv' if run == 'fx_frankfurt' else 'usd_dem_h10.csv'
                usd_name = 'eur_usd_ecb.csv'
                dem = data.series(dem_name, 'date', 'dem_per_usd', first='1972-07-31', last='1998-12-30' if run == 'fx_frankfurt' else '1998-12-31', positive=True)
                usd = data.series(usd_name, 'date', 'usd_per_eur', first='1999-01-04', last='2026-11-30', positive=True)
            exchange = FX(dem, usd, config.dem_last_day, dem_name, usd_name)
        calc_windows(daily, financing, cash, price, exchange, config, run, us, groups, windows, info, name)
    return windows


def summarize(windows, groups, config, run):
    rows = {}
    years = {}
    for group in groups:
        last_failure = 0
        for n in range(1, 26):
            pairs = windows[group, n]
            if pairs:
                minimum = min(q for _, q in pairs)
                worst = min(start for start, q in pairs if q == minimum or q <= minimum * (1 + 1e-12))
                misses = sum(q < MISS for _, q in pairs)
                row = (len(pairs), misses, minimum, month_text(worst).replace('-', ''))
            else:
                row = (0, 0, None, '')
            if row[0] == 0 or row[1] > 0:
                last_failure = n
            rows[group, n] = row
        years[group] = last_failure + 1
    metrics = {}
    for group, value in years.items():
        part, form, investment, h = group
        if part == 'main':
            metrics[f'{form}_years_{h}_{investment}'] = value
        elif form == 'savings':
            metrics[f'savings_years_{h}_2x_{part}'] = value
    if run == 'main':
        main_years = [years['main', 'savings', '2x', h] for h in HURDLES]
        lump_years = [years['main', 'lump', '2x', h] for h in HURDLES]
        metrics['savings_years_all_2x'] = max(main_years)
        metrics['hurdles_savings_later'] = sum(a > b for a, b in zip(main_years, lump_years))
        metrics['hurdles_savings_earlier'] = sum(a < b for a, b in zip(main_years, lump_years))
        metrics['min_starts_main'] = min(rows[('main', 'savings', '2x', 'deposit'), n][0] for n in range(1, 26))
        for h, value in zip(HURDLES, main_years):
            group = ('main', 'savings', '2x', h)
            n = min(value, 25)
            metrics[f'savings_starts_{h}_2x'] = rows[group, n][0]
            metrics[f'savings_windows_{h}_2x'] = (config.end - config.start_main) // (12 * n)
            for duration in (5, 15, 25):
                metrics[f'savings_worst_{h}_{duration}y'] = rows[group, duration][2]
        if ('us_pre', 'savings', '2x', 'deposit') in groups:
            for part in ('us_pre', 'us_post'):
                metrics[f'savings_hurdles_later_{part}'] = sum(a <= 25 and years[part, 'savings', '2x', h] > a for h, a in zip(HURDLES, main_years))
            metrics['min_starts_us'] = min(rows[(part, 'savings', '2x', 'deposit'), n][0]
                                           for part in ('us_pre', 'us_post') for n in range(1, 26))
    return rows, metrics


def write_json(path, obj):
    path.write_text(json.dumps(obj, indent=2, sort_keys=True, allow_nan=False) + '\n', encoding='utf-8')


def csv_output(path, header, rows):
    with path.open('w', encoding='utf-8', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(header)
        writer.writerows(rows)


def label(group, n):
    return '_'.join(group) + f'_{n:02d}'


def main():
    arguments = sys.argv[1:]
    world_only = arguments[:1] == ['--world-only']
    if world_only:
        arguments = arguments[1:]
    if len(arguments) != 3:
        print('Aufruf: run.py [--world-only] EINGABEORDNER LAUF AUSGABEORDNER', file=sys.stderr)
        return 1
    try:
        data = Input(Path(arguments[0]))
        run, out = arguments[1], Path(arguments[2])
        if run not in RUNS:
            fail('LAUF', '-', 'unbekannter Lauf')
        fake = (data.path / 'case.json').is_file()
        if fake and run not in ('main', 'rate_indexed', 'tax'):
            fail('case.json', '-', 'unbekannter Testlauf')
        config = Config.fake(data) if fake else Config.real()
        if world_only and fake:
            fail('case.json', '-', '--world-only ist nur fuer echte Reihen vorgesehen')
        has_us = not world_only and (not fake or (data.path / 'equity_us.csv').is_file())
        groups = selected_groups(run, has_us)
        if world_only and not groups:
            fail('LAUF', '-', 'Lauf enthaelt keinen MSCI World')
        info = {}
        windows = compute(data, config, run, fake, groups, info)
        rows, metrics = summarize(windows, groups, config, run)
        ordered = sorted(rows, key=lambda x: label(*x))
        write_json(out / 'metrics.json', metrics)
        write_json(out / 'info.json', info)
        detail = 'detail.csv' if run == 'main' else f'detail_{run}.csv'
        csv_output(out / detail, ('label', 'starts', 'misses', 'worst_ratio', 'worst_start'),
                   ((label(*key), *rows[key]) for key in ordered))
        if fake:
            csv_output(out / 'windows.csv', ('label', 'start', 'q'),
                       ((label(*key), month_text(start).replace('-', ''), q)
                        for key in ordered for start, q in sorted(windows[key])))
    except (OSError, ValueError, KeyError, TypeError, IndexError, ArithmeticError, csv.Error) as exc:
        print(f'Datenfehler: {exc}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
