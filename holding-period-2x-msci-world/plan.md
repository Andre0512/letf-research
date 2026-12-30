# Studienplan

Studie `lev2-holding-period-hurdles`, Art `question`. Stand 2026-12-29.
Gerechnet wird erst, wenn dieser Plan mit Prüfsummen festgeschrieben ist.

**Gekürzte Fassung.** Der Plan enthielt auch einen Härtetest mit US-Aktien. Dieser Teil fehlt hier, ebenso interne
Vermerke zu Nutzungsrechten. Die öffentliche Fassung ist gekürzt und redaktionell angepasst. Die Prüfsumme in
`freeze.json` gehört zur ursprünglichen Fassung.

## 1. Frage

Gab es in historischen Daten eine Spardauer, von der an bis 25 Jahre ein monatlicher Sparplan in ein täglich auf 2x
zurückgesetztes Investment bei jedem geprüften Startmonat vier Hürden mindestens erreichte, und wenn ja, welche?

1. Einsatz: Endwert mindestens so hoch wie die Summe der Raten.
2. Inflation: Endwert mindestens so hoch wie die Summe der Raten, jede auf den Preisstand des Endtags umgerechnet.
3. Geldmarkt: Endwert mindestens so hoch wie derselbe Sparplan zum Geldmarktzins.
4. Index ohne Hebel: Endwert mindestens so hoch wie derselbe Sparplan ohne Hebel (1x) in denselben Index, nach Kosten.

Zum Vergleich werden dieselben vier Hürden für eine Einmalanlage gerechnet.

Geltungsbereich: Modellrechnung mit Dividenden, Finanzierung und laufenden Kosten. Hauptteil ist der MSCI World
ab 1972 in Euro. Geprüft sind nur ganze Jahre. Kein 3x.
Die Studie beschreibt die Vergangenheit; "bei jedem geprüften Startmonat" heißt nie "sicher", und sie
sagt nicht, was jemand tun sollte.

**Anlass** (für die Rechnung ohne Bedeutung): eine verbreitete Faustregel zur Haltedauer eines Welt-ETF ohne Hebel
(etwa https://www.finanztip.de/indexfonds-etf/msci-world) und die Haltedauer von einem Tag in den Unterlagen eines
2x-ETF. Im Basisinformationsblatt des Amundi MSCI USA vom 28.04.2026 steht "Recommended holding period: 1 day."
(https://www.amundietf.de/pdfDocuments/kid-priips/FR0010755611/ENG/DEU). Im Prospekt steht "Die empfohlene Mindestanlagedauer beträgt 1 Tag."
(https://www.amundietf.de/pdfDocuments/prospectus/FR0010755611/DEU/DEU). Produkte dienen hier nur als Beleg für
Kosten und Haltedauer; eine Wertung ist damit nicht verbunden.

## 2. Stand des Wissens

Die Quellen stehen in `report.md`. Was für die Planung zählt:

- Kosten und Finanzierung sind vorab gut bestimmbar, die realisierte Varianz ist der Hauptfaktor (Avellaneda und
  Zhang 2009). Andere Arbeiten halten Volatilität allein für unvollständig und nennen die Autokorrelation der
  Renditen (Hsieh, Chang und Chen 2025). Murray und Sammon (2026) führen den Abzug auf das Aufzinsen zurück,
  nicht auf das tägliche Zurücksetzen selbst.
- Lange Fenster überlappen stark; selbst ein Jahrhundert enthält wenige unabhängige lange Fenster (Anarkulova,
  Cederburg und O'Doherty, Zusammenfassung 2021).
- Die gelesenen Produktunterlagen begründen den einen Tag nicht mit einer Rechnung über längere Haltedauern.

Keine gelesene Quelle prüft für 2x alle vier Hürden nebeneinander. Das macht diese Studie anders. Gesucht wurde zuerst zur Haltedauer und nach dem Umbau auch nach Rechnungen zu
Sparplänen, mit und ohne Hebel. Zu einzelnen Hürden gibt es solche Rechnungen; der öffentliche Abgleich steht in `comparison-public.md`. Dass
es keine gleiche Rechnung gibt, behauptet die Studie nicht. Die Rechnungen zu Sparplänen wurden erst nach der
Entscheidung für den Sparplan gesammelt; ihre Ergebnisse lagen der Planung nicht vor.

Gesucht wurde in beide Richtungen, auch nach Arbeiten, die den Hypothesen widersprechen. Suchorte: Websuche,
arXiv, MDPI, IDEAS, Hochschulseiten, FINRA, Anbieterseiten, deutsche Ratgeberseiten, Finanzblogs; SSRN, SEC und
EUR-Lex waren gesperrt oder leer. Fremde Ergebnisse zu den Hürden wurden, unabhängig von ihrer Richtung, in einer
Liste erfasst, die mit diesem Plan eingefroren wird. Der öffentliche Ausschnitt steht in `comparison-public.md`.

**Offenlegung:** Frage und Hürden wurden gewählt, als eigene Ergebnisse zum S&P 500 mit 2x schon bekannt waren.
Zu den Hürden 1 und 4 ist die Studie darum nicht unvoreingenommen. Methode, Kosten, Grenzen und Matrix stammen aus
einer getrennten Planung, der diese Ergebnisse nicht vorlagen. Der Sparplan wurde vor dem Einfrieren und vor jeder
Rechnung zum Hauptteil gewählt, weil er näher an den Zuschauern ist als die Einmalanlage.

## 3. Hypothesen

Die Kennzahlen sind in Abschnitt 6 definiert. Der Wert 26 ist keine Dauer, sondern heißt: bis 25 Jahre keine
gefunden. Alle Hypothesen gelten dem Sparplan. Zum Vergleich mit der Einmalanlage gibt es keine Hypothese.

- **H1 bis H4**, je Hürde im Hauptteil (Einsatz, Inflation, Geldmarkt, Index ohne Hebel).
  H0: `savings_years_<h>_2x` ist 26. H1: `savings_years_<h>_2x` ist höchstens 25.
- **H5** betrifft nur den Teil zu US-Aktien.

Es gibt keinen Signifikanztest: Die Fenster überlappen stark, und "kein Startmonat" ist eine Aussage über genau
diese Daten.

## 4. Daten

Hier stehen keine Werte. Jede Reihe friert der Snapshot mit Kennung, Abrufdatum und Hash ein. Datenende ist für alle Teile der 2026-11-30; spätere Werte werden nicht benutzt.

### Hauptteil: MSCI World

| Zweck | Reihe | Zeitraum |
|---|---|---|
| Aktien | MSCI World Net Total Return in US-Dollar, täglich | 1972-07-31 bis 2026-11-30 |
| Finanzierung von 2x | Federal Reserve H.15, Federal Funds effective, `RIFSPFF_N.D` | 1972-07-31 bis 2026-11-30 |
| Wechselkurs bis 1998 | Federal Reserve H.10, D-Mark je US-Dollar, täglich | 1972-07-31 bis 1998-12-31 |
| Wechselkurs ab 1999 | EZB-Referenzkurs, US-Dollar je Euro, täglich | 1999-01-04 bis 2026-11-30 |
| Geldmarkt 1 | Bundesbank, Tagesgeld Frankfurt, Tagesdurchschnitt | 1972-07-31 bis 2012-05-31 |
| Geldmarkt 2 | EZB, Zinssatz der Einlagefazilität | 2012-06-01 bis 2017-03-14 |
| Geldmarkt 3 | EZB, pre-€STR, täglich | 2017-03-15 bis 2019-09-30 |
| Geldmarkt 4 | EZB, €STR, täglich | 2019-10-01 bis 2026-11-30 |
| Preise bis 1990 | Destatis, früheres Bundesgebiet, siehe unten | 1972-07 bis 1991-01 |
| Preise ab 1991 | Destatis, Verbraucherpreisindex Deutschland, Gesamtindex | 1991-01 bis 2026-11 |

- Kennungen im Geldmarkt: 1 `BBIG1.D.D0.EUR.MMKT.GMFFM.ON.AVE.DA`, 3
  `MMSR.B.U2._X._Z.S12._Z.U.BO.WT.D76.MA._Z._Z.EUR._Z`, 4 `EST.B.EU000A2X2A25.WT`. Die Einlagefazilität gilt ab dem Tag,
  an dem ein Satz in Kraft tritt, bis zur nächsten Änderung.
- H.10: Tabellen `dat89_ge` und `dat96_ge`; Tage mit "ND" haben keinen Wert.
- Preise bis 1990: Preisindex für die Lebenshaltung aller privaten Haushalte, früheres Bundesgebiet, aus
  "Preisindizes für die Lebenshaltung, Lange Reihen von 1948 bis 1999". Ab 1991: Verbraucherpreisindex von Destatis,
  bezogen wie unten genannt. Beide sind Monatswerte und nicht saisonbereinigt.
- H.15 und H.10 kommen direkt vom Board of Governors.
- Der VPI ab 1991 wird über die Bundesbank bezogen (`BBDP1.M.DE.N.VPI.C.A00000.I20.A`, 2020 = 100, Quelle:
  Statistisches Bundesamt) und gegen Veröffentlichungen von Destatis geprüft.

Nur für Läufe in Abschnitt 7: EZB, Hauptrefinanzierungssatz (2012-06-01 bis 2017-03-14); Bundesbank, Frankfurter
Fixing, D-Mark je US-Dollar, täglich, `BBEX3.D.USD.DEM.AA.AC.000` (1972-07-31 bis 1998-12-30, letzter Wert der
Reihe); BLS, CPI-U, `CUUR0000SA0`, Monatswerte, alle Güter im US-Städtedurchschnitt, nicht saisonbereinigt.

Nur für die Teileprobe unten, nicht für die Rechnung, täglich von 1972-07-31 bis 2026-11-30: Kursindex des S&P 500,
MSCI USA als Kursindex und MSCI EAFE als Kursindex in US-Dollar.

### Kennzeichnung und Ausschlüsse

- Geschätzte Dividenden: MSCI World vor 1999. Das wird bei jedem Ergebnis
  des Teils genannt.
- Der Geldmarkt in Euro ist ein Zins für Banken, kein Tagesgeldkonto für Privatkunden. An jeder Naht wechselt die Art
  des Satzes; die Einlagefazilität ist ein Leitzins, kein Marktzins.
- MSCI World: Die Reihe beginnt mit dem Schluss vom 1972-07-31, weil Tageswerte bis 1972-06-30 auffällig sind.
- Nach der Plausibilitätsregel fehlerverdächtige Tagesstände: Vor dem Einfrieren entsteht im Manifest eine feste Korrekturliste, je Eintrag mit
  Datum, Eingriff, Quelle und Nachweis. Eingriffe gibt es nur nach der Teileprobe. Verglichen werden immer ungerundete Tagesrenditen; Grenzen sind eingeschlossen.

**Teileprobe.** Sie gilt für alle Handelstage vom 1972-07-31 bis zum Datenende und prüft die benutzte
Reihe, also den Nettoindex. Die Teile sind die Kursindizes MSCI USA und MSCI EAFE. `a(t)` ist der Abstand der
World-Rendite zur Spanne zwischen beiden Teilrenditen, in Basispunkten. 100 Basispunkte sind ein Prozentpunkt. Der Abstand ist positiv darüber, negativ darunter und sonst null.

1. Ein Paar sind zwei aufeinanderfolgende Handelstage `t` und `t+1`, an denen `a(t)` und `a(t+1)` entgegengesetzte
   Vorzeichen haben und beide dem Betrag nach mindestens 50 sind.
2. Die Rendite von `t-1` bis `t+1` liegt höchstens 50 Basispunkte außerhalb der Spanne der beiden Teile über dieselbe
   Zeit. Sonst wäre auch der Stand an `t+1` nicht gesichert.
3. Der Teil USA muss bestätigt sein: An `t` und an `t+1` weicht die Rendite des MSCI USA höchstens 50 Basispunkte von
   der des S&P 500 ab, beide als Kursindex. Sonst könnte ein falscher Teil den Abstand erzeugen.
4. Sind 1 bis 3 erfüllt, wird der Wert an `t` gestrichen. Der Tag ist dann kein Handelstag; die nächste Rendite läuft
   von `t-1` bis `t+1`.
5. Ist 2 oder 3 nicht erfüllt, fehlt ein nötiger Wert oder teilen sich zwei Paare einen Tag, bleiben die Werte stehen,
   und die Liste nennt sie als ungeklärt. Ein einzelner auffälliger Tag ohne Gegenbewegung löst keinen Eingriff aus; er
   kann von versetzten Feiertagen kommen.

Was die Teileprobe nicht prüfen kann:

- Weicht die Rendite des MSCI USA an einem Tag mehr als 50 Basispunkte von der des S&P 500 ab (beide Kursindex), ist der
  Tag nicht prüfbar, auch wenn der World zwischen seinen Teilen liegt: Er kann dort denselben Fehler tragen. Die Liste
  nennt alle diese Tage als nicht prüfbar, die Werte bleiben unverändert. Bekannte Beispiele: 1974-10-07 (falsch ist
  der MSCI USA, nicht der World), 1975-03-05, 1978-12-26, 1980-07-25 und 2000-01-06.
- Die Probe läuft auf allen Tagen der MSCI-Reihe, auch an US-Feiertagen. An Tagen ohne Stand des S&P 500 entfällt nur
  der Abgleich mit ihm; sie gelten nicht als Abweichung und kommen nicht auf die Liste. Am nächsten Tag mit Stand
  laufen beide Renditen des Abgleichs ab dem letzten gemeinsamen Tag. Trifft ein Paar auf einen Tag ohne Stand, gilt
  Punkt 5: Ein nötiger Wert fehlt, der Stand bleibt stehen und ist ungeklärt.

Begründung: Ein Index aus Teilen kann nicht stärker steigen oder fallen als alle seine Teile. 50 Basispunkte lassen
Platz für Kanada, das im World steckt, aber nicht im EAFE, und für Dividenden. Gestrichen statt ersetzt wird, weil es
für den Tag keinen gesicherten Stand gibt. Der EAFE wird nicht gegen eine zweite Reihe geprüft; ein Fehler dort bliebe
unerkannt.

**Offenlegung zur Regel:** Alle Grenzen sind Setzungen. Sie wurden nach Ansicht der auffälligen Tage in den
Datenreihen gewählt, aber vor jeder Rechnung mit Hebel. Der Lauf `raw_values` zeigt, was die Eingriffe ändern.

### Nutzungsbedingungen

- Gemeinfrei oder frei mit Quellenangabe, im Manifest je Reihe zu bestätigen: Federal Reserve, BLS, Destatis, Bundesbank, EZB.
- Indexstände sind geschützte Daten; eine Lizenz zur Weitergabe besteht nicht. Was davon nach außen
  geht, regelt Abschnitt 10.
- Bundesbank: Weitergabe und Vervielfältigung sind mit der Angabe "Quelle: Deutsche Bundesbank" erlaubt, die Daten
  dürfen nicht verfälscht werden (Nutzungsbedingungen, Abschnitt 4.1, gelesen am 2026-12-29).
- Es werden keine Zinswerte gezeigt.

## 5. Methode

### Bezeichnungen

Handelstag ist jeder Tag, für den die Aktienreihe des Teils einen Wert hat, auch ein Samstag. `t-1` ist der
vorige Handelstag, `d` die Zahl der Kalendertage von `t-1` bis `t`. Zinsen und Kosten sind Dezimalzahlen je Jahr
(1 % ist 0,01).

### Tägliche Rechnung

1. Aktienrendite `r(t)`: Wert an `t` geteilt durch Wert an `t-1`, minus 1.
2. Zins `i(t-1)`: Wert der Zinsreihe für den Tag `t-1`. Fehlt er, gilt der letzte frühere Wert derselben Reihe. Ist
   dieser bei einer täglichen Marktreihe mehr als sechs Kalendertage älter als `t-1`, bricht der Lauf ab. Bei
   Monatsreihen gilt der Wert des Monats, in dem `t-1` liegt. Der Zins von `t-1` gilt für die ganze Zeit bis `t`.
   Negative Zinsen bleiben negativ.
3. 2x: `L(t) = L(t-1) * (1 + 2*r(t) - (i_usd(t-1) + s)*d/360 - c2*d/365)`.
4. 1x: `U(t) = U(t-1) * (1 + r(t) - c1*d/365)`.
5. Geldmarkt: `M(t) = M(t-1) * (1 + i_cash(t-1)*z/360)`, ohne Kosten. `z` sind die Zinstage von `t-1` bis `t`.

**Zinstage `z`:** Im Hauptteil gilt bis einschließlich `t-1` = 1990-06-30 die deutsche Methode 30/360, wie die
Bundesbank-Reihe definiert ist, danach `z = d`. Für 30/360 ist `z = pos(t) - pos(t-1)` mit
`pos = 360*Jahr + 30*Monat + Tag`; der 31. eines Monats zählt als Tag 30, im Februar gilt der tatsächliche Tag. Ein
Schritt vom 30. zum 31. hat also null Zinstage, einer vom 28. Februar zum 1. März drei (im Schaltjahr vom 29. zwei).
Diese Regel für den 31. und den Februar ist eine Festlegung dieser Studie. Maßgeblich ist allein `t-1`; ein Schritt
über den Wechsel wird nicht geteilt. Im Lauf `usd` ist immer `z = d`.

**Jeder Kauf ist eine eigene Anlage:** `L`, `U` und `M` starten zum Schluss jedes Kauftags mit dem Wert 1. Das gilt für
die Einmalanlage und für jede einzelne Rate des Sparplans. Die Rendite des Kauftags selbst zählt nicht mehr. Ist die
Klammer von 2x oder 1x an einem späteren Tag nicht größer als null, ist dieser Kauf ab diesem Tag bis zum Endtag null.
Käufe zum Schluss dieses Tages oder danach sind davon nicht betroffen.

Nach einem Totalverlust mitten im Sparplan sind also alle früheren Raten verloren, und spätere Raten kaufen neu. Das
ist eine Annahme: Ein echter Fonds würde vermutlich geschlossen, und der Sparer müsste einen neuen finden.

Der Hebel wird in US-Dollar gerechnet und in US-Dollar finanziert. `i_usd` ist Federal Funds
effective, `i_cash` die Kette Geldmarkt 1 bis 4. Maßgeblich für den Wechsel einer Zinsreihe ist das Datum von `t-1`.

### Kosten

| Größe | Wert | Herkunft |
|---|---|---|
| Laufende Kosten 2x, `c2` | 0,60 % je Jahr | Amundi MSCI World (2x) Leveraged, FR0014010HV4, siehe unten |
| Laufende Kosten 1x, `c1` | 0,20 % je Jahr | Kostenansatz von Finanztip in der Rechnung zum MSCI World |
| Aufschlag auf den Zins, `s` | 0,50 % je Jahr | **Annahme** nach Murray und Sammon (2026), siehe unten |

- `c2`: Basisinformationsblatt vom 28.04.2026. Der Fonds finanziert auf SOFR-Basis (Prospekt vom 20.08.2026,
  Teilfonds Nr. 38). Zweite Angabe mit demselben Wert: Xtrackers 2x S&P 500, LU0411078552, Stand 01.12.2026.
- `s`: Murray und Sammon (https://arxiv.org/abs/2611.01392, Tabelle 2, Panel B) schätzen für 2x-ETFs auf
  US-Aktienindizes 0,5 % je Jahr nach Marktwert gewichtet und 0,4 % gleich gewichtet, bezogen auf den geliehenen
  Teil, also einmal das Vermögen bei 2x. So geht `s` auch in die Formel ein.
- Ein europäischer Fonds liegt darunter: Amundi 2x MSCI USA (FR0010755611) verlor in fünf Jahren bis November 2026
  gegenüber seinem auf Eonia-Basis finanzierten Index rund 0,6 % je Jahr, nach laufenden Kosten von 0,50 % also rund
  0,1 % (Factsheet vom 30.11.2026, eigene Umrechnung als Verhältnis von Fonds zu Index).

Annahmen sind: Der Aufschlag gilt auch für den MSCI World, heutige Kosten und Aufschläge gelten für alle Jahre, und
der Hebel wird immer in US-Dollar finanziert. Kaufkosten, Handelsspannen und Steuern sind im Hauptlauf null.

Für Kaufkosten je Rate gibt es keinen eigenen Lauf, weil ihre Wirkung auf `q` ohne Rechnung feststeht: Ein fester
Anteil `p` jeder Rate multipliziert `q` bei Einsatz, Inflation und Geldmarkt mit `1 - p`, wenn nur der Fonds ihn zahlt
und der Geldmarkt nichts kostet. Bei Hürde 4 kürzt er sich, wenn 2x und 1x gleich viel kosten. Ob sich dadurch eine
Spardauer verschiebt, prüft die Studie nicht.

### Währung und Preise

- Hauptteil: `X_EUR(t) = X(t) * fx(t)` für `X` gleich `L` oder `U`, nur an Kauf- und Endtagen. `fx` ist Euro je
  US-Dollar: bis 1998-12-31 D-Mark je US-Dollar geteilt durch 1,95583, ab 1999-01-04 der Kehrwert von US-Dollar je
  Euro. Vom 1999-01-01 bis 1999-01-03 gilt der letzte D-Mark-Kurs.
- Fehlt der Kurs an einem Tag `t`, gilt der letzte frühere vom Tag `t_fx`. Ist `t - t_fx` größer als fünf
  Kalendertage, bricht der Lauf ab.
- Preisstand `P` eines Kauf- oder Endtags ist der Indexwert des Kalendermonats, in dem dieser Tag liegt.
- Deutschland: bis Dezember 1990 die Reihe für das frühere Bundesgebiet. Ab Januar 1991 die Reihe für Deutschland,
  multipliziert mit dem Verhältnis beider Reihen im Januar 1991 (früheres Bundesgebiet durch Deutschland).
- USA, nur im Lauf `usd`: BLS-Monatswerte. Der fehlende Oktober 2025 ist die Wurzel aus September mal November 2025.

### Fenster

Sparplan und Einmalanlage benutzen dieselben Fenster.

- Startmonat ist jeder Kalendermonat mit mindestens einem Handelstag. Starttag ist sein letzter Handelstag,
  gekauft wird zum Schluss dieses Tages. Erster Startmonat: Juli 1972.
- Dauer `N`: jede ganze Zahl von 1 bis 25 Jahren, beim Sparplan Spardauer, bei der Einmalanlage Haltedauer. Endtag ist
  der letzte Handelstag im Kalendermonat, der `12*N` Monate nach dem Startmonat liegt; verkauft wird alles zu seinem
  Schluss. Letzter Endmonat ist November 2026.
- Hat der Start- oder der Endmonat keinen Handelstag, gibt es dieses Fenster nicht, auch nicht für den Sparplan.
- **Obergrenze 25 Jahre**, eine Setzung: Im Hauptteil passen zu jeder Dauer noch mindestens zwei nicht
  überlappende Fenster. Bei 30 Jahren wäre es nur eines.
- **Mindestzahl 300 Startmonate je Dauer**, eine zweite, eigene Setzung: Die Einstiege streuen damit über rund
  25 Jahre. Die Mindestzahl allein ließe im Hauptteil auch 29 Jahre zu. Sie gibt keine statistische Sicherheit, weil
  sich die Fenster benachbarter Startmonate fast ganz überlappen.
- Beide Setzungen gelten für Sparplan und Einmalanlage gleich, weil die Fenster dieselben sind. Benachbarte Sparpläne
  teilen sich zudem fast alle Raten.
- Unterschreitet eine Dauer die Mindestzahl, werden die Kennzahlen trotzdem nach Vorschrift berechnet, und die
  Dauer trägt überall den Zusatz "zu wenige Startmonate". Eine Dauer ganz ohne Fenster gilt als verfehlt.

### Raten des Sparplans

- Zu `N` Jahren gehören `n = 12*N` Raten: eine für den Startmonat und je eine für die folgenden `12*N - 1`
  Kalendermonate. Im Endmonat wird keine Rate gezahlt, nur bewertet. Die letzte Rate ist also rund einen Monat
  angelegt, die erste `N` Jahre. So haben Sparplan und Einmalanlage denselben Start- und Endtag.
- Kauftag `k_j` der Rate `j` ist der letzte Handelstag ihres Kalendermonats, gekauft wird zu seinem Schluss. Der
  Monatsletzte ist eine Setzung; er passt zu Start- und Endtag der Fenster.
- Hat ein Monat keinen Handelstag, wird seine Rate am ersten Handelstag danach zu dessen Schluss gekauft, neben den
  Raten, die dort ohnehin fällig sind. So bleibt die Zahl der Raten `n`. Bis dahin liegt das Geld ohne Zins, auch beim
  Sparplan im Geldmarkt; Preisstand und Wechselkurs sind die des Kauftags. Ausnahme zum Endmonat: Eine aus einem Monat
  ohne Handelstag verschobene Rate kann noch im Endmonat gekauft werden, nie nach dem Endtag.
- Jede Rate ist 1 Euro. Sie steigt nicht mit den Preisen; das prüft der Lauf
  `rate_indexed`.

### Hürden

`G_X(k)` ist das Wachstum eines Kaufs vom Kauftag `k` bis zum Endtag `b`, also `X(b)/X(k)` mit `X` gleich 1 am Tag `k`
vor der Umrechnung in Euro; im Hauptteil sind Zähler und Nenner je mit `fx` ihres Tages umgerechnet. `X` ist 2x (`L`)
oder 1x (`U`), `M` der Geldmarkt ohne Umrechnung. Summen laufen über `j` von 1 bis `n`, `a` ist der Starttag.

| Hürde | Schlüsselteil | `q` beim Sparplan | `q` bei der Einmalanlage |
|---|---|---|---|
| Einsatz | `deposit` | `Summe G_X(k_j) / n` | `G_X(a)` |
| Inflation | `inflation` | `Summe G_X(k_j) / Summe (P(b)/P(k_j))` | `G_X(a) / (P(b)/P(a))` |
| Geldmarkt | `cash` | `Summe G_X(k_j) / Summe G_M(k_j)` | `G_X(a) / G_M(a)` |
| Index ohne Hebel, nach Kosten | `unlevered` | `Summe G_L(k_j) / Summe G_U(k_j)` | `G_L(a) / G_U(a)` |

`unlevered` gibt es nur für 2x. Bei der Einmalanlage kürzt sich dort der Wechselkurs. Beim Sparplan kürzt sich nur der
Kurs des Endtags; die Kurse der Kauftage bleiben als Gewichte der Raten stehen, weil eine feste Rate in Euro je nach
Kurs verschieden viele US-Dollar kauft.

Ist der Zähler null, ist `q` für alle Hürden null, auch wenn der Nenner ebenfalls null ist. Verfehlt ist eine Hürde,
wenn `q` kleiner ist als `1 - 0.000000001`. Ob verfehlt, entscheidet der ungerundete Wert.

**Gereicht ab N Jahren:** das kleinste `N` von 1 bis 25, sodass bei `N` und bei jeder längeren Dauer bis 25
kein Startmonat die Hürde verfehlt. Gibt es kein solches `N`, verfehlt also bei 25 Jahren noch ein Startmonat die
Hürde, ist der Wert 26. Gleichwertig: längste Dauer mit mindestens einem Fehlschlag plus 1, ohne Fehlschlag 1.

### Konventionen

- Handelstage je Jahr: keine feste Zahl. Zinsen und Kosten laufen über Kalendertage, zurückgesetzt wird an jedem
  Handelstag der Reihe.
- Tageszählung der Zinsen: tatsächliche Kalendertage durch 360, auch für den Aufschlag. Einzige Ausnahme ist `i_cash` im Hauptteil bis 1990-06-30 mit 30/360. Laufende Kosten:
  tatsächliche Kalendertage durch 365.
- Signalzeitpunkt und Ausführungszeitpunkt: kein Signal. Kauf, Verkauf und Zurücksetzen zum Tagesschluss.
- Umgang mit Feiertagen und fehlenden Werten: Aktienreihen werden nie aufgefüllt. Die nächste Rendite läuft über
  die Lücke, mit einem einzigen Zurücksetzen und mit Zins und Kosten für alle Kalendertage.
- Kurs- oder Total-Return-Reihe: Total Return, netto. 1x und 2x nutzen
  dieselbe Reihe.
- Rundung der Zwischengrößen: keine, Gleitkommazahlen mit doppelter Genauigkeit. Gerundet wird bei der Ausgabe.
- Reihenfolge von Kosten, Steuern und Wiederanlage: Dividenden stecken in der Rendite; Zins, Aufschlag und Kosten
  gehen am selben Tag additiv ab; dann Umrechnung in Euro; Steuern nur im Lauf `tax`.

## 6. Kennzahlen

Schlüssel, Einheit und Rundung stehen in `metrics.toml`. `<h>` ist `deposit`, `inflation`, `cash` oder
`unlevered`. Jahre und Anzahlen haben keine Nachkommastelle, Faktoren drei.

| Schlüssel | Einheit | Bedeutung | Wofür |
|---|---|---|---|
| `savings_years_<h>_2x` | Jahre | Sparplan: gereicht ab N Jahren, 2x, Hauptteil | Antwort je Hürde |
| `savings_years_all_2x` | Jahre | größter der vier Werte `savings_years_<h>_2x` | Antwort für alle vier zusammen |
| `savings_years_<h>_1x` | Jahre | dasselbe für 1x, ohne `unlevered` | zeigt denselben Sparplan ohne Hebel |
| `savings_starts_<h>_2x` | Anzahl | Startmonate bei `savings_years_<h>_2x` | zeigt, worauf der Wert beruht |
| `savings_windows_<h>_2x` | Anzahl | nicht überlappende Fenster dabei | zeigt, wie wenig davon unabhängig ist |
| `savings_worst_<h>_5y`, `_15y`, `_25y` | Faktor | kleinstes `q` von 2x im Hauptteil | zeigt den Abstand zur Hürde |
| `lump_years_<h>_2x` | Jahre | Einmalanlage: gereicht ab N Jahren, 2x | Vergleich, Prüfung fremder Rechnungen |
| `lump_years_<h>_1x` | Jahre | dasselbe für 1x, ohne `unlevered` | prüft fremde Rechnungen ohne Hebel |
| `hurdles_savings_later` | Anzahl | siehe unten | wählt den Satz zur Einmalanlage |
| `hurdles_savings_earlier` | Anzahl | siehe unten | wählt den Satz zur Einmalanlage |
| `min_starts_main` | Anzahl | kleinste Zahl der Startmonate über alle `N` | prüft die Mindestzahl |

- `savings_` ist immer der Sparplan, `lump_` immer die Einmalanlage.
- `hurdles_savings_later` zählt die Hürden, bei denen `savings_years_<h>_2x` größer ist als `lump_years_<h>_2x`,
  `hurdles_savings_earlier` die, bei denen er kleiner ist. Der Wert 26 zählt dabei als größer als jede gefundene Dauer.
- `savings_starts_<h>_2x` und `savings_windows_<h>_2x` gelten bei der Dauer `savings_years_<h>_2x`, beim Wert 26 bei
  25 Jahren.
- Für die Einmalanlage gibt es keine eigenen Startzahlen, weil sie aus der Dauer folgen, und keine kleinsten Faktoren;
  beides steht für jede Dauer in `detail.csv`.
- `savings_windows_<h>_2x` ist der ganzzahlige Teil von `T/(12*N)`. `T` ist die Zahl der Monatsschritte vom ersten
  Startmonat bis zum letzten Endmonat, im Hauptteil 652.
- Der letzte mögliche Startmonat bei `N` Jahren ist November 2026 minus `N` Jahre und braucht keinen Schlüssel.
- 5, 15 und 25 Jahre sind ein gleichmäßiges Raster, keine Auswahl nach Ergebnis.

Dazu eine private Tabelle `detail.csv` für den Hauptlauf, damit jede einzelne Dauer verglichen werden kann:

- Format: UTF-8, Komma als Trenner, Dezimalpunkt, eine Kopfzeile.
- Spalten `label`, `starts`, `misses`, `worst_ratio`, `worst_start`; Zeilen alphabetisch nach `label`.
- `label` ist `<teil>_<form>_<anlage>_<h>_<NN>` mit Teil `main`, Form `savings` oder `lump`,
  Anlage `2x` oder `1x` und zweistelligem `N`. `1x` gibt es nur ohne `unlevered`.
- `misses` ist die Zahl der Startmonate, die die Hürde verfehlen. `worst_ratio` ist das kleinste `q`, ungerundet,
  `worst_start` sein Startmonat als JJJJMM. Ohne Startmonat sind `starts` und `misses` 0 und die beiden letzten
  Felder leer.
- Für die Wahl von `worst_start` gelten alle Verhältnisse mit höchstens `10^(-12)` relativem Abstand zum Minimum als
  gleich, also jedes `q` bis `worst_ratio * (1 + 10^(-12))`. Gewählt wird der früheste dieser Startmonate.
  `worst_ratio` bleibt das berechnete Minimum.

Jeder Lauf aus Abschnitt 7 liefert privat dieselbe Tabelle als `detail_<lauf>.csv`, mit den Zeilen für 2x zu den
Formen, Hürden und Teilen, für die er laut Abschnitt 7 eine Kennzahl liefert, je eine Zeile für jede Dauer von 1 bis
25.

Die Zahl der Fehlschläge je Dauer wird nicht veröffentlicht, weil sie als Trefferquote gelesen würde.

## 7. Robustheit

Jeder Lauf ändert nur das Genannte. Der Ausgang des Hauptlaufs bleibt. Ändert ein Lauf im Hauptteil, ob eine Hürde
erreicht ist, oder die Dauer, steht das unmittelbar neben dem Schlusssatz. Abweichungen der Einmalanlage stehen in deren Vergleichstabelle.

Alle Läufe gelten dem Sparplan. Die Einmalanlage läuft nur in `index_no_fee` und `usd` mit, weil fremde Rechnungen oft
in US-Dollar und gegen den Index ohne Kosten stehen. "Spar" steht in der Tabelle für `savings_years`.

| Lauf | Änderung | Kennzahlen | Wofür |
|---|---|---|---|
| `cost_low` | `c2` 0,50 %, `s` 0,02963 % | Spar`_<h>_2x` | günstiges Kostenszenario |
| `cost_high` | `s` 1,50 % | wie `cost_low` | ungünstiges Kostenszenario |
| `index_no_fee` | `c1` 0 % | Spar`_unlevered_2x`, `lump_years_unlevered_2x` | Vergleich mit dem Index selbst |
| `fixed_starts` | feste Startmonate | Spar`_<h>_2x` | Einfluss der jüngeren Einstiege auf die Lage |
| `raw_values` | Tageswerte ohne Eingriff | wie `cost_low` | Einfluss der Korrekturliste |
| `rate_indexed` | Rate steigt mit den Preisen | Spar`_<h>_2x` | Einfluss der festen Rate |
| `usd` | Hauptteil in US-Dollar | Spar`_<h>_2x`, `lump_years_<h>_2x` ohne `unlevered` | Einfluss von Währung und Land |
| `fx_frankfurt` | Wechselkurs bis 1998 vom Frankfurter Fixing | Spar`_<h>_2x` | Einfluss der Kursquelle vor 1999 |
| `cash_mro` | Geldmarkt 2 mit Hauptrefinanzierungssatz | Spar`_cash_2x` | Einfluss des Leitzinses |
| `tax` | deutsche Steuer | Spar`_inflation_2x`, Spar`_cash_2x` | kurze Gegenprobe zur Steuer |

- `cost_low`: 0,50 % sind die laufenden Kosten des Amundi 2x MSCI USA (FR0010755611), 0,02963 % der feste Aufschlag
  im Index des Xtrackers 2x S&P 500. `c1` bleibt in beiden Kostenläufen 0,20 %.
- `cost_high`: `c2` bleibt 0,60 %. Laut Produktseite blieb der Amundi MSCI World (2x) Leveraged vom 2025-12-23 bis
  2026-12-23 um 1,99 Prozentpunkte hinter seinem Index, nach laufenden Kosten also um rund 1,4. Das ist
  keine Bewertung des Fonds. Es ist ein einziges Jahr ohne belegte Ursache. Der Jahresabstand dient nur zur
  Motivation eines frei gesetzten Stressszenarios. Aus ihm wird kein Finanzierungsaufschlag geschätzt.
- `fixed_starts`: Nur die 353 Startmonate Juli 1972 bis November 2001. Für sie
  liegen alle Spardauern bis 25 Jahre vor; jede Spardauer prüft also dieselben Einstiege.
  - Der Lauf mit festen Einstiegen prüft nur die Lage einer gefundenen Spardauer. Ob es eine gibt, hängt allein von
    den Fenstern bei 25 Jahren ab und wird hier nicht unabhängig geprüft. Der Lauf kann bauartbedingt nur denselben
    oder einen kleineren Wert ergeben. Ein kleinerer Wert ist keine Bestätigung.
  - Ein kleinerer Wert wird so beschrieben: "Die letzten Fehlschläge stammen von Einstiegen ab Dezember 2001; für diese
    Einstiege sind längere Spardauern nicht vollständig geprüft."
- `raw_values`: Alle Eingriffe der Korrekturliste aus Abschnitt 4 (Teileprobe) werden zusammen
  zurückgenommen; die Reihen gelten dort, wie die Quelle sie liefert. Weicht der Lauf vom
  Hauptlauf ab, werden die Eingriffe einzeln nachgerechnet und als nachträglich gekennzeichnet.
- `rate_indexed`: Rate `j` ist `R_j = P(k_j)/P(k_1)` statt 1, im Kauf von 2x, 1x und Geldmarkt gleich. Jede Summe in
  Abschnitt 5 wird mit `R_j` gewichtet, und beim Einsatz steht `Summe R_j` statt `n`. Der Lauf ist nötig, weil eine
  feste Rate bei steigenden Preisen die frühen Raten stärker gewichtet und viele Sparer ihre Rate anheben.
- `usd`: keine Umrechnung, jede Rate ist 1 US-Dollar; `i_cash` ist gleich `i_usd`, `P` der BLS-Index. Hürde 4 läuft beim
  Sparplan mit, weil ohne Wechselkurs die Raten anders gewichtet sind. Bei der Einmalanlage entfällt sie, weil sich
  der Kurs dort kürzt.
- `fx_frankfurt`: Bis 1998-12-31 kommt nur der Kurs D-Mark je US-Dollar aus dem Frankfurter Fixing der Bundesbank statt
  aus H.10; sein letzter Wert gilt auch vom 1998-12-31 bis 1999-01-03. Umrechnungsfaktor 1,95583, Lückenregel,
  Finanzierung, Preise und Geldmarkt bleiben, ebenso der Kurs ab 1999-01-04. Hürde 4 läuft mit, weil
  der Kurs der Kauftage beim Sparplan auch dort wirkt.
- `cash_mro`: Vom 2012-06-01 bis 2017-03-14 gilt der Hauptrefinanzierungssatz der EZB statt der Einlagefazilität, je
  Satz ab Inkrafttreten.
- `tax`: Sparplan im Privatvermögen, Recht vom Stand 2026 auf alle Jahre angewandt. Keine Steuerberatung.
  - Annahme: Das Investment ist ein Aktienfonds (§ 2 Abs. 6 InvStG); nur dann gilt die Teilfreistellung von 30 %
    (§ 20 InvStG). Der Amundi MSCI World (2x) Leveraged ist laut Produktseite ein solcher. Steuersatz 26,375 %
    (§ 32d EStG mit Solidaritätszuschlag, ohne Kirchensteuer), kein Pauschbetrag, keine Verrechnung mit
    anderen Anlagen.
  - Am Endtag werden alle Anteile zugleich verkauft. Gewinne und Verluste der einzelnen Raten werden dabei miteinander
    verrechnet, weil sie im selben Jahr und beim selben Fonds anfallen. Versteuert wird also der Gewinn des ganzen
    Sparplans: Aus dem Endwert `V = Summe G_L(k_j)` in Euro wird `V - 0.184625*max(0, V - n)`.
  - Beim Geldmarkt wird jeder positive Zins mit `1 - 0.26375` multipliziert, negative bleiben unverändert.
  - Die Vorabpauschale fehlt, weil es für frühere Jahrzehnte keinen Basiszins gibt.
  - Hürde 1 und 4 entfallen auch beim Sparplan. 2x und 1x haben dieselbe Summe der Raten `n` und denselben Steuersatz,
    und die Formel wächst streng mit `V`; bei `V` gleich `n` lässt sie den Wert unverändert. Die Besteuerung des Gewinns
    erhält darum die Rangfolge der Endwerte und die Lage zum Einsatz. Würde jede Rate ohne Verrechnung der Verluste
    einzeln versteuert, gälte das nicht. Für den Vergleich nach Steuer wird die Toleranzentscheidung des Vergleichs
    vor Steuer übernommen.
- `us_closure_split`: teilt lange Intervalle ohne Aktienhandel an Monatsgrenzen. Der Lauf gehört zum Teil mit
  US-Aktien; die Regel steht hier, weil Testfall O13 sie prüft.
  - Geteilt wird jeder Schritt von `t-1` bis `t` mit `d` größer als 7, der mindestens einen Monatsersten nach `t-1` und
    vor `t` enthält. Die Teilpunkte sind genau diese Monatsersten. Alle anderen Schritte bleiben wie im Hauptlauf.
  - Teil `j` läuft vom Tag `u_j` bis zum nächsten Teilpunkt oder bis `t` und hat `d_j` Kalendertage; `u_1` ist `t-1`,
    die Summe der `d_j` ist `d`. Für den ganzen Teil gilt der Zins des Tages `u_j` nach Regel 2 in Abschnitt 5, bei
    Monatsreihen also der Wert des Monats, in dem der Teil liegt.
  - 2x: `L(t) = L(t-1) * (1 + 2*r(t) - Summe über j von (i_usd(u_j) + s)*d_j/360 - c2*d/365)`. Die Finanzierung wird
    also zeitanteilig addiert und der Hebel erst am nächsten Handelstag zurückgesetzt.
  - Geldmarkt: `M(t) = M(t-1) * Produkt über j von (1 + i_cash(u_j)*d_j/360)`. 1x bleibt unverändert.
  - Die Grenze von 7 Tagen ist eine Setzung: Wochenenden und einzelne Feiertage werden nicht geteilt.

## 8. Toleranzen

- Alle Kennzahlen in Jahren und Anzahlen: exakt gleich. `savings_worst_*`: höchstens 0,000001 Abstand vor der Rundung.
- `detail.csv`: `starts`, `misses` und `worst_start` exakt, `worst_ratio` höchstens 0,000001 Abstand.
- Dieselben Regeln gelten für jeden Lauf aus Abschnitt 7. Beide Seiten müssen im Hauptlauf denselben Ausgang der
  Matrix und dieselben Sätze zur Einmalanlage ergeben.
- Der Snapshot ist gesperrt, wenn eine Reihe aus Abschnitt 4 fehlt, nicht bis zum genannten Ende reicht
  oder die Korrekturliste fehlt. Reihen werden nicht still ersetzt.
- Anker: je Reihe mindestens drei Stichtage gegen eine zweite Quelle. Ohne zweite Quelle heißt die Reihe "nicht
  unabhängig geprüft" und steht so im Bericht.

**Orakelfälle.** O10 prüft die Trennung der Startmonate im Teil mit US-Aktien ("Härtetest", zwei "Regime"), der hier
fehlt. Jeder Kalendertag von 2001-01-01 bis 2030-12-31 ist Handelstag, erster Startmonat ist Januar
2001, letzter Endmonat Dezember 2030, also `T = 359`. Ohne andere Angabe sind Renditen, Zinsen, Aufschlag und Kosten
null, Preise und Wechselkurs konstant 1, und es wird nur der Hauptteil gerechnet. Eine Zinsangabe gilt für `i_usd`
und `i_cash`. Die Mindestzahl gilt hier nicht. Die Sollwerte folgen aus geschlossenen Formeln, nicht aus einem
Rechenprogramm; sie stehen in `oracle/<fall>/expected.json`. Toleranz 0,000000001 absolut, Anzahlen und Jahre exakt.
Schlüssel dort sind Kennzahlen aus Abschnitt 6 oder `<label>.<spalte>` aus `detail.csv`; `<label>.q_<JJJJMM>` ist das
`q` des einzelnen Fensters mit diesem Startmonat. `metrics` enthält Zahlen, `formulas` geschlossene Formeln.

O2 bis O9, O12 und O13 prüfen die Tagesrechnung an der Einmalanlage; wo unten nichts anderes steht, meinen ihre Angaben
diese, und "alle `years_*`" heißt dort alle `lump_years_*`. Der Sparplan setzt sich aus denselben Käufen zusammen. Seine
Summen, Kauftage und Nenner prüfen O11 und O14 bis O18, die Zählung im Härtetest prüft O10. O19 und O20 rechnen statt
des Hauptlaufs die Läufe `rate_indexed` und `tax`; ihre Schlüssel meinen die Werte dieser Läufe.

| Fall | Eingabe | Erkennt |
|---|---|---|
| O1 | alles null | falschen Umgang mit Gleichstand |
| O2 | Rendite am 1. des Monats +10 %, am 2. -10 % | falsches Zurücksetzen |
| O3 | Zins 3,6 %, `s` 0,5 %, `c2` 0,6 %, `c1` 0,2 % | falsche Tageszählung oder Kosten |
| O4 | Rendite am 1. +0,5 %, am 2010-06-15 `(1.01^(-90)-1)/2` | falsche Suche nach `N` |
| O5 | wie O3, ohne Handelstage von 2010-08 bis 2010-11 | aufgefüllte Lücken |
| O6 | Wechselkurs und Preise springen im Januar 2010 | verkehrte Umrechnung |
| O7 | am 1. +0,5 %, dazu am 15. Juni abwechselnd Einbruch und Anstieg | Suche nach der ersten statt dauerhaften `N` |
| O8 | Zins bis einschließlich 2010-06-30 null, danach 3,6 % | Zins vom falschen Tag |
| O9 | Jahrespreise verdoppeln sich von 2009 auf 2010 | falsche Verteilung auf Monate |
| O10 | Hauptteil null, Härtetest mit Einbruch am 2004-06-15 | vertauschte Regime |
| O11 | Rendite am 2010-06-15 -60 % | Totalverlust, der spätere Käufe oder Fenster mitnimmt |
| O12 | nur `i_cash` 3,6 %, Wechsel der Zinstage nach 2010-06-30 | falsche Zinstage |
| O13 | Monatszinsen, ohne Handelstage von 2010-08-16 bis 2010-11-14 | falsche Teilung in `us_closure_split` |
| O14 | Rendite am 1. +1 %, Preise steigen je Monat um 1 % | falsche Zahl der Raten, falscher Nenner |
| O15 | Rendite am 1. +0,5 %, am 2030-12-15 -25 % | Einbruch nahe am Ende, der nicht alle Raten trifft |
| O16 | Rendite am 1. +0,5 %, am 2001-02-15 -25 % | Einbruch am Anfang, der spätere Raten trifft |
| O17 | ohne Handelstage von 2010-08 bis 2010-11, mit Sprüngen | ausgelassene oder falsch datierte Raten |
| O18 | Wechselkurs halbiert sich, vorher +25 % am 2009-10-15 | gekürzter Wechselkurs in Hürde 4 |
| O19 | wie O14, gerechnet wird der Lauf `rate_indexed` | Rate nicht oder falsch mit den Preisen gewichtet |
| O20 | Renditen wie O16, `i_cash` an einem Tag, Lauf `tax` | Steuer je Rate, Zins ohne Steuer |

- O1: Jedes `q` ist 1, alle `savings_years_*` und `lump_years_*` sind 1.
- O2: Einsatz 2x `0.96^(12*N)`, 1x `0.99^(12*N)`, Hürde 4 der Quotient daraus; alle `years_*` sind 26. Bei
  jedem `N` haben alle Fenster dasselbe Verhältnis; `worst_start` ist darum der früheste Startmonat, 200101.
  Beim Sparplan ist der Einsatz `24 * (1 - 0.96^n) / n`, und alle `savings_years_*` sind 26.
- O3: Mit `D` Kalendertagen im Fenster ist 2x `(1 - 0.041/360 - 0.006/365)^D`, 1x `(1 - 0.002/365)^D` und
  Geldmarkt `(1 + 0.036/360)^D`. Alle `years_*` sind 26.
- O4: Fenster über den Einbruch haben für 2x den Faktor `1.01^(12*N-90)`, kleiner als 1 bis `N = 7`; alle anderen
  liegen über 1. `lump_years_deposit_2x` ist 8, `lump_years_unlevered_2x` 10, `lump_years_deposit_1x` 6.
- O5: Fenster mit Start- oder Endmonat von 2010-08 bis 2010-11 fehlen. Vom 2010-07-31 zum 2010-12-01 gibt es genau
  einen Schritt mit `d = 123`. Ein Fenster über die Lücke hat für 2x den Faktor
  `(1 - 0.041/360 - 0.006/365)^(D-123) * (1 - 0.041*123/360 - 0.006*123/365)`, für 1x und Geldmarkt entsprechend.
  Alle `years_*` sind 26.
- O6: Nur für diesen Fall liegt der Wechsel der Kursreihe zwischen 2009-12-31 und 2010-01-01 statt am in Abschnitt 5
  genannten Tag. Bis 2009-12-31 gilt D-Mark je US-Dollar mit 3,91166, ab 2010-01-01 US-Dollar je Euro mit 1; Preise
  sind ab 2010-01 doppelt so hoch. Fenster darüber: Einsatz 0,5, Inflation 0,25, Hürde 4 gleich 1.
- O7: Am 15. Juni gerader Jahre `(1.01^(-90)-1)/2`, ungerader Jahre `(1.01^90-1)/2`. Gerade `N`: jedes Fenster hat für
  2x `1.01^(12*N)`. Ungerade `N`: schlechtester Faktor `1.01^(12*N-90)`. Verfehlt sind genau 1, 3, 5 und 7.
  `lump_years_deposit_2x` ist 8; die falsche Suche ergäbe 2.
- O8: Fenster 2010-06-30 bis 2011-06-30: 2x `(1 - 0.0001)^364`, Geldmarkt `(1 + 0.0001)^364`.
- O9: Jahreswerte `E` bis 2009 gleich 1, ab 2010 gleich 2, im Hauptteil verteilt wie die US-Preise vor 1913, ohne
  Verkettung. Bei `N = 1` ist das Verhältnis zur Inflation für Dezember 2009 `2^(-6.5/12)`, für Juni 2009
  `2^(-11.5/12)`.
- O10: Härtetest auf demselben Kalender mit Renditen wie O4, Einbruch am 2004-06-15. Das erste Regime endet mit dem
  Startmonat Mai 2004. Hauptteil alle 1, zweites Regime alle 1.
  - Erstes Regime, Einmalanlage: verfehlt sind Einsatz, Inflation und Geldmarkt bis `N = 7`, ohne Hebel bis `N = 9`.
  - Erstes Regime, Sparplan: Am schlechtesten steht ab `N = 4` der Startmonat 2001-01, bei dem 41 Raten vor dem Einbruch
    liegen. Mit `c = 1.01^(-90)` ist sein Einsatz `101 * ((1.01^n - 1) - (1-c)*(1.01^n - 1.01^(n-41))) / n`. Die Werte
    sind 7 für Einsatz, Inflation und Geldmarkt und 8 ohne Hebel.
  - `savings_hurdles_later_us_pre` ist 4, `savings_hurdles_later_us_post` 0.
- O11: Bei der Einmalanlage haben Fenster über den Tag für 2x `q = 0` bei jeder Hürde und für 1x 0,4. Bei `N = 1` sind
  das genau die zwölf Startmonate 2009-06 bis 2010-05; ab Startmonat 2010-06 ist jedes `q` wieder 1.
  - Beim Sparplan sind nur Raten verloren, die vor dem Tag gekauft wurden. Startmonat 2009-06 mit `N = 1`: alle zwölf,
    `q = 0`. Startmonat 2009-07: Nur die Rate vom 2010-06-30 bleibt, Einsatz `1/12`, Hürde 4 `1/(11*0.4 + 1)`.
  - Startmonat 2001-01 mit `N = 25`: 113 von 300 Raten sind verloren, Einsatz `187/300`.
  - Alle `savings_years_*` und `lump_years_*` sind 26.
- O12: Nur für diesen Fall gilt 30/360 bis `t-1` = 2010-06-30 statt 1990-06-30, danach `z = d`. Fenster 2009-06-30 bis
  2010-06-30: 7 Schritte mit `z = 0` (30. zum 31.), einer mit `z = 3` (28. Februar zum 1. März), 357 mit `z = 1`, also
  Geldmarkt `1.0001^357 * 1.0003`. Fenster 2010-02-28 bis 2011-02-28, über den Wechsel: `1.0001^362 * 1.0003`. Fenster
  2010-06-30 bis 2011-06-30: `1.0001^365`. `lump_years_cash_*` sind 26, alle anderen 1.
- O13: Nur für diesen Fall gilt die Teilung aus `us_closure_split` im Hauptteil. Der Zins ist eine Monatsreihe:
  September 2010 3,6 %, Oktober 7,2 %, November 3,6 %, alle anderen Monate null. Der Schritt vom 2010-08-15 zum
  2010-11-15 hat `d = 92` und die Teile August 17, September 30, Oktober 31 und November 14 Tage.
  - 2x hat dort den Faktor `1 - 0.003 - 0.0062 - 0.0014 = 0.9894`, der Geldmarkt `1.003 * 1.0062 * 1.0014`. Danach
    folgen 16 Tagesschritte zum Zins für November, für 2x `(1 - 0.0001)^16`, für den Geldmarkt `(1 + 0.0001)^16`; endet
    das Fenster am 2010-11-30, sind es 15.
  - Bei `N = 1` verfehlt 2x den Einsatz bei elf Startmonaten: 2009-11 bis 2010-08 und 2010-11. Alle
    `lump_years_*_2x` und `lump_years_cash_1x` sind 26, `lump_years_deposit_1x` und `lump_years_inflation_1x` 1. Ohne
    Teilung wäre der Zins im langen Schritt null.
- O14: Jede Rate wächst je Monat um 2 % (2x) oder 1 % (1x), die letzte genau einen Monat lang. Einsatz für 2x
  `51 * (1.02^n - 1) / n`, für 1x `101 * (1.01^n - 1) / n`. Hürde 4 und Inflation für 2x sind beide
  `51 * (1.02^n - 1) / (101 * (1.01^n - 1))`, Inflation für 1x genau 1. Alle `savings_years_*` sind 1.
- O15: Betroffen sind nur Fenster mit Endmonat Dezember 2030, je Dauer eines, mit allen Raten.
  - Sparplan: Einsatz 2x `0.5 * 101 * (1.01^n - 1) / n`, 1x `0.75 * 201 * (1.005^n - 1) / n`, Hürde 4 der Quotient.
    Die Dauern sind für 2x 11, ohne Hebel 12, für 1x 10.
  - Einmalanlage: 2x `0.5 * 1.01^n`, 1x `0.75 * 1.005^n`. Die Dauern sind für 2x 6, ohne Hebel 7, für 1x 5.
  - `hurdles_savings_later` ist 4, `hurdles_savings_earlier` 0.
- O16: Betroffen sind nur Fenster ab Januar 2001 und dort beim Sparplan nur die erste Rate. Einsatz 2x
  `(101 * (1.01^n - 1) - 0.5 * 1.01^n) / n`; schon bei `N = 1` über 1. Alle `savings_years_*` sind 1, die Einmalanlage
  hat dieselben Dauern wie in O15. `hurdles_savings_later` ist 0, `hurdles_savings_earlier` 4.
- O17: Renditen +25 % am 2010-12-01 und +50 % am 2010-12-15, Preise ab 2010-12 doppelt so hoch. `i_cash` ist nur am
  2010-12-20 gleich 36, also 3600 %, das ergibt für einen Tag den Faktor 1,1; `i_usd` ist null.
  - Startmonat 2010-05, `N = 1`: Drei Raten sind vor der Lücke gekauft. Die vier Raten für 2010-08 bis 2010-11 kaufen
    zum Schluss des 2010-12-01, also nach dessen Rendite und vor der vom 2010-12-15. Fünf Raten folgen danach.
  - Einsatz 2x `(3*1.5*2 + 4*2 + 5) / 12 = 22/12`, Inflation `22 / (3*2 + 9)`, Geldmarkt `22 / (7*1.1 + 5)`, Hürde 4
    `22 / (3*1.25*1.5 + 4*1.5 + 5) = 22/16.625`.
  - `savings_years_inflation_1x` ist 26, weil 1x vor der Lücke nur um den Faktor 1,875 wächst, die Preise aber um 2;
    alle anderen `savings_years_*` sind 1. Startmonat 2001-01, `N = 25`, 1x gegen Inflation: 115 Raten vor der Lücke,
    vier am 2010-12-01, 181 danach, also `(115*1.875 + 4*1.5 + 181) / (115*2 + 4 + 181) = 402.625/415`.
- O18: Die Kursreihe wechselt zwischen 2009-12-31 und 2010-01-01 wie in O6, der Euro-Wert halbiert sich. Preise und
  Zinsen ändern nichts.
  - Startmonat 2009-06, `N = 1`, Sparplan: vier Raten vor der Rendite, drei danach und vor dem Kurssprung, fünf nach
    ihm. Einsatz `(4*1.5*0.5 + 3*0.5 + 5) / 12 = 9.5/12`, Hürde 4 `9.5 / (4*1.25*0.5 + 3*0.5 + 5) = 9.5/9`. Mit
    gekürztem Kurs käme fälschlich `14/13` heraus.
  - Einmalanlage im selben Fenster: Einsatz `1.5*0.5 = 0.75`, Hürde 4 `1.5/1.25 = 1.2`.
  - `savings_years_*` und `lump_years_*` sind 26 für Einsatz, Inflation und Geldmarkt, mit 2x und 1x, und 1 bei Hürde 4.
- O19: Eingaben wie O14, mit `R_j = 1.01^(j-1)`. Die Summe der Raten ist `100 * (1.01^n - 1)`, der Endwert von 2x
  `102 * (1.02^n - 1.01^n)`. Der Endwert von 1x und der Nenner der Inflation sind beide `n * 1.01^n`.
  - Einsatz und Geldmarkt für 2x `1.02 * (1.02^n - 1.01^n) / (1.01^n - 1)`, Inflation und Hürde 4 für 2x
    `102 * (1.02^n - 1.01^n) / (n * 1.01^n)`. Alle vier `savings_years_<h>_2x` sind 1.
  - Bei jedem `N` haben alle Fenster dasselbe Verhältnis; `worst_start` ist darum 200101.
- O20: `i_cash` ist nur am 2001-12-20 gleich 36, nach Steuer ergibt das für einen Tag den Faktor
  `1 + 0.1*0.73625 = 1.073625`; `i_usd` ist null.
  - Startmonat 2001-01, `N = 1`: `V = 101 * (1.01^12 - 1) - 0.5 * 1.01^12`, nach Steuer `V - 0.184625 * (V - 12)`.
    Inflation: dieser Wert durch 12. Geldmarkt: derselbe Wert durch `11*1.073625 + 1`, weil elf Raten vor dem Zinstag
    gekauft sind. Die erste Rate steht im Verlust; ohne Verrechnung käme ein kleinerer Wert heraus.
  - Startmonate 2001-02 und 2001-03, `N = 1`: `V = 101 * (1.01^12 - 1)`, Geldmarkt mit zehn und neun Raten vor dem
    Zinstag. Beide verfehlen, 2001-04 nicht mehr.
  - `savings_years_cash_2x` ist 2, `savings_years_inflation_2x` 1. Andere Kennzahlen liefert der Lauf nicht.

Kein Orakelfall prüft: die Wechsel zwischen den Zinsreihen, die Verkettung der Preise 1991, den fehlenden
Oktober 2025, die Korrekturliste mit Teileprobe samt `raw_values`, die
Lückenregeln für Wechselkurs und Zinsen, die geänderten Parameter in `cost_low`, `cost_high` und `index_no_fee`, die
festen Startmonate in `fixed_starts` und die ersetzten Reihen in `usd`,
`fx_frankfurt` und `cash_mro`. Diese Teile prüft nur der Vergleich der
beiden getrennten Rechnungen.
Den Wechsel der Zinsmethode von 1990 prüft O12 mit verschobenem Datum, die Teilung in `us_closure_split` prüft O13 an
einer erfundenen Schließung. Bei `tax` prüft O20 den Gewinn, nicht einen Sparplan im Verlust und keinen negativen
Zins.

## 9. Ergebnis-Matrix

`outcome_matrix.toml` wertet nur den Sparplan im Hauptteil des Hauptlaufs aus. Siebzehn Ausgänge decken
jeden Fall genau einmal ab:

1. `min_starts_main` unter 300: Der Hauptteil ist nicht auswertbar.
2. Sonst ein Ausgang je Kombination der vier Hürden, erreicht (`savings_years_<h>_2x` höchstens 25) oder nicht (26).

So steht im Schlusssatz nur bei erreichten Hürden eine Jahreszahl, und der Wert 26 erscheint dort nie. Der erste Satz
gibt jeweils die Antwort. In keinem Fall behauptet werden: eine Empfehlung, auch nicht für Sparplan oder Einmalanlage,
eine Prognose, eine Garantie, ein bestes Fenster, "man sollte", eine Ursache für einen Unterschied.

**Sparplan und Einmalanlage.** Ein eigener Satz, unabhängig vom Ausgang der Matrix. Er steht hier und nicht in der
Matrix, weil diese sonst jeden Ausgang viermal bräuchte. Ist `min_starts_main` unter 300, entfällt er. Sonst gilt genau
einer der vier Fälle:

1. `hurdles_savings_later` und `hurdles_savings_earlier` sind 0: "Beim Vergleich mit einer Einmalanlage unterschied
   sich das Ergebnis bei keiner der vier Hürden: Es ergab sich jeweils dieselbe Dauer in ganzen Jahren, oder für beide
   keine bis 25 Jahre."
2. Nur `hurdles_savings_later` über 0: "Bei {{m:hurdles_savings_later}} von vier Hürden war die Dauer, von der an bis
   25 Jahre kein geprüfter Startmonat sie verfehlte, beim Sparplan länger als bei der Einmalanlage, oder es gab sie nur
   bei der Einmalanlage. Kürzer war sie beim Sparplan bei keiner."
3. Nur `hurdles_savings_earlier` über 0: "Bei {{m:hurdles_savings_earlier}} von vier Hürden war die Dauer, von der an
   bis 25 Jahre kein geprüfter Startmonat sie verfehlte, beim Sparplan kürzer als bei der Einmalanlage, oder es gab sie
   nur beim Sparplan. Länger war sie beim Sparplan bei keiner."
4. Beide über 0: "Der Vergleich mit der Einmalanlage fiel je nach Hürde verschieden aus: Beim Sparplan war die Dauer,
   von der an bis 25 Jahre kein geprüfter Startmonat sie verfehlte, bei {{m:hurdles_savings_later}} von vier Hürden
   länger oder nicht vorhanden und bei {{m:hurdles_savings_earlier}} kürzer oder nur dort vorhanden."

In jedem Fall folgt: "Das gilt für die Simulation. Verglichen werden gleich lange Zeiträume, nicht gleich lange
angelegtes Geld: Beim Sparplan liegt eine Rate im Mittel nur rund halb so lange. Woran ein Unterschied liegt, prüft
die Studie nicht. Welche Form für jemanden besser passt, sagt der Vergleich nicht."

## 10. Veröffentlichung

Öffentlich werden nur die in `metrics.toml` freigegebenen Kennzahlen des Hauptlaufs und der Läufe aus Abschnitt 7.
Privat bleiben alle Datenreihen, Zinswerte, Anker, `detail.csv`, jede `detail_<lauf>.csv` und der Teil zu
US-Aktien. Nach außen gehen nie Indexstände, Renditereihen, normierte Kurven oder Startmonate einzelner
Extremwerte. Der
öffentliche Bericht sagt zu H5 nur: "Geprüft mit US-Aktien; das Ergebnis steht nur im Video."

Direkt unter dem Schlusssatz steht eine Tabelle zum Sparplan: je Hürde die Spardauer, die Zahl der Startmonate, die
nicht überlappenden Fenster und der letzte mögliche Startmonat, dazu der Hinweis auf geschätzte Dividenden vor 1999.
Daneben steht jede Abweichung eines Laufs nach Abschnitt 7, die den Hauptteil betrifft. Der Wert 26 wird immer als
"bis 25 Jahre keine gefunden" ausgeschrieben.

Die Tabelle nennt je Hürde die Zahl der geprüften Spardauern von N bis 25 (26 minus N). Ist sie 1, folgt auf den
Schlusssatz: "Für [Hürde] gilt das nur für genau 25 Jahre, die längste geprüfte Spardauer."

Nennt der Schlusssatz eine Spardauer, folgt im selben Absatz und im selben Bild: "Das ist keine Mindestdauer für
eigene Sparpläne. Zwischenzeitliche Verluste zeigt diese Zahl nicht."

Danach folgt der feste Satz zu Sparplan und Einmalanlage aus Abschnitt 9 mit einer zweiten, kleineren Tabelle: je Hürde
die Dauer für Sparplan und Einmalanlage, mit und ohne Hebel. Die Überschrift nennt sie Vergleich, nicht Ergebnis.

Auflagen für jeden Text und jedes Video:

- "Gereicht ab N Jahren" steht nur in Tabellen mit Definition. Außer in den festen Sätzen aus Matrix und Abschnitt 9
  heißt es sonst: "In dieser Modellrechnung verfehlte bei Spardauern von N bis 25 Jahren kein geprüfter Startmonat die
  Hürde", bei der Einmalanlage "Haltedauern". Im selben Absatz stehen: simuliert, Sparplan oder Einmalanlage, 2x,
  Datenreihe, Währung, Zeitraum, Vergangenheit, keine Prognose, und dass die Kennzahl zwischenzeitliche Verluste nicht
  zeigt. In Titel und Vorschaubild steht keine Spardauer oder Haltedauer in Jahren als Ergebnis. Im Video stehen diese
  Angaben im selben Bild wie die Zahl.
- Die Zahl der Startmonate erscheint nie als Quote oder Wahrscheinlichkeit.
- Hürde 4 vergleicht mit derselben Anlageform ohne Hebel nach Kosten, nicht mit dem Index selbst.
- Neben jeder Spardauer steht, dass sie nicht die Dauer ist, die das Geld im Mittel angelegt war.

Pflichtsätze:

- "Simulation im Nachhinein, kein gehandeltes Produkt."
- "Frühere Wertentwicklung, auch simulierte, ist kein verlässlicher Hinweis auf künftige."
- "Keine Anlageempfehlung und keine Steuerberatung."
- Beim Lauf `tax`: "Gerechnet unter der Annahme eines Aktienfonds nach § 2 Abs. 6 und § 20 InvStG, § 32d EStG,
  Stand 2026. Alle Anteile werden am Ende auf einmal verkauft. Ohne Vorabpauschale, Pauschbetrag und Kirchensteuer.
  Keine Steuerberatung."
- "MSCI ist eine Marke von MSCI Inc., S&P 500 eine Marke von S&P Dow Jones Indices LLC. Es besteht keine Verbindung zu
  diesen Unternehmen, und sie haben diese Studie nicht gebilligt."
- Alle Quellen mit Abrufdatum, bei Destatis, Bundesbank und EZB mit dem Zusatz "umgerechnet und verkettet".
- Fremde Videos mit Kanal, Titel, Datum, Link und Zeitmarke. Jede übernommene Zahl wird vorher am Video selbst
  geprüft. Wiedergegeben wird sinngemäß, mit den abweichenden Annahmen und ohne Wertung von Person oder Kanal.
  Untertitel und Bilder daraus werden nicht veröffentlicht oder verlinkt.

Grenzen, die der Bericht nennt:

- Die Spardauer ist nicht die mittlere Anlagedauer: Bei `N` Jahren liegt eine Rate im Mittel `(12*N + 1)/2` Monate, also
  rund die halbe Spardauer. Eine Spardauer und eine gleich lange Haltedauer sind darum nicht dasselbe Risiko.
- Bei einem Sparplan hängt der Endwert stark von den letzten Jahren ab, weil dann das meiste Geld angelegt ist.
- Längere Spardauern prüfen weniger und nur ältere Einstiege. Der Kennwert vermischt darum längeres Sparen mit dem
  Wegfall jüngerer Einstiege. Der Lauf `fixed_starts` zeigt das nur für die Lage einer gefundenen Spardauer. Er kann
  nur denselben oder einen kleineren Wert ergeben und prüft nicht unabhängig, ob es überhaupt eine gibt.
- Benachbarte Startmonate teilen fast alle Raten. Die Zahl der Startmonate ist darum keine Zahl unabhängiger Fälle.
- Kaufkosten je Rate sind null. Zahlt nur der Fonds einen Anteil `p` je Rate, multipliziert das `q` bei Hürde 1 bis 3
  mit `1 - p`. Ob sich dadurch eine Spardauer verschiebt, prüft die Studie nicht.
- Die Rate ist fest, wird nie ausgesetzt und wird immer am letzten Handelstag des Monats gezahlt. Nur eine mit den
  Preisen steigende Rate ist zusätzlich gerechnet.
- Nach einem Totalverlust läuft der Sparplan in der Rechnung weiter; ein echter Fonds würde vermutlich geschlossen.
- Wechselkurs und Indexschluss stammen nicht von derselben Uhrzeit; 1999 wechselt die Quelle und die Uhrzeit des
  Kurses.
- Der Aufschlag auf den Zins ist eine Annahme, und heutige Kosten gelten für alle Jahre.
- Reale ETFs ohne Hebel lagen teils näher am Index, als `c1` annimmt.
- Dividenden sind teils geschätzt.
- Der Geldmarkt in Euro besteht aus vier Reihen; an jeder Naht wechselt die Art des Satzes. Die Einlagefazilität ist ein
  Leitzins und liegt eher am unteren Rand.
- Ein Hebel mit Finanzierung in Euro und die Vorabpauschale sind nicht gerechnet.
- Nicht unabhängig geprüft sind der MSCI World vor 2008, der Frankfurter Geldmarkt vor 1999, die Einlagefazilität und
  der €STR. Der VPI ab 1991 stimmt mit der Veröffentlichung von Destatis überein, hat aber denselben Ursprung.
- Der Frankfurter Geldmarkt lag 2008 bis 2012 im Jahresmittel bis rund 0,1 Prozentpunkte unter dem EONIA.

Läufe, die erst nach dem Einfrieren verlangt werden, ändern die Matrix nicht und stehen im Bericht in einem eigenen
Abschnitt "Nachträgliche Prüfungen", getrennt vom vorab festgelegten Hauptbefund.
