# Nervenschall: Nervenkarte und Ausgangswert (kaiscribe-nerven-anatomie-n1, Teil 1)

Stand 31.12.2026, gemessen mit 3.35.129. Nur gelesen und ausgewertet; am KaiScribe-Programm wurde nichts geändert und nichts eingespielt. Den Bau macht `kaiscribe-nerven-anatomie-n2`.

## Abschluss
Georg, ich habe alle deine 1.360 Nervenschall-Befunde von Juli 2025 bis Dezember 2026 ausgewertet.
KaiScribe setzt derzeit nur etwa jeden zweiten deiner eigenen Sätze in den richtigen Absatz (49 von 100). Gemessen ist der Weg ohne KI.
Am schwächsten sind Iliohypogastricus/Ilioinguinalis, Plexus brachialis, Ischiadicus und Tibialis.
Daraus ist eine Karte entstanden: je Nerv, was in welchen Absatz gehört. Eingebaut ist sie noch nicht.
Offen sind neun kurze Fragen an dich, jede mit Vorschlag; sie stehen auf Seite 2 des Blatts.
Die Anatomie habe ich noch nicht in Fachbüchern nachgeschlagen, das kommt vor dem Einbau.

## Abdeckung
- rg: 1.360 von 1.360 Befunden (2025: 434, 2026: 926), 1.289 Patienten. 1.071 davon mit Nervenabschnitt, 289 sind Finger, Schulter und Ähnliches unter derselben Leistung.
- Ältere Befunde anderer Ärzte getrennt gezählt, nicht gelernt: uk 215, po 9, ben29 2.
- Rund 20 % je Patient fest beiseitegelegt: 275 Messbefunde, 1.085 Lernbefunde.
- **KaiScribe-Einfluss:** keiner erkennbar. Kein rg-Befund hat eine KaiScribe-Ablage; der KaiScribe-Titel „Hochauflösende Sonographie“ steht in etwa 7 Befunden. Nervendiktat gibt es in KaiScribe erst seit 17.12.2026.

## Ausgangswert
Gemessen wird: Kommt ein eigener Satz aus Georgs Befund, als Diktat eingegeben, wieder in denselben Absatz? 203 Nervenabschnitte, 741 eigene Sätze.

| | Übung | Ordi |
|---|---|---|
| alle Sätze | **49,3 %** | 42,2 % |
| nur Auffälligkeiten (357) | 61,3 % | 48,2 % |

Übung im Einzelnen: 365 richtig, 275 falscher Absatz, 44 nur im Ergebnis, 57 nicht auffindbar. Nennt der Satz Ort oder Muskel: 60,1 %; sonst 31,0 %. Von 144 Ergebnispunkten stehen 99 im Ergebnis. Programmfehler: 0.

| Nerv | Sätze | heute richtig | nur mit der Karte |
|---|---|---|---|
| Medianus | 216 | 48,6 % | 89,8 % |
| Ulnaris | 148 | 58,8 % | 84,5 % |
| Tibialis | 73 | 41,1 % | 57,5 % |
| Plexus brachialis | 65 | 15,4 % | 89,2 % |
| Peroneus | 61 | 67,2 % | 86,9 % |
| Cutaneus femoris lateralis | 51 | 90,2 % | 100 % |
| Radialis | 45 | 48,9 % | 62,2 % |
| Ischiadicus | 30 | 30,0 % | 70,0 % |
| Iliohypogastricus/Ilioinguinalis | 30 | 10,0 % | 30,0 % |
| Femoralis | 19 | 52,6 % | 84,2 % |
| Pudendus, Plexus cervicalis | 2 und 1 | zu wenige | zu wenige |
| **gesamt** | **741** | **49,3 %** | **81,0 %** |

„Nur mit der Karte“ ist die reine Zuordnung Satz → Absatz, ohne Textbau: eine Obergrenze für n2, kein erreichter Wert. Nur Auffälligkeiten: 88,8 %.

## Was heute schiefgeht
Mit erfundenen Diktaten nachgestellt:
1. Sätze ohne Ort landen im Muskelabsatz (Zustand nach OP, Motilität, Narbe). Der widersprechende Normalsatz „nicht eingeengt“ bleibt dabei stehen.
2. Die Motilität steht zusätzlich im Ergebnis, gegen Georgs Regel RH4.
3. Ein nebenbei erwähnter zweiter Nerv eröffnet eine leere zweite Untersuchung, der Satz geht verloren.
4. Der Femoralis-Querschnitt landet bei den Muskeln.

## Grenzen
- **Anatomie nicht belegt.** Die verlangten Fundstellen fehlen: Websuche und Webabruf waren in diesem Lauf nicht freigegeben. Die Karte ist nur aus Lehrbuchwissen gegengelesen und im Feld `anatomie_beleg` so gekennzeichnet. n2 muss vor dem Einbau belegen, zuerst den Abgang des R. dorsalis n. ulnaris (Vorlage „ca. 5 cm“).
- **Weg ohne KI gemessen** („Nur Befund“), wie beauftragt. Der KI-Weg „ganzes Diktat“, den rg nutzt, kann besser oder schlechter liegen.
- Das „Diktat“ sind Georgs fertige Sätze, nicht gesprochener Text. Hörfehler lassen sich daraus nicht lernen; die Synonyme sind von Hand gesetzt.
- Der richtige Absatz wird über Ähnlichkeit zu den Vorlagensätzen bestimmt; wo das nicht eindeutig ist, gelten mehrere Absätze als richtig.
- Karte und Prüfprogramm entstanden nebeneinander, die Messbefunde wurden mehrfach gerechnet. Zum Vergleich die Lernbefunde: 84,1 % (Auffälligkeiten 91,2 %, vor der letzten kleinen Korrektur am Plexus cervicalis).

## Hinweise für n2
- Karte: `tools/nerven/nervenkarte.json`, gebaut aus `karte_quelle.py` (Inhalt von Hand) mit `karte_bauen.py`. Dort ändern, nicht im JSON. Zuordnung zum Übernehmen: `tools/nerven/karte.py`.
- Stationsnummer = Absatznummer der Vorlage, Absatz 0 ist die Einleitung. **Ausnahme Plexus cervicalis:** Die Vorlage hat keine Einleitung, dort ist Station 1 der Absatz 0.
- Vergleich nach dem Bau (je Teil unter 30 s):
  `python3 tools/nerven/absatz_pruefen.py lauf --daten <nerven.jsonl> --aus <neu.jsonl> --teil 1/2 --weg uebung`, dann `2/2`, dann `bericht --aus <neu.jsonl>`. Ausgangswert: `tools/nerven/ausgangswert_3.35.129.json`.
- Größter Hebel: Sätze ohne Ort beim vorigen Satz lassen, statt sie an den Muskelabsatz zu hängen.
- Die neun Fragen gelten bis zu Georgs Antwort als offen; die Karte folgt so lange dem jeweiligen Vorschlag.

## Ablage und Datenschutz
- Blatt für Georg: `docs/nerven/nervenkarte_georg.pdf` (2 Seiten, angesehen).
- Rohdaten nur am Hetzner in `~/cj/work/kaiscribe-nerven-anatomie-n1/daten/` (nur eigener Benutzer), nicht im Repo. Satzmuster in der Karte: Zahlen maskiert, ab 3 Patienten; der Test prüft das.
- CAS nur gelesen (SELECT, danach ROLLBACK). Die Patientendaten auf der VM sind gelöscht und die Löschung geprüft.
- Nebenwirkung auf der VM: Die geplante Aufgabe `ksn3` wurde überschrieben und danach gelöscht; `vm.sh` legt sie bei jedem Lauf neu an. Im gemeinsamen Ordner `ksn3` blieben Hilfsdateien ohne Patientendaten.
