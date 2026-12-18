# kaiscribe-kp-evolution-kompakt-n1-einspielen – Kompakt (kp) mit gemeinsamer Befund-Kette in die Ordi

Von `kaiscribe-kp-evolution-kompakt-n1` (Do 18.12.2026, Bericht `BERICHT-KAISCRIBE-KP-EVOLUTION-KOMPAKT-N1.md`, Code auf main).
Peter 18.12.: „kp bitte auch an der kaiscribe evolution teilhaben lassen“ → stehende Regel: alle Gates grün → nächstes Einspielfenster
(Mo–Do 20:15–06:20, Fr ab 13:30, WE; 06:30–20:10 nie).

Offline schon grün (Hetzner, 18.12.): Soll-Fälle 199/199 (inkl. KP-KETTE-*, RH43-KP-AN), test_soll_faelle, Regel-Register,
Qualitäts-Gate (0 rot), Fähigkeiten-Parität, test_kompakt, test_kompakt_ui, test_nur_befund(_exe/_exe_ui), Paritäts-Ausgabe.

## Ablauf (wie `FOLGEJOB-KAISCRIBE-RH43-ERGEBNIS-JE-UNTERSUCHUNG-N1-EINSPIELEN.md`)
1. Version erst jetzt vergeben (nächste 3.35.x nach dem dann aktuellen main), Release-EXE über CI bauen; `test_uebung_paritaet.py`
   (am Hetzner > 2 min, dort nicht gelaufen) in der CI grün.
2. Windows-UI-Test der EXE inkl. Kompakt-Fall K grün.
3. VM-Probe mit genau dieser EXE, Kompakt-Ansicht, Kürzel kp, Testpatient 451898 (nie vidieren, Testeinträge sofort stornieren):
   a) RH43 nachgestellt (Schulter bds + Knie bds, Diktat aus Soll-Fall `RH43-KP-AN`): je Untersuchung eigenes Ergebnis,
      eine Leerzeile zwischen den Untersuchungen; b) Mammo unauffällig (`KP-KETTE-MAMMO-UNAUFFAELLIG`): Vorbefund wörtlich + rote
      Prüfzeile, keine Maske; c) Fall mit auffälligem Vorschlag (`KP-KETTE-VORSCHLAG-*`): markierter Vorschlag im Abschnitt, Wort
      „Senf“ nie sichtbar; d) Diktat mit Sprachbefehlen (`KP-KETTE-BEFEHLE`). rg-Soll-Fälle unverändert grün.
   Zusätzlich Messung (falls im Erstlauf ohne Zahl): `~/cj/work/kaiscribe-kp-evolution-kompakt-n1/vm/kp_mess.py` auf der VM in
   `C:\RaK\tmp\kpevo` (Gerüste 3.35.60/3.35.99 für 14.–18.12. liegen dort) → Zahl in den Bericht.
4. Tausch X: mit Sicherung + getestetem Rückweg (`vm_tausch.py lage`), nur außerhalb der Ordi-Zeit, nie während eines Diktats,
   Büro-PC exklusiv. Übung gleiche Version.
5. Rückweg für kp ohne neue Version: in `nur_befund_regeln.json` `kompakt_kette.kuerzel = []` (Diktat wieder als Ergänzung +
   „Nach Diktat neu strukturieren“), `ergebnis_je_untersuchung`/`tagesliste_ordi` kp herausnehmen.

VERBOTEN wie immer: CAS ändern, C-MOVE/C-GET/C-STORE, Header, CAS-DB schreiben. Keine Patiententexte in Commits/Berichten.
Meldungsruhe: nichts selbst an Telegram; Zustellung übernimmt die Queue über den `## Abschluss`.
