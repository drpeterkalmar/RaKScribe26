# KaiScribe: Mediastinum normweit trotz Verbreiterung (v3.35.149, kaiscribe-mediastinum-1000, 02.01.2027)

## Abschluss
Wird beim Thoraxröntgen eine Mediastinalverbreiterung diktiert, steht „Das Mediastinum normweit.“ nicht mehr daneben im Befund.
Das gilt für Peter und Georg, auch bei „verbreitertes/breites/erweitertes Mediastinum“, „Verbreiterung des Mediastinums“, Raumforderung, Verlagerung und Shift.
Auch bei „Verdacht auf Mediastinalverbreiterung“ fällt der Satz weg, so wie es bei Herz und Zwerchfell schon ist.
Bei „keine“, „nicht verbreitert“, „ohne Verlagerung“ bleibt der Normalsatz stehen.
Geprüft: alle 1848 Prüffälle, davon 22 neue. In den bisherigen Fällen ändert sich bei Peter genau einer, und zwar wie gewollt.

## Technik
- Ursache: `_NSR_THEMEN` (normalgeruest.py) hatte kein Thema Mediastinum. Nur die Widerspruchssperre (rg mit Funktionen) nahm den Satz weg, aber nicht bei breit/erweitert/Shift.
- Neu: Eintrag Mediastinum mit `_MED_FREMD`/`_MED_ENDE` (Verneinung davor/danach, fremdes Organ dazwischen); `widerspruch_zuordnung.json` um breit/erweitert/Shift ergänzt. „Herz verbreitert, Mediastinum mittelständig“ nimmt den Satz dort nicht mehr weg.
- Regel `mediastinum-normweit`, Soll-Fälle `MED-*` (rg, rg mit Texten, kp), festgeschrieben.
- Unverändert: Mediastinaltumor (Soll-Fall UD-MEDIASTINALTUMOR), mediastinale Lymphknoten, Pneumomediastinum.
- CI war schon vorher auf main rot: Gate 4 (Textquelle blieb stehen) hat kaiscribe-uebung-0101-einspielen behoben (509eee0). Hier nachgezogen: sechs Soll-Texte „mit bestätigten Texten“ zu Georgs Regeln vom 01.01. (Luxation 10d, Empfehlung nur im Ergebnis), test_soll_texte_rg jetzt 1056/1056.
- Bestand, nicht geändert, eigene Karten: „Verbreiterter Herzschatten“ lässt „Herz-Gefäßschatten normal konfiguriert“ stehen; „Mediastinale Raumforderung“ (rg mit Texten) macht aus dem Lungensatz „Die übrigen Lungenfelder …“.
- Auslieferung: kaiscribe-uebung-0101-einspielen-n2 nimmt 3.35.149 in die Übung und nach Freigabe in den Ordi-Tausch 04.01. mit.
- Nicht gelaufen: Browser und Windows-Oberfläche (am Hetzner nicht erlaubt); machen CI bzw. Freigabe.
