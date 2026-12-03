# kaiscribe-umzug-n3-rakscribe-weg – Werkzeuge (03.12.2026)

`X:\RaKScribe` → `X:\_Archiv\20261203\RaKScribe` (nichts gelöscht). Alle Skripte laufen vom Hetzner aus:
`vm.sh <skript.ps1> [weitere Dateien]` lädt das Skript nach `%TEMP%\ksn3` der Automaten-VM und startet es als rakauto in der
angemeldeten Sitzung (`schtasks /it`, X: über `C:\RaK\laufwerke.cmd`). Argumente gibt man über `ARGS="-Seit …"` mit. Die Ausgabe
landet in `<skript>_aus.u8`.

| Skript | Zweck |
|---|---|
| `inv1.ps1`, `inv2.ps1` | Bestandsaufnahme (nur lesen): X:\RaKScribe neueste Dateien, VM-Dateien/Aufgaben mit RaKScribe-Pfad, Brücken-/Formatierer-Versionen, `[dienst-alt]` |
| `buero_inv.ps1` | Büro-PC (über Ordi-Peer, gzip+Base64): Prozesse, Autostart, HKCU ViewProgramm, ini-Schlüssel |
| `buero_ini.ps1` | Büro-PC: `%LOCALAPPDATA%\RaK-Befund\RaKScribe-Format.ini` + `zentral`/`db_briefkasten` auf X:\KaiScribe (alter Test-Formatierer 2.5.10), Sicherung `.vor-umzug-n3-*` |
| `s1.ps1` | Ruhe abwarten, DB-Dienst sanft stoppen, `X:\RaKScribe\Daten\anfrage` → `anfrage.aus-umzug-n3-*`, DB-Dienst starten (ohne `[dienst-alt]`) |
| `spiegel_aus.ps1` | als **rakadmin** (`ssh dexa-vm-admin`): Aufgabe `\RaK\KaiScribe Uebergang-Spiegel` aus/an/lage |
| `gp.ps1 -Seit <ISO>` | Gegenprobe: neue/geänderte Einträge unter X:\RaKScribe seit Zeitpunkt |
| `s2.ps1 -Seit <ISO>` | Gegenprobe ≥ 30 min = 0, Prüfsummenliste, Verschieben, Prüfsummen nachher, RUECKWEG.txt + `rueckweg_rakscribe.ps1` ins Archiv, aenderungen.log |
| `nach.ps1 -Seit <ISO>` | Kontrolle danach: Lebenszeichen, DB-Dienst, Opus-Senf, DEXA-Automat (trocken), Formatierer-Zeiger (`zentral_umschalten.ps1 -Lage -Probe`) |
| `rueckweg_rakscribe.ps1` | Rückweg (liegt auch in `X:\_Archiv\20261203\`) |
