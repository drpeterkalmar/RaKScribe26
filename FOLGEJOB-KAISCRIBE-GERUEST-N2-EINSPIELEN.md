# kaiscribe-geruest-n2-einspielen – 3.35.13 abnehmen + auf X: tauschen, Plaza-Skript nachladen (WE 12./13.12.2026)

Folge von `kaiscribe-geruest-n2` (Bericht `BERICHT-KAISCRIBE-GERUEST-N2.md`). Startet NACH
`kaiscribe-leere-seite-bitte-wenden-n1-einspielen` (Büro-PC belegt). Muss bis So 13.12. abends fertig sein, damit der
Plaza-Mitlauf ab Mo 14.12. eine volle Woche protokolliert (Code steckt erst in 3.35.13). Kosten knapp (< 2 $):
fertige Auftragstexte liegen bereit, nichts neu bauen.

## Stand
- Release 3.35.13 gebaut (GitHub, SHA `480e1f036e34230ba7ac0a70d3ce28da4b5ed988dc290de4b4ca050a7663f85a`),
  Windows-UI-Test grün. X: hat noch 3.35.11.
- Übung (Punkt 2) und Plaza-Code (Punkt 3) sind in main.

## Schritte
1. Abnahme als Gast-Kopie am Testpatienten 451898: `docs/einspielen/geruest_n2/a1_auftrag.txt` per
   `cd docs/einspielen/geruest_n2 && python3 run2.py a1` (schreibt `a1_antwort.txt`; Frist im Bash-Aufruf ≤ 10 min, bei
   längerem Lauf `ordi_run.py warte <run>` in Teilen). „KS3513 BELEGT/PETER“ → später erneut, nicht drängeln.
   Fälle GA/GR/GN + Regression W0, KG1, Mammo MC1; `[GERÜST]`-Logzeilen und Team-Zeile prüfen.
2. Nur wenn 1 grün: Tausch X: auf 3.35.13 nach Memory „Tausch-Abmelde-Ablauf“ (live SHA = getesteter SHA), Latest setzen.
3. Plaza-Skript nachladen (Gerät = Modalität) + Freitag 11.12. neu exportieren: `docs/einspielen/geruest_n2/p3_auftrag.txt`
   per Mac-peer-run (NICHT an Ordi, siehe `p1_ordi_fehlgeleitet.txt`).
4. Kosten je Befund aus nutzung (Tag vorher / nachher) in den Bericht; Übung RH57/RH9 kurz nachspielen (`tools/uebung/paritaet.py`).
5. Bericht `BERICHT-KAISCRIBE-GERUEST-N2-EINSPIELEN.md`. Danach läuft `kaiscribe-geruest-n3` (ab 19.12., schon eingereiht).
