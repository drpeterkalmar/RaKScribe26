# Schluckakt: Satz-Bibliothek freigeschaltet (kaiscribe-schluckakt-frei-n1)

Stand 29.12.2026: gebaut, geprüft und auf main, Version @@VERSION@@. **Noch nicht in der Übung und nicht auf der Ordi.**
Freigabe: Georg Riegler, 29.12.2026, Karte #767 („a) passt, freischalten“). Die Wortlaute sind unverändert übernommen.
Einspielen und Beleg in der Übung: Nachtrag am Auftrag `kaiscribe-senf-ansage-prueffaelle-n1-einspielen` (heute Abend).

## Was jetzt gilt
- Diktiert der Arzt beim Schluckakt oder Breischluck eine der 24 Pathologien, steht der freigegebene Satz im Befund und die Kurzform im Ergebnis. Mehrere Pathologien gehen in einen Befund; ab zwei wird das Ergebnis nummeriert.
- Ein Schluckakt-Abschnitt mit Treffer entsteht ohne KI, nur aus Vorlage, Bibliothek und Diktat. Ohne Treffer läuft alles wie vorher.
- Die Bibliothek gilt für alle Kürzel. „Bild wie bei …“ im Ergebnis (Achalasie, Refluxoesophagitis) ist Georgs Regel vom 28.12. und wirkt nur in der Übung für rg.
- „Sonst unauffälliger Befund.“ wird nicht angehängt (nicht entschieden, wie im Auftrag).
- Web braucht keine Änderung: Dort gibt es für den Schluckakt nur die Vorlagenwahl.

## Erkennungsfehler, die vor dem Freischalten behoben sind
Der Stand vom 11.12. hätte diese Diktate als Befund eingesetzt (Prüfung vorher: 248 rote Fälle, jetzt 0):
- „Penetration und Aspiration nicht nachweisbar.“, „Verdacht auf Achalasie.“, „Zustand nach Zenker-Operation.“, „Bekannte Hiatushernie, unverändert.“
- Bei „Geringe Retention in den Valleculae beidseits.“ ging eine Angabe verloren.

Neue Grundregel: im Zweifel wörtlich. Verneintes, Fragliches, Früheres und Sätze mit einer Angabe, die die Bibliothek nicht unterbringt, bleiben so stehen, wie sie diktiert sind.

## Geprüft (nur erfundene Diktate)
- Alle 24 Pathologien in beiden Vorlagen, für rg in der Übung, kp in der Übung und kp auf dem Ordi-Weg.
- Zweifelsfälle: Text Zeichen für Zeichen gleich mit und ohne Bibliothek.
- Rückgängig, Streichen, Nachdiktat, mehrere Leistungen in einem Befund; Magen-Duodenum unverändert.
- Alle 1572 Soll-Fälle grün, davon 9 neue (`SKB-…`). Übrige Regionen damit unverändert.
- Fünf ältere Schluckakt-Soll-Fälle tragen jetzt den freigegebenen Wortlaut, mit Vermerk „Georg Riegler 29.12.2026“.
- 176 Offline-Tests: rot nur `test_ibl_altfall` und `test_untersuchungen_ruecklauf`, beide auch auf main ohne diese Änderung rot.

## Nicht geprüft
- Browser, Parität Übung/EXE und die volle Freigabe: laufen am Mac im Einspiel-Auftrag.
- Echte Aufnahme und Ordi (Testpatient).

## Bekannt
- Spasmus steht laut Freigabe **nach** dem Peristaltik-Satz. In der Übung nimmt die Widerspruchssperre „Die Oesophagusperistaltik regelrecht.“ heraus. Auf der Ordi gibt es diese Sperre nicht, dort stünde beides da. Das muss vor dem Ordi-Tausch entschieden sein.
- Pharyngozele: „kleine“ steht laut Freigabe nur im Ergebnis.
- Reflux nur im Siphon-Test: Der freigegebene Satz nennt auch „Bei Kopftieflagerung … kein … Reflux nachweisbar, jedoch …“.

## Technik
- `source_code/schluckakt.py` (Erkennung), `schluckakt_saetze.json` (Wortlaute), `nur_befund.py` und `pipeline.py` (Einbau), Regel `schluckakt-satzbibliothek`, Tests `test_schluckakt.py` und `test_schluckakt_kette.py`; im EXE-Bau eingetragen.
- Abschalten: `"aktiv": false` in `schluckakt_saetze.json`, dann wie vorher.
- Einzelfall-Sätze in Liste und Quellenangaben sind gekürzt, weil das Repo öffentlich ist.

## Abschluss
Diktierst du beim Schluckakt oder Breischluck eine der 24 Pathologien, steht dein freigegebener Satz im Befund und die Kurzform im Ergebnis.
Beispiel: kleines Zenker-Divertikel mit 8 mm, geringe postdeglutitive Aspiration (Rosenbek 8) und Reflux im Wasser-Siphon-Test ergeben einen Befund und drei nummerierte Punkte im Ergebnis.
Verneintes, Verdacht und Früheres bleiben so stehen, wie du es diktierst.
Bei Achalasie und Refluxösophagitis steht in der Übung im Ergebnis „Bild wie bei …“, wie von dir am 28.12. festgelegt.
In der Übung ist es noch nicht, das Einspielen ist für heute Abend beauftragt. Die Ordi bekommt es mit dem nächsten regulären Tausch nach dem 04.01.2027.
