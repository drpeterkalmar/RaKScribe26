# BERICHT kaiscribe-senf-korrigieren-pruefzeile-n1-einspielen (So 20.12.2026, Hetzner-Teil)

Stand: **3.35.72 gebaut, Windows-UI-Test grün, noch NICHT getauscht.** Freigabe/Tausch/VM-Probe/Übung laufen im Mac-Folgejob `kaiscribe-senf-korrigieren-pruefzeile-n1-einspielen-mac` (Browser-Gates gehen am Hetzner nicht).

- 3.35.71 (main 9995ea1) gebaut, Windows-UI-Test rot: Erwartung „Leiste“ kannte das neue ⚠✕ (pruef_weg) nicht → Test nachgezogen (`tests/windows/exe_ui_test.py`), neue Version 3.35.72 (main 1f816df). 3.35.71 nicht verwenden.
- Build 3.35.72 grün, Windows UI-Test (Lauf 50652641975) grün. Enthält rh9 (80ceef4).
- Offen (im Folgejob): `freigabe.py pruefen`, Tausch X:, VM-Probe inkl. CAS-Auftrag „sofort angenommen“, Übung auffrischen, Abschlusstext.

## Abschluss
Die neue KaiScribe-Fassung 3.35.72 ist gebaut und der automatische Windows-Test ist grün. Der Tausch in die Ordi folgt noch heute Abend bzw. vor Montag 06:20 durch einen Folgeauftrag am Mac, weil dafür die Browser-Prüfungen nötig sind. Mit dabei: Senf/Punkt korrigieren, rote Prüfzeile erledigen, Vidierliste-Diktieren nimmt KaiScribe-Befunde sofort an, sowie die Lungen-/Emphysem-Korrekturen vom Übungslauf.
