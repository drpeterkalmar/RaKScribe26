# kaiscribe-senf-titel-n1-einspielen – KaiScribe 3.33.6 (Senf mit Untersuchung als kleiner Titel) bauen, abnehmen, einspielen

> **ERSETZT** durch `FOLGEJOB-KAISCRIBE-SENF-JE-UNTERSUCHUNG-N1-EINSPIELEN.md` (3.33.7 enthält 3.33.6) – diesen Folgejob nicht mehr ausführen.

Von `kaiscribe-senf-titel-n1` (30.11.2026, Bericht `BERICHT-KAISCRIBE-SENF-TITEL-N1.md`). main `1a4f6a8` = 3.33.6, CI grün
(Tests 46408085679, Pages 46408808722). Release 3.33.6 ist **noch nicht** gebaut.

> **MELDUNGSRUHE (Peter 11.11.2026):** nichts selbst an Telegram. Was nur Peter kann → `kanban.py peter …` + Zeile „👉 …“.

## Voraussetzung
- Der Tausch #531 auf 3.33.5 (`FOLGEJOB-KAISCRIBE-LEKTOR-TAUSCH-N3.md`) ist erledigt, oder 3.33.6 kommt gebündelt mit dem nächsten Release.
  Nie zwei Tausche in einem Fenster. Nur ordifrei: Mo ab 17:30, nie Mo–Fr 06:30–17:30 bzw. nach der Sperre im Tausch-Skript.
- Ist main inzwischen weiter (neuere Version), dann diese Version bauen. Sie enthält 3.33.6.

## Ablauf
1. Release bauen: `gh workflow run build-exe.yml -f release=true` (Version aus VERSION). Danach müssen Windows-UI-Test (EXE) und
   Tests grün sein. sha256 von `KaiScribe.exe` notieren.
2. Abnahme am Testpatienten 451898, nur mit einer Kopie (neuer Ordner, wie A\exe7). Nie vidieren, alles stornieren.
   a. Senf-Ablage synthetisch für eine 451898-Diktatnummer: zwei Einträge (`untersuchung` „lws,knie2“ und „mams, uso“), je eine Zeile
      `RH xx · <kürzel> · <Text>`. SpeechMagic-Diktat öffnen (kp). Erwartet: `[SENF] LWS und Knie:` / Text / `[SENF] mams und uso:` / Text,
      je genau einmal.
   b. Strg+Alt+S (Übernehmen): Marken weg, die Titel bleiben als „LWS und Knie:“. Diktat zu und wieder auf → nichts doppelt.
   c. Dasselbe über die Brücke (KaiScribe-Fenster, CAS-Auftrag mit Leistungen): Das Senf-Feld zeigt „LWS und Knie:“ bzw. den lesbaren Namen
      der Leistung vor den Zeilen.
   d. Unauffällig (ein Eintrag, befund unauffaellig): `[SENF] LWS: unauffällig`.
   Rot → nicht einspielen, Fix-Job.
3. Tausch wie im bestehenden Skript: `kaiscribe_x_tauschen.ps1 -Schritt exe -Tag <ver> -Sha <sha>`. Die alte EXE wird `.alt`.
   Der Wächter startet über den Nachfolger-Weg neu, kein Kill. Belegen: Wächter-PID und `[INIT]` mit der neuen Version.
4. Erster echter kp-Fall mit Senf: Im Log `[SM] … eingefügt` steht die Zeilenzahl inkl. Titel. Nur Nummern und Längen protokollieren.
5. Bericht als Nachtrag in `BERICHT-KAISCRIBE-SENF-TITEL-N1.md` (≤ 6 Zeilen). Die Meldung an Peter macht die Queue.
