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

## Was jetzt anders ist (Version 3.33.13)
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

## Teil 2: Einspielen + Abnahme (Do 03.12.2026 Abend, Job kaiscribe-autostart-ueberall-n1-einspielen)
- **Tausch**: gemeinsamer Tausch auf **3.33.16** (enthält 3.33.13 + 3.33.15 + Mammo-Maske, laut Nachträgen eigener Job-Zusammenlegung). Ruhe 193 min, `kaiscribe_x_tauschen.ps1` 2.1 `-Schritt exe` im ersten Anlauf ok um 21:08–21:09.
  SHA256 f41b5dd1a7df…59e739a, 56890187 B (KaiScribe.exe = rakscribe26.exe). Sicherungen `KaiScribe.exe.vor3.33.16-20261203-210834.alt` und `rakscribe26.exe.vor3.33.16-20261203-210901.alt` (Inhalt = 3.33.12, SHA 7c37b972f441; das Skript hängt die NEUE Version an den Namen). Rückweg: `-Schritt zurueck` (→ 3.33.12).
  Der alte Wächter am Büro-PC stellte sich selbst um (21:10:15 „Nachfolger gestartet“), kein Abmelden nötig.
- **Büro-PC (CASWS14/cas) abgenommen**: `Wächter-Prozess 3.33.16 gestartet (CASWS14/cas, pid 47292, Nachfolger; Senf kp, rg; IB Lab kp, rg)`; Lebenszeichen `CASWS14-cas.json` wird jede Minute neuer (21:12:22 → 21:14:22, version 3.33.16, zustand laeuft); geplante Aufgabe „KaiScribe SM-Waechter (cas)“ vom Wächter selbst angelegt (Trigger bei Anmeldung, Benutzer cas, wscript … sm_waechter_start.vbs, Status Bereit; Letztes Ergebnis 267011 = noch nie gelaufen, normal); `sm_waechter_start.vbs` beginnt mit „Starter 2“;
  Starter-Probe von Hand: starter.log (UTF-16) `SM-Wächter-Starter: Anmeldung CASWS14/cas` + `SM-Wächter läuft schon – nichts zu tun`, `CASWS14-cas.anmeldung.txt` angelegt, weiter nur 1 Wächter (2 Prozesse). Kein Traceback im RL seit dem Tausch. Nicht geprüft: Start nach echter Neuanmeldung (kein Abmelden, kein Peter-Go) – das zeigt erst die Morgen-Kontrolle an den PCs ohne Dauersitzung.
- **Ursache 02.12. (belegt)**: RL 08:17:49–52: `Wächter-Prozess 3.33.12 gestartet (pid 4984 …)` + `Autostart Wächter: Starter neu …; Verknüpfung angelegt: C:\Users\plaza\…\Startup\KaiScribe SM-Waechter.lnk` (Georgs Hand-Start). Also **Ursache 1**: an RAKCLIENT04 (Konto plaza) fehlte die Autostart-Verknüpfung; Ursache 2 (Verknüpfung da, Start gescheitert) ist an diesem Tag nicht belegt. Zeile 07:27:39 (pid 28196, 3.33.12): Host/Benutzer stehen in 3.33.12-Zeilen nicht (erst ab 3.33.13), keine Ende- und keine Autostart-Zeile → nicht einzuordnen.
- **Morgen-Check eingerichtet** (`tools/waechter_morgencheck_einrichten.sh`): Skripte in `~/cj/work/kaiscribe-morgencheck/prog`, Leseteil auf `dexa-rakauto:C:\RaK\einrichtung\frogdiag\`, crontab Mo–Fr 07:45/08:15 (Sicherung `crontab.bak-autostart-20261202`; Rückweg `waechter_morgencheck_einrichten.sh zurueck`). `SENF_GRUPPE` in `~/cj/work/opus-senf/einstellungen.conf` ist gesetzt (nicht geändert). Probe `--jetzt 2026-12-03T21:20` (ohne Senden): Exit 0, CASWS14 grün; CASWS10 und RAKCLIENT04 „fehlt“ (dort läuft heute Abend noch kein Wächter 3.33.16 – erwartet; die Folge-Kontrolle zeigt, ob sie morgen von selbst starten).
- **Offen**: Punkt 5 (Morgen-Beleg RAKCLIENT04 + Peter-PC vor dem ersten Diktat, Morgen-Check 07:45/08:15 Exit 0) = Folgejob `kaiscribe-autostart-ueberall-n1-kontrolle`, ab Fr 04.12. 08:20, nur lesen. Wegen des späten Tauschs (Do 21:09) gilt Fr 04.12. statt Do 03.12. als erster Morgen. Abschluss nach außen erst danach.

## Abschluss
Eingespielt ist es: Der Senf-Wächter 3.33.16 läuft am Büro-PC und meldet sich jede Minute. Die zweite Startmöglichkeit (geplante Aufgabe bei der Anmeldung) ist dort angelegt, der Probestart war fehlerfrei.
- Am 02.12. fehlte an RAKCLIENT04 die Autostart-Verknüpfung, erst Georgs Hand-Start hat sie angelegt. Das ist jetzt behoben, und der Wächter prüft nach und startet bis zu 3× neu.
- Der Morgen-Check läuft Mo–Fr 07:45/08:15 und meldet hier nur, wenn an einem benutzten PC der Senf fehlt.
- Ob es an RAKCLIENT04 und Peters PC wirklich von selbst startet, sehen wir erst am Fr 04.12. früh; dann kommt die Bestätigung.
