# BERICHT kaiscribe-uebung-korrekturen-20261220-rh9-n2-einspielen (So 20.12.2026, Hetzner-Teil)

**Stand: 3.35.73 gebaut, Windows-UI-Test grün, Soll 403/403 grün. NICHT getauscht, Übung NICHT aufgefrischt** (beides braucht Browser-Freigabe am Mac).

- **Vorgänger-Prüfung:** `…-senf-korrigieren-pruefzeile-n1-einspielen-mac` hat 3.35.72 (Tag-Stand, vor 3.35.73 und vor rh9-n2) auf X: und in die Übung gebracht. rh9-n2 (78ce570) und rh9-einheit-mm (v3.35.73) stecken **nicht** darin: `git diff 3.35.72 HEAD` zeigt Änderungen in befund_regeln.py, normalgeruest.py, nur_befund.py, stt_risiko.py u. a.
- **Version:** VERSION stand auf main schon auf 3.35.73 (ohne Release, kein Tag); ich habe keine neue Nummer vergeben, sondern 3.35.73 aus main (676f653) gebaut (build-exe.yml, Lauf 50684286886 grün). Release 3.35.73: `KaiScribe.exe` 57 949 983 B, SHA256 `062e08b54a33120e3ae7c5c902aabf0dd41c1feb109d9768dc3a121d6534d3ab`.
- **Windows UI-Test (EXE)** Lauf 50684463985: grün.
- **Soll-Fälle** `tools/uebung/soll_faelle.py` (venv ~/cj/work/uebung-rh9-n2-einspielen/venv, Python 3.14 mit tkinter): **403/403 grün** (inkl. RH14-EINHEIT-VERMERK, RH23-SEITE-AUS-DIKTAT/-FEHLT, COX-ISG).
- Nicht ausgeführt (Hetzner: kein Browser): `freigabe.py` (Browser-Gates, VM-Gate), Tausch X: (`vm_tausch.py exe … 3.35.73`; Sperrzeit Mo–Fr 06:30–20:10, jetzt Sonntagabend frei), `vm_uebung.py auffrischen`, Übungs-Spiegel Vorbefund-Zählung je Art (RH14) – alles im Mac-Folgejob. Rückweg auf 3.35.72: `vm_tausch.py zurueck`.
- Hinweis: Workflow „Tests“ auf main war um 19:13 rot (nicht untersucht, kein Teil dieses Auftrags).
- Nichts an CAS geändert, keine Klicks an Befund-PCs, keine DICOM-Zugriffe.

## Abschluss
Die Korrekturen aus Georgs Übungslauf (Nachträge 5–15) stecken noch nicht in der Ordi: dort läuft 3.35.72. Die neue Fassung 3.35.73 ist gebaut, der automatische Windows-Test und alle 403 Soll-Fälle sind grün. Der Tausch auf X: und die Auffrischung der Übung fehlen noch, weil dafür die Browser-Prüfungen am Mac nötig sind – das muss ein Mac-Folgeauftrag noch vor Montag 06:30 erledigen.

👉 Mac-Folgejob „kaiscribe-uebung-korrekturen-20261220-rh9-n2-einspielen-mac“ starten (Freigabe 3.35.73, Tausch, Übung), bis Mo 21.12. 06:20.
