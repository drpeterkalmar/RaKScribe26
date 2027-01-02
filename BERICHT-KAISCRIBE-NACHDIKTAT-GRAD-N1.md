# Grad beim Nachbefunden im Befund mitändern (ab 3.35.150, kaiscribe-nachdiktat-grad-n1, 02.01.2027)

Besteller: Georg Riegler (rg), 02.01.2027 07:05 „Ja so machen“. Auf main ab 3.35.150. **Noch nicht in der Übung, noch nicht in der Ordi.**

## Was jetzt gilt (nur rg, Schalter `nachdiktat_grad`, wirkt nur zusammen mit `nachdiktat`)
- Ändert ein Diktat den Grad einer Diagnose im Ergebnis, folgt der Grad ihrer Beschreibung im Befund. Das gilt für „Ersetze …“, „Korrigiere Punkt n …“, „Korrigiere …“ am Cursor und eine überdiktierte Markierung.
- Unten steht „Im Befund mitgeändert: „Mäßige …“ → „Geringe …““ statt der roten Zeile. „Rückgängig“ nimmt beide Änderungen zusammen zurück.
- Geändert wird nur, wenn genau ein Satz zu dieser Diagnose gehört (Untersuchung, Seite, Höhe, Kompartiment, Gelenk) und dort der bisherige Grad steht.
- Ist der Satz wörtlich der Hauswortlaut des alten Grades, kommt der Hauswortlaut des neuen: erst Georgs bestätigter Satz, sonst K&L-Tabelle bzw. Spondylose-Satz. Sonst wechselt nur das Gradwort („mäßige“ → „geringe“, „mäßiggradige“ → „geringgradige“).
- Ein Kellgren-Grad in der Klammer folgt (gering 2, mäßig 3, hochgradig 4). Bei „Korrigiere Punkt …“ ohne Klammer bleibt sie mit dem neuen Grad stehen.
- Maße, Winkel, Prozent, Seite und andere Diagnosen bleiben. Knochendichte und Brust sind ausgenommen.
- Mehrere passende Sätze, gemischte Grade in einem Satz, „mäßig- bis hochgradig“, kein Grad: nichts geändert, der bisherige Hinweis bleibt.
- Von Hand getippt oder nur im Befund geändert: nur Hinweis unten.

## Entscheidungen dazu
- Georgs Wortlautliste enthält bisher nur Sätze für „mäßig“. Für die anderen Grade gilt bei Arthrosen die K&L-Tabelle, sonst das Gradwort.
- Hatte die Diagnose vorher keinen Grad und kommt einer dazu, ändert sich im Befund nichts; weicht die Beschreibung ab, steht unten ein Hinweis.
- Zwei Sätze mit demselben Grad („Mäßige Gelenksspaltverschmälerung medial. Mäßige Osteophyten lateral.“) zu „Gonarthrose“ ohne Ortsangabe gelten als mehrere mögliche Sätze: Hinweis.

## Geprüft
- 24 neue Soll-Fälle `ND-GRAD-…` (Regel `nachdiktat-grad`), dazu `ND-ERSETZEN-GRAD` mit neuem Soll. Gegenprobe am alten Stand (ohne die zwei von Hand getippten): 18 von 23 rot, die übrigen fünf sind „nichts ändern“ bzw. „Rückgängig“. Alle 96 Fälle mit bestehendem Befund grün.
- 144 Proben (6 Diagnosen, alle Gradwechsel, 4 Diktatwege): nur Gradwörter ändern sich, ein Schritt zurück stellt alles her.
- EXE-Sitzung rechnet dasselbe wie die Übung, kp unverändert, Rückweg-Datei geprüft.
- Echter Browser auf GitHub (Lauf 53262418244): 25 von 25 richtig, samt Zeile unter dem Befund und EOL, in beiden Durchgängen.
- Volle Prüfreihe auf GitHub (Lauf 53262407636, Stand c8a5066): grün.

## Nicht geprüft
- Windows-Oberfläche der EXE: erst in der Freigabe.
- Laufende Übung mit dem echten Beispielfall vom 26.12. und EXE mit echtem Befund aus CAS: im Folgeauftrag bzw. in der Abnahme am Testpatienten.

## Rückweg
Ordi ohne neue EXE: `ordi_funktionen.json` `{"rg": {"nachdiktat_grad": "aus"}}`, sonst Kürzel in `nur_befund_regeln.json` herausnehmen. Dann wieder nur die rote Prüfzeile.

## Wie es weitergeht
`kaiscribe-nachdiktat-grad-n1-einspielen` (eingereiht): FOLGEJOB-KAISCRIBE-NACHDIKTAT-GRAD-N1-EINSPIELEN.md.

## Abschluss
Änderst du beim Nachdiktieren den Grad im Ergebnis, ändert KaiScribe ihn jetzt auch in der passenden Beschreibung im Befund. Unten steht „Im Befund mitgeändert: …“, „Rückgängig“ nimmt beides zurück; ist es unklar, bleibt der Befund gleich und du bekommst einen Hinweis.
Geprüft an 25 erfundenen Befunden im Browser, auch beidseits, Wirbelsäule und Leber, alle richtig.
In der Übung ist es noch nicht: Das Einspielen ist eingereiht und kommt nach den zwei Einspielungen davor.
In die Ordi kommt es mit dem Tausch 04.–06.01., falls bis dahin freigegeben; nutzbar dort, sobald das Nachdiktieren aus der Vidierliste am Testpatienten abgenommen und eingeschaltet ist.
