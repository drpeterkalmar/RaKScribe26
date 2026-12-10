# sm-diktatnummer-unklar-n2-einspielen – KaiScribe 3.35.6 (SM-Fenster ohne Nummer = Fortsetzung desselben Diktats) einspielen + Abnahme 451898

Von `sm-diktatnummer-unklar-n2` (Do 10.12.2026, Bau auf dem Hetzner, Kanban #699). Bericht `BERICHT-SM-DIKTATNUMMER-UNKLAR-N2.md`.
Release-Regel (Georg): erst ein echter Lauf am Testpatienten 451898, sonst Rollback. 451898 NIE vidieren, Testeinträge
stornieren. CAS nur lesen außer den Testeinträgen am 451898 (Werkzeuge wie bei den letzten SM-Abnahmen).

> **MELDUNGSRUHE (Peter 11.11.2026):** nichts selbst an Telegram. Was nur Peter kann → `kanban.py peter …` + Zeile „👉 …“.
> **Zeit:** Updates nur Mo–Do ab 17:30 (heute Do). Uhrzeit mit `date` holen. Weiche, Vara, IB Lab, Roboter NICHT anfassen.
> Das RL `X:\KaiScribe\Programm\rakscribe.log` gilt für ALLE PCs – `[SM] … erkannt` ist kein Diktat am Büro-PC.

## Was eingespielt wird
GitHub-Release **3.35.6** (main 0069ddc, als *Vorabversion* markiert, „Latest“ = 3.35.5), Assets `KaiScribe.exe` /
`rakscribe26.exe`, je 57 043 047 B, sha256 `6c827122e6bdb04cc358ae186dddf9041c823ce062f2ba86edbee2fc11296451`.
CI auf 0069ddc: Tests, Build und Windows UI-Test (EXE) grün.
Rückweg: 3.35.5 (`.alt` des Tauschskripts).

Änderung (`source_code/sm_einfuegen.py`): Live 09./10.12. kam „Diktatnummer unklar“ bei kp 16×/17×. Belegt (M:\Diktate +
RL): das Fenster ohne Nummer ist DASSELBE Diktat – es kommt 0–1 s nach unserem „Diktat geschlossen“, im selben
CASSpeechMagic-Prozess, ohne Startprozess, und die .srd des Diktats entsteht erst, wenn das letzte Fenster der Kette zugeht.
Neu:
- `<Nr>: SpeechMagic-Diktat (kp) erkannt – Fortsetzung desselben Diktats (neues Fenster|selbes Fenster, Titel gleich|anders,
  gleicher Prozess, ganzer Text wieder da, ±n s zum Schließen, kein Startprozess)[, Warnung „Rahmen steht noch drin“ entfällt]`
  – nur, wenn der ganze Text der vorigen Sitzung (≥ 40 Zeichen) auf zwei Lesungen ≥ 1 s auseinander im neuen Fenster steht,
  kein CASSpeechMagic-Startprozess dazwischen kam und (bei anderem Titel) eine KaiScribe-Zeile im Text steht.
- Kurzes Kettenfenster: `SpeechMagic-Fenster (kp) nach n s wieder zu – Fortsetzung von <Nr> (…), nichts zu tun`.
- Die rote Warnung „Senf-Rahmen steht noch drin“ kommt erst ~2 s nach dem ECHTEN Schließen (nicht mehr bei jedem Fensterwechsel).
- Ohne Beleg wie bisher `Diktatnummer unklar – nichts eingefügt (…; gleicher Prozess wie <Nr> (Grund))`.

## Ablauf
0. `date` (Do ≥ 17:30). Vorher-Stand: KaiScribe.exe auf X: (Größe, SHA, Zeit), `X:\KaiScribe\Daten\waechter\*.json`, RL-Ende.
   Vorher prüfen: Build + „Windows UI-Test (EXE)“ auf 0069ddc grün (`gh.py info`). Rot → nicht einspielen, Ursache beheben.
1. Tausch wie am 09.12. (Memory „Release vom Hetzner“, „Tausch-Abmelde-Ablauf“; Vorlage
   `~/cj/work/sm-waechter-eingefroren-n1-einspielen/t1_auftrag.txt`…`t3`): Ordi-Hermes lädt das Asset direkt von GitHub nach
   `%LOCALAPPDATA%\hermes\work\ks_tausch\v3.35.6\rakscribe26.exe`, SHA prüfen, `kaiscribe_x_tauschen.ps1 -Schritt exe -Tag 3.35.6
   -Sha …` (Ruhe-Prüfung 20 min nicht aussetzen; `-Trotzdem` nur gegen die Zeitsperre 06:30–20:10). KaiScribe-Fenster an den
   Befund-PCs nicht abschießen. Rot → `.alt` zurück.
2. Umstellung belegen (≤ 10 min): je erreichbarem PC `[SM] Wächter-Prozess 3.35.6 gestartet (<PC>/<user>, …)` + Wachhund,
   Lebenszeichen `version 3.35.6`.
3. **Abnahme 451898 am Büro-PC ab 20:10** (Vorlage `~/cj/work/sm-waechter-eingefroren-n1-einspielen/an_auftrag.txt`: Senf-Testdatei,
   `cas_w.ps1`, `diktieren.ps1`, `tools/sm_probe.ps1`, `storno.ps1`), je für **kp und rg**:
   - **N (Normalfall):** Diktat öffnen → `Versuch 1/10 – … eingefügt`, `Kontrolle nach 3 s – steht drin`; schließen → genau
     EINE Warnung (Rahmen steht drin) erst nach ~2 s; wieder öffnen → nichts doppelt.
   - **W (Weiterschalten/Fensterwechsel im SM – der Live-Fall):** Während des Tests `tools/buero/sm_startprobe.py <aus> 300`
     mitlaufen lassen (protokolliert hwnd/pid/Titelwechsel, maskiert). Im offenen Testdiktat zuerst NUR LESEN die Bedienelemente
     des SM-Fensters auflisten (UI Automation: Buttons/Menüpunkte mit Namen, keine Texte), dann die Kandidaten ausprobieren, die
     im laufenden Diktat ein neues Fenster bzw. einen neuen Titel desselben Diktats erzeugen könnten (z. B. Korrektur/Wiedergabe/
     Umschalten Diktieren↔Bearbeiten, Zwischenspeichern, Minimieren/Wiederherstellen; nie „Fertig stellen“ ohne Aufnahme an
     fremden Einträgen, nie Vidieren). Ziel: Probe zeigt `FENSTER … (Titelwechsel)` bzw. neues hwnd mit gleichem pid ohne
     `START`; dann im RL `Fortsetzung desselben Diktats`, kein `unklar`, Senf genau einmal, Warnung nur beim echten Schließen.
     Lässt sich der Wechsel am Büro-PC nicht auslösen: notieren, welche Bedienelemente es gibt und was geprobt wurde → die
     Live-Kontrolle (Folgejob `sm-diktatnummer-unklar-n2-kontrolle`) ist dann der Beleg.
   - Gegenprobe: zwei verschiedene Testeinträge direkt hintereinander aus CAS öffnen → beide normal erkannt (Startprozess),
     keine Fortsetzung über die Grenze, jeder Senf nur im eigenen Diktat.
   - Alles stornieren, nie vidieren, Senf-/Merker-Testdateien löschen. Rot → Rollback auf `.alt` (3.35.5).
4. Grün → Release 3.35.6 als „Latest“ (`~/cj/work/sm-diktatnummer-unklar-n2/rel.py pre 3.35.6 nein`).
5. Bericht als Nachtrag in `BERICHT-SM-DIKTATNUMMER-UNKLAR-N2.md` („Nachtrag Einspielen“), Kanban #699 Notiz (nicht schließen –
   erst nach der Live-Kontrolle). Abschluss ≤ 10 Zeilen, einfache Sätze.
