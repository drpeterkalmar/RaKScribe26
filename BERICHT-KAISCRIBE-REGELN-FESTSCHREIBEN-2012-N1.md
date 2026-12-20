# Bericht kaiscribe-regeln-festschreiben-2012-n1 (Teil 1, Hetzner, 20.12.2026)

Stand: **KaiScribe 3.35.73** auf main (733e26b). Nichts eingespielt, nichts an Büro-PC/Befund-PCs (Teil 2).

## Erledigt
- **Inventar + Festschreibung** (7463c82): Georgs Dezember-Inventar `tests/regel_register/georg_dezember.json` (33 Regeln,
  fest/teil/offen/ablauf), Gate „keine Regel darf kippen“ `tools/uebung/festschreiben.py pruefen` (Soll-Fall nie gelöscht/
  abgeschwächt ohne Vermerk „Georg <Datum>“, Regel nie ohne Soll-Fall), Freigabe ruft es; Offline-Test `test_festschreibung.py` (CI).
  Nachgetragen: rh10-ergebnis-nur-diagnose, rh9-stt-nb-schreibweise + 6 Soll-Fälle.
- **Übungs-Neurechnung seit 03.12.** (a27f84b): Insuffizienzpunkt ganz, „Beurteilung: …“ (DEXA) nie verloren,
  Bandscheibenfach-Höhenminderung = Diagnose, Rest-Widerspruch Normalsatz → Prüfzeile; 8 Soll-Fälle rg+kp.
- **Nachtrag mm/cm (Georg 20.12. 17:57)** – Regel-ID **rh9-einheit-mm** (8eb2c2c, 3a51586):
  - `befund_regeln.einheiten_angleichen` / `einheiten_gemischt`; Schlussschritt in `normalgeruest.normalsatz_abgleich`
    (alle Ausgänge), Schalter `nur_befund_regeln.json → einheit_mm.kuerzel = [rg, kp]`.
  - Gemischt → alles mm (exakt ×10, Komma bleibt, x-Maße/Bereiche/„zwischen … und …“ mit). Nur eine Einheit → unverändert.
    cm/s, m/s, mmHg, mm Hg, cm², cm2, cm³, ml, ccm, °, % nie angefasst.
  - Hartes Gate: `soll_faelle.py` (Zeile „SOLL Längenmaße mm und cm gemischt = 0“) und `selbst_ueben.py` (`einheit_gemischt`).
    Bleibt trotz Umrechnung gemischt (unbekannte Schreibweise): rote Prüfzeile im Befund.
  - Prüffälle: RFS-RH17-EINHEIT-MM (14 mm + 1,1 cm → 14 mm + 11 mm), RFS-EINHEIT-NUR-CM (bleibt cm, kp),
    RFS-EINHEIT-CMS-NEBEN-MM (45 cm/s bleibt), RFS-EINHEIT-X-MASS (1,2 x 0,8 cm → 12 x 8 mm neben 5 mm);
    Offline-Test `tests/offline/test_einheit_mm.py` (13 Fälle, CI).
  - Zwei alte kp-Solls (NB-N9-ORGAN-NORMAL-WOERTLICH-KP, NB-N9-LK-REGION-WEICHTEIL-KP) hatten cm neben mm → auf mm gestellt,
    sonst wörtlich gleich geprüft, Vermerk „Georg 20.12.2026 17:57“.
- Normalsatz-Gate in `soll_faelle.py`: ein Rest-Widerspruch, den der Befund schon als Prüfzeile meldet (Fersensporn-Fälle,
  so gewollt seit a27f84b), zählt nicht mehr als rot.

## Prüfungen (Teil 1)
- Soll-Fälle voll: **388/388 grün**, Regeln ohne Soll-Fall 0, Normalsatz-Gate 0, Einheiten-Gate 0
  (Lauf in zwei Teilen, > 10 min am Hetzner; Ausgabe `~/cj/work/kaiscribe-regeln-festschreiben-2012-n1/soll_eh.txt`).
- Festschreibung GRÜN, Regel-Register 0 Fehler, befund_regeln_test (PY+TS 616/616), normalsatz_endgueltig/raus, nur_befund,
  geruest_unauffaellig, normalbefunde grün.

## Offen für Teil 2 (`kaiscribe-regeln-festschreiben-2012-n1-einspielen`, eingereiht, ordi+automaten-vm, ohne not-before – Sonntag)
- Einspielen 3.35.73 Ordi + Übung, Abnahme mm/cm in der Übungs-EXE-Kette, Meldung an Georg (Brief-Punkt 6),
  Cron-Vorschlag „selbst üben jede Nacht bis 27.12.“ (Brief-Punkt 5).
- Lücke: Gutachter-Quote vorher/nachher (Brief-Punkt 4) ist im Repo nicht als Zahl festgehalten; Teil 2 rechnet sie neu
  oder nennt sie offen.

## Abschluss
Die mm/cm-Regel ist jetzt fest eingebaut (Regel rh9-einheit-mm, Version 3.35.73).
Stehen in einem Befund mm und cm gemischt, wird alles in mm geschrieben (1,1 cm → 11 mm; 1,2 x 0,8 cm → 12 x 8 mm).
Steht nur cm drin, bleibt es cm. cm/s, mmHg, cm² und ml bleiben, wie sie sind.
Eine Version, in der ein Befund noch mm und cm gemischt hat, kommt nicht in die Ordi.
Alle 388 Prüffälle sind grün, darunter 4 neue für diese Regel.
Eingespielt wird im Folgeauftrag heute Abend. Danach kommt die Meldung an Georg.
