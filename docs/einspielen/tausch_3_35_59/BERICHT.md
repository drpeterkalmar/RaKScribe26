# kaiscribe-3-35-59-tausch-wiederholen (Fr 18.12.2026, Lauf 18:30–18:50)

Stand: X: unverändert **3.35.56** (sha e54c160ff885). 3.35.59 freigegeben, Tausch **belegt** → Folgejob +2 h.

- Lage 18:35 / Tausch-Versuch 18:38 (`vm_tausch.py exe 3.35.59 … --trotzdem`): `KS_TAUSCH=belegt` – KaiScribe.exe auf X:
  an CASWS08 offen (Wächter CASWS08 „laeuft“, Lebenszeichen 0–1 min, Version 3.35.56). Ruhe: letzte Diktat-Ablage > 320 min.
  Keine Gewalt, kein RDP, nichts an CASWS08/casmed.
- Release-EXE 3.35.59 frisch geladen, sha256 9f2b5b2663b3…a46a44c00 = Soll (57754218 Bytes),
  `~/cj/work/kaiscribe-3-35-59-tausch-wiederholen/rel3.35.59/KaiScribe.exe`.
- main hat 3.35.60 (RH43), aber **ohne** Freigabe-Beleg → nicht nehmen, solange `docs/freigabe/3.35.60.json` fehlt/rot.
- Rückweg unverändert: jüngste Sicherung `KaiScribe.exe.vor3.35.56-20261218-051046.alt` (sha 0e75321e7a71); 37 Sicherungen.

## Am Hetzner nötig gewordene Fixes (committet)
- `docs/freigabe/3.35.59.json` fehlte (JSON ist gitignoriert, ging mit der Arbeitskopie des Vorgängers verloren) → aus dem
  eingecheckten `3.35.59.md` wiederhergestellt; `code_stand` des Tags 3.35.59 = Beleg (a31e62eba832-…-1522b4ba2f65),
  `freigabe.py ok 3.35.59 --commit 3.35.59` grün. Mit `git add -f` eingecheckt.
- `tools/buero/vm_tausch.py`: am Hetzner (Linux) automatisch `VM_SSH_HOST=dexa-vm-admin` (sonst scp „Connection closed“);
  fehlt das Vaultwarden-Kennwort rakauto, Ersatzweg `tools/buero/vm_tausch_task.ps1` (Einmal-Aufgabe als angemeldetes
  rakauto, Interactive, mit X:, Aufgabe danach weg). Hängengebliebener `signal.alarm(120)` aus `kennwort()` wird
  zurückgenommen (sonst rc 142 nach 2 min).

## Weiter
Folgejob `kaiscribe-3-35-59-tausch-wiederholen-2` (frühestens 20:45, gleiche Antwort-Adresse), Kette alle ~2 h bis
spätestens Mo 21.12. 06:20; dann ggf. eine Zeile „bitte an CASWS08 KaiScribe schließen“.

# kaiscribe-3-35-59-tausch-wiederholen-2 (Fr 18.12.2026, Lauf 20:46–20:55)

Stand: X: unverändert **3.35.56** (sha e54c160ff885). Tausch 20:51 erneut **belegt** → Glied 3 eingereiht.

- Lage 20:49: CASWS08 „laeuft“ (alter_min=1, 3.35.56), übrige PCs beendet; Ruhe: letzte Diktat-Ablage vor 457 min.
- `vm_tausch.py exe 3.35.59 9f2b5b26…4c00 … --trotzdem` 20:51: `KS_TAUSCH=belegt` („nicht umbenennbar“). Keine Gewalt.
- 3.35.60: `docs/freigabe/3.35.60.md` sagt FREIGEGEBEN, aber `freigabe.py ok 3.35.60 --commit 3.35.60` rot – die
  `3.35.60.json` ist nicht in main (gitignoriert, nicht mit `add -f` eingecheckt). Nicht selbst nachgebaut; bleibt 3.35.59,
  bis der RH43-Einspieljob den Beleg nachreicht.
- Rückweg unverändert (`KaiScribe.exe.vor3.35.56-20261218-051046.alt`, sha 0e75321e7a71; 37 Sicherungen).

## Weiter
`kaiscribe-3-35-59-tausch-wiederholen-3`, not_before 18.12. 22:52, `--after` Glied 2, Antwort telegram:-5447406641;
Prompt `~/cj/work/kaiscribe-3-35-59-tausch-wiederholen-2/folge3.prompt`. Antwort von Glied 2 = keine.

# kaiscribe-3-35-59-tausch-wiederholen-3 (Fr 18.12.2026, Lauf 22:58–23:08)

Stand: X: unverändert **3.35.56** (sha e54c160ff885). Tausch 23:03 erneut **belegt** → Glied 4 eingereiht.

- Lage 22:59: CASWS08 „laeuft“ (alter_min=0, 3.35.56), übrige PCs beendet; letzte Diktat-Ablage vor 587 min.
- 3.35.60 jetzt grün: `freigabe.py ok 3.35.60 --commit 3.35.60` → OK (Beleg `3.35.60.json` inzwischen in main).
  Release-EXE 3.35.60 nach `~/cj/work/kaiscribe-3-35-59-tausch-wiederholen-3/rel3.35.60/` (sha 006ce572…44bb4;
  `gh` liegt am Hetzner nur unter `~/.local/bin/gh`, nicht im PATH).
- `vm_tausch.py exe 3.35.60 006ce572…44bb4 … --trotzdem`: 1. Versuch Hochladen rc=1 (UNGLEICH, vorübergehend),
  2. Versuch 23:03 Hochladen gleich, `KS_TAUSCH=belegt` („nicht umbenennbar“). Keine Gewalt.
- Parallel lief Job `kaiscribe-rh43-tausch-3-35-60` (gleicher Tausch) – Glied 4 tauscht nicht erneut, wenn X: schon ≥ 3.35.60.
- Rückweg unverändert (`KaiScribe.exe.vor3.35.56-20261218-051046.alt`, sha 0e75321e7a71; 37 Sicherungen).

## Weiter
`kaiscribe-3-35-59-tausch-wiederholen-4`, not_before 19.12. 01:05, `--after` Glied 3, Antwort telegram:-5447406641;
Prompt `~/cj/work/kaiscribe-3-35-59-tausch-wiederholen-3/folge4.prompt`. Antwort von Glied 3 = keine.
Absprache mit `kaiscribe-rh43-tausch-3-35-60` (Nachtrag 23:06): Glied 4 bleibt die eine Tausch-Kette (Ziel 3.35.60);
in Glied 3 kein weiterer Tauschversuch, kein weiterer Folgejob.

## Abschluss
KaiScribe-Tausch noch nicht live: X: bleibt 3.35.56, weil KaiScribe an CASWS08 offen ist. Nächster Versuch automatisch
19.12. ab 01:05 mit 3.35.60 (freigegeben), weiter alle ~2 h bis Mo 21.12. 06:20.

# kaiscribe-3-35-59-tausch-wiederholen-4 (Sa 19.12.2026, Lauf 01:06–01:35)

Stand: X: unverändert **3.35.56** (sha e54c160ff885). Tausch 01:27 erneut **belegt** → Glied 5 eingereiht.

- Lage 01:08 und 01:25: CASWS08 „laeuft“ (alter_min=1, 3.35.56), übrige PCs beendet; letzte Diktat-Ablage vor > 700 min.
  (Auf der VM lief zur selben Zeit eine KaiScribe 3.35.61 als Gast – VM-Probe des kp-Evolution-Jobs, nicht X:.)
- 3.35.61: GitHub-Release vorhanden, aber `docs/freigabe/3.35.61.json` fehlt in main → nicht freigegeben, weiter 3.35.60.
- EXE 3.35.60 sha256 erneut geprüft (006ce572…44bb4 = Soll). `vm_tausch.py exe 3.35.60 … --trotzdem` 01:27: Hochladen
  gleich, `KS_TAUSCH=belegt` („nicht umbenennbar“). Keine Gewalt, nichts an CASWS08/casmed.
- Ein erster exe-Aufruf 01:10 wurde vom 600-s-Limit des Bash-Werkzeugs abgebrochen (Ausgabe verloren); `lage` danach
  zeigte X: unverändert. Für Folgeglieder: exe per `nohup … &` starten und mit `tail --pid` warten (im Prompt vermerkt).
- Rückweg unverändert (`KaiScribe.exe.vor3.35.56-20261218-051046.alt`, sha 0e75321e7a71; 37 Sicherungen).
- Logs: `~/cj/work/kaiscribe-3-35-59-tausch-wiederholen-4/` (lage2.txt, exe1.txt).

## Weiter
`kaiscribe-3-35-59-tausch-wiederholen-5`, not_before 19.12. 03:30, `--after` Glied 4, Antwort telegram:-5447406641;
Prompt `~/cj/work/kaiscribe-3-35-59-tausch-wiederholen-4/folge5.prompt` (beide NACHTRÄGE übernommen). Antwort von Glied 4 = keine.

## Abschluss
KaiScribe-Tausch noch nicht live: X: bleibt 3.35.56, weil KaiScribe an CASWS08 offen ist. Nächster Versuch automatisch
19.12. ab 03:30 mit 3.35.60 (bzw. 3.35.61, sobald freigegeben), weiter alle ~2 h bis Mo 21.12. 06:20.

# kaiscribe-3-35-59-tausch-wiederholen-5 (Sa 19.12.2026, Lauf 03:31–03:40)

Stand: X: unverändert **3.35.56** (sha e54c160ff885). Tausch 03:36 mit **3.35.61** erneut **belegt** → Glied 6 eingereiht.

- Ziel jetzt nur 3.35.61 (NACHTRAG 02:57; `docs/freigabe/3.35.61.json` auf main, Prüfung „FREIGABE 3.35.61 OK“ im exe-Lauf).
- Lage 03:33: CASWS08 „laeuft“ (alter_min=1, 3.35.56), übrige PCs beendet; letzte Diktat-Ablage vor 861 min.
- EXE 3.35.61 frisch aus `gh release download 3.35.61` (sha256 cba54892…846436 = Soll), Hochladen „gleich“.
  `vm_tausch.py exe 3.35.61 … --trotzdem` 03:36: `KS_TAUSCH=belegt` („nicht umbenennbar“). Nichts an CASWS08/casmed.
- Rückweg unverändert (`KaiScribe.exe.vor3.35.56-20261218-051046.alt`, sha 0e75321e7a71; 37 Sicherungen).
- Logs: `~/cj/work/kaiscribe-3-35-59-tausch-wiederholen-5/exe.txt`.

## Weiter
`kaiscribe-3-35-59-tausch-wiederholen-6`, not_before 19.12. 05:40, `--after` Glied 5, Antwort telegram:-5447406641;
Prompt `~/cj/work/kaiscribe-3-35-59-tausch-wiederholen-5/folge6.prompt` (alle drei NACHTRÄGE, Ziel 3.35.61). Antwort Glied 5 = keine.

## Abschluss
KaiScribe-Tausch noch nicht live: X: bleibt 3.35.56, weil KaiScribe an CASWS08 offen ist. Nächster Versuch automatisch
19.12. ab 05:40 mit 3.35.61 (freigegeben), weiter alle ~2 h bis Mo 21.12. 06:20.

# kaiscribe-3-35-59-tausch-wiederholen-6 (Sa 19.12.2026, Lauf 05:41–05:50)

Stand: X: unverändert **3.35.56** (sha e54c160ff885). Tausch 05:46 mit **3.35.62** erneut **belegt** → Glied 7 eingereiht.

- Ziel jetzt nur 3.35.62 (NACHTRAG 05:10; `docs/freigabe/3.35.62.json` auf main, „FREIGABE 3.35.62 OK freigegeben 05:05:09“).
- Stolperstein: erster exe-Lauf meldete „FREIGABE 3.35.62 NICHT FREIGEGEBEN – Code ≠ geprüfter Stand“, weil der Tag
  3.35.62 im Worktree fehlte. Nach `git fetch --tags origin` OK. Im Folge-Prompt vermerkt.
- Lage 05:43: CASWS08 „laeuft“ (alter_min=1, 3.35.56), übrige PCs beendet; letzte Diktat-Ablage vor 991 min.
- EXE 3.35.62 frisch aus `gh release download 3.35.62` (sha256 865382cc…728a626 = Soll), Hochladen „gleich“.
  `vm_tausch.py exe 3.35.62 … --trotzdem` 05:46: `KS_TAUSCH=belegt` („nicht umbenennbar“). Nichts an CASWS08/casmed.
- Rückweg unverändert (`KaiScribe.exe.vor3.35.56-20261218-051046.alt`, sha 0e75321e7a71; 37 Sicherungen).
- Logs: `~/cj/work/kaiscribe-3-35-59-tausch-wiederholen-6/exe.txt`.

## Weiter
`kaiscribe-3-35-59-tausch-wiederholen-7`, not_before 19.12. 07:50, `--after` Glied 6, Antwort telegram:-5447406641;
Prompt `~/cj/work/kaiscribe-3-35-59-tausch-wiederholen-6/folge7.prompt` (alle NACHTRÄGE, Ziel 3.35.62). Antwort Glied 6 = keine.

## Abschluss
KaiScribe-Tausch noch nicht live: X: bleibt 3.35.56, weil KaiScribe an CASWS08 offen ist. Nächster Versuch automatisch
19.12. ab 07:50 mit 3.35.62 (freigegeben), weiter alle ~2 h bis Mo 21.12. 06:20.

# kaiscribe-3-35-59-tausch-wiederholen-7 (Sa 19.12.2026, Lauf 07:56–08:05)

Stand: X: unverändert **3.35.56** (sha e54c160ff885). Tausch 08:00 mit **3.35.63** erneut **belegt** → Glied 8 eingereiht.

- Ziel jetzt nur 3.35.63 (NACHTRAG 07:43; Freigabe-Beleg auf main, Commit 0df14c9, „FREIGABE 3.35.63 OK freigegeben 07:37:22“).
- EXE 3.35.63 frisch aus `/opt/homebrew/bin/gh release download 3.35.63` (57789574 B, sha256 1f8d0779…634b6f = Soll),
  Hochladen „gleich“. `~/.local/bin/gh` und `timeout` gibt es am Mac nicht (im Folge-Prompt korrigiert).
- Lage 07:58: CASWS08 „laeuft“ (alter_min=0, 3.35.56), übrige PCs beendet; letzte Diktat-Ablage vor 1126 min.
- `vm_tausch.py exe 3.35.63 … --trotzdem` 08:00: `KS_TAUSCH=belegt` („nicht umbenennbar“). Nichts an CASWS08/casmed.
- Rückweg unverändert (`KaiScribe.exe.vor3.35.56-20261218-051046.alt`, sha 0e75321e7a71; 37 Sicherungen).
- Logs: `~/cj/work/kaiscribe-3-35-59-tausch-wiederholen-7/exe.txt`.

## Weiter
`kaiscribe-3-35-59-tausch-wiederholen-8`, not_before 19.12. 10:00, `--after` Glied 7, Antwort telegram:-5447406641;
Prompt `~/cj/work/kaiscribe-3-35-59-tausch-wiederholen-7/folge8.prompt` (NACHTRÄGE, Ziel 3.35.63). Antwort Glied 7 = keine.

## Abschluss
KaiScribe-Tausch noch nicht live: X: bleibt 3.35.56, weil KaiScribe an CASWS08 offen ist. Nächster Versuch automatisch
19.12. ab 10:00 mit 3.35.63 (freigegeben), weiter alle ~2 h bis Mo 21.12. 06:20.

# kaiscribe-3-35-59-tausch-wiederholen-8 (Sa 19.12.2026, Lauf 10:00–10:10)

Stand: X: unverändert **3.35.56** (sha e54c160ff885). Tausch 10:03 mit **3.35.63** erneut **belegt** → Glied 9 eingereiht.

- Ziel 3.35.63 (Freigabe-Beleg auf main, „FREIGABE 3.35.63 OK freigegeben 07:37:22“). 3.35.64 steht auf main,
  hat aber keinen Freigabe-Beleg (`docs/freigabe/3.35.64.json` fehlt) → nicht verwendet.
- EXE 3.35.63 aus Glied 7 wiederverwendet (sha256 1f8d0779…634b6f = Soll, erneut geprüft), Hochladen „gleich“.
- Lage 10:01: CASWS08 „laeuft“ (alter_min=1, 3.35.56), übrige PCs beendet; letzte Diktat-Ablage vor 1249 min.
- `vm_tausch.py exe 3.35.63 … --trotzdem` 10:03: `KS_TAUSCH=belegt` – diesmal „KaiScribe an diesem PC liess sich nicht
  sanft schliessen“: auf der VM (DEXA, rakauto) läuft selbst ein fensterloses KaiScribe aus Temp (Start 09:35, nach dem
  Schließversuch neu 10:02; vermutlich Übung). Nicht angefasst (kein Stop-Process). Hauptblocker bleibt CASWS08.
  Nichts an CASWS08/casmed.
- Rückweg unverändert (`KaiScribe.exe.vor3.35.56-20261218-051046.alt`, sha 0e75321e7a71; 37 Sicherungen).
- Logs: `~/cj/work/kaiscribe-3-35-59-tausch-wiederholen-8/exe.txt`.

## Weiter
`kaiscribe-3-35-59-tausch-wiederholen-9`, not_before 19.12. 12:05, `--after` Glied 8, Antwort telegram:-5447406641;
Prompt `~/cj/work/kaiscribe-3-35-59-tausch-wiederholen-8/folge9.prompt` (NACHTRÄGE, Ziel 3.35.63, Hinweis VM-KaiScribe).
Antwort Glied 8 = keine.

## Abschluss
KaiScribe-Tausch noch nicht live: X: bleibt 3.35.56, weil KaiScribe an CASWS08 offen ist. Nächster Versuch automatisch
19.12. ab 12:05 mit 3.35.63 (freigegeben), weiter alle ~2 h bis Mo 21.12. 06:20.

# kaiscribe-3-35-59-tausch-wiederholen-9 (Sa 19.12.2026, Lauf 12:06–12:15)

Stand: X: unverändert **3.35.56** (sha e54c160ff885). Kein Tauschversuch: CASWS08 weiter belegt, und die neue Zielversion
**3.35.66** hat noch keinen Freigabe-Beleg.

- Ziel laut NACHTRAG 19.12. 11:36: **3.35.66** (3.35.65 + n12; SHA e4419fd1…a7e970e61; VM-Probe 3/3, Windows-UI-Test grün,
  Commit f42e0c6). `docs/freigabe/3.35.66.json` fehlt auf main (letzter Beleg 3.35.63) → laut Regel kein Tausch.
  3.35.63 nicht mehr verwendet (Ziel nie zurück).
- Lage 12:07: CASWS08 „laeuft“ (3.35.56, alter_min=1), übrige PCs beendet; letzte Diktat-Ablage vor 1375 min.
  Ein `exe --trotzdem` wäre wie in Glied 4–8 „belegt“ gewesen. Nichts an CASWS08/casmed, nichts an der VM-KaiScribe.
- Rückweg unverändert (`KaiScribe.exe.vor3.35.56-20261218-051046.alt`, sha 0e75321e7a71; 37 Sicherungen).

## Weiter
- `kaiscribe-freigabe-3-35-66-mac` (heavy, Browser): `freigabe.py pruefen` für 3.35.66, Beleg auf main; Antwort keine.
- `kaiscribe-3-35-59-tausch-wiederholen-10`, not_before 19.12. 14:10, `--after` Glied 9 + Freigabe-Job, Ziel 3.35.66,
  Antwort telegram:-5447406641; Prompt `~/cj/work/kaiscribe-3-35-59-tausch-wiederholen-9/folge10.prompt`. Antwort Glied 9 = keine.

## Abschluss
KaiScribe-Tausch noch nicht live: X: bleibt 3.35.56, weil KaiScribe an CASWS08 offen ist. Neues Ziel ist 3.35.66
(mit Hüft-/Becken-Vorlage). Ihr Freigabe-Beleg wird jetzt erzeugt. Nächster Tauschversuch automatisch ab 19.12. 14:10,
weiter alle ~2 h bis Mo 21.12. 06:20.

# kaiscribe-3-35-59-tausch-wiederholen-10 (Sa 19.12.2026, Lauf 14:11–14:20)

Stand: X: unverändert **3.35.56** (sha e54c160ff885). Kein Tauschversuch.

- Ziel 3.35.66 ist laut NACHTRAG 13:41 **rot** (Browser-Soll 242/243, Übungs-Anzeige-Maske; Fix a814188) → nicht tauschen.
  Die Nachfolgeversion 3.35.67 war um 14:11 noch nicht belegt (`docs/freigabe/3.35.67.json` fehlt; Job
  `kaiscribe-3-35-67-maskenfix-einspielen` läuft). Keine ältere Version getauscht (Ziel nie zurück).
- Lage 14:12: CASWS08 „laeuft“ (3.35.56, alter_min=1), übrige PCs beendet; letzte Diktat-Ablage vor 1500 min.
  Nichts an CASWS08/casmed, nichts an der VM-KaiScribe.
- Rückweg unverändert (`KaiScribe.exe.vor3.35.56-20261218-051046.alt`, sha 0e75321e7a71; 37 Sicherungen).

## Weiter
- `kaiscribe-3-35-59-tausch-wiederholen-11`, not_before 19.12. 16:15, `--after` Glied 10, Ziel = Version aus dem Nachtrag
  des 3.35.67-Jobs (sonst selbst prüfen), Antwort telegram:-5447406641; Prompt
  `~/cj/work/kaiscribe-3-35-59-tausch-wiederholen-10/folge11.prompt`. Antwort Glied 10 = keine.

## Abschluss
KaiScribe-Tausch noch nicht live: X: bleibt 3.35.56. KaiScribe ist an CASWS08 noch offen, und 3.35.66 ist bei der
Freigabe durchgefallen. Die korrigierte 3.35.67 wird gerade gebaut. Nächster Tauschversuch automatisch ab 19.12. 16:15,
danach weiter alle ~2 h bis Mo 21.12. 06:20.

# kaiscribe-3-35-59-tausch-wiederholen-11 (Sa 19.12.2026, Lauf 16:16–16:22)

Stand: X: unverändert **3.35.56** (sha e54c160ff885). Kein Tauschversuch.

- 3.35.66 bleibt rot (NACHTRAG 13:41). 3.35.67: Release gebaut (13:14), Windows-UI-Test 50491760707 grün, aber
  `docs/freigabe/3.35.67.json` fehlt auf main (16:17); Job `kaiscribe-3-35-67-maskenfix-einspielen` läuft noch
  (nicht rot) → kein eigener Folgejob dafür. Keine ältere Version getauscht (Ziel nie zurück).
- Lage 16:17: CASWS08 „laeuft“ (3.35.56, alter_min=1), übrige PCs beendet; letzte Diktat-Ablage vor 1625 min.
  Nichts an CASWS08/casmed, nichts an der VM-KaiScribe.
- Rückweg unverändert (`KaiScribe.exe.vor3.35.56-20261218-051046.alt`, sha 0e75321e7a71; 37 Sicherungen).

## Weiter
- `kaiscribe-3-35-59-tausch-wiederholen-12`, not_before 19.12. 18:20, `--after` Glied 11, Ziel ≥ 3.35.67 mit Beleg,
  Antwort telegram:-5447406641; Prompt `~/cj/work/kaiscribe-3-35-59-tausch-wiederholen-11/folge12.prompt`. Antwort Glied 11 = keine.

## Abschluss
KaiScribe-Tausch noch nicht live: X: bleibt 3.35.56. KaiScribe ist an CASWS08 noch offen, und die Freigabe der
korrigierten 3.35.67 läuft noch. Nächster Tauschversuch automatisch ab 19.12. 18:20, danach alle ~2 h bis Mo 21.12. 06:20.

# kaiscribe-3-35-59-tausch-wiederholen-12 (Sa 19.12.2026, Lauf 18:21–18:27)

Stand: X: unverändert **3.35.56** (sha e54c160ff885). Tausch auf 3.35.67 versucht → belegt.

- 3.35.67 freigegeben: `docs/freigabe/3.35.67.json` auf main (d248a6d), `freigabe.py ok 3.35.67 --commit 3.35.67` = OK,
  Windows-UI-Test 50491760707 grün. Release-EXE geladen: 57819839 B, sha256 3f385da3…05b6 = Soll.
- Lage 18:23: CASWS08 „laeuft“ (3.35.56, alter_min=0), übrige PCs beendet; letzte Diktat-Ablage vor 1751 min.
- `vm_tausch.py exe 3.35.67 … --trotzdem` 18:24: Hochladen gleich, dann `KS_TAUSCH=belegt` – KaiScribe.exe auf X:
  nicht umbenennbar (an CASWS08 offen). Nichts an CASWS08/casmed, nichts an der VM-KaiScribe.
- Rückweg unverändert (`KaiScribe.exe.vor3.35.56-20261218-051046.alt`, sha 0e75321e7a71; 37 Sicherungen).

## Weiter
- `kaiscribe-3-35-59-tausch-wiederholen-13`, not_before 19.12. 20:25, `--after` Glied 12, Ziel ≥ 3.35.67,
  Antwort telegram:-5447406641; Prompt `~/cj/work/kaiscribe-3-35-59-tausch-wiederholen-12/folge13.prompt`. Antwort Glied 12 = keine.

## Abschluss
KaiScribe-Tausch noch nicht live: X: bleibt 3.35.56. Die korrigierte 3.35.67 ist freigegeben und bereit, aber KaiScribe
ist an CASWS08 noch offen. Nächster Tauschversuch automatisch ab 19.12. 20:25, danach alle ~2 h bis Mo 21.12. 06:20.

# kaiscribe-3-35-59-tausch-wiederholen-13 (Sa 19.12.2026, Lauf 20:26–20:32)

Stand: X: unverändert **3.35.56** (sha e54c160ff885). Tausch auf 3.35.67 versucht → belegt.

- Ziel 3.35.67: `freigabe.py ok 3.35.67 --commit 3.35.67` = OK. Release 3.35.68 (18:55) existiert, hat aber keinen
  Freigabe-Beleg auf main → nicht genommen. Release-EXE 3.35.67 geladen: 57819839 B, sha256 3f385da3…05b6 = Soll.
- Lage 20:27: CASWS08 „laeuft“ (3.35.56, alter_min=1), übrige PCs beendet; letzte Diktat-Ablage vor 1875 min.
- `vm_tausch.py exe 3.35.67 … --trotzdem` 20:29: Hochladen gleich, dann `KS_TAUSCH=belegt` – KaiScribe.exe auf X:
  nicht umbenennbar (an CASWS08 offen). Nichts an CASWS08/casmed, nichts an der VM-KaiScribe.
- Rückweg unverändert (`KaiScribe.exe.vor3.35.56-20261218-051046.alt`, sha 0e75321e7a71; 37 Sicherungen).

## Weiter
- `kaiscribe-3-35-59-tausch-wiederholen-14`, not_before 19.12. 22:30, `--after` Glied 13, Ziel ≥ 3.35.67 (3.35.68 nur mit
  Beleg + grünem UI-Test), Antwort telegram:-5447406641; Prompt `~/cj/work/kaiscribe-3-35-59-tausch-wiederholen-13/folge14.prompt`.
  Antwort Glied 13 = keine.

## Abschluss
KaiScribe-Tausch noch nicht live: X: bleibt 3.35.56. Die freigegebene 3.35.67 ist bereit, aber KaiScribe ist an CASWS08
noch offen. Nächster Tauschversuch automatisch ab 19.12. 22:30, danach alle ~2 h bis Mo 21.12. 06:20.

# kaiscribe-3-35-59-tausch-wiederholen-14 (Sa 19.12.2026, Lauf 20:56–21:10) – TAUSCH GELUNGEN

Stand: X: = **3.35.67** (sha 3f385da38e21, 57819839 B). Kette beendet (kein Folgejob).

- Anlass: Peter 20:42 „schließ das Ding“ → Hermes beendete KaiScribe an CASWS08 20:53 per RDP (taskkill /T);
  Lebenszeichen CASWS08 steht seit 20:52:55 (Lage zeigt danach „laeuft“ mit wachsendem alter_min = veraltet).
- Ziel 3.35.67: `freigabe.py ok 3.35.67 --commit 3.35.67` = OK; 3.35.68/69/70 ohne Beleg auf main → nicht genommen.
  Release-EXE frisch geladen (`~/cj/work/kaiscribe-3-35-59-tausch-wiederholen-14/rel3.35.67/`), 57819839 B, sha256 3f385da3…05b6 = Soll.
- 20:58:43 `vm_tausch.py exe 3.35.67 … --trotzdem`: `KS_TAUSCH=ok`, alt e54c160ff885 (3.35.56) → Sicherung
  `KaiScribe.exe.vor3.35.67-20261219-205837.alt`, neu 3f385da38e21 zurückgelesen. Ruhe: letzte Diktat-Ablage vor 1906 min, keine Diktat-Brücke aktiv.
- Rückweg belegt (wie RUECKWEG.md): 20:59:59 `vm_tausch.py zurueck` → `KS_TAUSCH=ok SCHRITT=zurueck`, X: wieder e54c160ff885
  (57737052 B); 21:02:05 erneut `exe 3.35.67` → `KS_TAUSCH=ok`, X: 3f385da38e21 (57819839 B), Sicherung jetzt
  `KaiScribe.exe.vor3.35.67-20261219-210158.alt` (sha e54c160ff885 = 3.35.56). Rückweg ab jetzt: `vm_tausch.py zurueck` → 3.35.56.
- Abnahme ohne Befund-PC-Klicks: Freigabe-Beleg 3.35.67 (Soll-EXE 276/276 inkl. NB-MAMMO-RH58-VB-UEBER-SONO,
  NB-MAMMO-RH74-UNVERAENDERT, NB-MAMMO-OHNE-VB-GRUND, NB-SENF-IN-DEN-TEXT, NB-SENF-STT-SENFIN, NB-SENF-AM-ENDE; VM-Gate
  1007/1007; Windows-UI-Test der EXE 50491760707 grün). Eigene Gast-Probe auf der VM in diesem Lauf nicht nachgefahren
  (Leicht-Spur, VM-Probe der EXE lief bei der Freigabe). Nichts an CAS/casmed/CASWS08, nichts an der VM-KaiScribe (Übung/Wächter).
- Offen: Kontrolle am ersten echten rg-Fall Mo 21.12. (Log nur lesen, `tools/vm/x_lauf_hetzner.py`: 0 Traceback, Version 3.35.67
  im Lebenszeichen CASWS08, Mammo mit Vorbefund ohne [MASKE]-Zeile, Senf-Befehl). Die Wächter stellen sich beim nächsten Start selbst um.

## Abschluss
KaiScribe 3.35.67 ist live in der Ordi (X: getauscht 21:02, Rückweg auf 3.35.56 getestet).
Neu ab Montag: Der Vorbefund kommt auch an, wenn er 1 s später geliefert wird (alle Untersuchungsarten).
Keine Mammo-Maske mehr links für rg; „Senf in den Text übernehmen“ wirkt als Befehl.
Dazu: Kompakt (kp) nutzt jetzt dieselbe Befund-Kette wie rg (Ergebnis je Untersuchung, kein „bds“ im Text),
plus die Diagnose-/Beschreibungs-Verbesserungen (Schulter-Sono, Prothesen, Hüfte/Becken, Lymphknoten je Region).
