# sm-diktatnummer-unklar-n4-einspielen – KaiScribe 3.35.25 (SM-Fortsetzung bei Text fast nur aus KaiScribe-Zeilen) einspielen

Von `sm-diktatnummer-unklar-n4` (Di 15.12.2026, Bau auf dem Hetzner, Kanban #699). Bericht `BERICHT-SM-DIKTATNUMMER-UNKLAR-N4.md`.
Release-Regel (Georg 12.12.): erst testen, dann freigeben. Tausch nur mit grünem Freigabe-Beleg `docs/freigabe/<v>.json`
(`tools/uebung/freigabe.py pruefen`, dann `ok <v> --commit <v>`), Abnahme und Tausch mit derselben SHA. 451898 NIE vidieren,
Testeinträge stornieren. Weg für Tausch/Abnahme wie die letzten Einspiel-Jobs (Memory „Transcribe 1 live“: vom Hetzner per vm.sh,
„Tausch-Abmelde-Ablauf“, „Release vom Hetzner“, „Übung = EXE-Kette“, „Freigabe-Beleg je VERSION“).

> **MELDUNGSRUHE:** nichts selbst an Telegram. Was nur Peter/Georg kann → `kanban.py peter …` + Zeile „👉 …“.
> **Zeit:** Tausch Mo–Do ab 17:30, freitags ab 13:30 (`date`). Nie während eines Diktats tauschen. Weiche, Vara, IB Lab, Roboter
> NICHT anfassen. Das RL gilt für ALLE PCs.

## Was eingespielt wird
GitHub-Release **3.35.25** (main 6638c99, Code 4917f2c), Assets `KaiScribe.exe` / `rakscribe26.exe` – Größe + SHA256 im Bericht n4
(Abschnitt Release), sonst `~/cj/work/sm-diktatnummer-unklar-n4/gh.py release 3.35.25`. 3.35.25 = 3.35.24 („Punkt“ → „.“, enthält
3.35.20–3.35.23) + nur diese Änderung in `source_code/sm_einfuegen.py` (Gate `tests/offline/test_sm_fortsetzung_n4.py`):
- Vierter Fortsetzungs-Beleg, nur wenn der Text der vorigen Sitzung ohne KaiScribe-Zeilen < 40 Zeichen hat (kp übernimmt den Senf
  als Befund): eigene Senf-Zeilen der Sitzung (keine Titel „Knie:“, „…: unauffällig“, „Senf: …“, „Vergleich: …“, IB-Lab-Bausteine)
  zu ≥ 50 % wörtlich im neuen Fenster und zusammen ≥ 40 Zeichen → `eigene Zeilen M von N wieder da`; oder ≥ 1 davon + ganzer Text
  ≥ 85 % in Reihenfolge → `Text zu NN % wieder da (fast nur KaiScribe-Zeilen, …)`.
- Diagnose bei „Text anders“ zusätzlich `eigene Zeilen alt N / davon in neu M` (nur Zahlen).
- Unverändert: gleicher Prozess, gleiches Kürzel, kein Startprozess, 2-s-Fenster, zwei Lesungen.

## Ablauf
0. `date`. Welche Version läuft (Lebenszeichen/Startzeile CASWS08/CASWS10, EXE auf X:)? Heute laufen vorher
   `kaiscribe-nur-befund-exe-n1-einspielen`, `kaiscribe-phlebo-bibliothek-an-n1-einspielen`, `kaiscribe-t1-punkt-n1-einspielen`.
   - Läuft schon ≥ 3.35.25 (ein Vorgänger hat die neueste grüne Version genommen) → kein Tausch, nur Beleg prüfen und weiter bei 4.
   - Läuft < 3.35.24 und ein Vorgänger-Einspielen ist rot/abgebrochen (z. B. Nur-Befund-Generalprobe rot) → 3.35.25 auch NICHT
     tauschen (enthält dessen Änderung); Notiz #699, neu einreihen für den nächsten Abend nach dessen Fix.
   - CI auf 6638c99: Build Windows EXE + Windows UI-Test (EXE) grün? Rot → nicht einspielen, Ursache beheben.
1. Freigabe-Beleg 3.35.25 (`freigabe.py pruefen`, Browser-Probe nur am Mac über die Werkbank, VM-Gate; VM-Gate rot ohne Zeilen →
   wiederholen). Grün → `freigabe.py ok 3.35.25 --commit 3.35.25` rc 0. Rot → nicht tauschen.
2. Tausch wie der letzte Einspiel-Job (Rückweg `.alt` = die bisher laufende Version). Umstellung belegen: je PC
   `[SM] Wächter-Prozess 3.35.25 gestartet (<PC>/<user>, …)`.
3. Abnahme 451898 kp und rg (Vorlage n2/n3-Einspielen): N (Senf genau einmal, Warnung genau einmal, Wiederöffnen nichts doppelt)
   und G (zwei Testeinträge hintereinander, je eigener Startprozess, keine Fortsetzung über die Grenze). Rot → Rollback.
4. Grün → Release 3.35.25 „Latest“, Übung „Heute live“ nachziehen.
5. Live-Kontrolle einreihen: Brief `FOLGEJOB-SM-DIKTATNUMMER-UNKLAR-N4-KONTROLLE.md`, Name `sm-diktatnummer-unklar-n4-kontrolle`,
   nur lesen, `not-before` nächster Mo–Do 11:30 nach dem Tausch (nicht freitags). Ist er schon eingereiht: Termin prüfen.
6. Bericht als Nachtrag in `BERICHT-SM-DIKTATNUMMER-UNKLAR-N4.md` („Nachtrag Einspielen“), Kanban #699 Notiz (nicht schließen).
   Abschluss ≤ 10 Zeilen, einfache Sätze.
