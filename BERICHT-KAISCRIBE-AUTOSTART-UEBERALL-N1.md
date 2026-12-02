# BERICHT kaiscribe-autostart-ueberall-n1 – Teil 1 (Bau, Hetzner, Mi 02.12.2026)

Auftrag Georg (RaK Senf, 02.12.2026): „Regel: es soll immer überall alles laufen, wenn wir in der Früh starten.“
Auslöser: RAKCLIENT04 (Benutzer plaza) lief heute bis 08:17:49 ohne SM-Wächter. Georgs erste Diktate kamen deshalb ohne Senf.
Teil 1 = Ursache, Code, Offline-Tests, Version. Nichts am Büro-PC, an Befund-PCs oder an der VM.
Teil 2 = Folgeauftrag `kaiscribe-autostart-ueberall-n1-einspielen` (heute ab 17:35): Einspielen, Morgen-Check einrichten, Abnahme, Meldungen.

## Ursache (aus Code und Repo-Berichten, ohne Büro-PC-Beleg)
1. **Nur ein Startweg, und der wird nie repariert.** Die Verknüpfung „KaiScribe SM-Waechter.lnk“ legt erst der Wächter selbst an,
   sobald er in diesem Windows-Konto einmal läuft. Fehlt sie oder ist sie im Task-Manager unter „Autostart“ deaktiviert,
   startet bei der Anmeldung nichts, bis jemand KaiScribe öffnet. So war es heute an RAKCLIENT04 bis 08:17.
2. **Der Starter startete nur einmal und sah nicht nach** (Starter 1). Stirbt der Wächter gleich nach dem Start, bleibt die
   Sitzung ohne Wächter. Gründe dafür können sein: X: wird beim CAS-Start neu verbunden (CasmedNeu.bat), config.ini ist kurz
   nicht lesbar, oder X: kommt später als der Start. Der Fenster-Starter wartet seit 3.18.12 auf CAS, prüft nach und startet
   neu. Der Wächter-Starter konnte das bisher nicht.
3. **Nicht zuordenbar:** rakscribe.log liegt auf X: und gilt für alle PCs. Die Wächter-Zeilen nannten weder PC noch Benutzer.
   Die Zeile von 07:27:39 („Wächter-Prozess 3.33.12 gestartet (pid 28196 …)“) lässt sich deshalb keinem PC zuordnen.
- Welche der Ursachen 1/2 heute an RAKCLIENT04 gegriffen hat, bleibt ohne Büro-PC offen. Den Beleg holt Teil 2 aus
  rakscribe.log vom 02.12. zwischen 08:17 und 08:20. Steht dort `[SM] Autostart Wächter: … Verknüpfung angelegt`, fehlte die
  Verknüpfung (Ursache 1), und sie ist seit Georgs Hand-Start da. Steht dort nichts, war sie da, und es war Ursache 2.

## Was jetzt anders ist (Version @VERSION@)
| Punkt | Umsetzung |
|---|---|
| Start-Zeile mit PC | `[SM] Wächter-Prozess <ver> gestartet (<HOST>/<user>, pid …; Senf …)`. Auch End- und Abbruch-Zeilen tragen `(<HOST>/<user>)`, ebenso der Start aus dem Fenster (`vom Fenster, HOST/user`). Neues Modul `source_code/lebenszeichen.py`. |
| Lebenszeichen | Der Wächter schreibt sofort und dann jede Minute `X:\KaiScribe\Daten\waechter\<HOST>-<user>.json` (Version, Zeit, pid, Start, Nachfolger, Zustand). Beim Ende steht `zustand: beendet` mit Grund drin. Ins Log kommt nur ein Wechsel (geschrieben / X: fehlt / wieder da). Schalter `WAECHTER_ORDNER` in config.ini, mit `aus` wird nichts geschrieben. |
| Starter 2 | `sm_waechter_start.vbs` wartet auf X: (Frist je Runde) und meldet die Anmeldung auf X: (`<HOST>-<user>.anmeldung.txt`, Inhalt nur PC/Benutzer/Uhrzeit). Danach wartet er eine laufende CAS-Anmeldung ab (höchstens 120 s), hält 15 s Ruhe und startet den Wächter unsichtbar. **Nach 90 s prüft er nach** (Prozess mit `--sm-waechter`, eigener Benutzer). Läuft keiner, startet er **bis zu 3× neu**. Jeder Schritt steht in `%APPDATA%\KaiScribe\starter.log`. Läuft schon ein Wächter, tut er nichts (dazu kommt der Mutex der EXE). |
| Zweiter Startweg | Geplante Aufgabe **„KaiScribe SM-Waechter (<user>)“ bei Anmeldung** dieses Benutzers (LogonTrigger mit UserId: geht ohne Admin, nur interaktiv, Benutzerrechte, keine zweite Instanz, 20 s Verzögerung) → derselbe Starter. Sie hängt nicht am Autostart-Ordner. Fehlt sie, ist sie deaktiviert oder zeigt sie auf einen anderen Starter, legt der Wächter sie bei jedem Start neu an. Scheitert das Anlegen, steht der Grund im Log, und die Verknüpfung bleibt der Weg. Eine im Task-Manager deaktivierte Verknüpfung wird im Log gemeldet. |
| Doppelstart | Verknüpfung und Aufgabe starten beide den Starter. Der Mutex `Local\KaiScribe-SM-Waechter` lässt genau einen Wächter je Sitzung zu (unverändert). |
| EXE-Tausch | Unverändert: Bei neuer EXE startet der Wächter den Nachfolger. Die Start-Zeile des Nachfolgers trägt `, Nachfolger`. Den Starter bringt der Wächter beim Start auf Stand 2 (andere Kennung → `Starter nachgezogen`). |
| Morgen-Check | `tools/waechter_morgencheck.py` läuft am Hetzner als crontab Mo–Fr 07:45 + 08:15, ohne Agent. Leseteil `tools/vm/waechter_morgencheck_vm.py` über die Automaten-VM (`x_lauf_hetzner.py`, nur lesen). Wochenende und ZU-Tage aus dem Ordi-Kalender (`ORDIFREI … ZU=` in `~/.hermes/work/ordifreie_tage/*/ergebnis.md`) werden übersprungen. Jeder PC mit Anmeldung oder Nutzung seit 06:00 braucht ein frisches Lebenszeichen (≤ 10 min, `laeuft`). Als Nutzung zählt: Starter-Anmeldung, Brücken-Log, KaiScribe-Lauf-Datei (nur Feld `rechner`), rakscribe.log mit PC. Fehlt das Lebenszeichen, kommt **eine** Meldung an `SENF_GRUPPE` (dasselbe Ziel wie die anderen Senf-Meldungen): „Senf-Programm läuft nicht auf <PC> – bitte KaiScribe.exe einmal starten“, je PC und Tag höchstens einmal. Alles grün = still. Solange es noch kein Lebenszeichen gibt (vor dem Einspielen), bleibt der Check still. Exit 0 = gelaufen, 3 = VM nicht lesbar, 4 = Meldung nicht zugestellt. Log: `~/cj/work/kaiscribe-morgencheck/lauf.log`. |
| Selbstheilung | **Nicht eingebaut.** Einen Prozess in der Sitzung eines anderen PCs zu starten geht nur mit Admin-Fernzugriff, und die Admin-Freigaben der Befund-PCs sind zu (siehe Bericht waechter-zaehlt-nicht-n1). Das wäre nicht sicher. Die Selbstheilung sitzt deshalb im PC selbst: Starter 2 mit Nachstarts, die geplante Aufgabe, und das Fenster startet den Wächter weiter jede Minute nach. |

Dateien: `source_code/lebenszeichen.py` (neu), `source_code/bereitschaft.py` (Starter 2, Aufgabe, `lnk_abgeschaltet`),
`source_code/RaKScribe.py` (`sm_waechter_main`, Fenster-Logzeile), `source_code/config.py` (`WAECHTER_ORDNER`),
`.github/workflows/build-exe.yml` (`--hidden-import=lebenszeichen`), `tools/waechter_morgencheck.py`, `tools/waechter_morgencheck_cron.sh`,
`tools/waechter_morgencheck_einrichten.sh` (Teil 2, mit Rückweg `zurueck`), `tools/vm/waechter_morgencheck_vm.py`.

## Tests (offline, Hetzner, tkinter-Attrappe)
- Neu `tests/offline/test_autostart_ueberall.py`, **71 Prüfungen grün**, auch in der CI (test.yml). Geprüft werden:
  Kennung und Lebenszeichen (atomar, X: fehlt, `aus`, Takt loggt nur Wechsel, `beendet`, echter Thread).
  Starter 2: Nachprüfung und Nachstarts, CAS warten, Anmeldung, gleiche Kennung wie Python. VBS-Blöcke sind geschlossen, und
  kein Name kommt doppelt vor. Das hat beim Bau einen echten Fehler gefunden: Variable `kennung` und Funktion `Kennung()` wären
  in VBScript „Name redefined“ gewesen, jetzt `wer`.
  Aufgaben-XML (gültig, LogonTrigger nur für diesen Benutzer, IgnoreNew), anlegen/erneuern/deaktiviert/Rechte fehlen/entfernen.
  Start-/End-Zeile mit PC/Benutzer, config.ini, EXE-Bau-Modul.
  Morgen-Check: Auswertung, Ordi-Kalender, eine Meldung je PC und Tag, still bei Grün/ordifrei/nicht live, Exit 3/4, Probe.
  VM-Leseteil mit Attrappen-X:: liest nur `rechner`, nie Nummer oder Text; Anmeldung mit „-“ im Namen.
- `test_sm_waechter_bleibt.py` an das neue Zeilenformat angepasst.
- **Alle 81 Offline-Testdateien aus test.yml grün.**
- Nicht prüfbar am Hetzner (kein Windows): ob VBScript wirklich läuft, `schtasks /Create /XML` ohne Admin und der
  StartupApproved-Registry-Wert. Das klären der Windows-Build in der CI und die Abnahme in Teil 2 (starter.log, `schtasks /Query`).

## Andere Ordi-Dienste: Wächter ja/nein (nur aufgelistet, nichts umgebaut)
| Dienst | Wächter heute |
|---|---|
| KaiScribe-Fenster | ja: Starter `warte_auf_x.vbs` (Nachstarts) + Brücken-Sicherheitsnetz 2.5.35 |
| SM-Wächter (Senf/IB Lab ins SpeechMagic) | **neu**: Starter 2 + geplante Aufgabe + Lebenszeichen + Morgen-Check |
| IB-Lab-Weiche (VM) | ja: `RaK Weiche-Waechter` 1.2.0 (jede Minute, Puls-Datei, Neustart) + Hetzner-Cron `waechter-neustarts` |
| IB-Lab-Abholer (VM) | teilweise: `ibl/laufwache.py` (Hänger-Grenze) + KI-Wächter (Abholer-Status, Mo–Fr 07–19:50) |
| Rho-Wandler (VM) | über den KI-Wächter (IB Lab/Rho/Transpara) mit überwacht, kein eigener Neustart-Wächter |
| Opus-Senf (VM-Aufgabe `RaK Opus-Senf VM-Opus`) | kein eigener Wächter. Die VM-Automaten haben nur den allgemeinen autark-Herzschlag (Hetzner-Cron „VM-Herzschlag lesen“) |
| Vara | keiner (Job `vara-schnellweg-waechter-n1` wartet in der Queue) |
| Formatierer (befund_format, Büro-PC) | Hänger-Erkennung im Programm, kein Lebenszeichen nach außen |
Der Morgen-Check ist so gebaut, dass weitere Dienste ihr Lebenszeichen in denselben Ordner legen können
(`<HOST>-<user>.json`). Ein eigenes Feld „dienst“ kommt dazu, wenn der erste weitere Dienst angeschlossen wird.

## Offen → Teil 2 (Folgeauftrag)
Einspielen (Tausch auf X:), Morgen-Check einrichten, Abnahme am Büro-PC (Starter 2, Aufgabe, Lebenszeichen, Start-Zeile mit Host),
Beleg der Ursache (rakscribe.log 02.12. 08:17–08:20), Morgen 03.12. belegen (Start-Zeilen RAKCLIENT04 + Peter-PC vor dem
ersten Diktat, Morgen-Check Exit 0), dann Abschluss in RaK Senf. Details: `FOLGEJOB-KAISCRIBE-AUTOSTART-UEBERALL-N1-EINSPIELEN.md`.

## Abschluss
Teil 1 ist fertig. KaiScribe @VERSION@ ist gebaut, getestet und liegt in main. Eingespielt ist noch nichts, das kommt heute ab 17:35.
- Ursache: Der Senf-Wächter hatte nur einen Startweg, die Autostart-Verknüpfung. Der Starter startete einmal und sah nie nach.
  Im gemeinsamen Log stand außerdem nicht, an welchem PC ein Wächter startet.
- Neu: Der Starter prüft nach 90 s nach und startet bis zu 3× neu. Dazu kommt eine geplante Aufgabe „bei Anmeldung“ als zweiter Weg.
- Jede Start-Zeile nennt jetzt PC und Benutzer. Jeder Wächter meldet sich jede Minute auf X:.
- Morgen-Check Mo–Fr 07:45 und 08:15: Fehlt an einem benutzten PC das Lebenszeichen, kommt eine kurze Meldung hier in RaK Senf.
  Ordifreie Tage bleiben still.
- Tests: 71 neue Prüfungen und alle 81 Testdateien grün.
