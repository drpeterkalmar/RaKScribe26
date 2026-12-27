# Hallux valgus und Fersensporn bei „Sprunggelenk mit ganzem Fuß“ (27.12.2026)

Teil 1: Code, Tests, Version 3.35.103 (Commits 7122ab5, 1ae6a75). Nur Kürzel rg, nur Übung.
Teil 2: Einspielen und Beleg am Server im Auftrag `kaiscribe-hallux-sprunggelenk-fuss-n1-einspielen`.

## Abschluss
Beim Sprunggelenk mit ganzem Fuß steht bei Hallux valgus jetzt „Ansonst das Fußskelett … normal. Das Fußgewölbe ist regulär ausgebildet.“, ohne Gelenkwinkel.
Beim dorsalen Fersensporn steht „abgesehen vom dorsalen Calcaneus“ nur noch im Satz zum Fußskelett. Der Satz zur Malleolengabel bleibt normal.
Das ist in Version 3.35.103 fertig und geprüft, aber noch nicht in der Übung. Das Einspielen folgt als eigener Auftrag, danach kommt die Meldung.

## Was geändert ist
- `wortlaut_regeln.py`: Die bestätigten Fuß-Wortlaute gelten auch in der Kombination Sprunggelenk + Fuß (`KOMBI`). Umformulierungen der KI gehen auf den Vorlagensatz zurück, der Zusatz „abgesehen vom …“ bleibt nur im Zielsatz. „Ansonst …“ steht hinter der Beschreibung der Diagnose.
- 6 neue Soll-Fälle: je Punkt der Fall selbst, dazu Gegenproben (Fraktur Metatarsale 5, Hallux + Pes planus, plantarer Sporn, kp).

## Geprüft
- 1102 Soll-Fälle, 0 rot; alle Pflicht-Tests grün.
- 15 Diktate mit echter KI (0,27 $), Stand vorher gegen nachher: nur Hallux valgus und dorsaler Fersensporn ändern sich.
- Texte mit IB-Lab-FROG und kp unverändert; georg-fuss-winkel-1512 und fuss-stellung-kopplung nicht angefasst.
- Offline-Reihe (163 Tests ohne Browser): rot nur test_ibl_altfall und test_untersuchungen_ruecklauf, beide schon am Stand vorher.
- Browser-Tests noch nicht gelaufen, sie laufen vor dem Einspielen am Mac.

## Beobachtung (nicht geändert)
Bei Hallux valgus in dieser Kombination entfällt meist der Satz „Normale Form und Stellung …“ zur Malleolengabel, weil „Stellung“ als Widerspruch zur Valgusstellung gilt (bestehende Regel normalsatz-endgueltig).
