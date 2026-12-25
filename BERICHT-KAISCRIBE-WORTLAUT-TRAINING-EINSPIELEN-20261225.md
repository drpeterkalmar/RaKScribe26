# Wortlaut-Training einspielen (25.12.2026)

**Stand: auf main als 3.35.89, noch nicht in Übung/Ordi.** Release + Tausch macht der wartende Auftrag
`kaiscribe-wortlaut-antippen-n1-einspielen` (nur ein Einspielen für 3.35.85–89; Nachtrag an ihn gesetzt).

## Kurzstand
6 Zeilen bestätigt (alle rg), davon 5 mehrfach diktiert; 1 Leber-Zeile offen.
- Regeln (Soll-Fall je Zeile): LWS linkskonvexe Skoliose, BWS rechtskonvexe Skoliose, Coxarthrose rechts.
- Keine Regel, weil seit 3.35.87 Grad und Seite im Diktat verlangt werden: Fersensporn (Seite), Knieerguss (Seite),
  lumbosacrale Hyperlordose (Grad). Fersensporn hatte schon im alten Stand keinen Soll-Fall (lange Beschreibung
  ohne KI nicht wiedergegeben).
- STT: „keiner“ → „kleiner“ (2×), eng nur vor „dorsaler/plantarer Fersensporn“ (Fehlhör-Liste 2026-12-25a und
  Nur-Befund-Weg). „gradige“ nur 1×, nicht übernommen.

## Mit geändert
- `training_regeln.py`: ohne bestätigte kp-Zeile trägt die Regel `nur_rg`.
- Drei Tests gingen von leerer Wortlaut-Liste bzw. anderem Übungs-Aufruf aus und wurden angeglichen.

## Prüfungen
Soll-Fälle 516/516; die Sammelzeilen „Normalsatz widerspricht Diagnose = 8“ und „Ergebnis-Punkt ohne Nummer = 1“
sind rot wie auf main ohne diese Änderung. Register, Festschreibung, Satz-Bibliothek, Wortlaut-Tests, Fehlhör-Test,
Paritäts-Test EXE grün. Beim ersten Voll-Lauf (Stand 3.35.84) waren `test_ibl_altfall` und
`test_untersuchungen_ruecklauf` auch ohne meine Änderung rot.

## Hinweis
`holen` über `training.py` geht am Hetzner nicht (rakadmin-Zugang); `rg.json` per `scp dexa-rakauto` geholt.
`marke` steht nur am Hetzner; der Nachtlauf am Mac kann dieselben Zeilen noch einmal melden (dann „neu=0“).

## Abschluss
Georgs Training von heute: 6 Zeilen bestätigt.
3 davon sind jetzt feste Regel: LWS- und BWS-Skoliose, Coxarthrose rechts.
3 noch nicht: beim Fersensporn und Knieerguss fehlt die Seite, bei der Hyperlordose der Grad. Bitte nochmal antippen und mitsprechen.
Noch nicht in Übung und Ordi: das passiert mit dem schon wartenden Einspiel-Auftrag (Version 3.35.89).
