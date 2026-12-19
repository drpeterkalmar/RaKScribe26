# kaiscribe-diagnose-beschreibung-n6-freigabe-mac – Freigabe 3.35.63 (Browser), Tausch auf X:, Übung (MAC)

Von `kaiscribe-diagnose-beschreibung-n6-einspielen` (Bericht `BERICHT-KAISCRIBE-DIAGNOSE-BESCHREIBUNG-N6-EINSPIELEN.md`, Details `docs/einspielen/n6_einspielen/`).
3.35.63 (= 3.35.62 + n6: Lymphknoten-Normalsatz, gesprochene Titel ohne Abschnitt, Gallenblasenkonkrement, Marken-Zeilen Becken/Hüfte/WS, Nervensono-Punkte) ist gebaut:
Release 3.35.63 (Commit 49ef343), `KaiScribe.exe` 57 789 574 B, SHA256 `1f8d0779a8411b274af32cf9e58d1b6876be689fac235db54e869fb744634b6f`.
VM-Probe a–d als Gast grün (4/4, 0 Traceback, X: unverändert). Ohne Freigabe-Beleg tauscht `vm_tausch.py` nicht.

1. `gh run list --workflow test-exe-windows.yml`: UI-Test zu 3.35.63 grün? Rot → Ursache beheben.
2. `python3 tools/uebung/freigabe.py pruefen` (Mac, ein Browser, stumm) am Tag-Stand (Commit 49ef343 bzw. späteres `tools/uebung` beachten:
   `freigabe.py ok 3.35.63 --commit 3.35.63` muss OK sein) → `docs/freigabe/3.35.63.json/.md`, `git add -f`, via `cj zusammenfuehren`.
3. Tausch: `vm_tausch.py exe 3.35.63 1f8d0779a8411b274af32cf9e58d1b6876be689fac235db54e869fb744634b6f <datei>` (EXE per `gh release download 3.35.63`).
   Fenster: WE ganztags, Mo–Do 20:15–06:20, Fr ab 13:30. X: steht auf 3.35.56, CASWS08 hält KaiScribe offen (Karte #859); die Kette
   `kaiscribe-3-35-59-tausch-wiederholen-7` zielt jetzt auf 3.35.63 (Nachtrag). Keine zweite Kette. Danach Rückweg-Test.
4. Übung gleiche Version: `vm_uebung.py einspielen` (Gate) → `auffrischen` (Heute live = 3.35.63).
VERBOTEN: CAS ändern, C-MOVE/C-GET/C-STORE, Header, Klicks an Befund-PCs. Keine Patiententexte in Commits/Berichten.
