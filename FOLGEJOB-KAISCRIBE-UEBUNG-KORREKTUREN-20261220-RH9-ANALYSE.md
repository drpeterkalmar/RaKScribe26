# Folgeauftrag kaiscribe-uebung-korrekturen-20261220-rh9-analyse (Georg 20.12.2026, nur lesen + Bericht)

Keine Code-/Regeländerung. Nur lesen: casdb SELECT (nur via `hermes peer vm`, siehe Notizen), Plaza-DB lesend, Wortlaut-
Jahresauswertung, Literatur. Ergebnisse maskiert, nur Zählungen. Bericht `BERICHT-KAISCRIBE-UEBUNG-KORREKTUREN-20261220-RH9-ANALYSE.md`,
Abschluss an Hermes. Kein Bildabruf, kein C-MOVE/C-GET/C-STORE, CAS nicht ändern.

1. **mm vs. cm (Nachtrag 6.2)**: (a) Anteil mm/cm je Untersuchungsart/Struktur (Läsionen, Gelenkspalten/Abstände, Organgrößen
   Leber/Milz/Niere, Mamma-Herde, LK, Gefäße) und je Arzt (rg/kp), CAS-Befunde 2026 + Wortlaut-Jahresauswertung.
   (b) Literatur mit Quelle: ACR BI-RADS, Fleischner, LI-RADS/TI-RADS, ESR/RSNA strukturierte Befundung, SI-Empfehlungen,
   Sono-Organgrößen-Lehrbücher. → 5–8 Zeilen Empfehlung je Bereich zur Entscheidung durch Georg.
2. **Seite bei seitlosen Leistungen (Nachtrag 14)**: (1) Häufigkeit 2026 je Kürzel (hü, hüop, alle seitlosen
   Extremitäten-/Gelenk-Leistungen) je Monat. (2) Trefferquote automatischer Quellen gegen die im Befund genannte Seite:
   Zuweisungstext/-diagnose im CAS-Auftrag, Vorbefund gleicher Region (eindeutige TEP-Seite), andere Leistungen desselben
   Besuchs, Senf-Vorschlag (nur Hinweis), IB-Lab-HIPPO-Bericht, DICOM SeriesDescription/Laterality aus Plaza-DB (nur messen).
   (3) MTD-Weg: kann die RT die Leistung auf hüpl/hüpr umstellen bzw. ein Seitenfeld setzen, wo im CAS-Ablauf, Tarif
   hüop vs. hüpl/hüpr, Klicks je Fall. (4) Empfehlung 5–8 Zeilen: harte Regel = Kette mit Quote ≥ 99 % oder MTD-Pflicht;
   Rest → Prüfzeile. Entscheidung Georg/Peter.
3. **BI-RADS-Fenster vorbelegen (Nachtrag 9B)**: nur Stand lesen – Schalter `birads_vorbelegen.txt` je Kürzel, Auslösungen seit
   18.12., Fehlbelegungen (vorbelegt ↔ gesetzt), 219-Fälle-Nachlauf (siehe Bericht birads-vorbelegen-rg-frei-n1: Gate rot,
   rg 3 Fehlbelegungen in 386 Fenstern). Nichts freischalten; Zweitbefunder-Fenster nie anfassen.
Arbeitsweise knapp (Kostenbremse 20.12.), keine Polling-Schleifen.
