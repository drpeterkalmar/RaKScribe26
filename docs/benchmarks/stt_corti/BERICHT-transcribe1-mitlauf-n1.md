# KaiScribe: stiller Mitlauf Gemini Transcribe 1 neben Chirp – Einrichtung (kaiscribe-transcribe1-mitlauf-n1, 14.12.2026)

Peter 14.12.2026: „Ja“. Nur Messung, KaiScribe bleibt bei Chirp. Der Mitlauf liefert nie Text in einen Befund.

## Was läuft

- **Nachtlauf** täglich 22:00 (nach der Lern-Nacht 21:30), Hermes-Cron `e6548d5a39a9` „KaiScribe: Mitlauf Transcribe 1
  (bis 22.12.)“, Zustellung local, 9 Läufe 14.–22.12. Danach tut der Läufer nichts mehr (`ENDE` im Code).
  Kette: Stummel `~/.hermes/scripts/kaiscribe_t1_mitlauf.sh` → `~/cj/work/kaiscribe-transcribe1-mitlauf/lauf.sh`
  (eigene Kopie von origin/main, Sperre, Notschalter `aus.txt`) → `tools/transcribe1/mitlauf.py lauf` → VM
  `C:\RaK\t1_mitlauf\prog\t1_mitlauf.py` als rakauto (über `tools/vm/x_lauf_hetzner.py`).
- **Bericht an Peter**: Einmal-Cron `daa3bfc5a95d` am 22.12. 22:45 (`mitlauf.py bericht`, Ausgabe = Kurzfassung mit 👉,
  Telegram 25174), voller Bericht `~/cj/work/kaiscribe-transcribe1-mitlauf/BERICHT-transcribe1-mitlauf.md`.
- **Löschen**: Einmal-Cron `dc5929502e73` am 21.01.2027 löscht den VM-Zwischenspeicher `C:\RaK\t1_mitlauf\daten`
  (Texte); jeder Lauf löscht zusätzlich Texte älter als 30 Tage (die Merke „schon gesendet“ ohne Text bleibt).
- Cockpit: alle drei Jobs mit Klartext in `beschreibungen.json` (Sicherung `.bak-20261214-kaiscribe-t1`).

## Bauart und Abweichungen vom Brief (mit Grund)

1. **Zugang**: eigenes Dienstkonto `kaiscribe-t1-mitlauf@rakscribe` nur mit `roles/aiplatform.user` im Praxis-Projekt
   rakscribe (Vertex Multi-Region eu), angelegt über den Mac-Hermes (gcloud als Peter, kein Konsolen-Klick nötig),
   Schlüssel nur am Hetzner `~/cj/secrets/kaiscribe-t1-mitlauf-key.json` (600). Zur VM geht ein 1-h-Token, die Datei
   wird dort sofort gelöscht. Der Vorgänger-Stand vom Morgen (`mitlauf_mac.py`, Testprojekt rakscribe-test) ist
   entfernt, ebenso dessen Kostenausnahme in `tools/testkosten.py` – Patientenaudio geht nie ins Testprojekt.
2. **Takt vom Hetzner statt geplanter Aufgabe auf der VM**: so liegt kein Dauerschlüssel auf der VM, Kostengrenze,
   Buch und Bericht sind an einer Stelle, und der Weg ist derselbe wie beim Fehlhör-Nachtlauf. Gerechnet und an Google
   geschickt wird trotzdem nur auf der VM.
3. **Material**: lernen.db (`status final`, `stt` = Chirp-Rohtext der Produktion, `final` = vidierter/gedruckter
   Brief), Testpatient zählt nicht, mehrteilige Fälle (`laeufe > 1`) nicht (Chirp-Text = nur letzter Lauf). Ton =
   `<Nr>.wav` nur als PCM 16 bit (KaiScribe), 1-s-Stille übersprungen. **Die `.rakscribe.json` ist kein Filter**: die
   lernen.db-Fälle sind schon KaiScribe-Fälle, und ältere Merkdateien haben den KaiScribe-Block nicht durchgehend.
4. **Kein Schatten für SpeechMagic-Diktate möglich**: Seit Anfang Dezember diktieren kp/rg fast nur über SpeechMagic
   (14.12.: ~110 Diktate mit Ton, 1 KaiScribe-Ablage). Deren WAVs sind Philips-CELP (Formattag 288); auf der VM gibt
   es dafür keinen ACM-Treiber (geprüft: smcelp32.acm meldet nur Tag 289), und Chirp-Text gibt es dafür ohnehin nicht.
   Darum wertet der Mitlauf zusätzlich den **Altbestand ab 02.11.** (einmal gesendet, 0,25 $) – sonst hätte die Woche
   kaum Fälle.
5. **Varianten**: Transcribe 1 mit der Chirp-Liste der Produktion (85) und mit Liste inkl. SM (Kosten lassen es zu).
6. **Kosten**: harte Grenze 3 $ für den ganzen Mitlauf im Code (`GRENZE_USD`), gebucht je gesendeter Audio-Minute und
   Variante mit 0,004 $ (Listenpreis 0,0032 $), höchstens 120 min je Nacht; Grenze erreicht → nichts mehr senden +
   Kanban-Karte (tun). Stand 14.12.: **0,25 $** (61 Varianten-Minuten).
7. **Wertung** (`tools/transcribe1/t1_wertung.py`, Kennzahlen wie `voxtral_ab.bewerte`, Zahlen inkl. Wirbelhöhen):
   - Endtext-Eingrenzung: gewertet werden nur die Endtext-Wörter, die mindestens eine Hörung an ihrer Stelle trifft
     oder kurz (≤ 4 Wörter) ersetzt; Vorlagen-/Gerüst-Text, den keine Hörung trifft, fällt weg – für alle Hörungen
     dasselbe Stück (14.12.: 1 495 von 9 181 Endtext-Wörtern). Die absolute WER bleibt hoch (KaiScribe formuliert um),
     maßgeblich ist der Abstand.
   - Gesprochene Diktier-Befehle („Punkt“, `{Punkt}`, „neue Zeile“, „Absatz“) zählen bei keiner Hörung: Chirp liefert
     sie als Wörter/Marker (110 Marker in 50 Fällen), Transcribe 1 meist als Satzzeichen. Ohne diese Bereinigung sah
     Transcribe 1 um 8 Punkte besser aus – das war ein Artefakt.
8. **Datenschutz**: nach außen nur Zahlen je Fall (Tag, Kürzel, Minuten, Kennzahlen; keine Nummer, kein Text) und
   Fachwörter aus der Fachwortliste; jede Ausgabezeile mit Ziffernfolge ≥ 5 oder Datum wird verworfen. Kein Inhalt an
   ein Sprachmodell.

## Probelauf 14.12.2026 (17:40, Ordi zu) – 50 Diktate, 30,5 min Ton (46 rg, 3 kp aus Nov., 0 aus der Woche)

| Hörung | Fälle | Audio-min | WER % (Endtext-Stück) | Abstand zu Chirp | Fachwörter | Zahlen/Wirbelhöhen | Seite (Fälle falsch) | Verneinung | s je Audio-min |
|---|---|---|---|---|---|---|---|---|---|
| Chirp (Produktion) | 50 | 30.5 | 41.5 | – | 184/211 | 142/201 | 76/88 (16) | 13/19 | – |
| Transcribe 1 + Chirp-Liste | 50 | 30.5 | 38.8 | -2.7 Pkt | 185/211 | 144/201 | 78/88 (12) | 13/19 | 2.9 |
| Transcribe 1 + Liste inkl. SM | 50 | 30.5 | 38.2 | -3.3 Pkt | 189/211 | 141/201 | 78/88 (13) | 13/19 | 2.8 |

Je Fall (Transcribe 1 + Liste gegen Chirp): besser 18, schlechter 20, gleich 12. Erste Lesart: etwa gleichauf,
leichte Vorteile bei Seite und Tempo, kein klarer Vorsprung. Zähler: 113 finale Fälle seit 02.11., davon 13 mit
SpeechMagic-Ton, 12 Stille-WAVs, 9 ohne WAV, 10 mehrteilig, 18 ohne Chirp-Text/Endtext.

## Tests

`tests/offline/test_transcribe1_mitlauf.py` 8/8 (Fake-lernen.db, Fake-PCM/-CELP/-Stille-WAVs, Fake-Sender: nur PCM
geht hinaus, je Variante einmal, Token-Datei gelöscht, keine Nummer/kein Text in der Ausgabe, 30-Tage-Löschung,
Befehls-Bereinigung, Grenzen, Bericht ≤ 10 Zeilen), in `.github/workflows/test.yml`.

## Rückweg

`touch ~/cj/work/kaiscribe-transcribe1-mitlauf/aus.txt` (sofort still), dann `hermes cron remove e6548d5a39a9`
(und `daa3bfc5a95d`, `dc5929502e73`), `python3 tools/transcribe1/mitlauf.py loeschen` (VM-Texte), Dienstkonto
`gcloud iam service-accounts delete kaiscribe-t1-mitlauf@rakscribe.iam.gserviceaccount.com` (nach dem 22.12. ohnehin
löschen) und `~/cj/secrets/kaiscribe-t1-mitlauf-key.json` entfernen. An KaiScribe, Brücke, Arzt-PCs und X: wurde nichts
geändert.

## Abschluss

Der stille Mitlauf läuft seit heute: jeden Abend um 22:00 hört Transcribe 1 die neuen KaiScribe-Diktate ein zweites Mal, KaiScribe bleibt bei Chirp.
Erster Wert (50 ältere echte Diktate, 30 Minuten Ton): Fehlerquote Transcribe 1 38,8 % gegen Chirp 41,5 %, je Diktat 18-mal besser und 20-mal schlechter – etwa gleichauf.
Fachwörter 185 gegen 184 von 211, Zahlen/Wirbelhöhen 144 gegen 142 von 201, Seite 4 Fälle weniger falsch; Transcribe 1 braucht 2,9 s je Minute Ton.
Kosten bisher 0,25 $ (Grenze 3 $). Neue Fälle kommen wenige dazu, weil fast alle Diktate jetzt über SpeechMagic laufen – deren Ton ist nicht messbar.
Der Bericht mit Empfehlung kommt am 22.12. um 22:45.
