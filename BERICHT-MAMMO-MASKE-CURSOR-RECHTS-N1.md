# mammo-maske-cursor-rechts-n1 – Mammo-Maske: Diktat an Cursor rechts landet links (KaiScribe 3.33.16)

## Abschluss
Bei Mammo landet ein Diktat jetzt dort, wo du rechts in den Befund geklickt oder markiert hast. Das gilt mit und ohne „Nur Text“, genau wie bei den anderen Befunden. Die Maske bleibt dabei unverändert.
Klickst du in die Maske oder springst mit den Spul-Tasten, geht das Diktat wie bisher ins Maskenfeld. Die Statuszeile zeigt „Maske: <Feld>“ bzw. „Ergänzung an Cursor-Stelle“.
Hast du rechts etwas ergänzt, baut INS den Befund nicht mehr still neu: erst ein Hinweis, erst ein zweites INS baut neu, Strg+Z holt den alten Stand zurück.
Ab morgen früh an allen PCs (Tausch heute ab 17:30 zusammen mit dem Senf-Fix 3.33.15, Abnahme am Testpatienten heute ab 20:15).

## Ursache
`_aufnahme_umschalten` (Record-Start, `source_code/RaKScribe.py`): `self._maske_lauf = self._maske_aktiv()` und
`self._einfuegen_ziel = None if self._maske_lauf else self._einfuege_ziel_ermitteln()`. Eine offene Maske hatte also immer Vorrang, Cursor und
Markierung rechts wurden nie gelesen. Im RL vom 03.12. (CASWS10, RH091) sieht man das so: 11:49:07 `[BEFUNDFELD] Record: maske`, danach
`[MASKE] INS: Befund aus inspektion:diktat …`.

## Änderung (nur Python, Web-App hat keine Mammo-Maske → Punkt 5 entfällt)
- **Seite merken** (`_maske_seite`, „maske“ | „rechts“):
  - „rechts“ wird gesetzt beim Loslassen der Maus im Befund (`_befund_klick`, gilt für Klick und Markieren).
  - „maske“ wird gesetzt bei Klick in ein Maskenfeld (auch Kopf/Label), Vorspulen/Rückspulen, F3/Play/Knopf am Feld, beim Einschalten der Maske (F4), bei einer neuen Maske und nach jedem Befund aus der Maske.
  - Grund: Der Tastatur-Fokus allein reicht nicht. Ein Klick auf das Label eines Maskenfelds lässt den Fokus rechts stehen, und eine gehaltene Markierung (`ks_markierung`) bleibt auch ohne Fokus.
- **Record-Start mit offener Maske**:
  - Steht die Seite auf „rechts“, gilt dieselbe Regel `_einfuege_ziel_ermitteln` wie ohne Maske (Markierung, oder Fokus im Befund und KaiScribe vorne). Liefert sie eine Stelle, wird es kein Masken-Lauf. Das Diktat wird wörtlich eingefügt bzw. ersetzt die Markierung, samt Pause-Einfügen (3.31.0) und Status „Ergänzung an Cursor-Stelle“ bzw. „Ersetzt markierten Text (n Zeichen)“. Log: `[MASKE] Record: Cursor/Markierung im Befund rechts → Ergänzung an Cursor, Maske bleibt unverändert`.
  - Klick rechts, aber Fokus inzwischen weg → Maskenfeld. Log: `[MASKE] Record: Befund rechts ohne Cursor (Fokus weg) → Maskenfeld`.
- **Statuszeile Maske**: „Maske: <Feldname> · Aufnahme läuft“ bzw. „· Pause …“. Sie folgt dem Feld beim Spulen während der Aufnahme.
- **Nie still überschreiben (Punkt 4)**:
  - `_maske_befund_text` merkt sich den zuletzt aus der Maske gebauten Befund. Nummerierung und Lektor ziehen ihn mit, sie zählen nicht als Handänderung.
  - Weicht rechts ab (Ergänzung an Cursor, getippt, freier Text vor F4), baut INS nicht neu (auch nicht direkt nach einer Masken-Aufnahme). Dann kommen ein Hinweis „Rechts stehen Ergänzungen von Hand – INS noch einmal baut den Befund neu …“ und die Log-Zeile `[MASKE] INS: rechts stehen Änderungen von Hand – kein Neubau`.
  - Ein zweites INS ohne Änderung baut neu. Strg+Z holt den Stand mit den Ergänzungen zurück (`_rueck`, bestehende Mechanik).
  - Das ist dasselbe Muster wie die Warnung „offene Vorschläge“ und wie die 3.19.16-Regel. EOL schickt den sichtbaren Befund wie bisher. `_maske_eol_pruefen` bleibt unverändert (die Maske ist ja unverändert).
- Selbsttest-Trigger `befund_klick_vor#<Text>|<Text>` (Einzelklick vor eine Fundstelle) für die Abnahme.

## Tests
- `tests/offline/test_maske_ablauf.py` Abschnitt 4b (neu, 18 Prüfungen):
  - Maske + Cursor rechts (Nur Text aus) → Einfügen an der Stelle, Rest gleich, Maske/Version gleich, Log.
  - Maske + Markierung rechts (Nur Text an) → Ersetzen.
  - Klick in die Maske bei altem Fokus rechts → Maskenfeld, Status „Maske: Sonographie“, Status folgt beim Spulen.
  - INS mit Handänderungen → Hinweis, kein Neubau; zweites INS → Neubau; Strg+Z hin und zurück.
  - Unveränderter Maskenbefund + INS → kein Hinweis.
  - Klick rechts, Fokus weg → Maskenfeld.
- `tests/windows/exe_ui_test.py` Fall M (neu): Mit offener Maske Klick in den Befund rechts → Record → INS am echten Programm.
- Alle 82 Python-Gates aus test.yml lokal grün (Hetzner, tkinter-venv). CI „Tests“ auf 1f357a1 grün.
- Windows-UI-Test (EXE) 3.33.16 grün: 125/125, Lauf 47094811128, die neue Prüfung „mammo-maske-cursor-rechts-n1 …“ ✅.
- „Azure grün“ aus dem Brief = diese GitHub-Läufe (Windows-Runner).

## Release
- **3.33.16** = 3.33.15 (SM-Wächter-Fix, war noch nicht live) + dieser Fix. Commit 1f357a1, build-exe.yml grün.
- KaiScribe.exe = rakscribe26.exe = 56 890 187 B, SHA256 `f41b5dd1a7df65683de534899081089b5d229b15aae5254add83cfc4b59e739a`, Tag `3.33.16`.
- **Zusammengelegt statt zweitem Tausch (Punkt 8)**: Der wartende Tausch-Job `kaiscribe-autostart-ueberall-n1-einspielen` (Ordi-Fenster ab 17:30) hatte als Ziel 3.33.15. Per Nachtrag ist das Ziel jetzt 3.33.16. Das bleibt EIN Tausch, ohne Zwischenstand und ohne gegenseitige Rollbacks. Der Rückweg bleibt 3.33.12 (live).
- Nachtrag an `sm-waechter-haenger-n1-kontrolle` (Fr 04.12.): Die Start-Zeile heißt dann „Wächter-Prozess 3.33.16“. Dazu kommt das Zählen der `[MASKE] Record:`-Zeilen.
- **Abnahme 451898 (Punkt 7)**: Sie geht tagsüber nicht, weil die Test-Anmeldung am Büro-PC erst ab 20:10 möglich ist. Folgejob `mammo-maske-cursor-rechts-n1-abnahme`: nach dem Tausch-Job, frühestens 20:15, Ressource Ordi.
  - Werkzeug `tools/buero/mammo_cursor_abnahme.py` (Muster markierung_abnahme), mit Gast-Kopie 3.33.16, echter Mammo-Leistung, echter Spracherkennung und echter KI.
  - Fälle: MC1 = Cursor, Nur Text aus; MC2 = Markierung, Nur Text an.
  - Danach stornieren, nie vidieren. Schlusszeile `MCABN=ok …`.

## Entscheidungen (ohne Rückfrage, empfohlene Option)
- Die Seite wird über die letzte Handlung (Klick rechts bzw. Maske) bestimmt, nicht nur über den Tastatur-Fokus. Das ist sicherer gegen „Fokus steht noch rechts“ und gegen eine gehaltene Markierung.
- Neubau trotz Handänderungen = zweites INS (wie die bestehende INS-Warnung der Maske), kein Dialogfenster. Strg+Z als Rückweg.
- Steht beim Einschalten der Maske (F4) schon freier Text rechts, fragt INS jetzt auch erst nach. Bisher wurde er still ersetzt.

## Offen
- Abnahme am Testpatienten und Live-Beleg: Folgejobs (siehe oben).

Arbeitsdateien: `~/cj/work/mammo-maske-cursor-rechts-n1/` (version.sh, tests.sh, nachtrag_tausch.txt, nachtrag_kontrolle.txt,
abnahme_brief.md, ci/job_144212844672.log).

## Nachtrag Tausch
Do 03.12.2026 21:08–21:10 im Job kaiscribe-autostart-ueberall-n1-einspielen (gemeinsamer Tausch): **Tausch ja**, X: = **KaiScribe 3.33.16**, SHA256 f41b5dd1a7df65683de534899081089b5d229b15aae5254add83cfc4b59e739a, 56890187 B (KaiScribe.exe und rakscribe26.exe). Ruhe vorher 193 min, kein Abmelden. Rückweg 3.33.12 (`.alt`: `KaiScribe.exe.vor3.33.16-20261203-210834.alt`). Büro-Wächter hat sich selbst umgestellt: `Wächter-Prozess 3.33.16 gestartet (CASWS14/cas, pid 47292, Nachfolger …)`. Offen: die SM-Abnahme am 451898 ab 20:10 und die Mammo-Abnahme (eigene Folgejobs) – in diesem Job nicht gemacht. Peters PC (Karte #681, alter hängender 3.33.12-Wächter): Zustand nicht geprüft; 3.33.16 beendet ihn 10 min nach dem Tausch, sobald KaiScribe dort neu startet.
