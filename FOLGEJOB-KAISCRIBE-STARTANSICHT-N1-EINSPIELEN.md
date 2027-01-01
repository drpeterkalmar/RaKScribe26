# Startansicht ohne Fall: Freigabe und Übung (kaiscribe-startansicht-n1-einspielen)

Ziel: Georg (rg) sieht in der Übung schon vor dem ersten Fall die Nur-Befund-Ansicht mit „Bitte Fall wählen“.
Code ist auf main (ab 3.35.143). Zuerst lesen: BERICHT-KAISCRIBE-STARTANSICHT-N1.md. Besteller: Georg, 01.01.2027 18:26/18:29.

1. `git fetch && git rebase origin/main`. Neueste Version auf main nehmen, nie eine ältere über eine neuere. Läuft noch eine Freigabe
   (`/private/tmp/wlz*`, `/tmp/freigabe-3.35.*.sh`, `ps … freigabe.py`; am 01.01. lief die von 3.35.142), ihr Ende abwarten: nie zwei gleichzeitig.
   Ist eine Version ab 3.35.143 schon freigegeben und live in der Übung: nur noch Punkt 4 und 5.
2. Volle Freigabe `python3 tools/uebung/freigabe.py` samt Browser und VM-Gate, nichts abkürzen. CI „Tests“ und Windows-UI-Test müssen grün sein.
   Die Prüfungen A1–A13 der Startansicht laufen im Teil `--nb-aufnahme` mit.
3. Einspielen in die Übung: Release mit dieser Version als „Latest“ (sonst bleibt „Heute live“ alt), dann `vm_uebung.py einspielen`.
   Georg übt am Abend: erst nach 15 Minuten ohne seine Eingabe. Abgaben, Korrekturen und Einstellungen vorher sichern, nachher vergleichen
   (Anzahl und Inhalt gleich). Rückweg (vorige Version) vorher notieren. Montag 06:30–09:30 ruht.
4. Beleg in der echten Übung als rg, mit `&probe`, ohne Abgabe: Anmelden → „Bitte Fall wählen“, kein Diktatfenster, Tag mit rg-Fällen;
   Fall öffnen → Gerüst, nichts springt; Tag wechseln → wieder leer; Handy-Breite. kp: Ansicht und Tag wie vorher.
5. Ordi: KEIN eigener Tausch. Den Tauschauftrag für Mo 04.01.2027 ab 17:35 informieren (`claude_job.py nachtrag`): diese Version oder neuer, nur wenn bis
   04.01. 15:00 freigegeben; sonst Reserve 05./06.01. Den Gleichstand nicht verzögern. Abnahme dort zusätzlich: PC, an dem zuletzt rg diktiert hat,
   neu starten → „Bitte Fall wählen“; Record ohne Fall → nur Hinweis; ⋯ → „Diktieren ohne Patient“ nimmt auf; nach EOL wieder leer; kp wie bisher.

VERBOTEN: CAS ändern, C-MOVE/C-GET/C-STORE, Klicks an Befund-PCs, Testversand, Mails, Patientendaten in Berichten, Übungstag oder Abgaben
verändern. Repo ist ÖFFENTLICH. Kein Gemini in Tests.
Rot: selbst beheben, sonst Folgejob; nichts halb einspielen.

## Abschluss (deutsch, höchstens 4 Zeilen, für Georg, einfache Worte, ohne Dateinamen)
Seit wann die neue Startansicht in der Übung ist, was er sieht, wann sie in der Ordi kommt.
