# kaiscribe-punkt-satzende-n1 — „Punkt“ blieb am Satz-/Absatzende stehen (kp, 16.12.2026)

**Auftrag:** Peter 16.12.2026 vormittags, kp: „Der Punkt in KaiScribe ist hartnäckig“ – Becken/Hüfte mit HIPPO-Text,
Zeile „…athie - DD älteres Trauma Punkt“, danach harter Absatz und die KI-Anmerkung.
**Version:** 3.35.31 auf main (1c6e622, enthält 3.35.30). **Live:** noch nicht – Tausch + Abnahme macht der Folgeauftrag
`kaiscribe-punkt-satzende-n1-einspielen` (frühestens heute 20:10, Ruhe-Sperre; Peters „gleich“ würde vorziehen).

## Befund des Tages (16.12., bis ca. 09:00, nur lesen, ohne Patientendaten)
Quellen: `X:\KaiScribe\Programm\rakscribe.log`, Lauf-Ordner, CAS (nur SELECT über die Übungs-Spiegelung).
- 14 kp/rg-Befunde mit Brief im CAS (RH 1, 3, 4, 5, 9, 11, 13, 14, 15, 16, 18, 22, 24, 25).
- **Betroffen: 1 Befund – RH 22 (kp, 08:44–08:47, Becken stehend, HIPPO).** Weg: KaiScribe-Kompakt, Cursor rechts,
  Ergänzung ohne INS (12 Abschnitte, je Pause Transcribe 1 → Korrektur → wörtlich an die Stelle), zuletzt zwei Ergänzungen
  („- DD älteres Trauma …“, je 27 Zeichen) vor dem Absatz bzw. vor „Kleines Os acetabuli“, dann
  „EOL in der Pause: Ergänzung steht rechts – Aufnahme beendet, nichts neu aufgebaut“ → Befund (1146 Zeichen) an die Brücke.
- Im CAS steht RH 22 inzwischen mit „DD älteres Trauma.“ (beide Stellen, 1132 Zeichen = von Hand nachgebessert, noch nicht
  vidiert). Alle 14 Briefe: 0 × wörtlich „Punkt“/„Komma“/„Doppelpunkt“ (Stand ~09:00).
- SM-Weg (SpeechMagic + Senf) und rg-Vollansicht: keine Fundstelle.

## Ursache (welcher Pfad)
Der Ergänzungs-Weg (Kompakt/Vollansicht mit Cursor rechts, ohne INS) übergab den Befund bei „EOL in der Pause“ **ohne**
`nachbearbeiten` – die Absicherung `stt_woerter_befund` (seit 3.35.27, „Punkt“ am Zeilenende → „.“) lief dort nie. Die
Umwandlung direkt nach der Spracherkennung (`stt_woerter`) sieht nur den kurzen Abschnitt; ein „Punkt“ am Anfang eines
Abschnitts (Pause nach „… Trauma“) bleibt dort absichtlich stehen („Textanfang“). Die Längen im Log (Transcribe 1 = 27 Zeichen
= eingefügt 27 Zeichen) zeigen: die Umwandlung hat an diesem Abschnitt nichts geändert. Den genauen Wortlaut des
Abschnitts protokolliert KaiScribe nicht (Kompakt-EOL schreibt keine Lauf-Datei → Kanban #824).

## Fix (3.35.31)
- **Letzte Stelle vor Übernahme, jeder Weg:** `_eol_vorbereiten` (CAS-EOL und Strg+V-EOL) → `_satzzeichen_jetzt`: im Feld
  Zeichen für Zeichen (`stt_woerter_edits`, Cursor/Fett bleiben), Logzeile „[BEFUNDFELD] Gesprochenes Satzzeichen vor dem
  Weiterschicken ersetzt (n Stelle(n))“. CAS-Brief (`_cas_senden`) und Zwischenablage (`copy_formatted_report`) zusätzlich
  `stt_woerter_befund`. Web: `copyTextToClipboard` → `sttWoerterBefund`.
- **Ergänzung:** `stt_woerter_anschluss(vor, text)` ≡ `sttWoerterAnschluss` – beginnt ein Abschnitt mit „Punkt“/„Komma“/
  „Doppelpunkt“ …, gehört das Zeichen ans Wort davor („Trauma“ + „Punkt“ → „Trauma.“, „Trauma“ + „Punkt Kleines Os …“ →
  „Trauma. Kleines Os …“; steht schon „.“ davor → nichts eingefügt, keine Warnung „nicht erkannt“). Bleibt: am Zeilenanfang,
  nach Artikel („am“ + „Punkt der …“), vor Zahl/Zahlwort („Punkt 3“, „Punkt zwei“ = Ergebnispunkt). EXE `_erg_einsetzen` und
  Web (beide Ergänzungswege in App.tsx).
- **Satzende** im fertigen Befund jetzt auch mit geschütztem Leerzeichen bzw. schließender Klammer am Zeilenende.
- Unverändert: „Punktion“, „am Punkt“, „Punktum“, „Messpunkt“, „Punkt 3“; nie „..“.

## Tests
- Neu `tests/offline/test_punkt_satzende.py` (16 ✓, echter EXE-Code): RH-22-Ablauf (Abschnitt „- DD älteres Trauma“ + „Punkt“),
  Weiter-Diktat „Punkt Kleines Os …“, „Punkt“ hinter „.“, CAS-EOL mit Absatz + KI-Anmerkung, NBSP/Klammer/Leerzeichen,
  Wörter bleiben, Zwischenablage, Verdrahtung EXE + Web. In test.yml eingetragen.
- Fixtures `stt_woerter_befund` +3 (u. a. genau der RH-22-Satz + Absatz + Anmerkung), neu `stt_woerter_anschluss` (13);
  PY ≡ TS alle grün (TS 562/562). Regel-Register „punkt-satzende“ + Soll-Fall `RH22-PUNKT-SATZENDE` (Soll 83/83).
- Ganze Offline-Sammlung aus test.yml am Mac: grün bis auf die bekannten, auch auf 3.35.30 roten `test_maske_ablauf` (35 ✗
  vorher wie nachher), `test_live_anzeige_aus`, `test_sm_waechter_absturz`; `test_deploy_guard` nur unter python3.14 (yaml
  fehlt), mit python3 grün. tsc + eslint (`--max-warnings=0`) grün, Node-Tests pipeline/speechmike/audio/llm/uebung grün.
- **Browser-Probe** `tools/e2e_punkt_satzende_web.py` (Chromium stumm, Netz gespielt, Kompaktansicht): „DD älteres Trauma“ +
  Pause + „Punkt“ → „… Trauma.“; „Punkt Kleines Os acetabuli rechts.“ → „Trauma. Kleines Os …“ – 3/3 ✓.
- **Probe mit echter Aufnahme (451898)** steht noch aus: braucht die neue EXE auf X: → Folgeauftrag (Schritt 3).

## Diagnose-Werkzeuge (nur lesen, Nummern maskiert)
`tools/vm/_diag/punkt_cas_tag.py <Tag> [Wort]` (CAS-Briefe des Tages nach Satzzeichen-Wörtern), `punkt_sm_log.py`
(Log-Zeilen), `punkt_satzende_diag.py` (Lauf-Dateien), `punkt_lernen_diag.py`, `punkt_stt_muster.py` (lernen.db).

## Abschluss
Der „Punkt“ kam über das Nachdiktieren im Kompakt-Fenster: der diktierte Abschnitt wurde wörtlich eingesetzt und EOL hat
den Befund ohne die Schlussprüfung an CAS geschickt.
Heute betroffen: 1 Befund – RH 22 (kp, Becken); im CAS steht er inzwischen mit „.“. Die anderen 13 kp/rg-Befunde sind sauber.
Neu in 3.35.31: Jedes EOL und jedes Kopieren wandelt „Punkt“ am Zeilen- oder Satzende noch einmal in „.“ um. Ein „Punkt“
nach einer Diktatpause hängt sich als „.“ an das Wort davor. Punktion, „am Punkt“ und „Punkt 3“ bleiben.
Live: noch nicht – auf X: läuft 3.35.30. Der Tausch auf 3.35.31 mit Probediktat läuft heute ab 20:10 automatisch;
die Arzt-PCs holen das Update beim nächsten CAS-Start. Wenn du „gleich“ schreibst, wird früher getauscht.
