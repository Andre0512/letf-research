# Berichte von LETF.io

Hier liegen Berichte zu gehebelten ETFs, jeweils mit Rechenweg, Annahmen und Code.

| Bericht | Frage |
|---|---|
| [`holding-period-2x-msci-world`](holding-period-2x-msci-world/report.md) | Gab es beim MSCI World eine Spardauer, von der an ein Sparplan mit täglichem Hebel 2x bei jedem geprüften Startmonat Einsatz, Inflation, Geldmarkt und den Index ohne Hebel mindestens erreichte? |

## Was in einem Ordner liegt

| Datei | Inhalt |
|---|---|
| `report.md` | der Bericht mit Ergebnis, Grenzen und Quellen |
| `plan.md` | gekürzte und redaktionell angepasste öffentliche Fassung des Plans, der vor der Rechnung feststand |
| `deviations.md` | Abweichungen und Nachträge |
| `comparison-public.md` | Abgleich mit fremden Rechnungen |
| `metrics.toml`, `outcome_matrix.toml`, `outcome.json` | Kennzahlen, mögliche Schlusssätze und der eingetretene Fall |
| `results-public.json`, `posthoc.toml`, `posthoc-public.json` | Ergebnisse der geplanten und der nachträglichen Läufe |
| `freeze.json` | historische Prüfsummen der ursprünglichen Festlegungen vor der Rechnung |
| `analysis/`, `replication/` | getrennt geschriebene Rechner; `gemini` rechnet nur den Hauptlauf |
| `comparison/`, `oracle/` | Vergleich der Rechner und Testfälle mit Sollwerten |
| `SHA256SUMS` | Prüfsummen aller Dateien im Ordner |

Die Rechner wurden von KI-Modellen geschrieben und gegeneinander geprüft. Eine Begutachtung durch unabhängige Fachleute
gab es nicht.

Die Rechenregeln stehen in `plan.md`, die nachträglichen Läufe in `report.md` und die Schnittstelle in
`comparison/INTERFACE.md`. Die ursprünglichen Aufträge und Vergleichskriterien sind in `freeze.json` durch
historische Prüfsummen gekennzeichnet. Die drei ursprünglichen Dateinamen in `inputs_sha256` bezeichnen
den Rechenauftrag (`calc_brief.md`), die Zuordnung der Vergleichsfälle (`comparison_map.md`) und die damals
festgeschriebene Liste fremder Ergebnisse (`known_results.toml`). Es sind historische Bezeichnungen.
Die öffentliche Methodenbeschreibung steht im Plan und der öffentliche Abgleich in `comparison-public.md`.
Die Prüfsumme des Plans gehört zum ursprünglichen Plan. Die Prüfsumme `posthoc_sha256` in `posthoc-public.json` gehört zur ursprünglichen Fassung von `posthoc.toml`. Die öffentliche Kopie enthält redaktionelle Änderungen und hat deshalb eine andere Prüfsumme.
Die Datei `SHA256SUMS` prüft die hier bereitgestellten Dateien.

In den Ergebnisdateien gehören `code_ref`, `data_hash`, die Prüfsummen der Ergebnisse und die Prüfsummen der
Spezifikationen zur ursprünglichen Rechnung. `historical_command` beschreibt deren damaligen Aufruf aus dem
Studienordner, `command` dagegen den hier ausführbaren Aufruf mit eigenen Daten. Die Code-Prüfsummen in den
Ergebnisdateien beziehen sich daher auf den Code vor den nachträglichen Anpassungen der öffentlichen Kopie.

## Nachrechnen

```bash
cd holding-period-2x-msci-world
bash reproduce.sh
```

Das rechnet die Testfälle mit erfundenen Kursen und vergleicht sie mit Sollwerten. Nötig sind Linux, Python 3.12 und
bubblewrap.

Die Kursdaten fehlen aus Rechtsgründen. Wer eigene Daten hat, kann den Hauptlauf aus dem Studienordner ausführen.
Die Dateiformate und alle benötigten Dateien stehen in `comparison/INTERFACE.md` und [`DATA.md`](DATA.md).
`EINGABEORDNER` ist ein eigener Ordner mit den vorbereiteten CSV-Dateien einschließlich der Korrekturliste.

```bash
mkdir -p ausgabe-a ausgabe-b ausgabe-c
python3 -I analysis/run.py --world-only EINGABEORDNER main ausgabe-a
python3 -I replication/codex/run.py --world-only EINGABEORDNER main ausgabe-b
python3 -I replication/gemini/run.py --world-only EINGABEORDNER main ausgabe-c
```

Der Schalter `--world-only` ist eine nachträgliche Ergänzung der öffentlichen Kopie. Er beschränkt die Auswahl der
Rechenzweige auf den MSCI World. Die Rechenformeln und das Standardverhalten ohne Schalter sind gleich geblieben.
Der dritte Rechner deckt nur den Hauptlauf ab. Für geplante Varianten wird `main` durch den Laufnamen ersetzt,
zum Beispiel `cost_low` oder `usd`. Nähere Angaben zu den Varianten stehen in Plan und Schnittstellenbeschreibung.

Die veröffentlichten Zusatzläufe lassen sich mit denselben vorbereiteten Reihen und den Zusatzdateien aus
`DATA.md` ausführen. Die Programme suchen das zugehörige `run.py` in der öffentlichen Kopie im übergeordneten Ordner.
Diese Anpassung erspart das frühere Zusammenkopieren beider Programme. Beispiel:

```bash
mkdir -p zusatz-a zusatz-b
python3 -I analysis/robustness/extra.py EINGABEORDNER x_sofr zusatz-a
python3 -I replication/codex/robustness/extra.py EINGABEORDNER x_sofr zusatz-b
```

Alle Ausgabeordner müssen vor dem Lauf leer sein. Die Skripte schreiben auch interne Detailwerte für die eigenen
Daten aus. Die Ausgaben gehören nicht zum öffentlichen Paket.

## Hinweise

Simulation im Nachhinein, kein gehandeltes Produkt. Frühere Wertentwicklung, auch simulierte, ist kein verlässlicher
Hinweis auf künftige. Keine Anlageempfehlung und keine Steuerberatung.

Der Betreiber von LETF.io hält selbst ETFs mit Hebel, darunter den Amundi 2x MSCI USA (FR0010755611) und den Amundi 2x MSCI
World (FR0014010HV4).

Fehler gefunden? Bitte ein Issue öffnen. Kontakt: Impressum auf [LETF.io](https://letf.io).

## Lizenz

Code (`*.py`, `*.sh`): MIT, siehe [`LICENSE`](LICENSE). Texte, Tabellen und Ergebnisse: CC BY 4.0, siehe
[`LICENSE-TEXT`](LICENSE-TEXT), Namensnennung "LETF.io". Rechte Dritter an Indizes, Daten und Marken sind davon nicht erfasst.
