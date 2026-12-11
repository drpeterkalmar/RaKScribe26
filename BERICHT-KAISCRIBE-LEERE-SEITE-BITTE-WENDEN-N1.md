# Bericht kaiscribe-leere-seite-bitte-wenden-n1 (11.12.2026)

Die Ursache liegt im Formatierer (ris-mods, RaK-Befund), nicht in KaiScribe. Ausführlicher Bericht: ris-mods
`BERICHT_kaiscribe_leere_seite_bitte_wenden_n1.md`, Einspiel-Auftrag `auftraege/kaiscribe_leere_seite_bitte_wenden_einspielen.md`.

- KaiScribe-Kompakt-Briefe von kp: nur 3 (09.12., RH 111/123/057). Leere Seite = RH 057 (Seite 1 mit 15,4 cm Leerraum, Mehrteiler-Kette),
  behoben seit RaK-Befund 2.5.43 (alle PCs seit 10.12. 20:12).
- Ursulas Konvention aus 6 ihrer kp-Briefe: `---bitte wenden---`, eigene Zeile im Text, fett, 11 pt, zentriert, Ende Seite 1.
  Unser Fußzeilen-Feld (seit 2.5.34) sah sie in CAS nicht.
- Fix: RaK-Befund **2.5.44 = ris-mods `ccc64e5`** (Textzeile wie Ursula, altes Feld weg, leere letzte Seite weg). Tests: Formatierer 61/61,
  Brücke 1386 ok; echtes Word auf der VM 19/19 (Nachbauten Zweiseiter, Dreiseiter, DEXA, Mammo+Sono, Nervensono, Einseiter, knapp, leere Seite).
- KaiScribe-EXE unverändert (Georgs 3.35.9 / Phlebo 3.35.10 nicht berührt). Einspielen + Pflichtlauf 451898: Folgejob
  `kaiscribe-leere-seite-bitte-wenden-n1-einspielen` nach `kaiscribe-phlebo-vorlage-n1-einspielen`.
- Arbeitsdateien: `~/cj/work/kaiscribe-leere-seite-bitte-wenden-n1/` (Leseskripte l1–l4, wrun.sh, Probe-Ausgabe, pdf/ = Nachbauten).

## Abschluss
Die leere Seite kam von einem Brief mit zwei Untersuchungen vom 09.12.: Seite 1 blieb halb leer. Das ist seit 10.12. abends behoben.
„Bitte wenden“ steht künftig genau wie bei Ursula als „---bitte wenden---“ fett und mittig am Ende von Seite 1, nur bei mehrseitigen Briefen.
Es gilt nach dem Einspielen mit Test am Testpatienten (heute Nacht oder am Wochenende, nach den KaiScribe-Updates), spätestens ab Montag 14.12.
