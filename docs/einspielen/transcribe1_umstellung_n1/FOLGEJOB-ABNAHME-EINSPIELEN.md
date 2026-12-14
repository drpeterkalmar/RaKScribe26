# Folgeauftrag kaiscribe-transcribe1-umstellung-n2: 3.35.19 abnehmen und einspielen (Transcribe 1, kp + rg)

Grundlage: Brief kaiscribe-transcribe1-umstellung-n1 (/home/hermes/cj/briefs/kaiscribe-transcribe1-umstellung-n1--kaiscribe-transcribe1-umstellung-n1.md)
inkl. NACHTRAG Georg 14.12. 20:41: rg GLEICH wie kp auf transcribe1. Bericht n1: docs/einspielen/transcribe1_umstellung_n1/BERICHT.md.

## Lage (15.12. 00:45)
- Code fertig und auf main (89d1352), Version **3.35.19** (Schalter X:\KaiScribe\Daten\spracherkennung.json, Rückfall chirp_3,
  Spezialwortliste 300). Bau `build-exe.yml` für 3.35.19 um 00:4x gestartet (Helfer ~/cj/work/kaiscribe-transcribe1-umstellung/gh.py runs|run|release).
- Auf X: läuft seit 15.12. 00:18 **3.35.18** (Job kaiscribe-nb-aufnahme-fehlt-n1). Der Praxis-Fix-Zweig praxisfix-3.35.15-transcribe1
  ist damit überholt – NICHT einspielen (wäre ein Rückschritt).
- Büro-PC (CASWS14) ist aus → Abnahme und Tausch über die Automaten-VM: tools/buero/vm_tausch.py (lage | exe | zurueck),
  Schalter/Schlüssel: tools/transcribe1/schalter.py → tools/vm/transcribe1/t1_schalter_x.py.

## Schritte
1. Release 3.35.19 + „Windows UI-Test (EXE)“ grün? (gh.py runs / release 3.35.19 → SHA aus digest). Rot → beheben, neu bauen.
2. Freigabe-Beleg 3.35.19 wie gewohnt (Skill rakscribe26-pipeline, tools/uebung/freigabe.py) und Übung einspielen.
3. Gastkopie-Abnahme am Testpatienten 451898 über die VM, Vorlage docs/einspielen/transcribe1_umstellung_n1/a1_auftrag.txt
   (Version 3.35.19 statt 3.35.15, URL/BYTES/SHA aus dem Release, RAW = main). L1 J/kp, L2 T1W/kp, L3 Kompakt K1/kp, L4 T1L/rg,
   alle mit Schalter transcribe1. Dazu Teil 2: Rückfall (Kopie mit gestörtem Ort/Token → „[STT] transcribe1→chirp Grund …“,
   Diktat kommt an), rg zurück auf chirp ohne EXE-Tausch (nur Schalter-Datei der Kopie ändern → nächstes Diktat chirp_3).
   Einträge je Runde sofort stornieren, nie vidieren.
4. Grün → Feld „transcribe1“ im Praxis-Schlüssel auf X: prüfen (t1_schalter_x.py zeigen), Schalter X: kp=transcribe1,rg=transcribe1,
   dann `vm_tausch.py exe 3.35.19 <sha> <datei>` – nur außerhalb Mo–Fr 06:30–20:10. Verpasst → heute ab 20:10 (nicht --trotzdem).
   Rot → nicht einspielen, X: bleibt 3.35.18/Chirp, Kanban-Karte.
5. Einmal-Cron (Zustellung local) am ersten Echtbetrieb-Tag 12:30: t1_schalter_x.py protokoll → meldet nur bei 0 transcribe1-Zeilen
   oder Rückfällen > 20 %.
6. Ablauf „Georgs Ok → rg transcribe1“ / „Chirp zurück → Schalter des Absenders bzw. beider auf chirp“ in den Skill
   rakscribe26-pipeline (Mac-Spiegel ist am Hetzner nur lesbar → per Mac-peer-run oder als Kanban-Karte an Hermes).
7. Abschluss (≤4 Zeilen, RaK Senf): ab wann bei wem an, Abnahme, Zurückschalten, Wortlisten-Zahlen (85er 38,5 % / 300er 37,4 % /
   1000er 37,5 % WER an 51 echten Diktaten) und wie viele vorher falsch verstandene Wörter jetzt richtig kommen
   (phrases.json „transcribe1_fehlhoerer“ gegen Mitlauf-Paare auszählen, ohne neue Kosten).
