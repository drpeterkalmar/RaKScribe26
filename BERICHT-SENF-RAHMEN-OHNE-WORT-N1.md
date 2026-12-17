# Bericht senf-rahmen-ohne-wort-n1 (17.12.2026) – Teil 1 (Bau)

Peter (RaK Senf): „Bitte zukünftig im Befund das Wort Senf nicht mehr verwenden, die Bindestriche reichen.“
Korrektur 11:15: auch Hinweis-/Fußleiste und überall, wo Text in SpeechMagic oder KaiScribe übernommen werden kann.

## Stand
- RaKScribe26 main **3.35.41** (808ae53 + 3e04bba + 7849b9c), nicht live. ris-mods main `4a058b40` + `c63ea392`.
- Teil 2 gebündelt in `senf-sm-ibl-block-doppelt-n1-einspielen` (heute ab 20:15), Anleitung
  `FOLGEJOB-SENF-RAHMEN-OHNE-WORT-N1-EINSPIELEN.md`.

## Rahmen im SpeechMagic-Diktat
- Anfang `————————————` (12 Gedankenstriche), Ende `——— ——— ———` (3 × 3). Keine Zeile steckt in der anderen.
  Ein Nachtrag-Block beginnt mit derselben Anfangszeile. Rückfall `SM_SENF_RAHMEN = minus`: `------------` / `--- --- ---`.
- Erkennung nur als exakte ganze Zeile: `hat_senf`, `ist_rahmen`, `ohne_marken`, Win32 `marken_entfernen` und
  `einfuegen_vor` prüfen jetzt die Zeilengrenze. Gewöhnliche Gedanken-/Bindestriche, `———`, 11/13/14/20 Striche, Striche
  mitten in einer Zeile → nie eine Warnung, nie etwas gelöscht (Gate C1–C5).
- Altformate bleiben erkannt, übernehmbar, gewarnt: `————Senf————`, `————Senf Ende————`, `----- Senf -----`,
  `(Nachtrag)`-Zeilen, `[SENF]`. Ein alter Zeilentext mit „Senf“ zählt als „schon da“ (nichts doppelt).

## „Senf“ → „Vorschlag“ in allem Sichtbaren
- `senf_anzeige.ohne_senf_wort()` (Groß/klein bleibt, „senfkorngroß“ bleibt) – auch für Texte der VM, die KaiScribe
  weiterreicht („(Senf zu HIPPO: …)“, „⚠ Senf unauffällig – …“, „Vara: … (Senf: unauffällig)“, „im Senf nicht genannt“).
  Die VM (opus_senf) bleibt unverändert – ihre Texte gehen auch in den internen Senf-Chat, dort ist „Senf“ erlaubt.
- SM-Block, Senf-Feld („Vorschlag läuft…“, „Vorschlag: unauffällig“, Kopf „Vorschlag nur Hinweis“), Warnfenster
  („Vorschlags-Rahmen noch im Diktat …“), Nachtrag-Warnzeilen („⚠ Vara suspekt 84/100 re. – Nachtrag“).
- Kompakt: Lämpchen „Vorschlag ✓ eingebaut …“, „Vorschlag übernommen – bitte prüfen“, „Vorschlag ohne Ergebnis …“,
  „Vorschlag auffällig – Befund bitte diktieren“, Prüfzeilen „⚠ Prüfen: Vorschlag …“, Fußleiste/Meldungen (Grenze
  `_kp_warnung_setzen`/`_kp_meldung` ersetzt zusätzlich), Vorschlag-Text, Farbzeilen, Nachtrag nach Edit.
- Nur Befund (rg): Leiste „Vorschlag übernehmen“, Meldungen „✓ Vorschlag 1 übernommen“, Sprachbefehle
  „Vorschlag (n) übernehmen/falsch“ – „Senf …“ wird weiter verstanden. Nebenbei behoben: Absturz in `senf_punkte`, wenn
  ein Ergebnis keinen passenden Befund-Punkt hatte (2-teilige Liste → ValueError).
- Web (Kompakt-Handy, Übung, Nur Befund): dieselben Texte; `kompakt.ts ohneSenfWort` = Python; Übungs-Spiegel gleich.
- Bewusst unverändert (nie sichtbar/übernehmbar): Log-Zeilen, Config-Namen (`SM_SENF` …), interne Schlüssel, KI-Auftrag
  in `beschreibung.py`, Windows-Aufgabenbeschreibung des Wächters (Änderung würde die Aufgabe neu anlegen).

## Tests
- Neu `tests/offline/test_senf_ohne_wort.py` (alle grün): Rahmen, Sicherheitsnetz alt+neu inkl. Win32-Übernehmen,
  Fehlsperre mit gewöhnlichen Strichen, Senf-Feld, alle 24 Soll-Fälle mit Senf (Feld, Hinweis-/Fußleiste, Farbe,
  Nachtrag), Nur Befund, **statische Suche: kein „Senf“ in sichtbaren String-Literalen von source_code/** (Liste der
  Ausnahmen im Test).
- Angepasst: 20 bestehende Gates (Texte „Vorschlag“, Rahmen über `M.rahmen()`, Testzeile `TESTBEFUND` statt `TESTSENF`),
  Soll-Fälle (Hinweise), Regel-Register (neue Regel `senf-ohne-wort`), Web-Testfälle neu erzeugt.
- Gesamtlauf Offline (Python 3.14): 120 Dateien grün, 8 rot – genau die 8, die vorher schon rot waren
  (deploy_guard, ibl_altfall, ibl_nur_auffaellig, live_anzeige_aus, maske_ablauf, sm_waechter_absturz, testkosten,
  untersuchungen_ruecklauf). Web: `tsc -b` grün, Node-Tests grün (detect/ki_maske/misheard_hint brauchen ein Argument –
  auf main genauso). `test_sm_nummer_nachtrag` Punkt 7 schwankt unter Last (Zeit-Test), einzeln grün.
- ris-mods: `bruecke/tests/test_senf_marke` 12 grün.

## Wichtig für Teil 2
Die Brücken-Kontrolle auf der VM sucht live bisher nur `[SENF` – den Rahmen seit 3.33.7 hat sie nie gemeldet. Neue feste
Kopie `ris-mods/ordi-hermes/senf_rahmen_ohne_wort_n1/casdb.py` = Live-Stand + nur Rahmensuche. Zuerst sie, dann 3.35.41.

## Abschluss
Der Rahmen im SpeechMagic-Befund ist jetzt nur noch Striche, ohne Wort:
„————————————“ am Anfang, „——— ——— ———“ am Ende.
Auch sonst steht nirgends mehr „Senf“, wo Text übernommen werden kann (Feld, Hinweis- und Fußleiste, Prüfzeilen, Warnfenster): dort steht jetzt „Vorschlag“.
Alte Diktate mit dem bisherigen Rahmen werden weiter erkannt; gewöhnliche Striche im Befund lösen keine Warnung aus.
Version: KaiScribe 3.35.41 (fertig, getestet), Brücke ris-mods mit neuer Rahmensuche (fertig).
Live: noch nein. Eingespielt wird heute ab 20:15 zusammen mit dem bereits geplanten Tausch, zuerst die Brücke, dann KaiScribe.
Nebenbei gefunden: Die Brücke auf der VM hat bisher nur die alte „[SENF]“-Marke gesucht. Sie wird beim Einspielen mitbehoben.
