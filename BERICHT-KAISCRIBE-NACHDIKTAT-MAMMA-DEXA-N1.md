# Nachdiktat aus der Vidierliste auch für Mammographie, Brust-Ultraschall und Knochendichte (ab v3.35.147, kaiscribe-nachdiktat-mamma-dexa-n1, 01.01.2027)

Besteller: Georg Riegler (rg), 01.01.2027 19:41 „ja unbedingt alles einbauen“. Auf main, vollständig ab 7447c27 (Version 3.35.147, noch nicht veröffentlicht). **Noch nicht in der Übung, noch nicht in der Ordi.**

## Was jetzt gilt (nur rg, eigener Schalter `nachdiktat_mamma_dexa`; wirkt nur zusammen mit `nachdiktat`)
**Brust**
- Nur das Angesprochene ändert sich, der übrige Text bleibt Zeichen für Zeichen.
- Größe im Satz der Läsion, Wertung und Empfehlung nur im Ergebnis, ACR/BI-RADS in eigenen Zeilen unter dem letzten Punkt, Sonographie samt Überschrift streichbar.
- ACR/BI-RADS ändert nur Diktat oder Auswahl. Neuer verdächtiger Befund: alter BI-RADS wird geleert, mit Hinweis, ohne Vorschlag. Anderer Wert im CAS: nur Hinweis.
- Zweitbefund und Zweitbefunder sind gesperrt. Zwei Läsionen ohne Ortsangabe: nichts geraten, Hinweis.

**Knochendichte**
- Gesperrt: Überschrift, Werte, T-/Z-Wert, TBS, FRAX, Veränderung zum Vorwert, Tabellen, Bilder, QR. Das gilt auch für Cursor, Markierung, „Ersetze“, „Streiche“, „Korrigiere/Streiche Punkt n“. Von Hand geänderter Messwert: EOL legt nichts ab.
- Änderbar: Beurteilung und Zusatz. Widerspricht das Diktat einem Messwert, ändert sich nichts, Hinweis unten.
- „Befund neu“ leert dort nur den Text.

kp: Nachdiktat bleibt aus, Ergebnis wie vorher.

## Teile
- KaiScribe: `source_code/nd_spezial.py` (neu), angeschlossen in `nachdiktat.py`. Ordi: `NACHDIKTAT_MAMMA_DEXA` in config.ini, Standard aus.
- Brücke und Formatierer: ris-mods 0f22fe42, Schalter Standard aus (Bericht `BERICHT_kaiscribe_nachdiktat_mamma_dexa_n1.md` dort). Nie mit älterem Formatierer einschalten, sonst steht der Knochendichte-Teil doppelt im Brief.
- Übung: acht erfundene Beispielfälle (`nachdiktat_beispiele.py --satz mamma-dexa`): dreimal Mammographie, zweimal Brust-Ultraschall, dreimal Knochendichte (einmal mit LWS).

## Im zweiten Lauf gefunden und behoben
- Knochendichte allein hat keinen Normaltext. In der Übung ging der Befund deshalb in der alten Ansicht auf, Nachdiktieren war nicht möglich (11 Fälle im Browser rot). Jetzt öffnet er wie in der EXE, und „Aus Vidierliste öffnen“ ist auch dort da.
- Das Paritäts-Gate kannte diesen Weg der EXE nicht (dieselben 11 Fälle rot). Die EXE selbst war richtig; das Gate prüft diese Fälle jetzt gegen die gemeinsame Sitzung.

## Geprüft
- Alle 72 Soll-Fälle mit bestehendem Befund grün, 34 davon zu Brust und Knochendichte, je einer oder mehr mit Cursor (`ND-CURSOR-MAMMO`, `-MASO`, `-DEXA`).
- Wortgleichheit: Brust 240 Proben an 48 Briefformen; Knochendichte 352 Diktate an 48 Briefformen, 227 Cursorstellen, 15 Markierungen: keine gesperrte Zeile geändert.
- Echter Browser auf GitHub (Lauf 53206426892): 34/34 getippt, 34/34 mit Aufnahme bei den Cursor-Fällen (Mikrofon- und Erkennungs-Attrappe), EOL danach geprüft.
- Volle Prüfreihe auf GitHub (Lauf 53212204145, Stand 7447c27): grün. Davor war eine Schutzprobe rot, weil „Die Sonographie bitte rauslöschen.“ dort noch nicht als Streichbefehl eingetragen war; am Programm war nichts zu ändern.

## Nicht geprüft
- Echtes Word, echter CAS-Brief, echte EXE mit Befund aus CAS: Abnahme am Testpatienten 451898.
- Laufende Übung: erst nach dem Einspielen.

## Wie es weitergeht (eingereiht)
- Übung: `kaiscribe-nachdiktat-mamma-dexa-n1-einspielen`, nach `kaiscribe-uebung-0101-einspielen`.
- Ordi: `kaiscribe-nachdiktat-mamma-dexa-n1-ordi`, frühestens Samstag 09.01.2027, nach grüner Abnahme.

## Abschluss
Nachdiktieren aus der Vidierliste ist jetzt auch für Mammographie, Brust-Ultraschall und Knochendichte gebaut und an erfundenen Befunden geprüft. In der Übung ist es noch nicht; das Einspielen ist eingereiht.
Ausprobieren: Dann kommt ein eigener Tag mit acht Beispielfällen. Fall öffnen, der Befund steht schon da, nur die Änderung diktieren, zum Beispiel eine neue Läsion mit Größe oder „Die Sonographie streichen“.
Brust: BI-RADS und ACR ändern sich nur, wenn du sie diktierst oder auswählst. Kommt ein verdächtiger Befund dazu, wird der alte BI-RADS geleert und unten steht ein Hinweis.
Knochendichte: Messwerte, T- und Z-Werte, TBS, FRAX, Verlauf, Tabellen und Bilder bleiben gesperrt. Ändern lassen sich nur die Beurteilung und ein Zusatz; passt dein Diktat nicht zu den Werten, ändert sich nichts und unten steht ein Hinweis.
Ordi: frühestens Samstag, 09.01., und erst nach bestandener Prüfung am Testpatienten.
