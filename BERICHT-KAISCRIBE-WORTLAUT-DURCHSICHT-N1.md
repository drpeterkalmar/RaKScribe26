# Wortlautliste: Durchsicht vom 28.12.2026 (kaiscribe-wortlaut-durchsicht-n1)

Stand 29.12.2026: **in der Übung** (3.35.117), Liste angepasst, Kommentare beantwortet. Ordi unverändert.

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

## Einspielen (29.12.2026, 00:33–01:55)
- Freigegeben wurde 3.35.117 (enthält 3.35.115, 3.35.116 und die Nerven-Diagnose): ein Lauf statt drei. Beleg `docs/freigabe/3.35.117.md`; Browser-Soll getrennt gefahren 1039/1039, VM-Gate grün. Release „Latest“.
- `test_uebung_paritaet` am Hetzner grün. `test_maske_ablauf`, `test_ibl_altfall` dort nicht lauffähig (kein tkinter); `test_untersuchungen_ruecklauf` rot wie schon vorher.
- Einspielen: erster Versuch endete nach grünem Gate ohne Meldung und ohne Änderung, zweiter Versuch vollständig (rc 0).
- Ärztliche Liste: 30 Zeilen geändert, keine eigene Änderung überschrieben, übrige Schlüssel gleich; Sicherung `rg.json.vor-3.35.117`. 19/19 Kommentare beantwortet.
- Prüfsummen vorher = nachher: Abgaben, Schreibplatz, Übungsablage, Übungstag 20260927.
- Beleg mit der eingespielten Fassung am Übungsserver (erfundene Diktate, ohne Speichern, ohne KI): 12 rg-Punkte, 7 Fälle zu den Diagnosen, Prüfzeile beim Fuß. Zwei Abweichungen vom Standard-Soll (Vergleichsfall, Symphyse) nur in der Beschreibung: dort gilt der Wortlaut der ärztlichen Liste. kp in 12 Gegenproben gleich wie 3.35.113.
- Im Browser an der laufenden Übung nur Anmeldung, Version, Liste (rg) und Kompaktansicht (kp) geprüft; diktiert wurde dort nicht.
- Lehrbuch: Eintrag auf „aktiv“ (14 Regeln `wd-…`).
- Rückweg: zuerst `rg.json.vor-3.35.117` zurück, dann `vm_uebung.py zurueck`.

## Abschluss
Deine Durchsicht ist seit heute Nacht in der Übung, die 19 Antworten stehen in deiner Liste.
Zahl, Typ, Frist und Sehne stehen nur im Befund, wenn du sie diktierst.
Intima-Media: bis 0,9 mm normal, 1,0–1,3 geringe, 1,4–1,8 mäßiggradige, ab 1,9 mm hochgradige Hyperplasie.
Übergangswirbel, 12. Rippe und Os acetabuli kommen ins Ergebnis, die anderen Normvarianten nur in die Beschreibung; IB Lab geht bei Fuß und Beinachse vor.
Auch die Nerven-Diagnose ist schon drin, sie wird noch eigens geprüft. Offen ist nichts, keine Fragen.

Peter: Diktierte Diagnosen wie „Magengeschwür“ bleiben jetzt in der Übung auch in der Kompaktansicht stehen. In die Ordi kommt das mit dem Tausch ab 04.01.2027, 17:35. Offen ist nur, dass es bis dahin in der Übung fehlerfrei läuft.
