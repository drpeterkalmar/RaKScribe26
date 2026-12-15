# Bericht sm-diktatnummer-unklar-n3 – Fortsetzungs-Beleg „Text anders“ (Kanban #699)

Teil 1 (Bau, Mo 14.12.2026 tagsüber, Hetzner, ohne Büro-PC). Einspielen + Abnahme kommen aus dem Folgejob
`sm-diktatnummer-unklar-n3-einspielen` (Brief `FOLGEJOB-SM-DIKTATNUMMER-UNKLAR-N3-EINSPIELEN.md`).

## Ursache (aus den Logs vom 14.12., ohne Befundtext)
- Der alte Beleg verlangte den GANZEN zuletzt gelesenen Text der vorigen Sitzung wörtlich im neuen Fenster. In diesen Text
  gehören auch KaiScribes eigene Zeilen (Senf-Rahmen samt Senf). rg fügte am 14.12. 56× ein, und es gab 50× „NICHT eingefügt“
  bzw. 15× „Rahmen steht noch drin“. Bei 5 der 14 „Text anders“-Fälle stand der Rahmen beim Schließen noch drin
  (RH035, RH061, RH065, RH072, RH096). Zeigt SpeechMagic im neuen Fenster das gespeicherte Diktat ohne unser (nicht
  gespeichertes) Einfügen, oder diktiert bzw. korrigiert der Arzt im neuen Fenster weiter, war der wörtliche Vergleich falsch.
- Dazu ein Fallstrick: Das Textfeld des neuen Fensters wurde einmal beim ersten Takt gesucht und danach nie wieder. Baut
  sich das Fenster noch auf, kann das ein anderes RichEdit-Kind sein.
- Die 4 Fälle „ohne Kandidat“: Der Vorgänger war ein „unklar“-Fenster und keine Sitzung, also gab es für das nächste Fenster
  der Kette nichts zu vergleichen.
- Was genau SpeechMagic anders zeigt (Senf weg, umgebrochen, abgeschnitten oder ergänzt), ist ohne Büro-PC nicht belegt.
  Dafür schreibt 3.35.17 jetzt die Zahlen ins Log (siehe unten). Die Live-Kontrolle liest sie aus.

## Änderung (source_code/sm_einfuegen.py, 3.35.17)
- **Gelockerter Beleg.** Die Sicherungen bleiben: gleicher Prozess, gleiches Kürzel, kein CASSpeechMagic-Startprozess seit
  2 s vor dem Ende, Fenster höchstens 2 s vor bzw. nach dem Ende, zwei Lesungen ≥ 1 s, ≥ 40 Zeichen. Neu gilt als Beleg eines von dreien:
  1. der ganze Text wörtlich (wie bisher),
  2. der Text **ohne KaiScribe-Zeilen** wörtlich (Senf-Rahmen samt Inhalt, eingefügte Senf- und IB-Lab-Zeilen, alte Marken),
  3. davon **≥ 90 % der Wörter in gleicher Reihenfolge** (längste gemeinsame Teilfolge auf Wortebene; fängt ab, dass die
     Erkennung das Ende ändert oder der Arzt weiterdiktiert).
  Die Logzeile sagt, welcher Weg gegriffen hat (`ganzer Text wieder da` / `Text ohne KaiScribe-Zeilen wieder da` / `Text zu NN % wieder da`).
- **Diagnose nur in Zahlen** bei „Text anders“: Länge alt/neu, ohne KaiScribe-Zeilen, gemeinsamer Anfang %, Wörter %, in
  Reihenfolge %, Senf-Rahmen alt/neu, „neu = Anfang von alt“ (abgeschnitten) und „alt = Anfang von neu“ (angehängt). Kein Wort
  Befundtext; ein Test prüft das.
- **Textfeld** wird nach jedem Fehlbeleg neu gesucht.
- **Zweites Fenster einer Kette:** Ein „unklar“-Fenster im selben Prozess ohne Startprozess hält die Vorgänger-Sitzung als
  Kandidaten (höchstens 10 min). Das nächste Fenster wird gegen IHREN Text geprüft, nie gegen den des „unklar“-Fensters.
  Kam während des „unklar“-Fensters ein Startprozess, läuft die Kette nicht weiter. Die Warnung „Rahmen steht noch drin“ kommt
  wie bisher, wenn das „unklar“ gemeldet wird.
- Restrisiko (bewusst): Zwei Patienten mit fast gleichem Vorlagen-Text im selben Prozess ohne Startprozess innerhalb von 2 s
  würden als dieselbe Kette gelten. Das galt beim wörtlichen Vergleich genauso, denn gleiche Vorlage heißt gleicher Text.
  Die eigentliche Sicherung bleibt: ohne Startprozess öffnet CAS kein neues Diktat.
- Nebenbei: `build-exe.yml` bekommt `--hidden-import=schreibplatz`. Damit ist `test_import` wieder grün; der Test war seit 12.12. rot.

## Tests
- Neu: `tests/offline/test_sm_fortsetzung_n3.py`, 33 Prüfungen, grün. Abgedeckt: andere Umbrüche, Senf-Rahmen weg, Ende
  geändert, angehängt, erst abgeschnitten und dann geladen, falsches Textfeld zuerst; nie raten bei fremdem Text gleicher
  Länge, gleichem Vorlagen-Anfang, bleibend abgeschnittenem Text und nur gleichem Senf-Rahmen; Kette mit 2. Fenster, Startprozess
  im „unklar“-Fenster, anderem Prozess, fremdem Text im 2. Fenster und Pause > 2 s; kein Befundtext im Log; Laufzeit bei 6000 Wörtern.
- `test_sm_fortsetzung.py`: 6a erwartet jetzt `(Text anders: <Zahlen>)`, sonst unverändert grün.
- SM-/Senf-Gates (11 Dateien) und `test_import` grün beim Zusammenführen. Volle Liste (106 Dateien) in drei Teilen:
  rot sind nur zwei fremde Stellen, beide schon vor diesem Job rot. Erstens `test_buero_bau`: `tools/buero/tausch_auftrag.py`
  enthält die GitHub-URL. Zweitens `test_vorbefund_datum`: 3× Kombi HWS/LWS. Dafür gibt es Kanban **#803** (Spalte tun).
  Der Workflow „Tests“ auf main bleibt deshalb rot (erster roter Schritt jetzt EXE-Bau am Büro-PC statt EXE-Import).

## Release
- **3.35.17** (main b1a3aa9, Version beim Zusammenführen gesetzt; enthält 3.35.16).
- Build Windows EXE grün, **Windows UI-Test (EXE) grün**.
- `KaiScribe.exe` = `rakscribe26.exe`, 57 261 394 B, SHA256 `619b7467f51c116bcc8b51f71f067d082e5db528035ff8df326d4d85850fed3a`.
- Als **Vorabversion** markiert, „Latest“ bleibt 3.35.15 (= live).
- **Sperre:** 3.35.17 enthält 3.35.16 (Satz-Bibliothek + Teil C). Dafür gilt „EXE-Tausch in der Ordi erst nach Georgs Ok“ (#783,
  Frist 19.12.). Der Einspiel-Job prüft das zuerst. Ohne Ok tauscht er nicht, sondern macht nur den Freigabe-Beleg und reiht sich
  für den nächsten Abend neu ein. Notizen dazu auf #699 und #783.

## Lücken (für Teil 2)
- Freigabe-Beleg `docs/freigabe/3.35.17.json` fehlt noch. Er braucht die Browser-Probe am Mac und das VM-Gate. Am Hetzner geht
  das nicht, der Einspiel-Job macht es.
- Der Live-Fall (Fensterwechsel im offenen Diktat) ist am Büro-PC nicht auslösbar (10.12.). Beleg bleibt die Live-Kontrolle,
  Brief `FOLGEJOB-SM-DIKTATNUMMER-UNKLAR-N3-KONTROLLE.md`. Der Einspiel-Job reiht sie nach dem Tausch ein (Mo–Do ab 11:30).

Arbeitsdateien: `~/cj/work/sm-diktatnummer-unklar-n3/`, darin sm_tests.sh, gates.sh, version.sh, gh.py und rel.py.

## Abschluss
KaiScribe 3.35.17 ist gebaut, und der Windows-Test ist grün.
Heute kam „Diktatnummer unklar“ bei rg 16-mal, obwohl es jedes Mal dasselbe Diktat war.
Grund: KaiScribe verlangte im neuen Fenster exakt denselben Text, samt eigenem Senf-Rahmen.
Neu zählt der Text ohne die KaiScribe-Zeilen, oder 90 % der Wörter in gleicher Reihenfolge.
Auch das zweite Fenster derselben Kette wird jetzt erkannt. Patientendaten kommen nicht ins Log, nur Zahlen.
Ein fremdes Diktat wird weiterhin nie erkannt: Das prüfen 33 neue Tests, alle grün.
Eingespielt wird erst nach Georgs Ok zur Satz-Bibliothek, denn 3.35.17 enthält auch 3.35.16.
👉 Georg: Ok zur Satz-Bibliothek (Kanban #783), bis 19.12.; danach kommt der Fix automatisch abends in die Ordi.

## Nachtrag Einspielen (15.12.2026 04:40)
- Kein Tausch auf 3.35.17: Auf Georgs Wort (14.12. 20:25) ist **3.35.18** (= 3.35.17 + Nur-Befund-Aufnahme-Fix der Übung)
  seit 15.12. 00:18 auf X: (sha 6ba7216684ae…, Rückweg `KaiScribe.exe.vor3.35.18-20261215-001816.alt` = 3.35.15,
  Freigabe-Beleg `docs/freigabe/3.35.18.json` grün). Der #699-Fix ist damit schon in der Ordi. 3.35.17 bleibt Vorabversion,
  keine Freigabe 3.35.17 (wäre ein Rückschritt). Sperre #783 damit durch das Ok von Georg überholt.
- Abnahme 451898 nicht gemacht: Büro-PC ist aus (kommt nach, sobald er wieder an ist).
- Live-Kontrolle eingereiht: `sm-diktatnummer-unklar-n3-kontrolle`, Di 15.12. 11:30, nur lesen über die VM,
  „3.35.17“ im Brief als „3.35.18“ lesen. Ziel: höchstens 2× „Diktatnummer unklar“ je Kürzel und Tag, 0 Fehl-Einfügungen.

## Abschluss
KaiScribe 3.35.17 wurde nicht extra eingespielt. Seit heute 00:18 läuft in der Ordi schon 3.35.18, und die enthält den Fix.
Die Abnahme mit dem Testpatienten fehlt noch, weil der Büro-PC aus ist.
Heute um 11:30 prüft ein Lese-Job, ob „Diktatnummer unklar“ jetzt höchstens 2× je Kürzel vorkommt.

## Nachtrag Live-Kontrolle (Di 15.12.2026, gelesen 12:42 über die VM)
- Wächter **3.35.19** an CASWS08 und CASWS10 (seit 08:02, enthält 3.35.18/3.35.17-Fix), Lebenszeichen frisch, Notschalter aus.
  Gezählt 08:02–12:25. Skript und Ausgabe: `~/cj/work/sm-diktatnummer-unklar-n3-kontrolle/k5.ps1`, `k5_aus.u8` (nur Zahlen).

| heute | kp | rg | 14.12. kp/rg |
|---|---|---|---|
| erkannt – Senf | 59 | 50 | 76/139 |
| Fortsetzung desselben Diktats | 18 | 0 | 0/0 |
| – ganzer Text wieder da | 2 | – | |
| – Text ohne KaiScribe-Zeilen wieder da | 3 | – | |
| – Text zu NN % wieder da (91/94/95/96×3/97/98×3/99×3) | 13 | – | |
| „nichts zu tun“ (kurzes Fenster) | 0 | 0 | |
| bleibt Kandidat fürs nächste Fenster | 4 | 0 | |
| **Diktatnummer unklar** | **4** | **0** | 2/16 |
| [SENF]-Marke steht noch drin – Warnung | 5 (davon 3 mitten in einer Kette) | 0 | 5 in Ketten |

- Alle 18 Fortsetzungen: „selbes Fenster, Titel gleich, gleicher Prozess, +0,1 s zum Schließen, kein Startprozess“.
- **Fehl-Einfügungen: 0.** Bei allen 14 Nummern mit Fortsetzung entsteht die .srd erst beim Schließen des letzten Fensters
  (z. B. RH030: Fenster bis 09:08:23, .srd 09:08:22,8), und in keinem Fortsetzungs-Fenster wurde eingefügt (alle Einfügungen
  vor der Fortsetzung). Kein Senf in einem Fenster mit eigenem Startprozess.
- Die 4× „unklar“ (alle kp, alle letztes Fenster derselben Kette, .srd 8–53 s danach):

| Zeit | Vorgänger | Grund | alt/neu | ohne KS alt/neu | Anfang | Wörter | Reihenfolge (ohne KS) | Rahmen alt/neu | neu = Anfang von alt |
|---|---|---|---|---|---|---|---|---|---|
| 09:58:45 | RH048 | Text anders | 526/469 | 0/0 | 89 % | 85 % | 85 % (0 %) | ja/nein | ja |
| 10:37:30 | RH066 | Text anders | 90/157 | 90/157 | 29 % | 80 % | 80 % (80 %) | nein/nein | nein |
| 10:47:21 | RH061 | Text anders | 596/533 | 0/59 | 48 % | 87 % | 87 % (0 %) | nein/nein | nein |
| 11:52:36 | RH100 | Text vorher zu kurz | – | – | – | – | – | – | – |

- Deutung: rg ist gelöst (16 → 0). Bei kp scheitern 2 Fälle daran, dass der Text **nur aus KaiScribe-Zeilen** besteht (ohne sie
  bleiben 0 Zeichen, also kein Beleg über Weg 2/3). Einmal hat der Arzt einen kurzen Text weiterdiktiert (Anfang umgeschrieben),
  einmal war der Text unter 40 Zeichen.
- **Ziel nicht ganz erreicht** (kp 4 > 2), daher #699 offen. Fix-Folgejob `sm-diktatnummer-unklar-n4` eingereiht
  (`FOLGEJOB-SM-DIKTATNUMMER-UNKLAR-N4.md`): zusätzlicher Beleg über die eigenen Senf-Zeilen im neuen Fenster.
  Mit ihm wären es heute kp 2.

## Abschluss
Die Kontrolle von heute Vormittag zeigt: Der Fix wirkt.
Bei Georg (rg) gab es keinmal mehr „Diktatnummer unklar“, gestern waren es 16.
Bei kp hat KaiScribe 18-mal richtig erkannt, dass dasselbe Diktat weiterläuft.
Es gab keine einzige falsche Einfügung.
Bei kp blieb es noch 4-mal „unklar“, erlaubt sind höchstens 2.
In 2 dieser Fälle bestand der Text nur aus KaiScribes eigenen Zeilen. Dafür kommt ein kleiner Nachfix (n4).
