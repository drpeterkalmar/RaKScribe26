# kaiscribe-geruest-n3 – Plaza-Mitlauf: Wochen-Auswertung, Bericht an Georg, Freigabe-Karte (ab Sa 19.12.2026)

Folge von `kaiscribe-geruest-n2` (Bericht `BERICHT-KAISCRIBE-GERUEST-N2.md`). Phase 2 von Georgs Gerüst (11.12.2026):
eine Woche (Mo 14.12. – Fr 18.12.) nur protokollieren, KEINE Wirkung im Befund. Kosten knapp halten (nur lesen + zählen).

## Was läuft
- VM: Aufgabe `\RaK\RaK Plaza-Mitlauf` (rakauto, Mo–Fr 06:45 bis 20:15, endet 19.12.), ris-mods `weiche/plaza_mitlauf.py`:
  nur C-FIND (Serien CR/DX des Tages) → `X:\KaiScribe\Daten\plaza\serien_<Tag>.json`, abends `auswertung_<Tag>.txt` je Gerät.
  Stand/Rückweg: `weiche_vm.py plaza_stand` / `plaza_aus` (Mac-peer-run, siehe docs/einspielen/geruest_n2/p2_auftrag.txt).
- KaiScribe ≥ 3.35.13: liest die Liste im Hintergrund, schreibt je Auftrag (offen/befund) eine Zeile nach
  `X:\KaiScribe\Daten\plaza\mitlauf_<Tag>.jsonl` (nur Regionen/Zahlen, kein Text), Logzeile `[PLAZA]`. Schalter `PLAZA_MITLAUF`.
- Bekannt (11.12.): Plaza liefert auf Serienebene weder Laterality noch StationName (0/314) → Seite nur aus der
  Serienbeschreibung, Gerät = Modalität (CR/DX). BodyPart in 256/314 Serien.

## Aufgaben
1. Über den Büro-PC (Ordi, nur lesen): je Tag `auswertung_<Tag>.txt` + Zähler aus `mitlauf_<Tag>.jsonl` (Zeilen, Aufträge,
   stimmt, nur_cas, nur_plaza, seite_anders, nicht_diktiert, Median Bild→Liste, Median Lesen ms, Anteil „keine Serienliste“),
   `[PLAZA] … Fehler`-Zeilen im rakscribe.log zählen. Keine Nummern/Patientendaten hinaus.
2. Stichprobe der Abweichungen (nur_cas / nur_plaza / seite_anders): Ursache je Art (Region-Zuordnung in
   `source_code/plaza_mitlauf.py` zu grob? Leistung nicht durchgeführt? Serie unter anderer AccNo?). Zuordnungsfehler
   im Code beheben (Test `tests/offline/test_plaza_mitlauf.py`), echte Abweichungen nur zählen.
3. Bericht an Georg (kurz, Zahlen je Gerät, was ein Scharfschalten bringen würde, z. B. „Schulter nicht durchgeführt“
   automatisch erkennen) im Bericht `## Abschluss`. Danach EINE Kanban-Karte `--grund freigabe` (Peter/Georg) „Plaza-Mitlauf
   scharf schalten?“ mit den Zahlen. Ohne Freigabe bleibt alles nur Protokoll; Aufgabe auf der VM endet am 19.12. von selbst
   (bei Bedarf `plaza_start <Datum>` verlängern).
