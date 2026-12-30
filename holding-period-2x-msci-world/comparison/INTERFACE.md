# Schnittstelle von run.py

    python3 -I run.py [--world-only] EINGABEORDNER LAUF AUSGABEORDNER

`LAUF` ist `main` oder ein Name aus der Tabelle in Abschnitt 7 von plan.md. Der Eingabeordner ist nur lesbar
und kann weitere Dateien enthalten; das Programm übergeht sie. Der Ausgabeordner existiert und ist leer. Andere Pfade
liest und schreibt das Programm nicht. Python 3.12, nur Standardbibliothek, kein Netz, keine Uhrzeit, kein Zufall. Zwei
Läufe auf denselben Daten liefern bytegleiche Dateien. Richtwert: höchstens 15 Minuten je Lauf auf einem Kern.

Datenfehler und jeder ungeregelte Fall: Abbruch mit Meldung auf stderr und Rückgabewert 1. Nie auffüllen, nie raten.
Die Meldung nennt Datei und Datum, aber keine Kennzahl.

## Eingabe A: echte Reihen (es gibt keine Datei `case.json`)

CSV, UTF-8, LF, Komma, eine Kopfzeile, aufsteigend sortiert. Daten sind `JJJJ-MM-TT`, Monate `JJJJ-MM`. Ein Feld, das
keine Zahl ist (etwa `ND`), heißt: kein Wert an diesem Tag. Zinsen stehen in Prozent je Jahr. Dateien können Zeilen
außerhalb des gebrauchten Zeitraums enthalten.

| Datei | Spalten | Reihe |
|---|---|---|
| `msci_world_net.csv` | date,close | Aktien im Hauptteil |
| `spx_gross.csv` | date,close | S&P 500 brutto, ab 1927-12-30 |
| `us_equity_1885.csv` | date,total_return | Tagesrenditen; die erste Zeile 1885-02-17 ist die Rendite seit dem Basistag 1885-02-16. Der Basistag hat keine Zeile und ist Handelstag |
| `fed_funds.csv` | date,rate_pct | Federal Funds effective, ab 1954-07-01 |
| `usd_dem_h10.csv`, `usd_dem_frankfurt.csv` | date,dem_per_usd | H.10; Frankfurter Fixing |
| `eur_usd_ecb.csv` | date,usd_per_eur | EZB-Referenzkurs |
| `money_frankfurt.csv` | date,rate_pct | Geldmarkt 1 |
| `ecb_deposit_rate.csv`, `ecb_main_refi_rate.csv` | date,rate_pct | Leitzinsen, nur Tage einer Änderung, gültig bis zur nächsten |
| `pre_estr.csv`, `estr.csv` | date,rate_pct | Geldmarkt 3 und 4 |
| `cpi_west_germany.csv`, `cpi_germany.csv`, `cpi_us.csv` | month,index | Preise |
| `cpi_us_before_1913.csv` | year,e135,e183 | Jahreswerte 1884 bis 1913 |
| `commercial_paper.csv`, `call_money.csv` | month,rate_pct | NBER |
| `tbill_3m_issue.csv`, `tbill_3m_secondary.csv` | month,rate_pct | Zins 2 und 3 |
| `corrections.csv` | date,series,action,value,rule,evidence | Korrekturliste; die Reihen selbst sind noch unkorrigiert. `series` ist `spx_gross` oder `msci_world_net`; `action` ist `replace` (Stand durch `value` ersetzen) oder `drop` (Tag streichen). Alle Läufe außer `raw_values` wenden sie an |

Die Korrekturen sind vorab festgelegt; `run.py` wendet sie an. Für den MSCI World wurde genau ein
Tageswert nach der Teileprobe aus Abschnitt 4 des Plans gestrichen. Dazu legt man im eigenen Eingabeordner
`corrections.csv` mit folgendem Inhalt an (die Felder `value` und `evidence` bleiben leer):

```csv
date,series,action,value,rule,evidence
1974-05-30,msci_world_net,drop,,Teileprobe,
```

Die Liste enthält keine Indexstände. Für bereits bereinigte oder abweichende eigene Daten ist die Teileprobe
nach Plan zu prüfen und die Liste entsprechend auszufüllen. `raw_values` verwendet die unkorrigierten Reihen.

Mit `--world-only` sind nur die Dateien für den MSCI World nötig; die historischen US-Aktienreihen
und deren Zins- und Preisreihen entfallen. `cpi_us.csv` bleibt für den Lauf `usd` oder `x_usd_cost_low`
erforderlich. Die Varianten des Hauptteils sind `main`, `cost_low`, `cost_high`, `index_no_fee`,
`fixed_starts`, `raw_values`, `rate_indexed`, `usd`, `fx_frankfurt`, `cash_mro` und `tax`.
Der dritte Rechner (`replication/gemini/run.py`) unterstützt nur `main`.
Der Schalter gilt für echte Reihen. Für künstliche Testfälle bleibt der ursprüngliche Aufruf gültig.
Die Eingabedateien, Reihenkennungen, Einheiten und Zeiträume sind vollständig auch in der Datei
`DATA.md` auf der Ebene über dem Studienordner aufgeführt.

### Zusatzläufe mit extra.py

Aufruf: `python3 -I analysis/robustness/extra.py EINGABEORDNER LAUF AUSGABEORDNER` oder entsprechend
`replication/codex/robustness/extra.py`. Die Skripte beziehen `run.py` aus ihrem übergeordneten Ordner.
Neben den Dateien für den Hauptteil sind je nach Lauf folgende Dateien nötig, im selben Eingabeordner:

| Datei | Spalten | Reihe |
|---|---|---|
| `world_gross.csv` | date,close | MSCI World Gross Total Return in US-Dollar; Tageswerte, Indexstände, 1972-01-03 bis 2026-11-30; verwendet ab 1972-07-31; Bruttoreihe an den Handelstagen der korrigierten Nettoreihe |
| `sofr.csv` | date,rate_pct | New York Fed, Secured Overnight Financing Rate (SOFR), 2018-04-02 bis 2026-11-30; Prozent je Jahr; verwendet ab 2021-08-01 |
| `eonia.csv` | date,rate_pct | EZB, EONIA, `EON.D.EONIA_TO.RATE`, 1999-01-04 bis 2021-12-31, Prozent je Jahr |

Die öffentlichen Zusatzläufe sind `x_end_year`, `x_months`, `x_first_day`, `x_mid_month`, `x_usd_cost_low`,
`x_no_spread`, `x_no_cost`, `x_cost_low`, `x_cost_high`, `x_eur_funding`, `x_sofr`, `x_cash_daily`,
`x_cash_daily_30`, `x_cash_eonia`, `x_gross`, `x_gross_1998` und `x_lump_mid`. Alle ändern nur
die im Bericht beschriebene Annahme. Der historische Zusatzlauf `x_us_rate_lag` gehört zum US-Teil.
Die Ausgabe jedes Zusatzlaufs sind `metrics.json` und `detail.csv` im Ausgabeordner.

## Eingabe B: künstliche Testfälle (es gibt `case.json`)

Derselbe Rechenkern läuft auf einem künstlichen Kalender. `case.json` ersetzt genau diese Festlegungen aus dem Plan:

| Feld | Bedeutung |
|---|---|
| `start_main`, `start_us`, `end` | erster Startmonat im Hauptteil und im Härtetest, letzter Endmonat (`JJJJ-MM`) |
| `us_second_regime` | erster Startmonat des zweiten Regimes |
| `dem_last_day` | letzter Tag, an dem der D-Mark-Kurs gilt; danach US-Dollar je Euro |
| `day30_last` | letzter Tag `t-1` mit Zinstagen 30/360 im Hauptteil |
| `fee_2x`, `fee_1x`, `spread` | `c2`, `c1`, `s` als Dezimalzahl je Jahr |
| `split_main` | bei `true` gilt die Teilung langer Schritte aus `us_closure_split` im Hauptteil |

| Datei | Spalten |
|---|---|
| `equity.csv` | date,total_return: alle Handelstage des Hauptteils. Die erste Zeile ist der Basistag, ihre Rendite wird nicht benutzt |
| `equity_us.csv` | ebenso für den Härtetest. Fehlt sie, entfallen alle Kennzahlen und Zeilen des Härtetests |
| `rate_usd.csv`, `rate_cash.csv` | date,rate_pct (täglich) oder month,rate_pct (Monatsreihe): `i_usd` und `i_cash` des Hauptteils. Im Härtetest gilt `rate_usd.csv` für beide |
| `dem_per_usd.csv`, `usd_per_eur.csv` | date,Kurs |
| `prices.csv` | month,index, für beide Teile |
| `prices_yearly.csv` | year,index, statt `prices.csv`: Verteilung auf Monate wie bei den US-Preisen vor 1913, ohne Verkettung |

Testfälle der ersten beiden Rechner laufen mit `main`, `rate_indexed` und `tax`. Die Mindestzahl der Startmonate hat dort keine Wirkung.
Zusätzlich schreibt das Programm hier `windows.csv` mit `label,start,q`: jedes einzelne Fenster jeder Zeile aus
`detail.csv`, `start` als JJJJMM, `q` ungerundet.

## Ausgabe

- `metrics.json`: ein flaches Objekt Kennzahl zu Zahl, genau die Kennzahlen, die der Lauf laut Abschnitt 6 und 7
  liefert, mit den Schlüsseln des Hauptlaufs ohne Laufnamen. Ungerundet. Jahre und Anzahlen sind ganze Zahlen.
  Hat ein Minimum kein Fenster, ist der Wert `null`.
- `detail.csv` bei `main`, `detail_<lauf>.csv` sonst, wie in Abschnitt 6 und 7. Gleitkommazahlen mit `repr`.
- `info.json`: beim Lauf `us_closure_split` das Feld `split_steps` (Liste von `[t-1, t]`), beim Lauf `us_rate_bridge`
  das Feld `bridge_pct` (die abgezogene Konstante in Prozentpunkten), sonst ein leeres Objekt.

JSON mit `indent=2, sort_keys=True` und einem Zeilenende am Schluss. CSV mit LF.
