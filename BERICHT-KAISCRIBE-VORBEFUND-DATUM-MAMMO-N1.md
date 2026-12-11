# Bericht kaiscribe-vorbefund-datum-mammo-n1 (Fr 11.12.2026, 17:05–18:30) – Datum der Voruntersuchung + Mammo aus dem Vorbefund

Georg (Übung RH1, Tag 09.12., Mammo-Screening + US, Vorbefund 05.12.2024): „wenn ich sage im vergleich zur Voruntersuchung
befundänderung sollst das Datum der Voruntersuchung korrekt eintragen … Bei der Mamma kannst du dann den Vorbefund
übernehmen und jene Teile ändern die diktiert wurden“

## Abschluss
KaiScribe 3.35.9 ist gebaut und geprüft (alle Tests grün, Windows-Test 143 von 143).
Sagt man „im Vergleich zur Voruntersuchung …“ ohne Datum, setzt KaiScribe das Datum der passenden Voruntersuchung ein, z. B. „vom 05.12.2024“.
Das gilt für alle Untersuchungen. Ein diktiertes Datum bleibt immer.
Gibt es keine passende Voruntersuchung, rät KaiScribe nicht, sondern zeigt rot „Datum der Voruntersuchung bitte prüfen“.
Mammographie (rg): Der unauffällige Vorbefund ist der Ausgangstext. Nur die diktierten Teile werden ersetzt, das alte Vergleichsdatum wird das Datum des Vorbefunds.
ACR/BI-RADS kommen aus dem Vorbefund, wenn nicht diktiert. Die Übernahme steht immer rot mit „bitte prüfen“ da.
Peters Mammo-Maske (kp) bleibt unverändert.
In der Ordi und in der Übung kommt 3.35.9 heute nach dem Tausch von 3.35.8 (ab 20:15, Folgejob). Danach in der Übung „Heute live“ wählen.
Grenze: Bei mehreren Untersuchungen in einem Diktat bekommt nur die mit dem Vorbefund das Datum, die anderen die rote Zeile.

## Was gebaut ist (main f2a143f = 3.35.9, Commit 2f7e996)
- **`source_code/voruntersuchung.py`** (neu; Name nicht „vorbefund“, weil der IB-Lab-Abholer ein gleichnamiges Modul hat und
  `geruest.py` beide lädt – das machte `test_uebung_geruest` rot). Läuft deterministisch NACH der KI
  (`pipeline._vorbefund`, nach `ibl_anwenden`, vor Rho/Schluss/Prüfzeilen). Der Vorbefund geht nie an die KI.
  - Teil 1: „zur/zum/mit der/der Voruntersuchung|Voraufnahme|Vorbefund|Vormammographie“ ohne Datum → „… vom TT.MM.JJJJ“,
    auch KI-Platzhalter „vom [Datum]“. Nichts bei: diktiertem Datum/„vor 3 Jahren“, Verneinung („keine Voruntersuchung“,
    „Vergleich … nicht möglich“, „auswärtig“), ohne Bezug im Diktat (bit-gleich). Mehrzahl („den Voruntersuchungen“) →
    Prüfzeile. Zuordnung je Abschnitt: Vorbefund der Brücke = jüngster früherer Besuch mit derselben CAS-Leistung
    (`untersuchung` = Leistungstext) bzw. Mammo↔Mammo; Seite muss passen; genau EIN passender Abschnitt, sonst Prüfzeile.
    Auch im Restructure (nur Teil 1).
  - Teil 2 (nicht kp): Mammo-Vorbefund BI-RADS 1/2 und Brief = Doppelbefundung → je Feld (maske.zerlegen): nicht diktiert =
    Vorbefund wörtlich (Vergleichskopf → Datum des Vorbefunds, `vorschlag_mit_datum`), „unverändert“ = Vergleichssatz
    (`maske.vergleich`), diktiert = KI-Fassung. Ergebnis aus dem Vorbefund, außer diktiert/neues BI-RADS. ACR/BI-RADS
    diktiert gilt, sonst Vorbefund + „… aus dem Vorbefund vom … übernommen – bitte prüfen“. Kontrollsatz des Vorbefunds
    bleibt, wenn BI-RADS gleich und nichts zu Kontrolle diktiert; Gruß/Befunder/Sprachzeilen nie. Ohne Sono heute fällt der
    Sono-Teil weg. Vorbefund BI-RADS ≥3/0/unklar oder Brief ≠ Doppelbefundung → keine Übernahme, Prüfzeile. Immer Prüfzeile
    „Mammographie: Vorbefund vom … übernommen (…) – bitte prüfen“.
  - Senf/Vara kennt die Befundkette nicht: die Ausnahmen „auffälliger Senf“/„Vara ≥ 76“ gelten weiter nur in Kompakt (kp).
- **EXE**: `_pipeline_kontext(cas, ibl, auftrag)` → `vorbefund`, `leistungen`, `vorbefund_mammo = (Kürzel ≠ kp)`.
  `cas_auftrag.kontext_lesen` behält `kurz`/`mammo` des Vorbefunds. Mammo-Maske (kp, Vollansicht mit Maske) unverändert.
- **Nebenbefund 3.35.8** (behoben): Seit `_art_passt` (heute) galt die Leistung Mammasonographie bei einem Mammo-Befund mit
  diktierter Sono als „bestellt, aber nicht diktiert“ (Mammo-Vorlage = Röntgen). `cas_vorlagen._sono_im_befund`: Mammo-Abschnitt
  mit Sono-Wort im Diktat erledigt sie; ohne Sono bleibt die Prüfzeile.
- **Übung**: `uebung_dienst.befund` liest den Vorbefund des Falls aus `haus.json` (nur VM) und das Kürzel; `befund_kette`
  gibt beides an Fassungen, deren `Kontext` das Feld kennt (ältere Fassungen wie bisher).
- **Gates**: `tests/offline/test_vorbefund_datum.py` (45 Prüfungen, in test.yml), `test_cas_kontext` Datenschutz-Wächter von
  „pipeline.py enthält nie ‚vorbefund‘“ auf „die Funktionen vor/bei der KI kennen ihn nicht + kein Prompt enthält ihn“
  umgestellt, Regel-Register neu `vorbefund-datum`, `vorbefund-mammo-uebernahme`, `mammo-sono-im-befund` (Quelle Georg
  11.12.2026), build-exe `--hidden-import=voruntersuchung`, Abnahme-Fall **V1** in `tools/buero/abend_abnahme.py`.

## Belege
- Mac (Python 3.12 mit tkinter): alle test.yml-Gates wie main; rot an beiden Ständen nur `test_sm_waechter_absturz`,
  `test_maske_ablauf`, `test_live_anzeige_aus` (Mac-Eigenheiten, auf GitHub grün). GitHub „Tests“ auf f2a143f grün.
- Release **3.35.9**: KaiScribe.exe 57.072.342 B, SHA256 `f59681843168c23f0f5a8a16153b7bbb4bd24a890a732b8116db709a7514df00`,
  Windows UI-Test (EXE) **143/143**. „Latest“ bewusst wieder auf **3.35.8** gesetzt: die Übung nimmt „Latest“ als „Heute live“,
  und n2 tauscht heute 3.35.8 – sonst hätte die Übung 3.35.9 als live gezeigt, während die Ordi 3.35.8 hat.

## Offen
- Folgejob `kaiscribe-vorbefund-datum-mammo-n1-einspielen` (nach n2): Gast-Abnahme 451898 (W0 W1 W2 S1 V1), Tausch 3.35.9 ab
  20:15, dann „Latest“ = 3.35.9, Übung auffrischen + Dienst-Neustart, Georgs RH1 (09.12.) per Text-Diktat nachstellen,
  Abschlussmeldung an Georg. Brief: `FOLGEJOB-KAISCRIBE-VORBEFUND-DATUM-MAMMO-N1-EINSPIELEN.md`.
- Kanban **#770**: Brücke liefert nur EINEN Vorbefund → Datum je Leistung für Kombi-Diktate (casdb, nur SELECT).
- Nicht live gemessen: echte KI-Ausgabe für Mammo mit Vorbefund (Feldnamen „Inspektion und Palpation:/Mammographie:/
  Sonographie:“ wie Vorlage angenommen); das zeigt die RH1-Nachstellung im Folgejob.
