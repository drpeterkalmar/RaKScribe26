# Bericht kaiscribe-knie-ganzbein-n1 – Übung wie in der Ordi (Georg 11.12.2026, Übung 09.12. RH57)

## Ursache RH57 (Knie re. mit Patella axial + Ganzbein mit LAMA)
- Die Übung hängte das Diktat als **Ergänzung** an das IB-Lab-Gerüst (`App.tsx` gab `geruest=false` fest). Darum standen die
  Knie-Sätze unter „## Ganzbeinaufnahme im Stand“, ein Knie-Abschnitt fehlte, Gonarthrose fehlte im Ergebnis.
  Die EXE baut in dieser Lage (unberührtes Gerüst, noch kein Diktat) einen NEUEN Befund (`_nur_geruest`) – jetzt auch die Übung.
- Rohe „## …“: Nach Ergänzung/Cursor blieb die Ansicht auf „Bearbeiten“. Fertiger Befund → Ansicht „Formatiert“ (fett).

## Gebaut (3.35.11, enthält 3.35.8–3.35.10)
- `befundfeld.geruest_erhalten`: neuer Teil ohne Gerüst-Gegenstück an seine Stelle der CAS-Reihenfolge → Knie VOR Ganzbein
  (EXE und Übung, gemeinsamer Code). Gerüst-Teile bleiben wörtlich.
- `pipeline._seite_hinweise`: misst IB Lab (LAMA) derselben Region genau eine Seite, entfällt „Seite weder … bitte prüfen“.
- Übung: Gerüst-Modus wie EXE, Titel fett, `spiegel.leistungen_bruecke` ohne stillen Rückfall (nur Brücken-Code),
  `roh.json` mit `db_leistungen`, `vm_uebung.py neu-spiegeln`.
- **Paritäts-Gate** `tools/uebung/paritaet.py` (Regel `uebung-paritaet-gate`): je Fall aller Übungstage Text-Diktat aus dem
  vidierten Befund durch Ordi-Kette (Brücke → cas_leistungen-Datei → cas_auftrag.Kanal, IB Lab frisch) und Übungs-Kette
  (Dienst.befund) → gleicher Befund; jede CAS-Leistung hat Abschnitt oder Prüfzeile. Rot = kein Einspielen
  (`vm_uebung.py einspielen` prüft vorher, `auffrischen` danach).
- Leitsatz (Georg) in `readme.md`, `tools/uebung/README.md`, Regel-Register `leitsatz-arzt-diktiert-nur-saetze`.

## Belege
- Mac (/usr/bin/python3): test_regel_register, test_schulter_ergebnis, test_uebung, test_uebung_geruest,
  test_uebung_befund_kette, test_uebung_paritaet (synthetisch), test_phlebo_vorlage, test_vorbefund_datum,
  befund_regeln_test grün; `uebung_test.mjs` 90/90.
- Rebase auf 3.35.10: Konflikt nur Regel-Register (beide Seiten neue Regeln) – zusammengeführt.

## Offen (Folgejob `kaiscribe-knie-ganzbein-n1-einspielen`, Brief `FOLGEJOB-KAISCRIBE-KNIE-GANZBEIN-N1-EINSPIELEN.md`)
- EXE-Release 3.35.11 bauen (build-exe) + Windows-UI-Test, „Latest“ erst nach dem Tausch.
- Alle Übungstage mit Brücken-Code neu erzeugen (`neu-spiegeln`) und Gate über ALLE Fälle auf der VM – Zahl der geprüften
  Fälle und Abweichungen erst dort; in diesem Lauf nicht gelaufen (Kostenbremse).
- Abnahme 451898 (W0 W1 W2 S1 V1 P1 P2 + neu KG1 Knie+Ganzbein), Tausch ab 20:15, Übung auffrischen, RH57 nachstellen.

## Abschluss
Die Übung rechnet jetzt wie die Ordi: Wenn nur das IB-Lab-Gerüst dasteht und du das Knie diktierst, baut KaiScribe einen
eigenen Abschnitt „Kniegelenk rechts in 2 Ebenen mit Patella axial“ VOR der Ganzbeinaufnahme, mit Normaltext und Gonarthrose
im Ergebnis. Überschriften erscheinen fett. Die Seite aus IB Lab (LAMA) gilt als Beleg – keine falsche Prüfzeile mehr.
Neu: Vor jedem Einspielen vergleicht ein Prüflauf alle Übungsfälle Ordi gegen Übung; jede Abweichung stoppt das Einspielen.
Dein Leitsatz steht als oberste Regel im Programm: Ihr diktiert Sätze und Ergebnisse, KaiScribe baut den Rest.
Gebaut als Version 3.35.11. Das Einspielen (Ordi + Übung, alle Übungstage neu, Prüflauf über alle Fälle) folgt heute Abend
bzw. am Wochenende als eigener Schritt; danach kommt die Zahl der geprüften Fälle.
