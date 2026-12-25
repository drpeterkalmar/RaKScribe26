# Wortlautliste: Sätze antippen statt Befehle (kaiscribe-wortlaut-antippen-n1, 25.12.2026)

**Noch nicht live.** Teil 1: gebaut, geprüft, auf main seit 3.35.87. Einspielen in Übung und Ordi samt Abnahme: gebündelt im wartenden Auftrag
`kaiscribe-ws-regionswort-ergebnis-n1-einspielen` (Nachtrag gesetzt, eigener Folgeauftrag zurückgezogen), frühestens 3.35.89 – in 3.35.87 fehlte dem
Windows-Bau ein Modul des ganzen Diktats. GitHub „Tests“ für 3.35.89: grün. Auftrag: Georg Riegler 25.12.2026 19:17–19:31.

## Bedienung
- Jede Zeile zeigt einen fertigen Satz: „Sag z. B.: Mäßiggradige Coxarthrose rechts.“ (alle 640 Befundzeilen, je einmal durch die Kette gerechnet).
- Fehlt Grad oder Seite im Diktat: „Grad und Seite fehlen – nochmal antippen“. Alte bestätigte Zeilen bleiben erhalten und zeigen denselben Hinweis.
- Nach dem Diktat stehen alle Normalsätze einzeln da, „bleibt“ oder durchgestrichen „fällt weg“. Ein Tipp schaltet um, ohne Aufnahme und ohne Bestätigung.
- Beschreibungs- oder Ergebnissatz antippen, neu sprechen: nur dieser Satz wird ersetzt.
- Bestätigen wie bisher durch die nächste Zeile. Grüne Zeilen bleiben änderbar und grün; der letzte Stand gilt.

## Was gemerkt wird
- Nur was der Arzt selbst umgeschaltet oder neu gesprochen hat, wird Regel: gleiche Untersuchung + gleiche Diagnose, jeder Grad, jede Seite.
- Neu gesprochene Sätze gelten nur, wo die Kette genau den ersetzten Satz wieder schreibt (gleicher Grad); die Seite kommt aus dem heutigen Diktat.
- Das Diktat gewinnt: Widerspricht ein anderer Befund, fällt der behaltene Satz. „Gelenkspalt normal weit“ neben Coxarthrose lässt sich nicht
  behalten; die Zeile sagt dann „Passt nicht zum Befund – bleibt draußen“.
- Zeilen ohne Grad/Seite werden noch keine Regel, außer es wurde darin etwas umgeschaltet.
- Weg in die Ordi: Nachtlauf (21:30) → `georg_wortlaute.json` → nächste Version. Nur rg; kp aus (Schalter `wortlaut_antippen` in `nur_befund_regeln.json`).
  Für kp ist damit auch der bisherige Weg der bestätigten Wortlaute aus (Datei war leer, also keine Änderung).

## Zwei Fehler der Kette (nur rg)
- „Streiche den CCD-Winkel“ ließ „Ist im Normbereich.“ stehen → der ganze Satz fällt.
- „Harmonische Kyphose der Brustwirbelsäule.“ neben Skoliose stand auch im Ergebnis → nur noch im Befund.

## Prüfungen
- Neuer Test `tests/offline/test_wortlaut_antippen.py`, 3 neue Soll-Fälle, 3 Regeln im Register; Soll-Fälle EXE-Kette alle grün,
  EXE ≡ Übung 323/323 (nach dem Zusammenführen mit 3.35.85). Browser-Probe der Übung (Befundfeld im Browser = Soll): 431 Prüfungen, 0 Fehler (vor dem Zusammenführen; die Freigabe in Teil 2 wiederholt sie).
- Browser-Probe Wortlautliste PC und Handy grün: umschalten, einen Satz neu, neu laden, bestätigen, grüne Zeile ändern. Das Kunst-Mikrofon der Probe
  wurde ersetzt (das von Chrome blieb bei der zweiten Aufnahme stumm, auch mit dem alten Stand).
- Alle übrigen Tests aus GitHub „Tests“ am Mac: rot sind `test_sm_waechter_absturz`, `test_maske_ablauf` und `test_live_anzeige_aus`;
  dieselben sind auch ohne diese Änderung rot.
- Nicht geprüft: Georgs echte Zeilen auf der Übungs-VM (in Teil 1 kein Zugriff).

## Rückweg
Nur Ordi/Kette: `wortlaut_antippen.kuerzel` leeren. Übung: `vm_uebung.py zurueck`; die neuen Felder in `rg.json` stören den alten Stand nicht.

## Abschluss
Noch nicht live, die Meldung „ab jetzt“ kommt nach dem Einspielen.
- In der Wortlautliste steht dann bei jeder Zeile ein fertiger Satz zum Nachsprechen, mit Grad und Seite.
- „Fällt weg“ änderst du mit einem Tipp auf den Satz. Passt ein anderer Satz nicht: antippen und nur diesen neu sprechen.
- Bestätigt wird wie bisher mit der nächsten Zeile. Deine Wahl gilt danach für die Diagnose bei jedem Grad und jeder Seite.
- Was nicht geht: einen Normalsatz behalten, der dem Befund klar widerspricht.
