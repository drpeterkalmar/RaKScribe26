# kaiscribe-rh43-tausch-3-35-60 – 3.35.60 (RH43 + 3.35.59) auf X: tauschen, Probe, Übung live

Von `kaiscribe-rh43-ergebnis-je-untersuchung-n1-einspielen` (Bericht `docs/einspielen/rh43_einspielen/BERICHT.md`).
Release 3.35.60 liegt bereit: `KaiScribe.exe` 57 758 998 B, SHA256 `006ce572365b0b40d6b2b4c3d1ca27c8961a7764dac5546a169dcb5a26444bb4` (Download: `gh release download 3.35.60 -R drpeterkalmar/RaKScribe26 -p KaiScribe.exe`
in einen neuen leeren Ordner, SHA prüfen). Freigabe-Beleg 3.35.60 + Windows-UI-Test 159/159 grün; `freigabe.py ok 3.35.60 --commit 3.35.60` muss grün sein.
X: = 3.35.56. Ist X: schon ≥ 3.35.60: nicht noch einmal tauschen, nur Probe/Übung/Kontrolle. Ist X: = 3.35.59 (Kette tausch-wiederholen):
trotzdem auf 3.35.60 tauschen (neuere EXE).

1. Tausch: `python3 tools/buero/vm_tausch.py exe 3.35.60 006ce572365b0b40d6b2b4c3d1ca27c8961a7764dac5546a169dcb5a26444bb4 <datei>` (Fr ab 20:10 / Wochenende ganztags; nie hart beenden).
   Bisher 18.12. 20:31–20:58 nur `KS_TAUSCH=belegt` (CASWS08 hat KaiScribe offen). Mehrfach versuchen (z. B. alle 10 min bis 06:30,
   Sa/So den ganzen Tag); bleibt es belegt: Kanban-Karte `kanban.py peter … --grund vorort --was "KaiScribe auf CASWS08 schließen"`
   (eine Karte), im Bericht eine Zeile „👉 …“. Rückweg testen (`vm_tausch.py zurueck`, dann wieder 3.35.60) wie in
   `docs/einspielen/tausch_1812_frueh/RUECKWEG.md`; SHA zurücklesen.
2. VM-Probe mit genau dieser EXE (Gast, nie CAS/vidieren; Muster `~/cj/work/kaiscribe-tausch-1812-frueh/gp.py`, `gp_lauf.ps1`),
   RH43 nachgestellt: Schulter bds + Knie bds, Diktat aus Soll-Fall `RH43-ERGEBNIS-JE-UNTERSUCHUNG`: je Untersuchung eigenes Ergebnis,
   kein „Schulter beidseits“/„Kniegelenk beidseits“ im Text, AC-Satz bei Schulter, Hinweisleiste je Abschnitt eine Zeile; kp unverändert
   (`RH43-KP-AUS`). Dazu einige rg-Fälle des Tages (Thorax, Knie, Hüfte …): 0 Traceback.
3. Übungs-Programm einspielen (Cron-Doktor 18.12. 21:45, Cron dca0d148f07b rot): `prog\befund_kette.py`/`prog\paritaet.py` auf der
   VM sind noch VOR dd4b77e (Gate-Ausgabe „RH76: Prüfzeilen“ ohne „nur EXE … nur Übung …“) → das nächtliche Gate bleibt rot
   (20261215 RH76/RH82, Hüft-TEP + HIPPO-Seite, genau Rotbefund 2 aus `docs/einspielen/rh43_einspielen/BERICHT.md`). `auffrischen`
   lädt `prog` NICHT hoch. Deshalb `python3 tools/uebung/vm_uebung.py einspielen` (Gate mit dem neuen Paket ist Pflicht; rot → kein
   Einspielen, dann Ursache klären), danach `vm_uebung.py paritaet --tag 20261215` → grün belegen. Unabhängig davon, ob der EXE-Tausch
   (Schritt 1) schon geklappt hat. Kein Lauf parallel zu einem Cron-`auffrischen` (05:45/20:45, Dauer bis ~45 min).
4. Übung live: `python3 tools/uebung/vm_uebung.py auffrischen` (Heute live = 3.35.60 = Ordi); Browser-Check der Übung am Mac
   (`e2e_uebung_web.py --soll` gegen die Live-Übung bzw. `--probe`, nur ein Browser, stumm).
5. Kontrolle am nächsten echten rg-Fall (Log nur lesen, `tools/vm/x_lauf_hetzner.py`).

VERBOTEN: CAS ändern, C-MOVE/C-GET/C-STORE, Header, Klicks an Befund-PCs. Keine Patiententexte in Commits/Berichten.
Antwort (RaK Sonstiges): live ja/nein mit Version; Ergebnis steht jetzt je Untersuchung, kein „bds“ im Text (nur rg).
