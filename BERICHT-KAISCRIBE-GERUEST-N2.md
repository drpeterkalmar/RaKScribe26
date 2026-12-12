# Bericht kaiscribe-geruest-n2 (12.12.2026)

## Erledigt
- **Version 3.35.13** (Gerüst vor dem Diktat + Plaza-Mitlauf) in main, EXE gebaut, Windows-UI-Test grün.
- **Übung gleich wie EXE** (Punkt 2): Vollansicht = Normal-Gerüst der Fassung, `/api/live` liefert grau/farbig aus
  `normalgeruest.live_stand` (keine eigene JS-Logik), Paritäts-Gate um GA/GR/GN erweitert. Browser-Check nur am Mac (offen).
- **Plaza-Mitlauf** (Punkt 3): `source_code/plaza_mitlauf.py` + VM-Aufgabe (nur C-FIND, Mo–Fr bis 19.12.), keine Wirkung
  im Befund. Befund 11.12.: Plaza liefert auf Serienebene keine Seite/kein Gerät → Gerät = Modalität.
- **CI repariert**: „Tests“ waren seit 11.12. rot (Brücken-Code fehlte in CI; danach Lint-Fehler `no-control-regex` in
  `web_app/src/App.tsx` aus diesem Job) – beides behoben.

## Offen → `FOLGEJOB-KAISCRIBE-GERUEST-N2-EINSPIELEN.md` (eingereiht nach dem laufenden Einspiel-Job)
- Abnahme 451898 (Gast-Kopie), Tausch X: 3.35.11 → 3.35.13, Plaza-Skript nachladen (`p3_auftrag.txt`), Kosten je Befund.
  Grund: Büro-PC gerade vom Job `kaiscribe-leere-seite-bitte-wenden-n1-einspielen` belegt; Kostenbremse dieses Laufs.
- Wochen-Auswertung Plaza: `FOLGEJOB-KAISCRIBE-GERUEST-N3-PLAZA-AUSWERTUNG.md` (ab Sa 19.12.).

## Abschluss
Das Normal-Gerüst vor dem Diktat ist fertig gebaut (Version 3.35.13) und hat den Windows-Test bestanden.
Die Übung zeigt jetzt dasselbe wie das Programm in der Ordi: rechts grau eingesetzt, diktierte Sätze farbig.
Der Plaza-Abgleich ist gebaut und schreibt ab Montag eine Woche lang nur mit, ohne den Befund zu ändern.
Noch nicht in der Ordi: Die Abnahme am Testpatienten und der Tausch laufen am Wochenende als eigener Schritt,
sobald der Büro-PC frei ist. Danach kommt am 19.12. die Wochen-Auswertung für Georg.
