# Bericht kaiscribe-uebung-korrekturen-20261220-rh9 (20.12.2026)

## Stand
Wiederaufnahme nach Kostenbremse. Der WIP des Vorlaufs wurde auf main gebracht, Rückschritte behoben, gegen alle Gates
geprüft und nach main zusammengeführt (cea8c70, 4 Commits).

Eingebaut (rg, Nur-Befund-Weg EXE + Übung):
- **Brief RH9 Emphysem**: „<Grad> Emphysem/Emphysemaspekt“ → Befund „<Grad>er Emphysemaspekt mit abgeflachtem Zwerchfell
  und erweitertem Retrosternalraum sowie vermehrter Lungentransparenz.“ (Retrosternalraum nur mit Seitbild im Titel),
  „Zwerchfell in normaler Lage“ raus, Ergebnis wie diktiert. RH9-Infiltrat + Steatose bleiben (Positiv-Soll).
- **Nachtrag 1 (RH10)**: Lungenbefund vor „Die übrigen Lungenfelder und Gefäßzeichnung …“; „Klammer auf/zu“ → „( )“
  (STT „kann man zu“), Bewertung „im Sinne/kompatibel mit/am ehesten“ → Befund Beschreibung, Ergebnis Kurzform + Bewertung.
- **Nachtrag 2/3/4 (RH12)**: Ansage-Regel (Teilregion/Untersuchung, wird nie geschrieben, freigegeben 20.12. 09:08),
  Pneumothorax bleibt im Thorax-Abschnitt samt Ergebnis-Punkt, Rippenfraktur → knöcherner Hemithorax.
- **STT (Nachtrag 7.2/8.2)**: echoarme/echoreich… klein + zusammen, „vaskulär ist das Zeichen“ → Vaskularisationszeichen,
  Fibrosdose/Fibrostose → Fibroostose.

Bewusst eingeschränkt (Gate-Schutz): Thorax-Lungen-Ordnung nur rg (kp-Kompakt-Soll unverändert); Bewertungs-Teilung nicht
bei „verdächtig/suspekt auf“ (Soll RH72); Laufsatz-Teilung RH20 gebaut, aber aus (`_LAUF_AN = False`, bricht RH78) → n2.

Register: Regeln `rh9-emphysem-beschreibung`, `rh9-ansage-teilregion`, `rh9-klammer-befehl` (nur_rg: kp nur mit Peters
Wort) + 5 Soll-Fälle (RH9 Emphysem/Infiltrat/Steatose, Emphysem gering/ausgeprägt, RH12 Pneumothorax-Kombi, RH10 Klammer).
Soll NSE-RH12-PNEUMOTHORAX (aus normalsatz-endgueltig-n1) nachgezogen: Lungenbefund vor „Die übrigen Lungenfelder“.

## Tests (Hetzner, nach letztem Rebase)
Soll-Fälle 370/370 grün · test_regel_register 0 Fehler · test_nur_befund 0 · test_qualitaet_gate 0 ·
test_normalsatz_endgueltig 0 · test_faehigkeiten_paritaet 0 (vor letztem Rebase). Kein Browser-/VM-Test (Hetzner).

## Offen → Folgeaufträge
- `FOLGEJOB-KAISCRIBE-UEBUNG-KORREKTUREN-20261220-RH9-N2.md`: Nachträge 5–15 (Nummerierung an der Wurzel + Gate RH20,
  Befundkonstanz/Vorbefund alle Arten, mm/cm-Gate, Senf+Nachdiktat verschmelzen, Pseudarthrose an Fraktursatz,
  Mamma-Sono-Punkte, Coxarthrose-Beschreibung + KL-Grad, RH23 TEP/Trochanter, Seite-Kette).
- `FOLGEJOB-KAISCRIBE-UEBUNG-KORREKTUREN-20261220-RH9-ANALYSE.md`: mm/cm-Analyse + Literatur, Seiten-Analyse (Nachtrag 14),
  BI-RADS-Vorbelegung Stand lesen.
- Einspielen: Nachtrag an den wartenden Job `kaiscribe-senf-korrigieren-pruefzeile-n1-einspielen` (main-Stand inkl. rh9,
  Übung gleiche Version).
Arbeitsdateien: `~/cj/work/kaiscribe-uebung-korrekturen-20261220-rh9/` (VM-Abgaben maskiert, Skripte).

## Abschluss
Georgs Rückmeldungen zu RH9, RH10 und RH12 sind eingebaut und auf main; alle Prüfungen sind grün (370 von 370 Soll-Fällen).
- Emphysem: Der Befund schreibt jetzt „Mäßiggradiger Emphysemaspekt mit abgeflachtem Zwerchfell und erweitertem Retrosternalraum sowie vermehrter Lungentransparenz“, mit dem diktierten Grad. Den Retrosternalraum gibt es nur bei einer Seitaufnahme.
- Lungenbefunde stehen vor „Die übrigen Lungenfelder …“. „Klammer auf/zu“ wird zu echten Klammern.
- Region ansagen („Knöcherner Hemithorax.“) wechselt den Abschnitt und wird nicht geschrieben. Der Pneumothorax steht jetzt im Thorax-Ergebnis.
- Die Sprachfehler „echo arme“, „vaskulär ist das Zeichen“ und „Fibrosdose“ werden richtig geschrieben.
- Eingespielt wird mit dem nächsten Einspiel-Job; die Übung bekommt dieselbe Version.
- Die Nachträge 5–15 sind noch offen und als eigener Folgeauftrag eingereiht: Nummerierung, Befundkonstanz/Vorbefund, mm/cm, Verschmelzen, KL-Grad, TEP, Seite. Die Analysen zu mm/cm, Seite und BI-RADS laufen als zweiter Folgeauftrag.
