# BERICHT kaiscribe-ergebnis-aufzaehlung-n1-einspielen (Sa 19.12.2026)

**Stand: 3.35.68 gebaut, Windows-UI-Test der EXE grün – aber Freigabe ROT, deshalb NICHT getauscht, Übung unverändert.** X: = 3.35.67 (Tausch-Kette Glied 14, 21:02).

## Was gelaufen ist
- Version 3.35.68 (= main f41890d inkl. Ergebnis-Aufzählung + RH76/RH83/RH85): Release-Build 50526264873 grün (`KaiScribe.exe` 57 836 887 B), Windows-UI-Test 50526458213 grün.
- `freigabe.py pruefen` (Lauf 21:40, Beleg `docs/freigabe/3.35.68.md`): Soll-Fälle EXE-Kette 301/301, Diagnose→Beschreibung, Fähigkeiten-Parität, Browser-Probe, Nur-Befund-Aufnahme, VM-Gate grün. **Zwei Rote:**
  1. **Browser-Soll bricht bei Fall 299 ab** (`NB-24-30-DIKTAT-BLEIBT`, danach `NB-OHNE-VORLAGE-DIKTAT-HINWEIS`; beide aus Nachtrag 9/10 von rh76-n1, Leistung „ohne Vorlage“): In der Übung erscheint die Nur-Befund-Zeile `.nb-tippen` nicht, weil `nbAn` (web_app/src/App.tsx:1387) `ueFall.geruest_normal` verlangt – ohne Vorlage gibt es keins. Die ersten 298 Browser-Fälle (inkl. aller neuen RH72/RH78/RH76/RH83/RH85) waren grün. Reproduzierbar mit `e2e_uebung_web.py --soll --soll-fall NB-24-30-DIKTAT-BLEIBT`.
  2. **Qualitäts-Gate** `ub:20261209-RH57_rg_3`: Gutachter „schlechter – B nummeriert nicht“. Ursache vermutlich veraltete Referenz: seit RH43 (3.35.67) hat jede Untersuchung ihr eigenes Ergebnis (Knie 1 Punkt, Ganzbein 1 Punkt), die Referenz kennt noch die gemeinsame Nummerierung 1./2.; die festen Prüfungen sind alle grün (`ergebnis_nummeriert` True). Nicht durch die Aufzählung verursacht.
- Nebenbei: Browser-Soll-Zeitlimit in `freigabe.py` von 1500 auf 3000 s (301 Fälle; erster Lauf scheiterte am Limit).
- Nicht gemacht (wegen rot): VM-Probe RH72/RH78, Tausch X:, Übung „Heute live“. Die laufenden Parallel-Jobs (rh76-n1, uebung-korrekturen-1912-n1) haben seither weiter auf main gepusht (u. a. kp-Aufzählung) – eine neue Version muss sie ohnehin einschließen.

## Folgejob
`kaiscribe-ergebnis-aufzaehlung-n2-einspielen`: beide Roten beheben, neue Version nach aktuellem main, Freigabe, VM-Probe, Tausch, Übung.

## Abschluss
Die Ergebnis-Aufzählung (Diktat „in einer Wurst“ wird im Ergebnis zu 1. 2. 3.) ist als Version 3.35.68 gebaut und der Windows-Test ist grün. In die Ordi und in die Übung ist sie noch nicht: zwei Prüfungen waren rot (die Übung zeigt Fälle ohne Vorlage nicht an; eine Referenz im Qualitätstest ist veraltet). Ein Folgeauftrag behebt das und spielt sie ein, die Ordi bleibt solange auf 3.35.67.
