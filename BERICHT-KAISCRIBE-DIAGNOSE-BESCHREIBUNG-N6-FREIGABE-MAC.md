# kaiscribe-diagnose-beschreibung-n6-freigabe-mac (Sa 19.12.2026 06:51–08:45, Mac)

Auftrag `FOLGEJOB-KAISCRIBE-DIAGNOSE-BESCHREIBUNG-N6-FREIGABE-MAC.md`.

## 1. Windows-UI-Test der EXE – grün
`test-exe-windows.yml` Lauf 50449119290 (05:29 UTC) am Commit 49ef343 (= Tag 3.35.63): success.

## 2. Freigabe-Beleg 3.35.63 – grün, auf main (0df14c9)
`freigabe.py pruefen` am Stand c14b0b8 (seit Tag 3.35.63 keine Änderung in `tools/uebung`), ein Browser, stumm
(`--mute-audio`, `--use-angle=metal`): Soll-Fälle EXE-Kette 222/222, Browser 189/189, Diagnose→Beschreibung grün,
Parität Nur Befund grün, Qualitäts-Gate grün, Browser-Probe/Nur-Befund-Aufnahme grün, VM-Gate grün
(12 Tage, 1007/1007, Öffnen 2032/2032). `freigabe.py ok 3.35.63 --commit 3.35.63` → OK.
Hinweis: ein versehentlicher Start (`pruefen --help` startet die Prüfung) wurde nach 30 s gezielt per PID beendet, dann sauber neu.

## 3. Tausch auf X: – belegt
EXE `gh release download 3.35.63` (57 789 574 B, SHA = Soll 1f8d0779…). `vm_tausch.py exe 3.35.63 …` 07:39 (Samstag, Fenster offen):
Hochladen SHA gleich, dann `KS_TAUSCH=belegt` – X:\…\KaiScribe.exe nicht umbenennbar, Wächter `CASWS08 zustand=laeuft`.
X: unverändert **3.35.56** (sha e54c160ff885), Rückweg-Sicherung unverändert (37 Sicherungen). Rückweg-Test entfällt bis zum Tausch.
Kette: Nachtrag an `kaiscribe-3-35-59-tausch-wiederholen-7` (Server, queued): Ziel nur 3.35.63, Beleg auf main (0df14c9),
nach dem Tausch Rückweg-Test. Keine zweite Kette. Karte #859 (vorort) bleibt.

## 4. Übung – Heute live 3.35.63, Gate grün
- `vm_uebung.py einspielen` (07:45–08:05): Gate GRÜN (1007/1007, Öffnen 2032/2032, Soll 239/239); live = 3.35.63,
  älter 3.35.62/61/60/59/57 (3.35.56 entfernt).
- `vm_uebung.py auffrischen` (08:05–08:43): Gerüst mit Zeitbudget (28 Tage im nächsten Lauf), Gate GRÜN (1007/1007, Soll 239/239).

## Abschluss
3.35.63 ist freigegeben: 222 von 222 Sollfällen und 189 von 189 Browser-Fällen stimmen, die Übung läuft schon damit.
In der Ordi ist noch 3.35.56: Der Tausch ging nicht, weil KaiScribe an CASWS08 offen ist. Die Wiederholung tauscht automatisch, sobald es zu ist.
Neu in 3.35.63: Lymphknoten-Normalsatz, gesprochene Titel ohne Abschnitt, Gallenblasenkonkrement, Marken-Zeilen Becken/Hüfte/WS, Nervensono-Punkte.
👉 KaiScribe an CASWS08 schließen (Karte #859), bis Mo 21.12. 06:20
