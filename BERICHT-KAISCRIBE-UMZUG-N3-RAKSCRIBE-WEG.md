# Bericht kaiscribe-umzug-n3-rakscribe-weg: X:\RaKScribe stillgelegt (Do 03.12.2026, 22:37–00:10)

Peter hat am 03.12. gefragt: „Brauchst du X/rakscribe noch? Verwirrt sonst nur.“ Darum gibt es auf X: jetzt nur noch `X:\KaiScribe`.
`X:\RaKScribe` liegt unverändert in **`X:\_Archiv\20261203\RaKScribe`**: 1237 Dateien, 977 029 004 Byte, die Prüfsummen vorher und
nachher sind gleich. Gelöscht wurde nichts. Gearbeitet habe ich nur außerhalb der Ordi-Zeit (Do ab 22:37). CAS und Plaza habe ich
nicht angefasst, die Roboter-Sperre ebenfalls nicht.

## 1. Wer hat X:\RaKScribe noch benutzt? (Bestand, nur gelesen, 22:40–23:15)

Die Belege kommen aus der Automaten-VM (als rakauto mit `schtasks /it`, `tools/vm/umzug_n3/inv1.ps1` und `inv2.ps1`) und aus dem
Büro-PC über den Ordi-Peer (`buero_inv.ps1`). Die Rohausgaben liegen in `~/cj/work/kaiscribe-umzug-n3-rakscribe-weg/`.

| Stelle | Zugriff auf X:\RaKScribe | Befund | Maßnahme |
|---|---|---|---|
| VM-Aufgabe `\RaK\KaiScribe Uebergang-Spiegel` (umzug-n2) | **schreibt** `Bruecke\*` und `Daten\senf\*` jede Minute (zuletzt 21:35) | Das war der eigentliche Schreiber von `senf`. Opus-Senf selbst schreibt längst nach X:\KaiScribe. Am 02.12. stand im Log ein „Not enough space“ | Aufgabe **deaktiviert** (rakadmin, `spiegel_aus.ps1 -Schritt aus`) |
| VM DB-Dienst 2.5.41, Teil `[dienst-alt]` | **schreibt** `Daten\dienst.json` als Puls alle paar Sekunden | Seit 25.11. kamen dort **0 Anfragen**. Kein PC fragt mehr im alten Briefkasten | DB-Dienst sanft gestoppt (`db-dienst.stopp`, vorher Ruhe abgewartet). Den leeren Ordner `Daten\anfrage` habe ich in `anfrage.aus-umzug-n3-…` umbenannt und den Dienst neu gestartet. Er läuft seit 23:15:59 nur mit `[dienst] … X:\KaiScribe\Daten`, `[dienst-alt]` gibt es nicht mehr |
| `kaiscribe_x_tauschen.ps1` (ris-mods) | **schreibt** `rakscribe26.exe` beim Tausch, zuletzt 21:06 mit 3.33.16 | Die Datei kommt nur noch auf die Liste, wenn es sie gibt (`$ZIELE … Test-Path`). Fehlt sie, wird sie nicht neu angelegt | keine Änderung nötig. Die 17 `.alt`-Kopien sind mit ins Archiv gegangen |
| DEXA-Automat (dexabot) `ZENTRAL = X:\RaKScribe\Bruecke` | **liest** Peters Freigabe `dexa_trotzdem_<Nr>.txt` | Die Freigabe kam bisher nur über den Spiegel dorthin. Ohne Spiegel wäre sie unsichtbar geblieben | **dexa_automat 1.8.19**: X:\KaiScribe\Bruecke zuerst, der alte Ort bleibt stiller Rückfall. Tausch 22:58 mit `werkzeuge/vm_u3/u3_vm.ps1`, siehe unten |
| QR-Schalter `qrblk_schalter.ps1`, `qrn1b_notschalter.ps1` (ris-mods, von `mac/qrblk_schalter.py`/`qrn2_schalter.py` hochgeladen) | **schreiben** `\\casmed\casmed$\RaKScribe\Bruecke\qr_*.txt` | Seit 21.11. wirkten sie nur über den Spiegel (die Formatierer 2.5.40 lesen X:\KaiScribe) | auf `X:\KaiScribe\Bruecke` umgestellt |
| `automaten_vm/abholer_beleg.ps1` (Lesewerkzeug) | liest `Daten\protokolle`, `Daten\laeufe` | Das Werkzeug lieferte seit 21.11. leere Zähler | X:\KaiScribe zuerst, der alte Ort als Rückfall |
| Formatierer-Zeiger `fmt_zip_vm.py`/`zentral_umschalten.ps1` | – | Beide nehmen schon seit n2 X:\KaiScribe\Formatierer, ein `X:\RaKScribe\Formatierer` gibt es nicht mehr. Nur der Hilfetext war alt | Hilfetext korrigiert |
| Formatierer CASWS15/CASWS03/VM | – | 2.5.40, protokollieren nach `X:\KaiScribe\Daten\protokolle` (heute 07:22/08:33) | – |
| Formatierer **2.5.10 am Büro-PC** (Testläufe, zuletzt 01.12. 17:41–20:49) | schrieb `Daten\protokolle\format_CASWS14.log` und hätte den Ordner beim nächsten Testlauf neu angelegt | Er läuft gerade nicht. In der ini standen nur `ki`-Werte, die Pfade waren also die alten Standardwerte | `%LOCALAPPDATA%\RaK-Befund\RaKScribe-Format.ini` um `zentral = X:\KaiScribe\Bruecke` und `db_briefkasten = X:\KaiScribe\Daten` ergänzt, Sicherung `.vor-umzug-n3-20261203-231424` |
| Brücken der Befund-PCs | – | CASWS10 2.5.40, RAKCLIENT04 2.5.35, CASWS14 2.5.40, CASWS08 2.5.27. Alle ≥ 2.5.27, also X:\KaiScribe. Ein `rakscribe_exe = X:\RaKScribe\…` in alten bruecke.ini wird zu `X:\KaiScribe\Programm\KaiScribe.exe` | – |
| KaiScribe-EXE von X:\RaKScribe (CAS-ViewProgramm/Autostart nicht umgestellter Benutzer) | – | `X:\RaKScribe\rakscribe.log` ist seit **21.11. 05:02** unverändert, also hat seit 12 Tagen kein PC die alte EXE gestartet. Büro-PC: ViewProgramm/Autostart zeigen auf C:\KaiScribe bzw. X:\KaiScribe\Programm | – |
| KaiScribe-EXE (RaKScribe26) | liest `Daten\senf` als Zwilling | Fehlt X:\RaKScribe, nimmt die EXE X:\KaiScribe (`umzug.x_pfad`, `senf_anzeige.ordner_kandidaten`) | keine neue EXE nötig. Im Quelltext ist der Standard `SENF_ORDNER` jetzt X:\KaiScribe (wirkt ab der nächsten Version, das Verhalten bleibt gleich) |
| RaK-Start 1.8 (custom.bat, alle PCs) | – | X:\KaiScribe vor X:\RaKScribe | – |
| Opus-Senf, Vara, Weiche, Lernen, Übung (VM) | nur lesend als Rückfall (Notaus-Tupel, Zwilling) | schreiben nach X:\KaiScribe | – |
| Lebenszeichen `X:\KaiScribe\Daten\waechter` | – | Bisher gibt es nur `CASWS14-cas`, das Lebenszeichen kam erst mit 3.33.16 heute 21:09. CASWS10, RAKCLIENT04 und CASWS08 kommen mit dem ersten Start am Fr 04.12. dazu (Morgen-Check 07:45/08:15) | – |

Nicht direkt prüfen konnte ich CASWS10, RAKCLIENT04, CASWS15 und CAS03NEU (die Admin-Freigaben sind zu). Für sie gelten die Spuren auf
X: aus der Tabelle: Brücken- und Formatierer-Protokolle, das alte rakscribe.log und die RaK-Start-Protokolle.

## 2. Umgestellt (Code, gepusht nach main)

- **dexabot `946ef9b`**: dexa_automat 1.8.19 (`trotzdem_da`, ZENTRAL als Tupel, Test `tests/test_dexa_automat_1819.py`). Alle
  Repo-Tests sind grün, Werkzeug `werkzeuge/vm_u3/u3_vm.ps1`. VM-Tausch 22:58:13 zwischen zwei Takten, Sicherung
  `C:\RaK\dexa-automat.bak-20261203-u3`, SHA rückgelesen. Seitdem läuft jeder Takt mit rc 0, `DEXA_STAND automat=1.8.19 offen=0`, FEHLER 0.
- **ris-mods `46b176b`, `6d6c310`**: QR-Schalter-Skripte, abholer_beleg (protokolle + laeufe), Hilfetexte (fmt_zip_vm, qrblk/qrn2,
  dexa_schatten, vara_weg).
- **RaKScribe26** (dieser Commit): `SENF_ORDNER_STANDARD` = X:\KaiScribe\Daten\senf, Docstrings, config.ini-Beispiel, Test angepasst;
  Werkzeuge `tools/vm/umzug_n3/` (vm.sh, Bestand, s1/s2/nach, Rückweg, LIESMICH). Offline-Tests test_senf_anzeige, test_umzug,
  test_config, test_produktname grün (uv-Python 3.14 mit tkinter).
- Büro-PC: die ini-Ergänzung oben. VM: Spiegel-Aufgabe aus, DB-Dienst ohne alten Briefkasten. Beides steht in
  `C:\RaK\einrichtung\aenderungen.log`.

## 3. Gegenprobe (Brief Punkt 3)

Ab 23:17:20 (Spiegel aus, `[dienst-alt]` weg) bis 23:48:47, also **31 min**, gab es unter X:\RaKScribe rekursiv **0** neue oder geänderte
Einträge (1252 Einträge, LastWriteTime/CreationTime). Zwischenstände 23:20 und 23:30 lagen ebenfalls bei 0. Den Opus-Senf-Takt (jede Minute),
den DEXA-Takt (alle 2 min) und den DB-Dienst-Puls deckt das ab.

## 4. Verschoben und belegt

- `s2.ps1`: Prüfsummenliste `X:\_Archiv\20261203\RaKScribe-sha256.txt` (SHA256, Byte, Pfad). Um **23:50:53** ging `Move-Item` als Umbenennen
  auf demselben Share. Nachher sind es 1237 Dateien mit **gleichen Prüfsummen**, `X:\RaKScribe` gibt es nicht mehr. Auf X: liegen jetzt nur
  `KaiScribe` und `KaiScribe-Übung` (der Übungsordner war schon vorher da).
- **KaiScribe-Start belegt** (Büro-PC CASWS14/cas über den Ordi-Peer, 23:54–23:55): Ich habe den alten SM-Wächter beendet und
  `sm_waechter_start.vbs` gestartet. starter.log meldet `SM-Wächter gestartet: X:\KaiScribe\Programm\KaiScribe.exe – 17 s nach der Anmeldung`.
  Das Lebenszeichen `CASWS14-cas.json` hat einen neuen Start (pid 87580), Version 3.33.16, Zustand `laeuft`, geändert 23:55:18.
- **Senf-Ablage**: Die Aufgaben „RaK Opus-Senf Takt/Sono/VM-Opus“ laufen nach dem Verschieben jede Minute mit rc 0, Takt 23:53:04
  (`neu_reif 0`, nachts keine neuen Diktate). Ablage `X:\KaiScribe\Daten\senf`, zuletzt 21:34.
- **DEXA-Automat**: Takte 23:52 und 23:54 mit rc 0, 1.8.19, FEHLER 0. Trockenprobe auf der VM: `ZENTRAL` X:\KaiScribe\Bruecke da,
  X:\RaKScribe\Bruecke weg, `trotzdem_da` läuft ohne Fehler.
- **Formatierer-Zeiger**: `zentral_umschalten.ps1 -Lage -Probe` meldet `zeiger=2.5.40-c5a71f9`, alle Versionsordner „ok“ (X:\KaiScribe\Formatierer).
- **DB-Dienst**: Seit dem Verschieben gibt es 0 Fehler und 0 `[dienst-alt]`. `X:\KaiScribe\Daten\dienst.json` wird weiter erneuert.

## 5. Rückweg

Im Archiv liegen `X:\_Archiv\20261203\RUECKWEG.txt` und `rueckweg_rakscribe.ps1` (als rakauto). Das Skript verschiebt den Ordner
zurück, benennt `anfrage` zurück und startet den DB-Dienst sanft neu. Danach als rakadmin
`C:\RaK\einrichtung\u3\spiegel_aus.ps1 -Schritt an`. Für den DEXA-Automaten ist kein Rückweg nötig (er liest beide Orte). Falls doch:
`u3_vm.ps1 -Schritt zurueck` = 1.8.18. Büro-PC-ini: die Sicherung `.vor-umzug-n3-*` zurückkopieren. Einen Rückweg habe ich nicht gebraucht.

## 6. Nachkontrolle

`nach.ps1 -Seit 2026-12-03T23:50:53` um **00:06** (15 min nach dem Verschieben):
- `X:\RaKScribe` gibt es weiterhin nicht, es wurde also nicht neu angelegt. Archiv, RUECKWEG.txt und das Rückweg-Skript sind da.
- Das Lebenszeichen CASWS14-cas ist von 00:05:19 (3.33.16, `laeuft`, Start 23:55).
- DB-Dienst: 2 Logzeilen, 0 Fehler, 0 `[dienst-alt]`, `dienst.json` (neu) von 00:06:04.
- Opus-Senf: Takt/Sono 00:06:01 mit rc 0, senf-Log seit dem Verschieben 0 Fehler. Der Spiegel steht seit 21:35 still.
- DEXA: `DEXA_STAND 2026-12-04T00:06:01 automat=1.8.19 offen=0`, automat.log 0 Fehler, Trockenprobe wie oben.
- Formatierer-Zeiger 2.5.40-c5a71f9, alle Versionsordner ok.

## Restpunkte (kein Handlungsbedarf für Peter)

- Die Mac-Kopie von ris-mods wird nicht automatisch gepullt. Wer `qrblk_schalter.py`/`qrn2_schalter.py` aus einem alten Mac-Stand startet,
  bekommt einen Fehler (Ordner fehlt). Neu angelegt wird dabei nichts. main ist richtig.
- Alte Diagnose-Kopien auf der VM (`C:\RaK\einrichtung\frogdiag\kf_chk.ps1`, `frog_diag.py`) lesen nur X:\RaKScribe und liefern leere
  Zähler. Die gepflegten Fassungen in `tools/vm/` lesen X:\KaiScribe.
- `C:\RaKScribe-Py` (Büro-PC, VM) und `%LOCALAPPDATA%\RaKScribe` (Austausch Brücke ↔ EXE) sind lokale Ordner, nicht X:. Sie bleiben
  bewusst (siehe Bericht n1).
- Ein Benutzer, der noch nie `KaiScribe-einrichten.cmd` ausgeführt hat und im CAS auf einen alten ViewProgramm-Eintrag klickt, sähe
  „Programm nicht gefunden“. Belegt ist seit 21.11. keiner; die Abhilfe wäre der Doppelklick auf `X:\KaiScribe\KaiScribe-einrichten.cmd`.

## Abschluss

`X:\RaKScribe` ist weg: Der Ordner liegt unverändert im Archiv `X:\_Archiv\20261203\RaKScribe` (1237 Dateien, Prüfsummen gleich, nichts gelöscht).
Vorher habe ich die letzten Nutzer auf `X:\KaiScribe` umgestellt: DEXA-Automat 1.8.19 (liest deine „trotzdem“-Freigaben), QR-Schalter, Spiegel aus, DB-Dienst nur noch neuer Briefkasten.
Danach 31 min Gegenprobe ohne Schreibzugriff. Nach dem Verschieben sind KaiScribe-Start (Büro-PC), Senf-Takt, DEXA-Takt und Formatierer-Zeiger grün.
Der Rückweg ist ein Skript neben dem Archiv (`RUECKWEG.txt`).
