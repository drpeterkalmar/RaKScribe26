# sm-diktatnummer-unklar-n2 – SM-Fenster ohne Diktatnummer bei kp (Kanban #699, Fix-Job)

Folge von `sm-waechter-haenger-n1-kontrolle2` (Bericht `BERICHT-SM-WAECHTER-HAENGER-N1.md`, Abschnitt „Nachtrag Kontrolle 09.12.“).
Live 09.12. (KaiScribe 3.35.0, enthält den #699-Fix 3.33.19) an CASWS10/kp bis 11:34: **17 Diktate erkannt (13 Senf drin), 16× „Diktatnummer unklar – nichts eingefügt“, 0× „Nummer nachträglich bestimmt“**. Ziel war ≤ 2 je Kürzel und Tag. rg hatte am 09.12. bis dahin kein SM-Diktat.
Vergleich: kp 01.12. 67×, 03.12. 17×; rg 04.12. 23× (vor 3.33.19).

## Diagnose-Verteilung (wörtlich aus dem RL, Belege `~/cj/work/sm-waechter-haenger-n1-kontrolle2/k3_out.txt`)
- 12× `kein Startprozess (kp) in den 2 min davor erfasst; Takt bis 0.5 s` (einmal 0.6 s) → die Startwache sieht **gar keinen** neuen CASSpeechMagic-Startprozess. Der Takt ist also nicht die Ursache.
- 4× `letzter Startprozess (kp) 46–99 s vor dem Fenster, schon vergeben` → das Fenster kommt im selben Ablauf wie ein schon erkanntes Diktat (z. B. 10:53:12/10:53:20 ≈ 96 s nach dem Start von RH082 um 10:51). Wahrscheinlich wird dasselbe Diktat wieder geöffnet oder im laufenden SpeechMagic weitergeschaltet.
- Fensterdauer: 2, 3, 4 s (Durchblättern) bis 15–112 s (echte Diktate ohne Senf). 11 von 16 sind ≥ 17 s.
- Ketten: 10:49:51 → 10:50:44, 10:53:12 → 10:53:20, 11:21:07 → 11:21:25 → 11:22:57, 11:31:27 → :37 → :45 → 11:32:20. Das nächste Fenster kommt 0–8 s nach dem Schließen des vorigen.
  Hypothese: Peter schaltet innerhalb von SpeechMagic zum nächsten bzw. vorigen Diktat (oder öffnet aus der SM-eigenen Liste). Dann gibt es keinen neuen Startprozess mit -d/-n; die Befehlszeile des residenten CASSpeechMagic trägt die Nummer seines ERSTEN Diktats und ist zu Recht ausgeschlossen.

## Auftrag
1. Am Code (`source_code/sm_einfuegen.py`, `_neu`/`_kandidat`/`_nachtragen`/`_diagnose`/Startwache) und nur lesend über den Ordi-Hermes (RL gilt für alle PCs, Maskierung wie üblich) klären, woher die Nummer in diesen Fällen kommen kann. Kandidaten: Fenstertitel bzw. Felder des SM-Fensters nach dem Öffnen, die CasMed-/SpeechMagic-Brücke oder Dateien, die SpeechMagic beim Laden schreibt (z. B. im Diktat-Ordner M:\Diktate, Zeitstempel ≈ Fenster). Nie raten: lieber nichts einfügen als ins falsche Diktat.
2. Für „schon vergeben“: Wird dasselbe Fenster bzw. derselbe Prozess nach „Diktat geschlossen“ binnen kurzer Zeit erneut geöffnet und ist die Nummer **eindeutig** belegbar (gleicher Fenstertitel o. ä.), dann dieselbe Nummer weiter bedienen (Merker verhindert doppelt).
3. Fix + Offline-Tests (in test.yml), Version beim Zusammenführen. Einspielen Mo–Do ab 17:30 über `kaiscribe_x_tauschen.ps1` mit Rückweg. Abnahme am 451898 (kp + rg, auch Weiterschalten im SM), danach Live-Kontrolle am nächsten Ordi-Tag: unklar ≤ 2 je Kürzel und Tag, 0 Fehl-Einfügungen.
4. Kanban #699 mitführen und erst schließen, wenn das Ziel live erreicht ist.
Rahmen: Meldungsruhe, Hetzner-Nachtspur, keine Befundtexte/Namen.
