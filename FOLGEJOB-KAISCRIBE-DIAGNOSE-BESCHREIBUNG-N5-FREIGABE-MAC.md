# kaiscribe-diagnose-beschreibung-n5-freigabe-mac – Freigabe 3.35.62 (Browser), Tausch auf X:, Übung (MAC)

Von `kaiscribe-diagnose-beschreibung-n5-einspielen` (Bericht `BERICHT-KAISCRIBE-DIAGNOSE-BESCHREIBUNG-N5-EINSPIELEN.md`, Details `docs/einspielen/n5_einspielen/`).
3.35.62 (= 3.35.61 + n5: Mammo gutartig ohne VB, Phlebo je Bein, Schilddrüse, Nervensono RH105, Abschnittswahl per Titel) ist gebaut:
Release 3.35.62, `KaiScribe.exe` 57 778 813 B, SHA256 `865382cc4a258c64925ed099107ef50cb5ed4167a7db0490d22cddcd8728a626`.
VM-Probe a–d als Gast grün (4/4, 0 Traceback, X: unverändert). Windows-UI-Test der EXE: Lauf nach dem Build (CI `test-exe-windows.yml`) – Ergebnis prüfen.
Es fehlt der Freigabe-Beleg (braucht Browser → am Hetzner nicht möglich). Ohne Beleg tauscht `vm_tausch.py` nicht.

1. `gh run list --workflow test-exe-windows.yml`: UI-Test zu 3.35.62 grün? Rot → Ursache beheben.
2. `python3 tools/uebung/freigabe.py pruefen` (Mac, ein Browser, stumm) am Tag-Stand von 3.35.62 (Tag/Commit 4e253f4; nach späteren Änderungen an `tools/uebung`
   Beleg am Tag-Stand: `freigabe.py ok 3.35.62 --commit 3.35.62` muss OK sein, siehe BERICHT N4-Einspielen) → `docs/freigabe/3.35.62.json/.md`, `git add -f`, via `cj zusammenfuehren`.
3. Tausch: `python3 tools/buero/vm_tausch.py exe 3.35.62 865382cc4a258c64925ed099107ef50cb5ed4167a7db0490d22cddcd8728a626 <datei>` (EXE per
   `gh release download 3.35.62 -R drpeterkalmar/RaKScribe26 -p KaiScribe.exe` in neuen leeren Ordner). Fenster: WE ganztags, Mo–Do 20:15–06:20, Fr ab 13:30; nie
   während eines Diktats. Stand 19.12. 03:54: X: = 3.35.56, `KS_TAUSCH=belegt` – CASWS08 hat KaiScribe offen (Karte #859). Die Kette
   `kaiscribe-3-35-59-tausch-wiederholen-6ff` zielt auf 3.35.62 (enthält 3.35.61) – keine zweite Kette. Danach Rückweg-Test (`vm_tausch.py zurueck`, wieder 3.35.62).
4. Übung gleiche Version: `vm_uebung.py einspielen` (Gate) → `auffrischen` (Heute live = 3.35.62).
5. Kontrolle am nächsten echten rg-Fall (nur lesen, `tools/vm/x_lauf_hetzner.py`): 0 Traceback.
VERBOTEN: CAS ändern, C-MOVE/C-GET/C-STORE, Header, Klicks an Befund-PCs. Keine Patiententexte in Commits/Berichten.
