# kaiscribe-rh59-punkt-senf-kopplung-n1-herkunft – RH59 (16.12.) Lauf-Protokoll lesen, Freigabe der Fix-Version, Übung

Folge von `kaiscribe-rh59-punkt-senf-kopplung-n1` (Bericht `BERICHT-KAISCRIBE-RH59-PUNKT-SENF-KOPPLUNG-N1.md`). Die Fixes
(angeklebtes „…punkt“, „Sto sehr durchbaut“ → „knöchern durchbaut“, Fuß-Kopplung bei Arthrodese) sind auf main
(Version siehe Bericht, ≥ 3.35.37). Ist main inzwischen höher: die aktuelle main-Version nehmen, nie zurück.

**ZEIT:** frühestens **17.12.2026 20:15** (VM-/Log-Zugriff laut Georgs Auftrag erst ab 20:15). Ordi-Tausch nur außerhalb
06:30–20:10, nur mit grünem Beleg, nie während eines Diktats.

## Ablauf
1. **Herkunft nachlesen (nur lesen, ohne Patientendaten):**
   `python3 tools/vm/x_lauf_hetzner.py 'C:\RaK\einrichtung\frogdiag\rh_herkunft_diag.py' 20261216 59`
   (vorher `x_lauf_huelle.ps1` + `tools/vm/_diag/rh_herkunft_diag.py` nach `dexa-rakauto:C:/RaK/einrichtung/frogdiag/` kopieren;
   vom Mac: `x_lauf_mac.py tools/vm/_diag/rh_herkunft_diag.py 20261216 59`).
   - Frage 1 – „Gelenkspaltpunkt“: steht das angeklebte Wort schon im `stt_roh` (Transcribe 1 hat geklebt → der Fix in
     `stt_woerter` greift ab der neuen Version direkt nach der Spracherkennung) oder erst in `diktat`/`ergebnis_vorschlag`
     (dann hat ein späterer Schritt – Korrektur/Lektor – geklebt → dort zusätzlich `br.stt_woerter` bzw. Fix + Soll-Fall)?
     Steht „Sto sehr“ wirklich so im `stt_roh` (Verhörer-Regel 2026-12-17a passt)?
   - Frage 2 – „Zustand nach Arthrodese … Materialbruchs“: steht der Satz (Muster arthrodes/zugschraube/lockerungszeichen/
     materialbruch) im `stt_roh` → **diktiert**, kein Regelverstoß. Steht er NUR im `ergebnis_vorschlag` bzw. in der
     Senf-Ablage → Regelverstoß (Senf nie als Befundtext, nichts Erfundenes): Weg im Log suchen („Senf … übernehmen“,
     [NB]/[KOMPAKT]/[LEKTOR]-Zeilen), Ursache + Fix + Soll-Fall (Regel `kp-senf-nie-im-befund` bzw. neu für rg).
     Code-Stand 3.35.30 kennt im Nur-Befund-Weg (rg) Senf im Befund nur über „Senf <n> übernehmen“ – mit dem Senf-Wortlaut
     („MTP-I-Arthrodese … ohne Lockerungszeichen“); der Befund hatte einen anderen Wortlaut („Großzehengrundgelenks rechts“,
     „Materialbruchs“) → erwartet: diktiert.
2. **Freigabe-Beleg** `tools/uebung/freigabe.py pruefen` für die main-Version (Soll-Fälle inkl. `RH59-FUSS-ARTHRODESE-KOPPLUNG`,
   `RH59-FUSS-OHNE-ARTHRODESE`, Browser-Weg, VM-Gate) → `docs/freigabe/<version>.*` grün; Release per `build-exe.yml`.
   Hetzner hatte kein `node_modules` → `tsc`/`eslint` zuerst laufen lassen (CI-Lauf nach dem Push prüfen).
3. **Übung** „Morgen“ mit grünem Beleg auffrischen (`vm_uebung.py auffrischen`).
4. **Ordi:** bleibt bis zu Georgs Ok aus der Übung auf 3.35.34 (Regel aus kaiscribe-diagnose-beschreibung-n1-uebung: 3.35.35+
   erst nach Georgs Ok). Liegt das Ok vor: Tausch wie üblich (`vm_tausch.py exe`, Sicherung + Rückweg), außerhalb 06:30–20:10.
5. Bericht `BERICHT-KAISCRIBE-RH59-PUNKT-SENF-KOPPLUNG-N1-HERKUNFT.md`; `## Abschluss` kurz an Georg (ohne Patientendaten):
   woher „Gelenkspaltpunkt“ und der Arthrodese-Satz kamen, welche Version in Übung/Ordi läuft.
