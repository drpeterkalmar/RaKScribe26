# Handsatz bleibt, bestätigte Wortlaute greifen überall (v3.35.124, kaiscribe-handsatz-wortlaut-n1, 29.12.2026)

Karten #969 und #973. Alles gilt nur in der Übung für rg; kp und Ordi bleiben gleich.

## A – von Hand eingefügter Satz (#969)
- Der Browser merkt sich, welche Sätze von Hand dazukamen, und schickt sie mit. Die Kette lässt sie beim nächsten Diktat stehen. Widerspricht ein Handsatz dem Diktat, bleibt er und eine Prüfzeile nennt ihn.
- Von Hand wieder gelöscht = nicht mehr geschützt. Ein Streich-Befehl gilt weiterhin. Schalter `handsatz_bleibt` in `nur_befund_regeln.json`.
- Geschützt sind Normalsätze. Auffällige Handsätze laufen über die bisherigen Regeln.
- Die 15 Fälle der Liste BEKANNT sind weg: Für rg ist das Gerüst beim Öffnen jetzt derselbe Text wie „Nur Befund“ ohne Diktat (`Dienst.fall_offen`). Ein echter Fehler war dabei: Der Normalsatz zur Hüftprothese („kein periprothetischer Aufhellungssaum“) löschte sich selbst. Behoben.

## B – bestätigte Wortlaute (#973)
| Punkt | Stand |
|---|---|
| LWS mit Anterolisthese | „Ventralverschiebung …“ steht einmal, nichts doppelt, Bandscheibensatz bleibt vor den Weichteilen |
| Symphyse, beide Zeilen | bestätigter Text wird eingesetzt |
| Sprunggelenke ohne KI | greift |
| Trochanter, Patella, Tuberculum mit KI-Attrappe | greift |
| „Unverändert zur Voruntersuchung“ (LWS) | wird Befundkonstanz; ohne Voruntersuchung und ohne Datum bleibt die Prüfzeile |
| dazu gefunden | Kleinzehe, Eminentia, Daumenprothese, Ansatztendinose Schulter, Thenar (im Medianus-Befund) |

## Geprüft (nur erfundene Diktate, kein Gemini)
- 1583 Soll-Fälle grün, davon 11 neue (`HW-…`); drei neue Regeln festgeschrieben.
- 1362 Fälle: Gerüst beim Öffnen = „Nur Befund“ ohne Diktat, 0 Abweichungen; kp unverändert.
- 176 Offline-Tests: rot nur `test_ibl_altfall` und `test_untersuchungen_ruecklauf`, beide auch auf main rot. Ebenso schon vorher auf main: `soll_faelle.py` meldet 12 Normalsatz- und 13 Nummern-Hinweise.

## Nicht geprüft
- Echte KI (im Browser-Beleg durch eine feste Antwort ersetzt).

## Live-Beleg in der Übung (30.12.2026, Job kaiscribe-handsatz-wortlaut-n1-einspielen)
3.35.124 war schon live (Freigabe aus dem Auftrag davor), daher keine zweite Freigabe und kein Einspielen. Browser an der laufenden Übung, erfundene Diktate, speichernde Aufrufe gesperrt (keiner kam vor).
- a) HWS: Handsatz steht nach zwei Diktaten noch da; von Hand gelöscht bleibt er weg.
- b) Widersprechender Handsatz bleibt, der Hinweis nennt ihn.
- c) Hüft-TEP: Satz zu den Lockerungszeichen beim Öffnen da, kein „von Hand geändert“ mitgeschickt.
- d) Ventralverschiebung genau einmal, Bandscheibensatz vor den Weichteilen; Symphyse, Trochanter, Sprunggelenk, Patella, Tuberculum, Befundkonstanz greifen.
- e) kp: HWS-Fall öffnet wie gewohnt; drei Fälle gegen 3.35.118 verglichen, nur die Versionsnummer des Gerüsts ist anders.
- Karten #969 und #973 geschlossen. Im Lehrbuch gibt es keine `hw-`Regeln, nichts umzustellen.

## Bekannt
- „Gelenkerguss im Kniegelenk“: Im Befund steht der ausführliche Haussatz (Recessus suprapatellaris), nicht das bestätigte „<Grad> Gelenkerguss.“. Der Grad steht im Ergebnis. Nicht geändert, war nicht Teil der Karte.

## Abschluss
In der Übung bleibt ein von Hand eingefügter Satz jetzt beim nächsten Diktat stehen; widerspricht er dem Diktat, steht ein Hinweis dabei.
Die bestätigten Texte greifen auch bei Anterolisthese, Symphyse, Sprunggelenk, Trochanter, Patella, Tuberculum und „Unverändert zur Voruntersuchung“.
Belegt im Browser an Version 3.35.124 mit erfundenen Diktaten (ohne echte KI); kp ist unverändert.
Offen ist dazu nichts, die Karten 969 und 973 sind geschlossen.
