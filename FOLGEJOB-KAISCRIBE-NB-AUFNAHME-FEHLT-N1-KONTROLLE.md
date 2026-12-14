# kaiscribe-nb-aufnahme-fehlt-n1-kontrolle – Läuft 3.35.18 an den Arzt-PCs? (Di 15.12.2026, nur lesen)

Von `kaiscribe-nb-aufnahme-fehlt-n1` (Bericht `docs/einspielen/nb_aufnahme_fehlt_n1/BERICHT.md`). Georg 14.12. 20:25:
„Wichtig ist das für morgen in der Ordi 3.35.16 funktioniert.“ → In der Nacht 15.12. 00:18 wurde X: auf **3.35.18**
umgestellt (enthält 3.35.16 + 3.35.17; sha256 `6ba7216684ae…`). Sicherung: `X:\KaiScribe\Programm\KaiScribe.exe.vor3.35.18-20261215-001816.alt` = 3.35.15.

> **MELDUNGSRUHE:** nichts selbst an Telegram. Nur lesen. Keine Patientendaten. 451898 nie vidieren.
> Büro-PC (CASWS14) ist aus → alles über die VM: `python3 tools/buero/vm_tausch.py lage` (rakauto, X:, nur lesen).

## Ablauf (frühestens 15.12. 09:30)
1. `date`. `python3 tools/buero/vm_tausch.py lage` → X: sha `6ba7216684ae`, Lebenszeichen je PC (`X:\KaiScribe\Daten\waechter\<PC>-<user>.json`).
   Erwartet: CASWS08, CASWS10, RAKCLIENT04 mit `version=3.35.18`, sobald dort CAS/KaiScribe heute gestartet wurde
   (`alter_min` klein). Ein PC noch 3.35.15 mit frischem Lebenszeichen = er läuft seit gestern durch → beim nächsten Start ok
   (der Wächter stellt sich bei neuer EXE selbst um); notieren, nicht eingreifen.
2. rakscribe.log auf X: (über die VM, nur Zählen, keine Inhalte): seit 06:30 Zeilen `[SM] Wächter-Prozess 3.35.18 gestartet`,
   `Traceback`/`EXCEPTION`/`WinError` (Anzahl + Kurztext ohne Befundtext), Zahl der Diktate (EOL/„An CAS übergeben“).
3. Bewertung:
   - grün: mind. ein Arzt-PC mit 3.35.18 und Diktaten, keine neuen Tracebacks → Kanban-Notiz #783/#785 „Ordi 3.35.18 läuft“.
   - rot (KaiScribe startet nicht / Traceback in jedem Diktat / Georg meldet Ausfall): **Rückweg** ist EIN Befehl
     `python3 tools/buero/vm_tausch.py zurueck --trotzdem` (tagsüber nur, wenn Peter oder Georg es sagt bzw. KaiScribe
     nachweislich nicht diktiert) → stellt 3.35.15 zurück; die PCs nehmen sie beim nächsten KaiScribe-Start.
     Sonst Kanban-Karte `peter --grund go` „Rückweg auf 3.35.15?“ mit Lagebild.
4. Bericht als Nachtrag in `docs/einspielen/nb_aufnahme_fehlt_n1/BERICHT.md` („Nachtrag Kontrolle“), Abschluss ≤ 6 Zeilen.

Hinweis: In der EXE gibt es die Nur-Befund-Ansicht noch nicht (Folgejob nach Georgs Ok #785). In der Ordi diktiert rg also wie
bisher (Diktatfenster + Befund); neu in der EXE ist nur der #699-Fix (SpeechMagic-Fortsetzung, `sm_einfuegen.py`).
