# Hallux valgus und Fersensporn bei „Sprunggelenk mit ganzem Fuß“ (27.12.2026)

Teil 1: Code, Tests, Version 3.35.103 (Commits 7122ab5, 1ae6a75). Nur Kürzel rg, nur Übung.
Teil 2: Einspielen und Beleg am Server im Auftrag `kaiscribe-hallux-sprunggelenk-fuss-n1-einspielen`.

## Abschluss
Beim Sprunggelenk mit ganzem Fuß steht bei Hallux valgus jetzt „Ansonst das Fußskelett … normal. Das Fußgewölbe ist regulär ausgebildet.“, ohne Gelenkwinkel.
Beim dorsalen Fersensporn steht „abgesehen vom dorsalen Calcaneus“ nur noch im Satz zum Fußskelett, der Satz zur Malleolengabel bleibt normal.
Das ist seit 27.12. um 14:05 in der Übung (Version 3.35.103) und an der laufenden Übung nachgeprüft.

## Was geändert ist
- `wortlaut_regeln.py`: Die bestätigten Fuß-Wortlaute gelten auch in der Kombination Sprunggelenk + Fuß (`KOMBI`). Umformulierungen der KI gehen auf den Vorlagensatz zurück, der Zusatz „abgesehen vom …“ bleibt nur im Zielsatz. „Ansonst …“ steht hinter der Beschreibung der Diagnose.
- 6 neue Soll-Fälle: je Punkt der Fall selbst, dazu Gegenproben (Fraktur Metatarsale 5, Hallux + Pes planus, plantarer Sporn, kp).

## Geprüft
- 1102 Soll-Fälle, 0 rot; alle Pflicht-Tests grün.
- 15 Diktate mit echter KI (0,27 $), Stand vorher gegen nachher: nur Hallux valgus und dorsaler Fersensporn ändern sich.
- Texte mit IB-Lab-FROG und kp unverändert; georg-fuss-winkel-1512 und fuss-stellung-kopplung nicht angefasst.
- Offline-Reihe (163 Tests ohne Browser): rot nur test_ibl_altfall und test_untersuchungen_ruecklauf, beide schon am Stand vorher.
- Browser-Tests liefen vor dem Einspielen am Mac (siehe unten).

## Beobachtung (nicht geändert)
Bei Hallux valgus in dieser Kombination entfällt meist der Satz „Normale Form und Stellung …“ zur Malleolengabel, weil „Stellung“ als Widerspruch zur Valgusstellung gilt (bestehende Regel normalsatz-endgueltig).

## Einspielen (Teil 2, 27.12.2026)
- Freigabeprüfung 3.35.103 (Stand 1ae6a75) am Mac: 11:22 bis 13:24, grün. Beleg auf Zweig `freigabe-3.35.103`.
- Erster Einspiellauf 13:24 bis 13:43: rc=0, aber live blieb 3.35.102. „Live“ ist in der Übung das GitHub-Release „Latest“, und für 3.35.103 gab es noch keines.
- Release nachgeholt: Tag 3.35.103 auf 1ae6a75, `build-exe.yml` auf diesem Tag (main stand inzwischen bei 3.35.105).
- Zweiter Einspiellauf 13:47 bis 14:07: Einspielen, Gerüst, Beleg und Lage je rc=0. Live seit 14:05.
- Beleg am Übungsserver (`live_server.py`, aufgezeichnete KI-Antworten): 13 Sätze je rg und kp, alle OK. Übungsseite HTTP 200.
- Rückweg: 3.35.102 liegt am Übungsserver.
- Kein Ordi-Tausch, keine Änderung an KaiScribe am Büro-PC oder an den Befund-PCs.
- 3.35.104 und 3.35.105 sind nicht freigegeben und nicht eingespielt (Auftrag `standardbefunde-ruecklauf-n3-einspielen`).
