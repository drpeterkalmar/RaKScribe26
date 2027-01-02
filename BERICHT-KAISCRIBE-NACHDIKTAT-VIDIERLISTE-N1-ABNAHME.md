# Nachdiktat aus der Vidierliste: Abnahme am Testpatienten (kaiscribe-nachdiktat-vidierliste-n1-abnahme, 02.01.2027)

**Reif: ja** für Georg (rg), ab KaiScribe **3.35.151**. Nicht mit 3.35.150 oder älter: Dort konnte ein Satz ohne Meldung verschwinden.

## Was zusammen in die Ordi muss
| Teil | mindestens | Schalter |
|---|---|---|
| KaiScribe | 3.35.151 (43b1e0b) | `NACHDIKTAT = rg` in der `config.ini` |
| Brücke und Lese-Dienst (ris-mods) | 0f22fe42 | `nachdiktat = rg` in der `bruecke.ini` |
| Formatierer (ris-mods) | 2.5.58 aus 0f22fe42 | – |

Rückweg: beide Schalter leeren, dann verhält sich alles wie bisher (geprüft). Nur `nachdiktat = rg` lässt Mammographie und Knochendichte unverändert; die haben eigene Schalter (Folgejob kaiscribe-nachdiktat-mamma-dexa-n2-ordi).

Bedingung für den Tausch: Die Übung läuft bis 03.01. abends ohne Fehler, und 3.35.151 ist voll freigegeben.

## Geprüft am Büro-PC
Eigene Testkopie, Testpatient, echter CAS-Brief, echtes Word. Vier Einträge (zweimal Knie, Mammographie, Knochendichte), nie vidiert, alle vier storniert (Beleg: keine aktive Zeile mehr).

| Probe | Ergebnis |
|---|---|
| Öffnen | Text wie im Brief, auch Sonderzeichen; Lese-Dienst und direkte Abfrage gleich |
| EOL ohne Änderung | nichts geschrieben |
| Satz dazu, EOL, Brief öffnen | nur diese Stelle und der Ergebnispunkt anders; Kopf, Unterschrift, Bilder gleich; alte Fassung gesichert |
| „Ersetze … durch …“ | nur das Wort anders, im KaiScribe und im Brief |
| „Patellahochstand rechts.“ | ersetzt den Normalsatz und wird Ergebnispunkt (vorher: verschwunden) |
| Brief zwischen Öffnen und EOL geändert | nichts abgelegt; laut Programm Meldungsfenster, Text gesichert und in der Zwischenablage (Fenster selbst nicht fotografiert) |
| Brief zwischen EOL und Öffnen von der Schreibkraft geändert | nichts ersetzt, ihr Text bleibt; Meldung „Brief wurde inzwischen geändert – nichts ersetzt, Diktat liegt im Diktat-Ordner“ |
| Cursor: Satzmitte, Satzende, Ergebnispunkt, zweites Diktat ohne Klick | genau dort eingefügt, im Brief ebenso |
| „Füge bei Gonarthrose medial an“ | richtig |
| „Medial“ ohne Cursor | nichts geändert, Hinweis |
| Rückgängig in der Pause, Strg+Z und Knopf | je ein Schritt zurück |
| Spracherkennung ohne Netz | nichts geändert, „Abschnitt nicht erkannt – bitte noch einmal diktieren“ |
| Schalter aus; Mammographie und Knochendichte nur mit `nachdiktat = rg` | wie bisher |

Übung: 46 von 57 abgegebenen Befunden kamen aus der Vidierliste, kein Fehlereintrag. Der Dienst führt kein eigenes Fehlerprotokoll; fehlerfrei heißt hier: alle Abgaben liegen vollständig vor.

## Gefunden und behoben (3.35.151)
1. In der Ordi-Fassung fehlte beim Einarbeiten das Arztkürzel: „Patellahochstand rechts.“ verschwand ohne Meldung. Die Übung war nicht betroffen.
2. Strg+Z wirkte in der Pause nach einem Diktat nicht.
3. Überdiktiertes Gradwort wurde falsch gebeugt („hochgradigen ausgeprägte“).

Dafür neue Prüfungen in `tests/offline/test_nachdiktat_cursor.py`; Abnahme-Skript: `tools/buero/nachdiktat_abnahme.py`.

## Nicht geprüft
- Markierung überdiktieren mit Stimme in der fertigen 3.35.151: nur als Rechenprobe grün. In der Vorversion ging es am Büro-PC, mit dem Beugungsfehler aus Punkt 3.
- QR-Code: Der Testbrief hatte keinen.
- Volle Freigabe von 3.35.151: macht der Tausch-Auftrag. Prüfreihe und Windows-UI-Test auf GitHub sind für 43b1e0b grün.

## Achtung beim Tausch: ESET
Nach dem Austausch der EXE in der Testkopie meldete ESET „Anwendung geändert … Firewallregeln deaktivieren?“ und sperrte ihr das Netz, also auch die Spracherkennung. Nichts wurde erlaubt oder umgangen. Das Fenster steht am Büro-PC noch offen; es betrifft nur die inzwischen gelöschte Testkopie, „Regeln deaktivieren“ ist richtig. Nach dem echten Tausch am Büro-PC prüfen, ob die Spracherkennung Netz hat, bevor Montag jemand diktiert. Fragt ESET auch dort, entscheidet Peter.

## Abschluss
Ja, es ist für den 04.01. reif: Nachdiktieren aus der Vidierliste klappt am Testpatienten mit echtem Brief.
Geprüft: Nur die diktierte Stelle ändert sich, Kopf, Unterschrift und Bilder bleiben, die alte Fassung wird aufgehoben.
Hat inzwischen jemand anderer den Brief geändert, wird nichts überschrieben, und es kommt ein Hinweis.
Dabei drei Fehler gefunden und behoben; der wichtigste: Ein Satz konnte in der Ordi ohne Meldung verschwinden.
Noch offen: die volle Freigabe der neuen Version und eine Übung ohne Fehler bis 03.01. abends.
Mammographie, Brust-Ultraschall und Knochendichte prüfen wir gleich anschließend.
