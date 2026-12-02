# kaiscribe-autostart-ueberall-n1-einspielen – SM-Wächter überall von selbst: Einspielen + Morgen-Check + Abnahme

Teil 2 von `kaiscribe-autostart-ueberall-n1` (Georg, RaK Senf, 02.12.2026: „Regel: es soll immer überall alles laufen, wenn wir in
der Früh starten.“). Teil 1 (Bau) ist erledigt: `BERICHT-KAISCRIBE-AUTOSTART-UEBERALL-N1.md`, Version **@VERSION@** in main.
Repo RaKScribe26. Ressourcen ordi + automaten-vm. Start frühestens Mi 02.12. 17:35.

> Rahmen (unverändert aus dem Auftrag): Änderungen an PCs/VM nur Mo–Do ab 17:30, Fr ab 13:30, WE. Büro-PC CASWS14 nie abmelden, nie
> Mo 06:30–09:30. Ausnahme: der bekannte Abmelde-Ablauf aus `BERICHT-KAISCRIBE-TAUSCH-531-JETZT.md`, nur nach Peters Go (Kanban #531).
> CAS nur über die Oberfläche. Nichts löschen. Vor jeder Änderung Sicherung `.bak-autostart-20261202`, Rückweg aufschreiben.
> Senf-JSON nie roh ausgeben, keine Vara-Zeile, keine Namen/Pat.-Nr. MELDUNGSRUHE: Meldungen nach außen nur über den Abschnitt
> `## Abschluss` des Berichts (die Queue stellt zu), Peter-Aufgaben nur per `kanban.py peter … --grund`.

## 1. Release + Tausch auf X:
- Release @VERSION@ per `build-exe.yml` (version=@VERSION@), Windows-UI-Test (EXE) grün, SHA256 notieren.
- Tausch `X:\KaiScribe\Programm\KaiScribe.exe` (+ `X:\RaKScribe\rakscribe26.exe`) wie beim Tausch #531: `kaiscribe_x_tauschen.ps1`
  (Sicherung `KaiScribe.exe.vor@VERSION@-….alt`). Die Wächter an allen PCs stellen sich selbst auf den Nachfolger um.
  Gemeinsamer Tausch: Ist am selben Abend ein anderer RaKScribe26-Tausch dran (z. B. `kaiscribe-lektor-scharf-n4`), dann nur EIN
  Tausch auf die höhere Version, die beide enthält.
- Rückweg: `kaiscribe_x_tauschen.ps1 -Schritt zurueck` (→ 3.33.12). Geplante Aufgabe je PC: `schtasks /Delete /TN "KaiScribe SM-Waechter (<user>)" /F`.
  Hetzner-crontab: `tools/waechter_morgencheck_einrichten.sh zurueck`.

## 2. Beleg der Ursache vom 02.12. (Lücke aus Teil 1, nur lesen)
- rakscribe.log (`X:\KaiScribe\Programm\rakscribe.log` + `.1`) am 02.12. zwischen 08:17:00 und 08:21:00: alle Zeilen
  `[SM] Autostart Wächter`, `[SM] Wächter-Prozess`, `[AUTOSTART]` (nur diese Zeilen, ohne Text).
  - `… Verknüpfung angelegt …` → die Verknüpfung fehlte an RAKCLIENT04 (Ursache 1), seit Georgs Hand-Start ist sie da.
  - keine Autostart-Zeile → die Verknüpfung war da, und der Start ist gescheitert oder kam nie (Ursache 2). Das fängt Starter 2 auf.
- Auch die Zeile von 07:27:39 (pid 28196) einordnen, wenn möglich (Brücken-Logs/laeufe dieses Zeitraums je PC).

## 3. Abnahme am Büro-PC (Sitzung cas, nach dem Tausch)
- rakscribe.log: `[SM] Wächter-Prozess @VERSION@ gestartet (CASWS14/cas, pid …` (bzw. der Nachfolger mit `, Nachfolger`).
- `[SM] Lebenszeichen geschrieben: X:\KaiScribe\Daten\waechter\CASWS14-cas.json`. Die Datei wird jede Minute neuer: zweimal
  im Abstand von 2 min lesen, nur `version`/`zeit_text`/`zustand` ausgeben.
- `[SM] Autostart Wächter: Starter nachgezogen …; geplante Aufgabe „KaiScribe SM-Waechter (cas)“ angelegt …`. Prüfen mit
  `schtasks /Query /TN "KaiScribe SM-Waechter (cas)" /V /FO LIST` (Trigger bei Anmeldung, Benutzer cas, Aktion wscript … sm_waechter_start.vbs).
  Steht dort `NICHT angelegt (Rückgabe …)`, den Grund in den Bericht schreiben. Die Verknüpfung bleibt dann der Weg; kein Admin-Umbau.
- `%APPDATA%\KaiScribe\sm_waechter_start.vbs` beginnt mit `' KaiScribe-SM-Waechter-Starter 2`.
- Starter-Probe ohne Abmelden: `wscript //B //Nologo "%APPDATA%\KaiScribe\sm_waechter_start.vbs"` einmal von Hand starten. In
  `starter.log` müssen stehen: `SM-Wächter-Starter: Anmeldung CASWS14/cas` und `SM-Wächter läuft schon – nichts zu tun`. Danach muss
  `X:\KaiScribe\Daten\waechter\CASWS14-cas.anmeldung.txt` da sein. Damit ist bewiesen, dass das VBS fehlerfrei läuft (am Hetzner nicht prüfbar).
- Optional (nur wenn ohnehin ein Abmelde-Ablauf mit Peters Go läuft): nach der Neuanmeldung in starter.log
  `SM-Wächter gestartet … s nach der Anmeldung` + `SM-Wächter läuft 90 s nach dem Start`.
- Rot → Fix im Repo (Teil-1-Werkzeuge, Gate `tests/offline/test_autostart_ueberall.py`) oder Rückweg aus Punkt 1.

## 4. Morgen-Check einrichten (Hetzner + VM)
- `bash tools/waechter_morgencheck_einrichten.sh` aus der Arbeitskopie. Es kopiert nach `~/cj/work/kaiscribe-morgencheck/prog`, lädt
  den Leseteil per scp auf `dexa-rakauto:C:\RaK\einrichtung\frogdiag\` und trägt die crontab-Zeilen 07:45/08:15 Mo–Fr ein
  (vorher Sicherung `crontab.bak-autostart-20261202`).
- Probe ohne Senden: `python3 ~/cj/work/kaiscribe-morgencheck/prog/waechter_morgencheck.py --jetzt <heute>T20:00`. Erwartet wird
  Exit 0, und im Log steht CASWS14 grün (Lebenszeichen aus Punkt 3). Die VM-Ausgabe enthält nur PC/Benutzer/Zeiten/Zähler.
- `SENF_GRUPPE` in `~/cj/work/opus-senf/einstellungen.conf` gesetzt? (Gleiches Ziel wie die übrigen Senf-Meldungen. Nicht ändern.)

## 5. Morgen Do 03.12. (Folge-Kontrolle ab 08:20, nur lesen) – „fertig“ laut Auftrag
- rakscribe.log 03.12. ab 06:00: Start-Zeilen `Wächter-Prozess @VERSION@ gestartet (RAKCLIENT04/plaza, …` UND von einem Peter-PC
  (`CASWS08/…` oder `CASWS10/…`), jeweils **vor dem ersten Diktat** dieses PCs (erstes `[SM] … erkannt` bzw. erste Brücken-Zeile).
- `~/cj/work/kaiscribe-morgencheck/lauf.log`: Läufe 07:45 und 08:15 mit Exit 0 (cron.log). Gab es eine Meldung, dann mit Grund.
- Lebenszeichen-Dateien je PC (nur Name, Version, Alter).
- Beides grün → Abschluss (≤ 4 Zeilen) in RaK Senf über `## Abschluss`. Kanban-Karte schließen.
- Fehlt RAKCLIENT04 trotzdem, gibt es zwei Möglichkeiten. a) Er bekommt die Morgen-Check-Meldung, und es gibt einen 1-Zeilen-Hinweis
  für Georg vor Ort: „An RAKCLIENT04 einmal `X:\KaiScribe\Programm\KaiScribe.exe` doppelklicken – ab der nächsten Anmeldung
  startet der Senf-Wächter von selbst.“ b) Rot laut Auftrag: Rollback (Punkt 1) + Grund, Fix-Job.
- Diese Kontrolle als eigenen Folgeauftrag `kaiscribe-autostart-ueberall-n1-kontrolle` einreihen (not-before 03.12. 08:20,
  nur lesen, `--ressource automaten-vm`), falls dieser Lauf vorher endet.

## Meldung nach außen (erst wenn belegt live)
Abschluss in RaK Senf (≤ 4 Zeilen), z. B.:
„Senf-Wächter @VERSION@ läuft: startet an jedem Diktier-PC bei der Anmeldung von selbst (prüft nach, startet neu, zweiter Weg über
geplante Aufgabe). Jede Start-Zeile nennt den PC. Morgen-Check Mo–Fr 07:45/08:15 meldet hier, wenn an einem benutzten PC der
Senf fehlt; alles grün = still.“
