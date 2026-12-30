# Abgleich mit bekannten Ergebnissen (öffentlicher Teil)

Die Kriterien standen jeweils vor dem Lauf fest, der sie prüft. Unabhängig sind sie trotzdem nicht alle: Ein Teil
wurde erst nach dem Einfrieren des Plans ergänzt oder verschärft. Für verfehlte Fälle gab es eine zweite Runde mit
neuen Annahmen, und dabei kannten wir die Abweichungen der ersten Runde. Bei den zwei Fällen mit echten Fonds waren
einzelne Ergebnisse schon überschlägig bekannt. Alles hier ist also eine Nachrechnung fremder Angaben unter deren
Annahmen, keine Bestätigung des eigenen Ergebnisses. Keiner dieser Fälle ändert die Ergebnisse der Studie.

Sechs Vergleichsfälle mit eigenen US-Aktienreihen vor 1970 fehlen hier, darunter ein verfehlter und ein strittig umgestufter Fall.

Bei den Videos stammen die Zahlen aus automatischen Untertiteln, die im Bericht verlinkten Stellen haben wir am 30.12.2026 am Video selbst angesehen.

Die Quellenunterlagen wurden am 27.12.2026 gesammelt. Bei den Reddit-Beiträgen war der direkte Abruf an diesem Tag nicht möglich. Vom MSCI-Factsheet lag der Wortlaut der Tabelle vor; das PDF selbst war beim Abruf nicht zugänglich. Der Beleg zur Ausschüttung bei Carpenter, Lu, Whitelaw wurde am 29.12.2026 abgerufen.

## Nachgerechnet, Kriterium erfüllt

Unter den Annahmen der Quelle kommt unsere Rechnung im Rahmen der festgelegten Grenze auf dieselben Werte.

- **MSCI World Leveraged 2X Daily Net Index, Factsheet, Stand 31.03.2025,
  https://www.msci.com/documents/10199/50c1e33f-003e-fc76-39d4-3dbf6a90b608**
  - Quellenstand: Der Wortlaut der Tabelle lag vor, das PDF war beim Abruf nicht zugänglich.
  - Nachgerechnet: die Rendite des täglich doppelt gehebelten Index und des Index ohne Hebel über vier Zeiträume.
  - Begrenzung: Die Rechenregel für den Hebel trifft den Index des Anbieters unter dessen Konventionen, also ohne
    Fondskosten. Ob nur mit Fed Funds oder später mit SOFR gerechnet wird, lässt sich daran nicht unterscheiden,
    beides passt. Über Haltedauern sagt der Abgleich nichts.
- **r/Finanzen: 2x MSCI World Backtest – KORREKTUR!, 04.09.2025, https://redd.it/1n8nvvp**
  - Quellenstand: Der direkte Abruf war nicht möglich.
  - Nachgerechnet: die Rendite mit doppeltem Hebel, wenn die Rendite ohne Hebel wie in der Quelle vorgegeben ist.
  - Begrenzung: Die Rendite ohne Hebel ist damit nicht geprüft. Unsere Zählung der Zinstage weicht von der Quelle ab,
    und unsere Daten beginnen später. Der Fall misst einen einzigen Zeitraum, keine Startmonate.
- **Finanztip: MSCI World, Stand 10.12.2026, Tabelle der Verlustphasen,
  https://www.finanztip.de/indexfonds-etf/msci-world**
  - Nachgerechnet: die Dauer von sechs Verlustphasen des MSCI World ohne Hebel in Monaten.
  - Begrenzung: Die Dauern passen, wenn jede Phase am höchsten Monatsende vor dem Tief beginnt. Diese Festlegung haben
    wir erst gewählt, nachdem die erste nicht gepasst hatte. Die Phase um die Finanzkrise beginnt dann bei uns im Mai
    2007, in der Quelle im November 2007.
- **Trefis: Why Own Stocks When T-Bills Pay ...?, 16.12.2026,
  https://www.trefis.com/stock/spy/articles/635150/why-own-stocks-when-t-bills-pay-4-4/2026-12-16**
  - Nachgerechnet: wie oft der Geldmarkt nach einem Jahr vor Aktien lag, bei Einstiegen an Monatsenden mit hohem Zins
    seit 1993.
  - Begrenzung: Fonds und letzter Startmonat sind in der Quelle nicht eindeutig; wir haben Varianten gerechnet, nicht
    jede erfüllt das Kriterium. Gezählt sind abgeschlossene Einjahresfenster, nicht alle ausgewählten Monatsenden.
    Ohne Hebel.
- **History of Market: S&P 500, Holding periods, https://historyofmarket.com/sp500/holding-periods/**
  - Nachgerechnet: die Zahl der Verlustfenster und die schwächste Rendite des S&P 500 über 1 bis 20 Jahre.
  - Begrenzung: Geprüft sind ausgewählte Dauern mit den Jahreswerten der Quelle, also die Zählung und nicht die Daten.
- **History of Market: S&P 500, Holding periods, Abschnitt After inflation,
  https://historyofmarket.com/sp500/holding-periods/**
  - Nachgerechnet: dieselben Größen nach Abzug der Inflation.
  - Begrenzung: Geprüft sind ausgewählte Dauern mit den Jahreswerten der Quelle, also die Zählung und nicht die Daten.
- **History of Market: S&P 500, Inflation-Adjusted, https://historyofmarket.com/sp500/inflation-adjusted/**
  - Nachgerechnet: Anfang und Ende der drei langen Phasen unter dem alten Hoch in Kaufkraft.
  - Begrenzung: Geprüft mit den Monatswerten der Quelle, Kursindex ohne Dividenden.
- **Murray, Sammon (2026), Tabelle 1, https://arxiv.org/abs/2611.01392**
  - Nachgerechnet: die Indexrendite, ab der ein täglich doppelt gehebeltes Produkt nach einem Jahr gleichauf liegt.
  - Begrenzung: Nur die Formel, kein Verlauf und keine Sparraten.
- **Avellaneda, Zhang (2009): Path-dependence of Leveraged ETF returns, Entwurf,
  https://math.nyu.edu/~avellane/LeveragedETF20090515.pdf**
  - Nachgerechnet: die Formel für den Gleichstand mit einem nicht angepassten Hebel.
  - Begrenzung: Geprüft sind Formel und Programm. Der Vergleich gilt nicht dem Index ohne Hebel.
- **Trainor, Carroll (2013), Journal of Financial Studies & Research, Tabelle 1,
  https://www.ibimapublishing.com/journals/JFSR/2013/715425/715425.pdf**
  - Nachgerechnet: alle Felder der ersten Tabelle.
  - Begrenzung: Die Tabelle misst den Abstand zum Vielfachen der Indexrendite, nicht das Erreichen einer Hürde. Ihre
    Tage sind keine Haltedauer im Sinn dieser Studie.
- **Trainor (2026): Beyond Volatility Decay: Correcting Relative Expected Return Estimates for Leveraged Exchange
  Traded Funds, Journal of Risk and Financial Management 19(1), 20, veröffentlicht 25.12.2025,
  https://www.mdpi.com/1911-8074/19/1/20**
  - Nachgerechnet: die jeweils erste Zahl in allen Feldern der dritten und siebten Tabelle.
  - Begrenzung: Modell mit angenommener Rendite und Schwankung, keine Geschichte.
- **Carpenter, Lu, Whitelaw (2026): In Defense of Leveraged and Inverse Funds, 18.08.2026,
  https://pages.stern.nyu.edu/~rwhitela/papers/In%20Defense%20of%20Leveraged%20and%20Inverse%20Funds.pdf**
  - Nachgerechnet: Mittel und Streuung der Überschussrenditen gegenüber dem Geldmarkt über bis zu einem Jahr und die
    Rendite über 15 Jahre.
  - Begrenzung: Der Lauf allein verfehlt fünf Prüfungen, alle beim Fonds ProShares Short S&P 500 (SH). Seine Reihe enthält eine Ausschüttung aus dem Geschäftsjahr bis Mai 2023,
    die im Kurs nicht zu sehen ist; ohne sie sind alle Prüfungen erfüllt. Danach gesucht haben wir erst, nachdem das
    Kriterium verfehlt war. Der Jahresabschluss des Fonds nennt für dieses Jahr
    eine Summe, in die sie nicht passt.

## Nachgerechnet, Kriterium nicht oder nur teilweise erfüllt

Bei diesen sieben Fällen ist der Unterschied nicht vollständig erklärt. Weitere Varianten haben wir nicht gesucht.

- **Notgroschen: MSCI World mit Hebel: Wie performen Buy&Hold und SMA Strategie?, Video, 13.09.2025,
  https://youtu.be/mig2cmqYtLA**
  - Nachgerechnet: den Anteil der Startmonate, in denen der Sparplan mit doppeltem Hebel vor dem ohne Hebel lag.
  - Ergebnis: In unserer Rechnung war bei 20 Jahren der Anteil der geprüften Startmonate, in denen der gehebelte
    Sparplan vorn lag, kleiner als in der Quelle, und auch bei 30 Jahren gab es Startmonate, in denen er hinten lag. Die Quelle spricht von 25 bis
    30 Jahren, ab denen es keinen solchen Fall gab. In ihrer Grafik ist das ab 28 Jahren so, bei 25 Jahren noch nicht.
  - Begrenzung: Der Autor rechnet nach eigener Angabe in einem Kommentar unter dem
    Video in Dollar. Unsere Rechnung in Dollar verfehlt auch den mittleren Vorsprung und den größten Rückgang der Quelle.
    Unsere Rechnung in Euro ist mit dem mittleren Vorsprung vereinbar. Beim größten Rückgang hält sie die vorab gesetzte Grenze
    nur mit Monatsenden ein und nur gegenüber den gerundeten Werten aus dem Video. Gegenüber dem genaueren Wert der Grafik
    für den doppelten Hebel liegt sie knapp außerhalb.
    Die Daten der Quelle beginnen früher, uns fehlen also frühe Startmonate. Das erklärt aber nicht die Startmonate,
    in denen der Hebel bei uns hinten lag. Schrittweite, Aufschlag und Zählung der Zinstage nennt die Quelle nicht.
    Unsere Nachrechnung kommt unter unseren Annahmen zu einem anderen Ergebnis als die Quelle für Spardauern von 20 Jahren und von etwa 28 bis 30 Jahren. Die Ursache ist offen.
- **BestFolio: DCA Into a Leveraged ETF: The Return Path Matters More Than the Average, 27.07.2026, aktualisiert
  13.10.2026, https://bestfolio.app/blog/dca-leveraged-etf-path-dependence**
  - Nachgerechnet: die Häufigkeit und das Ausmaß, mit denen doppelter Hebel hinter dem S&P 500 lag.
  - Ergebnis: Alle Angaben zum Sparplan passen. Bei der Einmalanlage über 20 Jahre lag der Hebel bei uns etwas
    seltener hinten.
  - Begrenzung: Fast der ganze Unterschied verschwindet, wenn der Hebel wie in der Quelle auf den Fonds nach Kosten
    wirkt. Der Rest ist ungeklärt.
- **Deutsches Aktieninstitut: MSCI World-Rendite-Dreieck für die monatliche Geldanlage, Stand Dezember 2025,
  https://www.dai.de/detail/msci-world-rendite-dreieck-fuer-die-monatliche-geldanlage-1**
  - Nachgerechnet: die Renditen monatlicher Sparpläne auf den MSCI World ohne Hebel.
  - Ergebnis: Die niedrigsten Renditen passen bei allen geprüften Spardauern. Die höchste über 25 Jahre liegt bei uns
    etwas höher.
  - Begrenzung: Ein Teil liegt am Wechselkurs, der Rest ist ungeklärt.
- **Finanztip: MSCI World, Stand 10.12.2026, Tabelle mit Fußnote 1,
  https://www.finanztip.de/indexfonds-etf/msci-world**
  - Nachgerechnet: die niedrigste, mittlere und höchste Rendite des MSCI World ohne Hebel.
  - Ergebnis: Die niedrigsten Renditen passen. Die mittleren über 10 und 15 Jahre liegen bei uns tiefer, die höchste
    über 15 Jahre höher.
  - Begrenzung: Das Raster der Startzeitpunkte nennt die Quelle nicht. Tage, Monatsenden und Jahresenden erklären den
    Unterschied nicht.
- **Christian W. Röhl, Scalable Capital, 29.01.2025,
  https://de.scalable.capital/en/cwr-cash-wealth-returns/msci-world-renditedreieck**
  - Nachgerechnet: Verluste ab 15 Jahren und zwei Renditen des MSCI World ohne Hebel.
  - Ergebnis: Bei den geprüften Einmalanlagen mit 15 bis 25 Jahren Haltedauer zwischen den Jahresenden
    1972 und 2024 gab es keinen Verlust. Die früheren Einstiege aus der Rechnung der Quelle konnten wir nicht prüfen. Eine der beiden Renditen passt. Die zweite, Ende
    1997 bis Ende 2007, liegt bei uns etwas tiefer.
  - Begrenzung: Eine andere Quelle des Wechselkurses liegt nahe, ist nach unserer Regel aber nicht gezeigt.
- **Summitward: Do Daily Resets Hurt Leveraged ETFs? 100 Years of Data, 11.10.2026, Absatz zu ProFunds UltraBull
  (ULPIX), https://summitward.com/learn/leveraged-etf-daily-reset**
  - Nachgerechnet: die Rendite eines echten Fonds und den Anteil der Tage, an denen sein Vermögen seit Auflage unter
    dem des Index lag.
  - Ergebnis: Die Indexrendite und der Stand Ende 2008 passen. Fondsrendite und Anteil der Tage liegen knapp
    außerhalb.
  - Begrenzung: Die uns zugänglichen Fondsdaten haben Lücken und widersprüchliche Ausschüttungen. Rendite und Anteil
    der Tage sind mit zwei verschiedenen Fassungen der Ausschüttungen geprüft, eine einheitliche Reihe haben wir
    nicht. Dass dies die Ursache ist, haben wir nicht gezeigt.
- **Kagels Trading: Renditedreieck, aktualisiert 15.09.2026, https://www.kagels-trading.de/renditedreieck/**
  - Nachgerechnet: Verlustfenster und schwächste Renditen des DAX ohne Hebel.
  - Ergebnis: Alle Zählungen und die Tabelle der Quelle passen. Eine Rendite, die im Text genauer steht, verfehlen wir
    knapp.
  - Begrenzung: Anderer Index als in der Studie. Die Ursache ist ungeklärt.

## Nicht überprüfbar

Hier fehlen Angaben, ohne die sich die Rechnung nicht nachstellen lässt. Diese Fälle bestätigen nichts und widerlegen
nichts. Beim ersten Fall bleibt aber ein Unterschied stehen: Unter unseren Annahmen kommen wir auf andere Werte
als die Quelle.

- **Finanztip: Sparplan mit 2x-Hebel: Doppelte Rendite mit Amundis Glomumbo?, Video, 23.11.2025,
  https://youtu.be/Ahq0jus7Mf4**: Zinsreihe, Aufschlag, Indexvariante, Währung der Indexreihe und Kauftage fehlen. Wir haben den Fall gerechnet
  und das Kriterium verfehlt, je nach Währung bei anderen Angaben. Erst danach haben wir ihn als nicht überprüfbar
  eingestuft.
- **Notgroschen: Was passiert, wenn du per Sparplan in gehebelte ETF investierst?, Video, 16.09.2024,
  https://youtu.be/9Q-iMan9Szg**: Datenzeitraum und Währung sind nicht genannt. Die Kosten des Hebels fehlen, wie der
  Autor später in einem Kommentar selbst schreibt.
- **Notgroschen: 97 % schlagen den Markt? Die Wahrheit über Hebel-ETF!, Video, 11.04.2026,
  https://youtu.be/kx_8ueVpNA4**: Blocklänge, Zufallsstand und Kostenhöhe sind nicht genannt.
- **Marco der Finanzchemiker: Was wäre wirklich mit Sparplänen auf S&P500 Leveraged ETFs passiert? (Analyse
  1885-2025), Video, 10.11.2025, https://youtu.be/geMb8QBKwq8**: Die Finanzierungskosten sind nach Angabe
  des Autors in Kommentaren unter dem Video nicht enthalten.
- **ChemStats Archiv: Eine kleine Reise in gehebelte Welten - Vectis Mundi (Teil I), 02.09.2025,
  https://redd.it/1n6je6h**: Schrittweite der Fenster und Umgang mit der Teilfreistellung sind nicht genannt, die
  Reihen vor 1999 sind modelliert.
- **ChemStats Archiv: Eine kleine Reise in gehebelte Welten - Vectis Mundi (Teil II), 09.10.2025,
  https://redd.it/1o21g35**: Die Aussage steht ohne Zahl, Schrittweite der Fenster und Zahl der Fälle fehlen.
- **r/LETFs: Debunking the "Leveraged ETFs Are Not a Long-Term hold" myth. Big backtest, 21.07.2021,
  https://redd.it/oox58w**: Finanzierungskosten und Zinsreihe sind nicht genannt.
- **Finanzkun: Streuung durch MSCI World, 27.10.2018, https://finanzkun.de/artikel/streuung-durch-msci-world/**:
  Zeitraum, Währung und Indexvariante fehlen.
- **Larry Swedroe, CBS MoneyWatch: What the Lost Decade of Investing Means in Real Terms, aktualisiert 07.10.2009,
  https://www.cbsnews.com/news/what-the-lost-decade-of-investing-means-in-real-terms/**: Methode, Preisindex und
  Behandlung der Dividenden sind nicht genannt.
- **Anarkulova, Cederburg, O'Doherty: Zusammenfassung der Autoren, Harvard Law School Forum, 13.12.2021,
  https://corpgov.law.harvard.edu/2021/12/13/stocks-for-the-long-run-evidence-from-a-broad-sample-of-developed-markets**:
  Die gelesenen Zusammenfassungen enthalten weder die vollständige Methode noch die Länderreihen. Für das Beispiel
  Japan sind Reihe, Währung und Preisindex nicht genannt.
- **Murray, Sammon (2026), Tabelle A2, Panel A und B, https://arxiv.org/abs/2611.01392**: Die Liste der Fonds ist
  nicht veröffentlicht.
- **Murray, Sammon (2026), Tabelle 7, Panel B, https://arxiv.org/abs/2611.01392**: Die Liste der Fonds und die
  Zuordnung der Vergleichspaare sind nicht veröffentlicht.
- **FINRA, Regulatory Notice 09-31 (2009), https://www.finra.org/rules-guidance/notices/09-31**: Einordnung der
  Aufsicht ohne Kennzahl.
