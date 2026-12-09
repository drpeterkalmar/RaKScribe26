# sm-waechter-eingefroren-n1-einspielen – KaiScribe 3.35.2 (Wächter-Absturz: Zwischenablage ohne pywin32, Wachhund, Absturz-Protokoll) einspielen + Abnahme 451898

Von `sm-waechter-eingefroren-n1` (Mi 09.12.2026, Bau auf dem Hetzner). Peter 09.12. 09:05 „Rh37 no mustard“, 09:16 „Kaiscribe neu
gestartet. Im taskman lief nichts.“ → der Wächter an CASWS10 war um 08:47:38 (RH030, nach „füge ein“) still abgestürzt.
Bericht: `BERICHT-SM-WAECHTER-EINGEFROREN-N1.md`. Release-Regel (Georg): erst ein echter Lauf am Testpatienten 451898, sonst
Rollback. 451898 NIE vidieren, Testeinträge stornieren. CAS nur lesen (Testeinträge nur 451898 wie in den Abnahme-Werkzeugen).

> **MELDUNGSRUHE (Peter 11.11.2026):** nichts selbst an Telegram. Was nur Peter kann → `kanban.py peter …` + Zeile „👉 …“.
> **Zeit:** Updates nur Mo–Do ab 17:30 (heute Mi). Uhrzeit mit `date` holen. Weiche, Vara, IB Lab, Roboter NICHT anfassen.
> Das RL `X:\KaiScribe\Programm\rakscribe.log` gilt für ALLE PCs – `[SM] … erkannt` ist kein Diktat am Büro-PC.

## Was eingespielt wird
GitHub-Release **3.35.2** (main e860b87, derzeit als *Vorabversion* markiert, „Latest“ = 3.35.0), Assets `KaiScribe.exe` /
`rakscribe26.exe`, je 57 015 450 B, sha256 `8e9ad16f2587609a422e96cf7c448cabb535d437209618f99912378de77aa62f`.
CI: Tests, Build und Windows UI-Test (EXE) auf e860b87 grün. Rückweg: 3.35.0 (`.alt` des Tauschskripts).
- `sm_einfuegen.Ablage`: Zwischenablage im Wächter nur noch über ctypes (64-bit-Signaturen, genau GlobalSize Bytes, keine
  GDI-/privaten Formate) statt pywin32 `win32clipboard` (Absturzverdacht: Text bis zur nächsten Null gelesen, CF_HDROP,
  private Griffe per GlobalLock).
- **Wachhund** `KaiScribe.exe --sm-waechter-wachhund --lz X:\KaiScribe\Daten\waechter` (einer je Sitzung, Mutex
  `Local\KaiScribe-SM-Wachhund`, der Wächter startet ihn beim Start und jede Minute). Alle 20 s: Lebenszeichen (lokal +
  X:, das jüngere) > 150 s bei lebender Wächter-pid (Name + `--sm-waechter` + Startzeit) → genau diese pid beenden +
  Nachfolger; pid weg + kein Wächter-Mutex (2× gesehen) → neu starten, mit Auszug aus der Ereignisanzeige.
  RL: `[SM] Wachhund gestartet (<PC>/<user>, …)`, `[SM] Wachhund (<PC>/<user>): Wächter pid … stand seit …, beendet und
  neu gestartet` bzw. `… ist weg (Absturz?) … – neu gestartet; Ereignisanzeige: …`.
- **Absturz-Protokoll** `X:\KaiScribe\Daten\protokolle\absturz_<PC>.log` (faulthandler alle Threads + Ausnahme-Haken; Kopfzeile
  je Wächter-Start).
- **Merker „unbestätigt“**: Einfügen ohne Abschluss (Absturz) → beim nächsten Öffnen erneut, außer Rahmen/Zeilen stehen schon
  drin. RL: `… erkannt – …, Einfügen beim letzten Mal ohne Abschluss (senf; Absturz?) – fehlt es im Text, kommt es erneut`.
- **Abnahme-Auslöser** `%LOCALAPPDATA%\RaKScribe\sm_testfall.txt` (≤ 15 min alt, Inhalt `einfrieren` oder `absturz`): beim
  nächsten Einfügen friert der Wächter ganz ein (hält den GIL) bzw. stürzt nativ ab – genau der Fall vom 09.12. Datei wird
  vorher gelöscht (einmalig).

## Ablauf
0. `date` (Mi ≥ 17:30). Vorher-Stand: KaiScribe.exe auf X: (Größe, SHA, Zeit), `X:\KaiScribe\Daten\waechter\*.json`, RL-Ende.
1. Tausch wie gewohnt (Memory „Release vom Hetzner“, „Tausch-Abmelde-Ablauf“): Ordi-Hermes lädt das Asset direkt von GitHub
   nach `%LOCALAPPDATA%\hermes\work\ks_tausch\v3.35.2\rakscribe26.exe`, SHA prüfen, `kaiscribe_x_tauschen.ps1 -Schritt exe -Tag
   3.35.2 -Sha 8e9ad16f…`. Ruhe-Prüfung (20 min) nicht aussetzen. KaiScribe-Fenster an den Befund-PCs nicht abschießen.
   Rot → `.alt` zurück.
2. Umstellung belegen (≤ 10 min): je PC ein `[SM] Wächter-Prozess 3.35.2 gestartet (<PC>/<user>, …, Nachfolger …)` und ein
   `[SM] Wachhund gestartet (<PC>/<user>, …)`; Lebenszeichen `version 3.35.2`. Am Büro-PC CASWS14 zusätzlich per
   `Get-CimInstance Win32_Process`: genau 1× `--sm-waechter` und 1× `--sm-waechter-wachhund` in der Sitzung cas.
3. **Abnahme 451898 am Büro-PC ab 20:10** (Test-Anmeldung, CasMed, Kürzel kp; Werkzeuge wie bei den letzten SM-Abnahmen:
   `tools/sm_probe.ps1`, Senf-Datei `X:\KaiScribe\Daten\senf\<nr>.json` synthetisch mit `status fertig`, weil Testeinträge
   keinen echten Senf bekommen; Testeintrag per `cas_w.ps1` nur 451898, danach `storno.ps1`):
   - **N (Normalfall):** Diktat öffnen → `Versuch 1/10 – … eingefügt`, `Kontrolle nach 3 s – steht drin`; schließen, wieder
     öffnen → nichts doppelt (`schon einmal eingefügt`, kein zweites `eingefügt`). Merker-Datei ohne `unbestaetigt`.
   - **E (Einfrieren):** `sm_testfall.txt` = `einfrieren` in `%LOCALAPPDATA%\RaKScribe` der Sitzung cas, neuer Testeintrag
     mit Senf-Datei, Diktat öffnen, Pause → nach `füge ein` steht der Wächter (keine Zeile, Lebenszeichen steht). Erwartet
     **binnen ≤ 3 min**: `Wachhund (CASWS14/cas): Wächter pid … stand seit …, beendet und neu gestartet` + `Wächter-Prozess
     3.35.2 gestartet (… Nachfolger)`. Dann Diktat schließen und wieder öffnen → `… ohne Abschluss … kommt erneut` und genau
     ein `eingefügt`, Text enthält den Senf genau einmal.
   - **A (Absturz):** wie E mit `absturz` → Prozess weg; erwartet **binnen ≤ 1 min** `Wachhund …: Wächter pid … ist weg
     (Absturz?) … – neu gestartet` (mit oder ohne `Ereignisanzeige: …` – notieren, was kommt), `absturz_CASWS14.log` mit
     `Windows fatal exception: access violation` und Stack (`_testfall`, `einfuegen`). Wiederöffnen → genau einmal eingefügt.
   - Gegenprobe: in allen Fällen kein Doppel-Einfügen, keine zweite Wächter-/Wachhund-Instanz.
   - Alles stornieren, nie vidieren. Rot → Rollback auf `.alt` (3.35.0), Release 3.35.2 bleibt Vorabversion.
4. Grün → Release 3.35.2 als „Latest“ markieren (API `PATCH /releases/<id>` `{"prerelease": false, "make_latest": "true"}`;
   Helfer `~/cj/work/sm-waechter-eingefroren-n1/rel.py pre 3.35.2 nein`). 3.35.1 bleibt Vorabversion (nie live).
5. Kontrolle Do 10.12. ab 09:30 (nur lesen, eigener kurzer Folgejob oder Teil dieses Jobs, wenn er so lange läuft): je PC
   Wächter + Wachhund 3.35.2, alle `[SM] Wachhund`-Zeilen, `absturz_*.log` vorhanden?, kp: erkannt / eingefügt / steht drin.
6. Nachtrag in `BERICHT-SM-WAECHTER-EINGEFROREN-N1.md` (Abschnitt „Nachtrag Einspielen“), `## Abschluss` ≤ 6 Zeilen,
   keine Patientendaten/Diktatnummern (nur RH-Nummern). Committen, `cj zusammenfuehren --keine-tests` (nur Bericht).

## Offene Punkte aus dem Bau (ohne Windows nicht belegbar)
- Echte Ursache des Absturzes: an CASWS10 nicht lesbar (Ereignisanzeige per RPC zu, Name nicht auflösbar). Ab 3.35.2 kommt sie
  beim nächsten Mal ins RL (Ereignisanzeige-Auszug) und ins `absturz_<PC>.log`.
- `wevtutil`-Ausgabe auf deutschem Windows: Feldnamen „Name des fehlerhaften Moduls“, „Ausnahmecode“, „Fehleroffset“ werden
  erkannt; bei Fall A notieren, ob der Auszug kommt (sonst Folgekarte).
- Windows-Fehlerdialog (WER) könnte einen abgestürzten Prozess am Leben halten → dann greift der Wachhund über „stand seit“.
