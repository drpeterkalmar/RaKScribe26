# kaiscribe-rh43-uebung-3-35-60-mac (Fr 18.12. 23:29 – Sa 19.12.2026 ~01:00, Mac)

Auftrag `FOLGEJOB-KAISCRIBE-RH43-UEBUNG-3-35-60-MAC.md`. Außerhalb der Cron-Fenster (05:40–06:35 / 20:40–21:35), immer nur
ein VM-Lauf, ein Browser (stumm, GPU). Kein EXE-Tausch, kein CAS-Schreiben, kein C-MOVE/C-GET/C-STORE, keine Header.

## 1. Einspielen (Gate Pflicht) – grün
`vm_uebung.py einspielen` (23:29–23:56): Web-App gebaut (11 Dateien), Paket hoch (SHA gleich), **Gate mit dem neuen Paket
GRÜN**: 12 Tage, 1288/1288 Befund gleich, Gerüst beim Öffnen 2596/2596, Soll 209/209, Gerüst-Soll 3/3; Lücken nur Hinweis.
Danach Paket eingespielt (prog 85 Dateien, web 11), Aufgabe + `tailscale serve :8555` laufen. VM-`prog` jetzt = Stand mit
dd4b77e (IB-Lab-Seitenbeleg) – Ursache des roten Crons dca0d148f07b behoben.

## 2. `paritaet --tag 20261215` – grün (nach Gerüst-Neurechnung)
- 1. Lauf ROT: Befund 171/171 gleich (RH76/RH82 **ohne** „Seite weder in der CAS-Leistung noch im Diktat“), aber Gerüst beim
  Öffnen 300/344 – das gespeicherte Übungs-Gerüst des 15.12. stammte noch vom alten `prog` (einspielen rechnet es nicht neu;
  das Gate vor dem Einspielen rechnet frisch und war deshalb grün).
- `vm_uebung.py geruest 20261215`: prog + 3.35.55/56/57/59/60 je 172 Fälle, 0 Fehler.
- 2. Lauf **GRÜN**: Gerüst 344/344, Befund 174/174 (inkl. Soll), Soll 209/209, Grund „keiner“.

## 3. Auffrischen – „Heute live“ = 3.35.60, Gate grün
Lage: Release „Latest“ ist inzwischen **3.35.61** (kp-Evolution, 23:35 veröffentlicht, Freigabe-Beleg fehlt noch). Bisher
blieb `auffrischen` dann beim alten live (3.35.56), obwohl 3.35.60 freigegeben ist (`freigabe.py ok 3.35.60` → OK 20:05).
Änderung (Commit „Übung auffrischen: Latest ohne Freigabe …“): ist Latest nicht freigegeben, wird die **neueste freigegebene**
Version zwischen bisherigem live und Latest „Heute live“ (`uebung_kern.live_ersatz`); Morgen = Latest wird wie bisher eigens
geprüft (ohne Beleg → kein Morgen). Test `tests/offline/test_uebung_versionen.py` +5 Prüfungen, 0 Fehler.
`vm_uebung.py auffrischen` (00:09–00:40): live **3.35.60**, Morgen –, älter 3.35.59/57/56/55/34 (3.35.34 neu gebaut);
Gerüst mit Zeitbudget (25 Tage rechnet der nächste Lauf); **Gate GRÜN**: 12 Tage, 1007/1007, Gerüst 2032/2032.
`/api/status` der Live-Übung: `live 3.35.60`.

Hinweis: X: ist noch **3.35.56** (`vm_tausch.py lage` 00:48, sha e54c160ff885; CASWS08 hat KaiScribe offen) – die Übung ist der
Ordi damit einen Tausch voraus, bis die Tausch-Kette (Glied 4, Karte #859) 3.35.60 auf X: bringt. Sobald 3.35.61 einen grünen
Freigabe-Beleg hat, wird es beim nächsten Auffrischen „Heute live“ (Sache von `kaiscribe-kp-evolution-kompakt-n1-einspielen`).

## 4. Browser-Check – grün (ein Browser, `--mute-audio`, `--use-angle=metal`)
- `e2e_uebung_web.py --soll`: **176/176** Soll-Fälle, Befundfeld wörtlich = Soll, darunter `RH43-ERGEBNIS-JE-UNTERSUCHUNG`,
  `RH43-DREI-EINE-PATHO`, `RH43-BDS-EINSEITIG`, `NB-UNVERAENDERT-NACHLADEN`; keine Anfrage an fremde Ziele; FEHLER 0.
- Live-Übung (`--url …:8555/?uebung --oeffnen 20261218:RH43`, rg, nur öffnen, nichts abgegeben): Version 3.35.60, 2 Abschnitte
  „Schultergelenk beidseits in 2 Ebenen“ / „Kniegelenk beidseits in 2 Ebenen“, **je eigenes `## Ergebnis`**; „beidseits“ nur im
  Normalsatz der eigenen Region (wie EXE, Gerüst-Parität 344/344). FEHLER 0.

## Abschluss
Die Übung läuft jetzt mit dem neuen Programm, „Heute live“ ist 3.35.60.
Alle Prüfungen sind grün: Einspiel-Prüfung 12 Tage (1288 Fälle), Tag 15.12. (174 Fälle, RH76/RH82 ohne Seiten-Meldung),
Prüfung nach dem Auffrischen (1007 Fälle), Browser 176 von 176 Soll-Fällen.
RH43 (Schulter und Knie beidseits) zeigt in der Übung je Untersuchung ein eigenes Ergebnis.
Der rote Auffrisch-Cron sollte ab morgen früh wieder grün sein.
Neu: Ist das neueste Release noch ungeprüft (jetzt 3.35.61), zeigt die Übung die neueste geprüfte Version statt einer alten.
In der Ordi läuft noch 3.35.56 – der Tausch auf 3.35.60 wartet weiter auf den offenen PC CASWS08.
