# Bericht kai-sonntag-kaiscribe-hippo-rot-n1 (Teil 1: Bau), So 29.11.2026 – Kanban #527 (KaiScribe-Teil)

Gebaut und getestet am Hetzner-Server. An Büro-PC, Befund-PCs, CAS und X: wurde nichts verändert (Queue-Regel Teil 1).
Version **3.33.1** auf main (`03f2658`, enthält 3.33.0). Test-Build (Vorabversion) **test-46238050002**: `KaiScribe.exe`
56.895.774 B, sha256 `5b16b207edcc2419e3288d5d269cdf1bf5668d22861d5bd9c6039a553f7f004c`. GitHub: Tests grün (46237696532),
Build Windows EXE grün (46238050002), Windows-UI-Test grün (46238196657), Web-Deploy grün.

## 1. HIPPO-Prüfzeilen rot (`source_code/ibl_bausteine.py` `anzeige_hinweise`)
- HIPPO-Hinweise des Abholers mit „prüfen“ bekommen jetzt „⚠ “ wie bei SQUIRREL. Damit zeigt die IB-Lab-Zeile sie rot. Das
  gilt für „IB Lab HIPPO-Beinlängendifferenz: Seite am Bild prüfen (Trochanter minor tiefer = länger).“ (Abholer ≥ 1.3.17),
  für die Prothesen-Zeile und für die Ganzbein-Zeile. Hinweise ohne „prüfen“ (z. B. „Werte aus 2 Aufnahmen …“) bleiben amber.
  Es gibt kein doppeltes „⚠“.
- **TS-Gegenstück**: In der Web-App (`web_app/src`) gibt es keine IB-Lab-Anzeige. IB Lab läuft nur in der EXE (siehe
  `pipeline.ts`: „ohne CAS/IB Lab — die gibt es nur in der EXE“). Deshalb gibt es dort nichts zu ändern.

## 2. Testdaten mit dem aktuellen Abholer
- Neuer Erzeuger `tools/hippo_bausteine_erzeugen.py`. Er nutzt den Code von ris-mods main (Abholer 1.3.20, `ibl/vorbefund.py` +
  `ibl/hippo_ergebnis.py`, Brücke `bruecke/ibl_bausteine.py`) und die 16 echten, anonymen Fälle vom 18.11.
  (`ibl/tests/fixtures_hippo/faelle_20261118.json`). Gegenprobe: Mit `--bld-seite hippo` ergibt er die alte Datei bis auf
  die Neuerungen des Abholers seit 18.11. (Feld `ergebnis_becken`, Fall 54 „Becken a.p.:“ und Hinweis zu 2 Aufnahmen).
- `tests/offline/hippo_bausteine.json` und der Snapshot `snapshots/hippo_befunde.txt` sind neu erzeugt (Standard
  `bld_seite = aus`). Die Beinlängendifferenz steht jetzt ohne Seite im Text, dazu die Prüfzeile. Bei Fall 55 (11 mm) gibt es
  den eigenen Ergebnispunkt „Beinlängendifferenz von 11 mm.“.
- `test_ibl_hippo_text.py`: Die drei Prüfungen mit „links kürzer“ (Fall 61, Becken und Hüfte, Fall 54) erwarten jetzt den
  Satz ohne Seite. Keine Prüfung wurde entfernt. Neu dazu: BLD-Prüfzeile rot, kein „kürzer“ in irgendeinem Fall, rot genau
  bei den Fällen mit BLD, Prothese/Ganzbein rot, Hinweis ohne „prüfen“ bleibt amber, kein doppeltes ⚠.
- Lokal liefen alle 75 Python-Tests aus `test.yml`. Für die 28 Tests mit Fenster gab es dabei eine tkinter-Attrappe, weil der
  Server kein tkinter hat. `test_live_anzeige_aus` war einmal rot (Zeitfehler) und danach 2× grün. Auf GitHub ist alles grün.
- `tools/ibl_abnahme_bausteine.py --hippo` (Fall 52) bringt die neue Prüfzeile schon mit (geprüft).

## 3. Release / Einspielen
- Das Einspielen wird gebündelt: Der Nachtrag hängt am wartenden Auftrag `kai-sonntag-kaiscribe-n1-einspielen` (heute Abend).
  Dort kommt zuerst 3.33.0 (nicht überholen), danach die Kopie 3.33.1 an 451898 mit Fall 52. Grün heißt: „Beinlängendifferenz
  von 1 mm.“ ohne Seite und die rote Prüfzeile. Dann wird test-46238050002 zum Release 3.33.1 und es gibt EINEN Tausch mit
  3.33.1. Bei Rot: kein Release 3.33.1, zurück auf 3.33.0.
- Kanban #527 steht auf `warte` (Einspielen/Abnahme heute Abend). Sie wird im Einspiel-Auftrag geschlossen.

## Abschluss
KaiScribe 3.33.1 ist fertig gebaut und getestet. Wichtige IB-Lab-Prüfzeilen der Hüfte zeigt das Programm jetzt rot, wie bei
der Wirbelsäule. Ein Beispiel ist „Beinlängendifferenz: Seite am Bild prüfen“. Die Testfälle (16 echte, anonyme Fälle)
entsprechen dem heutigen Stand: Die Beinlängendifferenz steht ohne Seite im Text, kein „links kürzer“ mehr. Alle Tests sind
grün, auch auf GitHub und im Windows-Test. Heute Abend spielt der geplante Einspiel-Auftrag zuerst 3.33.0 und dann 3.33.1 ein
und prüft beide am Testpatienten.
