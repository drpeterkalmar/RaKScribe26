# Folgeauftrag kaiscribe-seitenregel-n1-einspielen (Teil 2)

Herkunft: kaiscribe-seitenregel-n1 (Teil 1, 21.12.2026, Hetzner), Georg 21.12.2026 08:05 + Nachtrag Zwischenlösung 08:16.
Teil 1 hat gebaut und nach main gebracht: `source_code/seitenregel.py`, Schalter `nur_befund_regeln.json` → `seitenregel.modus`
(rg „aus“, kp „aus“), Prüfzeilen über `stt_risiko`/`schreibplatz.risiko`, 14 neue Soll-Fälle (`SEITE-*`), 6 Register-Regeln
(`seitenregel-*`), Gate `tests/offline/test_seitenregel.py`. Version: siehe Bericht `BERICHT-KAISCRIBE-SEITENREGEL-N1.md`.

## Auftrag
1. Einspielen nur im Fenster Mo–Do 20:15–06:20 (heute 21.12. frühestens 20:15), nur grüner, freigegebener Stand:
   `tools/uebung/freigabe.py pruefen` für die neue Version (alle Gates inkl. Browser-Soll und VM), Freigabe-Beleg je VERSION.
   Nichts abkürzen. Rückweg vorher sichern (laufende 3.35.73 bleibt als Rücktausch-Stand bereit).
2. Nachweis Schalter AUS = heutiger Ordi-Stand (Nachtrag Punkt 4): Soll gesamt grün (alle 403 alten Fälle unverändert,
   Teil 1 am Hetzner: 417/417 grün) UND Qualitäts-Gate ohne Verschlechterung gegen 3.35.73. Nur dann tauschen.
3. X:-Tausch wie gewohnt (vm.sh / kaiscribe_x_tauschen), Übung auf dieselbe Version, VM-Probe: ein rg-Fall
   „Kniegelenk re.“ + Diktat ohne Seite → Titel wie 3.35.73 („Kniegelenk rechts in 2 Ebenen“), d. h. Schalter wirkt nicht.
   Keine Klicks an Befund-PCs, CAS nur lesend, nichts an CAS ändern.
4. Karte #875 (Seite) eintragen: „Zwischenlösung: Seite immer diktieren; Umstellung nach Regelung der Leistungseingabe“ +
   Stand (Version, Schalter rg/kp aus, Stufen diktat/voll gebaut) + den Befund unten.
5. Meldung (erst wenn belegt live): an Georg/RaK Sonstiges – neue Version live, Seiten-Regel gebaut und AUS, Verhalten
   unverändert; Umschalten auf seine Ansage. Wichtig mitschicken: den Befund unten (Entscheidung nötig).

## Befund aus Teil 1 (Entscheidung nötig, steht auch im Bericht)
Der Nachtrag nimmt an, dass KaiScribe heute „nur die diktierte Seite“ nimmt. Das stimmt im Nur-Befund-/Kompakt-Weg NICHT:
das Gerüst setzt die Titel-Seite aus der CAS-Leistung (Diktat ohne Seite → „Kniegelenk rechts …“), und eine diktierte
andere Seite („Kniegelenk links.“ bei Leistung rechts) ändert den Titel heute nicht (bleibt „rechts“). Mit Schalter „aus“
bleibt genau das (Nachtrag Punkt 4: identisch). Georgs Zwischenlösung „nur die diktierte Seite gilt“ ist die Stufe
„diktat“ – sie braucht seine ausdrückliche Ansage (rg) bzw. Peters (kp): `seitenregel.modus.rg = "diktat"`.

## Lücken (nur am Büro-PC/Mac prüfbar)
- Browser-Soll der 14 neuen Fälle: 13 laufen nicht im Browser (`browser: false`, Stufe ≠ aus), SEITE-AUS-RG/KP-WIE-HEUTE
  laufen im Browser mit.
- tkinter-UI-Tests (test_import, *_ui) liefen am Hetzner nicht (kein tkinter); die Logik ist reines Python.
