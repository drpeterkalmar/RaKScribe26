# kaiscribe-punkt-satzende-n1-einspielen – KaiScribe 3.35.31 („Punkt“ am Satz-/Absatzende) freigeben, tauschen, abnehmen

Folge von `kaiscribe-punkt-satzende-n1` (Bericht `BERICHT-KAISCRIBE-PUNKT-SATZENDE-N1.md`). main = **3.35.31** (1c6e622),
enthält 3.35.30 (live auf X: seit 15.12. 22:35) – nichts davon zurückdrehen. Ist main inzwischen höher, die aktuelle
main-Version einspielen (nie zurück).

**ZEIT:** Tausch Mo–Fr 6:30–20:10 nur auf Peters Wort. Dieser Auftrag startet **frühestens 16.12.2026 20:10** (Ruhe-Sperre
gilt danach nicht). Schreibt Peter vorher „gleich“, darf `vm_tausch.py exe --trotzdem` früher. Nie während eines Diktats
(laufende Aufnahme/Wächter-Diktat im Log prüfen). Sicherung + Rollback (`vm_tausch.py zurueck` = 3.35.30). Arzt-PCs holen das
Update beim nächsten CAS-Start.

## Was 3.35.31 ändert (Kurz)
- Kompakt-Ergänzung ohne INS: beginnt ein erkannter Abschnitt mit „Punkt“ (Pause nach „… Trauma“), wird daraus „.“ am Wort
  davor (`befund_regeln.stt_woerter_anschluss`); steht dort schon ein Zeichen, wird nichts eingefügt.
- Letzte Stelle vor Übernahme: jede EOL (`_eol_vorbereiten` → `_satzzeichen_jetzt`, Logzeile
  „[BEFUNDFELD] Gesprochenes Satzzeichen vor dem Weiterschicken ersetzt (n Stelle(n))“), CAS-Brief und Zwischenablage
  zusätzlich `stt_woerter_befund`. Vorher ging „EOL in der Pause – nichts neu aufgebaut“ ohne diese Absicherung an die Brücke.

## Ablauf
1. **Freigabe-Beleg** (Pflicht): `tools/uebung/freigabe.py pruefen` für 3.35.31 → `docs/freigabe/3.35.31.*` grün (Soll-Fälle 83
   inkl. `RH22-PUNKT-SATZENDE`, Browser-Weg). Release 3.35.31 per `build-exe.yml` (workflow_dispatch), Windows-UI-Test grün.
2. **EXE tauschen** (`vm_tausch.py exe`, ab 20:10 ohne `--trotzdem`), Sicherung + Rückweg wie bei 3.35.30.
3. **Probe mit echter Aufnahme** (Testpatient 451898, nie vidieren, sofort stornieren), Weg wie bei der Abnahme 3.35.30/
   NB-Aufnahme über die VM: Kompakt-Vorschlag öffnen, Cursor hinter ein Wort OHNE Satzzeichen vor einem Absatz setzen,
   Record → „DD älteres Trauma“ → Pause → „Punkt“ → Pause → EOL. Soll im übergebenen Text (`cas_ergebnis_<nr>.txt`) bzw. im
   CAS-Brief: „… DD älteres Trauma.“, kein Wort „Punkt“, kein „..“. Dazu eine Zeile mit „Punktion“ bzw. „am Punkt“ – bleibt.
   Im Log die `[STT] transcribe1 ok (… Zeichen)` des Abschnitts „Punkt“ notieren (was liefert Transcribe 1 für ein
   allein gesprochenes „Punkt“? – Länge genügt, kein Text ins Protokoll).
4. **Kontrolle am Folgetag** (17.12. ab 11:30, nur lesen): `x_lauf_mac.py tools/vm/_diag/punkt_cas_tag.py 20261217` →
   0 Befunde mit wörtlichem „Punkt“/„Komma“/„Doppelpunkt“; im Log `x_lauf_mac.py tools/vm/_diag/punkt_sm_log.py 20261217 "Satzzeichen|nur .Punkt"`
   – wie oft griff die neue Sicherung (Zahl in den Bericht).
5. Übung (dexa:8555) nur mit grünem Beleg neu spiegeln (`vm_uebung.py auffrischen`).
6. Bericht `BERICHT-KAISCRIBE-PUNKT-SATZENDE-N1-EINSPIELEN.md`; `## Abschluss`: welche Version live ist, Probe ja/nein.

Bekannte Mac-Ausfälle auch OHNE diese Änderung: test_deploy_guard (yaml unter python3.14 – mit python3 grün),
test_maske_ablauf (35 ✗ auch auf 3.35.30), test_live_anzeige_aus, test_sm_waechter_absturz.
