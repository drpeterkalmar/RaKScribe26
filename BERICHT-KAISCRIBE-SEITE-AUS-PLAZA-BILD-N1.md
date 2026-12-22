# Bericht kaiscribe-seite-aus-plaza-bild-n1 (Teil 1: Messen und Bauen, Hetzner, Di 22.12.2026)

**Stand: KaiScribe 3.35.77 und opus_senf 1.36.0 auf main. Noch nichts eingespielt, Stufe `bild` für rg und kp noch „aus“.
Einspielen: `kaiscribe-seite-aus-plaza-bild-n1-einspielen`, ab heute 20:15.**

## Messung (nur gelesen, vorhandene Senf-Bilder)
225 Untersuchungen vom 15. bis 21.12.2026 (ältere Bilder liegen nicht mehr vor). Gelesen wird die Bildbeschriftung R/L vor der
Maskierung, ohne Modell und ohne CAS-Seite/Diktat. „Sicher“ = auf jedem Bild der Region gelesen und alle gleich. Eine
Untersuchung mit zwei Regionen zählt je Region. Wahrheit = Seite im Befund (sonst Leistung, 2×).

| einseitige Regionen | n | sicher gelesen | davon richtig |
|---|---|---|---|
| **Multix** | 146 | 134 = 92 % | 133 = **99,3 %** |
| Hüfte / Knie / Schulter | 26 / 26 / 25 | 25 / 25 / 24 | alle |
| Hand / Ellbogen / Sprunggelenk | 23 / 5 / 13 | 21 / 5 / 13 | alle |
| Fuß | 28 | 21 | 20 |
| **Luminos** | 30 | 29 = 97 % | 29 = **100 %** |
| Hüfte / Knie / Schulter | 11 / 6 / 4 | 11 / 6 / 3 | alle |
| Hand / Fuß / Sprunggelenk | 3 / 4 / 2 | 3 / 4 / 2 | alle |

- Beide Geräte erfüllen die Bedingung (≥ 99 %). **Luminos steht nur auf 29 Fällen**: Schon ein Fehler wären 96,6 %. Multix liegt
  mit einem Fehler knapp über der Grenze. Deshalb nach dem Einschalten nachzählen (steht im Folgeauftrag).
- Die eine Abweichung (Multix, Fuß, 18.12., RH 29): Marker auf allen Bildern L, Leistung links, Sprunggelenk im selben Befund
  links, Text „Fuß rechts“. Wahrscheinlich ist der Befund falsch; sie zählt hier trotzdem als Fehler. Karte für Georg.
- Nicht sicher gelesen (13): Marker fehlt auf mindestens einem Bild oder die Bilder sind uneinig.
- **Grenze:** Bei beidseitigen Befunden (68 Regionen) zeigte das Bild 18× nur einen Marker. Er sagt dann nicht „einseitig“.
  Diese Fälle sind in den 99,3 % / 100 % nicht enthalten. Darum bleibt ein Beidseits-Titel unberührt, und die Seite kommt nur bei Hüfte (ab 2 Bildern),
  Schulter und Ellbogen allein aus dem Bild. Bei Hand, Fuß, Knie, Sprunggelenk nur zusammen mit Diktat oder Leistung.
- Zeitpunkt (122 Öffnungen): Die Seite war 117× schon da, wenn der Arzt den Fall öffnete (kp 79/83, rg 38/39).
- **Nicht gemessen:** die 84 Fälle mit falscher Leistungsseite, weil es dazu keine vorhandenen Bilder gibt und kein
  zusätzlicher Abruf erlaubt war. In der Stichprobe wich die Leistung nur 1× von 151 vom Befund ab, und zwar bei RH 29. Dass das Bild
  eine wirklich falsche Leistung aufdeckt, ist also nur mit Prüffällen belegt.

## Gebaut
- **Senf (opus_senf 1.36.0):** `bildseite` je Region (R/L/B/?) und `bildgeraet` in der Ablage. Kein zusätzlicher Abruf,
  das Modell sieht davon nichts; Regel „Marker nie für die Projektion“ bleibt.
- **KaiScribe (3.35.77):** Stufe `bild` in `source_code/seitenregel.py`, je Gerät abschaltbar (`seitenregel.bild_geraete`).
  1. Zwei von drei (Bild, Diktat, Leistung) einig: diese Seite gilt still in Titel und Standardsätzen.
  2. Diktat gegen Bild und Leistung, oder Bild gegen Leistung ohne diktierte Seite: rote Prüfzeile, nichts umgeschrieben.
  3. Nur die Leistung widerspricht: Notiz für den Schreibraum „Leistung links ≠ Bild/Diktat rechts – Leistung prüfen“.
  4. Leistung ohne Seite, nichts diktiert: Seite aus dem Bild (Grenze siehe oben), sonst wie bisher „Seite fehlt“.
  5. Kein sicherer Marker oder Senf noch nicht so weit: wie heute. KaiScribe wartet nie.
  6. Sono, Mammo, DEXA, Ganzbein, beidseits unberührt. Bei der Beckenübersicht zählt ein Befund der Gegenseite nicht als Seite.
- Je Punkt Prüffälle im Regel-Register (`seite-bild-*`).

## Geprüft
Offline am Hetzner: `test_seitenregel` 0 Fehler. Probe mit eingeschalteter Stufe (nicht committet): Festschreibung,
Fähigkeiten-Parität, `test_nur_befund`, `test_kombi_ein_titel` grün. In `test_seitenregel` sind dann genau die 4 Prüfungen rot, die „aus“
als Vorgabe erwarten; sie gehören beim Einschalten angepasst. Hier nicht prüfbar (kein tkinter/Browser): Oberflächen-Tests, EXE
und VM-Gate. `test_nur_befund_exe` war im früheren Lauf mit Stufe „aus“ grün, mit „bild“ hier nach 60 s abgebrochen. Beides im Folgeauftrag.

## Abschluss
Die Seite aus dem Bild ist fertig gebaut, aber noch nicht eingeschaltet. Das passiert heute ab 20:15 für Peter und Georg gleichzeitig, wenn die letzten Prüfungen grün sind.
Gemessen an 225 Untersuchungen vom 15. bis 21.12.:
Multix: R/L sicher lesbar in 92 %, davon richtig 99,3 % (133 von 134). Luminos: sicher lesbar in 97 %, davon richtig 100 %, aber nur 29 Fälle.
Dann gilt: Sind sich zwei von Bild, Diktat und Leistung einig, steht diese Seite still im Titel. Widerspricht dein Diktat beiden anderen, kommt eine rote Prüfzeile.
Ist kein Marker sicher lesbar, bleibt alles wie heute.
👉 Georg: Befund vom 18.12., RH 29 ansehen: Im Text steht „Fuß rechts“, Bilder und Leistung sagen links. Bis heute Abend.
