# kaiscribe-rh43-uebung-3-35-60-mac – Übungs-Programm einspielen, Gate grün, Übung „Heute live“ 3.35.60, Browser-Check (MAC)

Von `kaiscribe-rh43-tausch-3-35-60` (Bericht `docs/einspielen/rh43_tausch_3_35_60/BERICHT.md`). Muss am **Mac** laufen:
`vm_uebung.py einspielen`/`auffrischen` bauen die Web-App (npm/vite) – am Hetzner gibt es kein `node_modules` und keinen Build.

Warum: Cron dca0d148f07b (Übung auffrischen, 05:45/20:45) ist rot, weil `prog\befund_kette.py`/`prog\paritaet.py` auf der VM
noch VOR dd4b77e sind (IB-Lab-Seitenbeleg, 20261215 RH76/RH82 Hüft-TEP + HIPPO „rechts“; Rotbefund 2 aus
`docs/einspielen/rh43_einspielen/BERICHT.md`). `auffrischen` lädt `prog` NICHT hoch – nur `einspielen` tut das.

**Zeitfenster:** nicht parallel zu einem Cron-`auffrischen` (Start 05:45 und 20:45, Dauer bis ~45 min) → nicht zwischen
05:40–06:35 und 20:40–21:35 starten. Nur ein Lauf auf der VM gleichzeitig.

1. `python3 tools/uebung/vm_uebung.py einspielen` (Gate mit dem neuen Paket ist Pflicht; rot → nichts eingespielt, Ursache
   klären: zuerst VM-`prog` gegen origin/main vergleichen). Danach `python3 tools/uebung/vm_uebung.py paritaet --tag 20261215`
   → GRUEN belegen (RH76/RH82 ohne „Seite weder in der CAS-Leistung noch im Diktat“).
2. `python3 tools/uebung/vm_uebung.py auffrischen` → „Heute live“ = 3.35.60 (= Release Latest; ist X: inzwischen 3.35.60, auch =
   Ordi). Gate am Ende grün.
3. Browser-Check der Übung: `tools/uebung/e2e_uebung_web.py --soll` gegen die Live-Übung (bzw. `--probe`), genau EIN Browser,
   stumm (`--mute-audio`), WebGL über GPU. RH43-Soll (Schulter bds + Knie bds je eigenes Ergebnis, kein „beidseits“) grün.

Den EXE-Tausch auf X: macht die Kette `kaiscribe-3-35-59-tausch-wiederholen-N` (Ziel 3.35.60) – hier NICHT tauschen.
VERBOTEN: CAS ändern, C-MOVE/C-GET/C-STORE, Header, Klicks an Befund-PCs. Keine Patiententexte in Commits/Berichten.
Antwort: keine eigene (Antwort-Adresse `keine`); Ergebnis nur im Bericht `docs/einspielen/rh43_tausch_3_35_60/UEBUNG_MAC.md`.
