# kaiscribe-kp-evolution-freigabe-mac – Freigabe 3.35.61 (Browser), Tausch auf X:, Übung (MAC)

Von `kaiscribe-kp-evolution-kompakt-n1-einspielen` (Bericht `BERICHT-KAISCRIBE-KP-EVOLUTION-KOMPAKT-N1-EINSPIELEN.md`, Details `docs/einspielen/kp_evolution_einspielen/`).
3.35.61 (= 3.35.60 + Kompakt kp mit Befund-Kette) ist gebaut: Release 3.35.61, `KaiScribe.exe` 57 774 021 B, SHA256
`cba54892a99e5847a619e535a379dcc3385575199883280428ebabf8b5846436`; CI Tests grün (inkl. test_uebung_paritaet), Windows-UI-Test 159/159 (inkl. Fall K), VM-Probe kp grün.
Es fehlt der Freigabe-Beleg (braucht Browser → am Hetzner nicht möglich). Ohne Beleg tauscht `vm_tausch.py` nicht.

1. `python3 tools/uebung/freigabe.py pruefen` (Mac, ein Browser, stumm) → `docs/freigabe/3.35.61.json/.md`, `git add -f`, über `cj zusammenfuehren`.
   `freigabe.py ok 3.35.61 --commit 3.35.61` muss grün sein. Rot → Ursache beheben (nicht umgehen).
2. Tausch: `python3 tools/buero/vm_tausch.py exe 3.35.61 cba54892a99e5847a619e535a379dcc3385575199883280428ebabf8b5846436 <datei>`
   (EXE per `gh release download 3.35.61 -R drpeterkalmar/RaKScribe26 -p KaiScribe.exe` in neuen leeren Ordner). Fenster: Mo–Do 20:15–06:20, Fr ab 13:30, WE ganztags; nie
   während eines Diktats, nie hart beenden. Letzter Stand 19.12. 00:20: `KS_TAUSCH=belegt` – CASWS08 hat KaiScribe offen (Karte #859).
   Die Kette `kaiscribe-3-35-59-tausch-wiederholen-4` (Ziel 3.35.60) ist damit überholt: 3.35.61 enthält 3.35.60; nach der Freigabe nur auf 3.35.61 tauschen.
   Danach Rückweg-Test (`vm_tausch.py zurueck`, wieder 3.35.61, `docs/einspielen/tausch_1812_frueh/RUECKWEG.md`).
3. Übung gleiche Version: nach `kaiscribe-rh43-uebung-3-35-60-mac` `vm_uebung.py einspielen` (Gate) → `auffrischen` (Heute live = 3.35.61).
4. Kontrolle am nächsten echten kp-Fall (nur lesen, `tools/vm/x_lauf_hetzner.py`): Kompakt-Fenster, Ergebnis je Untersuchung. kp-Messung (Zahl vorher/nachher):
   `~/cj/work/kaiscribe-kp-evolution-kompakt-n1/vm/kp_mess.py` auf der VM in `C:\RaK\tmp\kpevo` → Zahl in `BERICHT.md` hier daneben.
Rückweg für kp ohne neue Version: `nur_befund_regeln.json` `kompakt_kette.kuerzel = []`, `ergebnis_je_untersuchung`/`tagesliste_ordi` kp herausnehmen.
VERBOTEN: CAS ändern, C-MOVE/C-GET/C-STORE, Header, Klicks an Befund-PCs. Keine Patiententexte in Commits/Berichten.
