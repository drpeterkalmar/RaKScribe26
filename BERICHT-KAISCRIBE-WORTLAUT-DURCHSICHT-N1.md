# Wortlautliste: Durchsicht vom 28.12.2026 (kaiscribe-wortlaut-durchsicht-n1)

Stand: gebaut und auf main, **noch nicht in der Übung**. Einspielen = Folgeauftrag `kaiscribe-wortlaut-durchsicht-n1-einspielen`.

- **Umfang:** alle fünf Korrekturen, fünf Antworten und 19 Kommentare. Gilt nur für die Übung mit Kürzel rg; kp und Ordi unverändert (eigene Gegenproben F, D2, D3).
- **Regeln:** 14 neue Einträge `wd-…` im Regelregister, 85 erfundene Soll-Fälle `WD-…` mit Gegenproben, dazu `tests/offline/test_wortlaut_durchsicht.py`.
- **Ärztliche Liste:** wird erst beim Einspielen geändert. Trockenlauf gegen die aktuelle Fassung (seit 28.12. 13:35 unverändert): 30 Zeilen, keine Überschneidung mit eigenen Änderungen. Skript, Ausgangsstand und Kommentar-Antworten liegen privat, nicht im Repo.

## Festgelegte Lesarten
- Intima-Media zwischen 0,9 und 1,0 mm sowie ab über 5 mm (Verdacht auf Hörfehler): keine Ableitung, der diktierte Satz bleibt. Ein diktierter Grad geht vor.
- Unfall bei Genant: auch Sturz und Trauma; „Kein Trauma“ zählt nicht als Unfall.
- Ein Rundherd „im Vergleich zur Voruntersuchung größer“ ist ein Befund und behält seine Nummer.

## Prüfung (28.12.2026)
- Grün: test_soll_faelle, test_nur_befund, test_wortlaut_durchsicht, test_wortlaut_zusammenfassen, test_festschreibung, test_regel_register; Web-Tests, tsc und eslint.
- Drei Prüfungen in zwei Tests an die neuen Vorgaben angepasst (Vergleichssatz, Name an der Symphyse).
- **test_uebung_paritaet:** mit Python 3.14 ganz grün, aber sehr langsam. Mit dem System-Python griff meine Zeitgrenze nach dem Teil „GRÜN“; der Stand vor der Änderung scheitert dort genauso an seinen 300 s. Grenze auf 900 s erhöht.
- **Zwei Tests am Mac rot, auch ohne diese Änderung** (Gegenlauf mit dem alten Stand, gleiche Prüfpunkte): `test_maske_ablauf` (4 Punkte), `test_sm_waechter_absturz` (1 Punkt). Nicht angefasst; Ursache offen.
- **Nicht gelaufen:** volle Freigabe mit Browser-Lauf und VM-Gate (Folgeauftrag).
- Keine KI-Kosten in Tests.

## Abschluss
Deine Durchsicht ist fertig gebaut, aber noch nicht in der Übung. Das Einspielen ist beauftragt und kommt nach der vollen Prüfung.
Dann gilt: Zahl, Typ, Frist und Sehne stehen nur im Befund, wenn du sie diktierst.
Intima-Media: bis 0,9 mm normal, 1,0–1,3 geringe, 1,4–1,8 mäßiggradige, ab 1,9 mm hochgradige Hyperplasie.
Übergangswirbel, 12. Rippe und Os acetabuli kommen ins Ergebnis, die anderen Normvarianten nur in die Beschreibung. IB Lab geht beim Fuß und bei der Beinachse vor.
Alle 19 Kommentare sind eingebaut, die Antworten stehen dann in deiner Liste.
Offen ist nichts, keine Fragen.
