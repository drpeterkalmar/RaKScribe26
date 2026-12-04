# BERICHT ibl-altfall-format-n1 – IB-Lab-Altfälle: alte Vorbefund-Texte nie mehr ins KaiScribe-Gerüst

Auftrag: Georg 04.12.2026 08:08, RH 159 vom 16.11.2026 (Ganzbein): „Warum stehen hier die IB LAMA drinnen?“
Stand: Fr 04.12.2026 vormittags. KaiScribe **3.33.17** in main. Release `3.33.17` gebaut, `Windows UI-Test (EXE)` grün,
SHA256 `01a5fb88efdafdba9de552de3147dd9948a2c2dd0759b1b27e686f17c059fe55`. Einspielen ab Fr 13:30 als Folgejob
`ibl-altfall-format-n1-einspielen` (`FOLGEJOB-IBL-ALTFALL-FORMAT-N1-EINSPIELEN.md`).

## Ursache (belegt, nur lesend auf X: über die VM)
- `X:\IBL-Vorbefunde\<AccNo>_lama.json` des Falls: `programm` = **ibl-abholer 1.3.5**, `version` 1, `aktualisiert` 2026-11-16T15:01,
  Ergebnis enthält „Valgische Beinachse …“ (IB Labs eigene Klassifikation, Einzelwerte). Georgs LAMA-Regeln kamen erst mit
  Abholer 1.3.6 (17.11.), ohne Norm 1.3.9 (18.11.), Mikulicz-Anmerkung 1.3.15 (21.11.).
- Der Abholer schreibt eine Ablage-Datei nur neu, wenn neue Ergebnisse kommen (`baustein_und_vorbefund`: „unverändert“). Ein
  neuer Abholer lässt alte Dateien also im alten Text stehen; Brücke und KaiScribe haben sie ungeprüft übernommen.
- Ausmaß am 04.12.: 1239 Ablage-Dateien der Module LAMA/FROG/HIPPO/SQUIRREL/PANDA/KOALA, davon der Großteil (Studien Okt. bis
  ca. 21.11.) vor dem jeweiligen Regel-Stichtag (z. B. LAMA 69 alt / 26 aktuell, HIPPO 303 alt / 116 aktuell).

## Änderung (Punkt 1 des Auftrags)
- `source_code/ibl_bausteine.py`: `STICHTAG` je Modul = Abholer-Fassung der letzten Textregel (aus dem VERSION-Verlauf von
  ris-mods `ibl/abholer.py`, `*_ergebnis.py`, `regeln/*.toml`):

  | Modul | Stichtag | letzte Textregel |
  |---|---|---|
  | LAMA | 1.3.15 | 1.3.6 Ergebnistext, 1.3.9 ohne Norm, 1.3.15 Anmerkung Mikulicz-Linie |
  | FROG | 1.3.15 | 1.3.7 Fuß-Text, 1.3.8 Seite, 1.3.9 ohne Norm, 1.3.15 nie 0 Befundzeilen |
  | HIPPO | 1.3.18 | 1.3.11 Text, 1.3.17 BLD ohne Seite, 1.3.18 Becken/BLD ≥ 10 mm als Ergebnispunkt |
  | SQUIRREL | 1.3.14 | Skoliose-Text 20.11. (27.11. nur Bestätigung, kein Textwechsel) |
  | PANDA | 1.3.10 | Knochenalter-Ergebnisbefund |
  | KOALA | 1.3.19 | Prothese/Metall, halbe Seite (Knie-Automatik ohnehin aus) |

  Rho (eigene Rho-Regel, nur Anzeige) und RBfracture (nur Hinweis) haben keinen Stichtag. Die 29.11.-Änderung bei HIPPO (1.3.21)
  betrifft nur eine Prüfzeile, keinen Text.
- `programm_nachladen()`: Die Brücke reicht `programm` nicht durch → KaiScribe liest es beim CAS-Takt aus derselben Ablage-Datei
  (gleiche Fassung; ist die Datei schon neuer und trotzdem alt, gilt auch die ältere Kopie als alt). Logzeile
  `[IBL] Abholer-Fassung aus der Ablage: …`. SpeechMagic-Senf (`sm_einfuegen.ibl_bausteine_lesen`) liest die Datei ohnehin direkt
  und gibt `programm` jetzt mit.
- `aus_liste()`: Altfall → Befundzeilen, Ergebnis, `befundtext`, „nicht zugeordnet“ leer, d. h. nichts in Gerüst, Einsetzen nach
  der KI, Prompt-Block, Markierung oder Senf. Sichtbar bleibt ein Hinweis `LAMA: Altfall vor Regeländerung – nicht übernommen
  (ibl-abholer 1.3.5)`, das Band zeigt `LAMA beidseits (Altfall)` ohne Haken, und die IB-Lab-Details (Klick auf die Zeile) zeigen den
  alten Text darunter. Logzeile `[IBL] Altfall vor Regeländerung – nicht übernommen: LAMA v1 (ibl-abholer 1.3.5)`.
- Datei ohne `programm` (sehr alt) = Altfall. Ist die Ablage nicht lesbar (Feld fehlt), bleibt alles wie bis 3.33.16. Das kommt
  praktisch nicht vor, weil Brücke und KaiScribe dieselbe Datei auf X: lesen. `aktualisiert` taugt nicht als Ersatz.
- **Neu rechnen in KaiScribe: nicht gebaut.** `vorbefund.py` braucht Kataloge, Regeln und die SR-Eingaben des Abholers (ris-mods);
  das gehört zum Abholer (`--neu-aufbauen`). Eine dort neu geschriebene Datei trägt die aktuelle Fassung und gilt dann
  automatisch wieder.

## Punkt 2 (Alt-Vorbefunde neu erzeugen): nicht gemacht, weil nicht sicher
- `abholer.py --neu-aufbauen` schreibt eine Datei NICHT neu, wenn der Text gleich bleibt. Dann bliebe `programm` alt, und
  KaiScribe würde auch richtige Texte weiter als Altfall sperren. Eine `.alt-20261204`-Sicherung kennt der Abholer nicht.
- Sicher ginge es nur mit einer Abholer-Änderung (bei „Text gleich“ die Fassung bestätigen, vorher `.alt-…` daneben). Das braucht
  ein Einspielen auf der Automaten-VM, und die neuen Fassungen gehen an offene Aufträge. → Kanban #696 (Spalte tun).

## Test (Punkt 3)
- Neu: `tests/offline/test_ibl_altfall.py` (32 Prüfungen). Der RH-159-Fall ist nachgebaut (Form der Datei vom 16.11., Abholer
  1.3.5, synthetische Werte): kein „Valgische/Varische Beinachse“, kein „−1,1“, nichts von LAMA in Gerüst, Befund, Prompt,
  Markierung oder Senf, gar kein Gerüst, Hinweis, Band und Details wie oben. Gegenprobe im aktuellen Regelstand: das Gerüst
  bekommt den neuen Ergebnissatz ohne „valgisch“. Dazu Grenzen je Modul (HIPPO/SQUIRREL/PANDA/FROG mit echten Fixtures),
  `programm_nachladen` (gleiche/neuere/fehlende/kaputte Datei, Ablage aus), SpeechMagic-Weg und der EXE-Ablauf (CAS-Takt →
  Altfall, kein Gerüst, Band, Details).
- Echter Fall gegengeprüft (nur lesend, keine Daten ausgegeben): Die Datei von RH 159 trägt `ibl-abholer 1.3.5` und wird damit als
  Altfall erkannt.
- Ganze Offline-Suite (venv mit tkinter): alles grün außer `test_ibl_nur_auffaellig.py` und `test_testkosten.py`. Beide sind
  schon auf dem Stand vor der Änderung rot (gegen `git archive HEAD` geprüft), also nicht von dieser Änderung.
- Angepasst: In `test_sm_einfuegen.py` und `test_ibl_frog_einsetzen.py` tragen die Ablage-Fixtures jetzt `programm` „ibl-abholer
  1.3.23“ wie echte Dateien. Diese Tests prüfen das Nachladen, nicht den Regelstand.

## Werkzeuge / Ablage
- `~/cj/work/ibl-altfall-format-n1/vm/ibl_alt_zaehlen.ps1` (läuft per `tools/vm/umzug_n3/vm.sh`, nur lesen, zählt je Modul/Fassung).
- `~/cj/work/ibl-altfall-format-n1/gh.py` (Build anstoßen, Läufe, Release-SHA).

## Offen
- Einspielen + Pflicht-Abnahme 451898 ab Fr 04.12. 13:30: Folgejob `ibl-altfall-format-n1-einspielen` (eingereiht, Ordi exklusiv).
- Abholer: Fassung bei unverändertem Neuaufbau bestätigen + `.alt`-Sicherung, danach einmal `--neu-aufbauen` für Okt./Nov.
  (ris-mods, Kanban #696).

## Abschluss
Alte IB-Lab-Vorbefunde von vor Georgs Regeländerungen (z. B. LAMA vom 16.11. mit „valgisch bei MAD −1,1 mm“) kommen nicht mehr in den KaiScribe-Befund.
KaiScribe zeigt dann nur „LAMA (Altfall)“ in der IB-Lab-Zeile, der alte Text steht nur in den Details. Gilt für LAMA, FROG, HIPPO, SQUIRREL, PANDA und KOALA.
Version 3.33.17 ist gebaut und getestet. Am Testpatienten geprüft und eingespielt wird heute ab 13:30.
