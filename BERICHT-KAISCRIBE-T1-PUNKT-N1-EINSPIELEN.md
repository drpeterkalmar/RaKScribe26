# Bericht kaiscribe-t1-punkt-n1-einspielen (Di 15.12.2026 ~14:10) – NICHT eingespielt

## Abschluss
Noch nicht getauscht: Auf X: läuft weiter 3.35.19, „Punkt“ → „.“ ist noch nicht live.
Grund: Dieser Lauf durfte als Parallel-Spur keinen Browser starten (Mac 8 GB, zwei Jobs gleichzeitig), die Freigabe-Prüfung
und die Probe mit echter Aufnahme brauchen aber Browser. Ohne grünen Freigabe-Beleg wird nie getauscht (Georgs Regel).
Geprüft ohne Browser: Soll-Fälle der EXE-Kette 57/57 grün, X: gelesen. Es wurde nichts verändert.
Ein Folgejob (Schwer-Spur, nur 3.35.25 statt 3.35.24) macht Prüfung, Tausch und Abnahme, sobald der Mac frei ist.

## Belegt
- `soll_faelle.py` (3.35.25): 57/57 grün, Regeln ohne Soll-Fall 0.
- `vm_tausch.py lage` 14:11: X: KaiScribe.exe 57281593 B, 15.12. 03:25, sha 838d0ad02606 (= 3.35.19, 32 Sicherungen, Rückweg
  nähme `…vor3.35.19-20261215-032530.alt`). Wächter: CASWS08/CASWS10 3.35.19 laufen; CASWS14/RAKCLIENT04 beendet.
  Ruhe: jüngste Ablage vor 7 min (Diktat-Ordner), Brücke XQ ablage.kaiscribe_block=True (beim Tausch beachten).

## Offen (Folgejob `kaiscribe-t1-punkt-n1-einspielen-n2`)
1. `freigabe.py pruefen` für 3.35.25 (Browser-Teile, VM-Gate) → `docs/freigabe/3.35.25.json` grün.
2. Release 3.35.25 (SHA256 b90f0416…facb, 57339396 B, UI-Test grün) mit `vm_tausch.py exe` tauschen, Rückweg `zurueck`.
3. Probe mit echter Aufnahme 451898 („… Skoliose Punkt. Kein Gleitwirbel Punkt“; „Punktion“/„am Punkt“ bleiben), sofort stornieren.
4. Log-Beleg kp-Fall LWS 15.12. vormittags (STT-Art, übernehmender Pfad), ohne Patientendaten.
5. Übung neu spiegeln (`vm_uebung.py auffrischen`) nur mit grünem Beleg; „Latest“ auf 3.35.25 nach Tausch.
