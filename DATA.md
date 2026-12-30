# Daten

In diesem Repository liegen keine Kurse, Indexstände, Renditereihen oder Zinswerte. Veröffentlicht sind nur daraus
berechnete Kennzahlen.

## Bericht `holding-period-2x-msci-world`

Alle Reihen für diese Studie wurden am 29.12.2026 abgerufen. Die Liste unten gibt die Dateiformate,
Reihen und den benötigten Zeitraum an. Die gleichen Dateinamen gelten für beide Rechner.

| Daten | Quelle |
|---|---|
| MSCI World | Indexdaten von MSCI Inc.; Dividenden vor 1999 selbst geschätzt |
| Federal Funds Rate, D-Mark je US-Dollar | Board of Governors of the Federal Reserve System, H.15 und H.10 |
| Referenzkurs, Einlagezins, Hauptrefinanzierungssatz, pre-€STR, €STR | Europäische Zentralbank, umgerechnet und verkettet |
| Tagesgeld Frankfurt, Frankfurter Wechselkurs | Quelle: Deutsche Bundesbank, umgerechnet und verkettet |
| Preise in Deutschland | Statistisches Bundesamt (Destatis), ab 1991 bezogen über die Deutsche Bundesbank, umgerechnet und verkettet |
| Preise in den USA | U.S. Bureau of Labor Statistics |

Die Indexdaten werden auch auf Anfrage nicht weitergegeben. Eine Lizenz zur Weitergabe besteht nicht.

MSCI ist eine Marke von MSCI Inc., S&P 500 eine Marke von S&P Dow Jones Indices LLC. Es besteht keine Verbindung zu diesen
Unternehmen, und sie haben diese Berichte nicht gebilligt.


## Eingabedateien

CSV-Dateien mit UTF-8, Komma als Trennzeichen und Kopfzeile; aufsteigend sortiert. Tagesdaten als
JJJJ-MM-TT, Monatsdaten als JJJJ-MM. Die Zinsen sind in Prozent pro Jahr, Preise und Indexstände
in ihrer jeweiligen Basis, Wechselkurse in der angegebenen Notierung. Die folgende Übersicht nennt
die Eingaben für alle veröffentlichten Läufe und für den ursprünglichen, zusätzlich im Code enthaltenen US-Teil.

| Datei | Spalten | Reihe und Zeitraum |
|---|---|---|
| `msci_world_net.csv` | date,close | MSCI World Net Total Return in US-Dollar, 1972-07-31 bis 2026-11-30; Indexdaten von MSCI Inc., Dividenden vor 1999 geschätzt |
| `fed_funds.csv` | date,rate_pct | Federal Reserve H.15, Federal Funds effective, `RIFSPFF_N.D`, 1954-07-01 bis 2026-11-30 (World ab 1972-07-31) |
| `usd_dem_h10.csv` | date,dem_per_usd | Federal Reserve H.10, `dat89_ge`, `dat96_ge`, 1972-07-31 bis 1998-12-31 |
| `usd_dem_frankfurt.csv` | date,dem_per_usd | Bundesbank, `BBEX3.D.USD.DEM.AA.AC.000`, 1972-07-31 bis 1998-12-30, nur fx_frankfurt |
| `eur_usd_ecb.csv` | date,usd_per_eur | EZB-Referenzkurs, `EXR.D.USD.EUR.SP00.A`, 1999-01-04 bis 2026-11-30 |
| `money_frankfurt.csv` | date,rate_pct | Bundesbank, `BBIG1.D.D0.EUR.MMKT.GMFFM.ON.AVE.DA`, 1972-07-31 bis 2012-05-31 |
| `ecb_deposit_rate.csv` | date,rate_pct | EZB Einlagefazilität, `FM.B.U2.EUR.4F.KR.DFR.LEV`, Änderungen 1999-01-01 bis 2016-03-16, gültig bis zur nächsten Änderung, verwendet 2012-06-01 bis 2017-03-14 |
| `ecb_main_refi_rate.csv` | date,rate_pct | EZB Hauptrefinanzierungssatz, `FM.B.U2.EUR.4F.KR.MRR_FR.LEV`, gleicher Zeitraum und Regel, nur cash_mro |
| `pre_estr.csv` | date,rate_pct | EZB, `MMSR.B.U2._X._Z.S12._Z.U.BO.WT.D76.MA._Z._Z.EUR._Z`, 2017-03-15 bis 2019-09-30 |
| `estr.csv` | date,rate_pct | EZB, `EST.B.EU000A2X2A25.WT`, 2019-10-01 bis 2026-11-30 |
| `cpi_west_germany.csv` | month,index | Destatis, Preisindizes für die Lebenshaltung aller privaten Haushalte, früheres Bundesgebiet, lange Reihen von 1948 bis 1999, 1972-07 bis 1991-01 |
| `cpi_germany.csv` | month,index | Destatis, Bundesbank `BBDP1.M.DE.N.VPI.C.A00000.I20.A`, 2020 = 100, 1991-01 bis 2026-11 |
| `cpi_us.csv` | month,index | BLS CPI-U, `CUUR0000SA0`, nicht saisonbereinigt, 1913-01 bis 2026-11, für World nur usd und x_usd_cost_low |
| `corrections.csv` | date,series,action,value,rule,evidence | Korrekturliste gemäß INTERFACE.md; dort steht die World-Korrektur vollständig |
| `world_gross.csv` | date,close | MSCI World Gross Total Return in US-Dollar, Indexdaten von MSCI Inc., 1972-01-03 bis 2026-11-30, für x_gross und x_gross_1998 |
| `sofr.csv` | date,rate_pct | New York Fed, SOFR, 2018-04-02 bis 2026-11-30, für x_sofr |
| `eonia.csv` | date,rate_pct | EZB, `EON.D.EONIA_TO.RATE`, 1999-01-04 bis 2021-12-31, für x_cash_eonia |

Für den Hauptlauf mit `--world-only` werden genau diese Dateien gebraucht: `msci_world_net.csv`,
`fed_funds.csv`, `usd_dem_h10.csv`, `eur_usd_ecb.csv`, `money_frankfurt.csv`,
`ecb_deposit_rate.csv`, `pre_estr.csv`, `estr.csv`, `cpi_west_germany.csv`,
`cpi_germany.csv` und `corrections.csv`.
Die Datumsgrenzen und die Lückenregeln stehen in Plan und Schnittstelle. Für die unabhängige
Teileprobe benötigt man zusätzlich die Kursindizes MSCI USA, MSCI EAFE und S&P 500 in US-Dollar
ab 1972-07-31 bis 2026-11-30. Diese Hilfsreihen werden nicht von run.py gelesen.

Nur für den historischen Rechenmodus mit US-Aktien (ohne den World-Schalter, keine Ergebnisse in diesem Paket):

| Datei | Spalten | Reihe und Zeitraum |
|---|---|---|
| `spx_gross.csv` | date,close | S&P 500 Gross Total Return, 1927-12-30 bis 2026-11-30 |
| `us_equity_1885.csv` | date,total_return | Schwert (1990), US-Aktien, Tagesrenditen als Dezimalzahl, 1885-02-17 bis 1927-12-30, Basistag 1885-02-16 |
| `cpi_us_before_1913.csv` | year,e135,e183 | Historical Statistics, Jahrespreisindizes 1884 bis 1913 |
| `commercial_paper.csv` | month,rate_pct | NBER Macrohistory, Commercial Paper New York, `M13002US35620M156NNBR`, 1885-02 bis 1937-12 |
| `call_money.csv` | month,rate_pct | NBER Macrohistory, Call Money, `M13001USM156NNBR`, 1885-02 bis 1930-12 |
| `tbill_3m_issue.csv` | month,rate_pct | Federal Reserve H.15, `RIFSGFPIM03_N.M`, 1931-01 bis 1933-12 |
| `tbill_3m_secondary.csv` | month,rate_pct | Federal Reserve H.15, `RIFSGFSM03_N.M`, 1934-01 bis 1954-06 |

Für künstliche Testfälle werden die nachstehenden Eingaben durch `comparison/oracle_inputs.py` erzeugt.
Sie sind in `comparison/INTERFACE.md` beschrieben: `case.json`, `equity.csv`, optional
`equity_us.csv`, `rate_usd.csv`, `rate_cash.csv`, `dem_per_usd.csv`, `usd_per_eur.csv`,
`prices.csv` oder `prices_yearly.csv`. Die Testfälle benötigen keine echten Daten.
