# Bericht kaiscribe-kompakt-n2-einspielen – KaiScribe 3.35.0 (Kompakt für kp) eingespielt (Mo 07.12.2026)

**Stand: LIVE.** X:\KaiScribe\Programm\KaiScribe.exe = **3.35.0**, SHA256 `6816cc381e7e…c86b` (56 979 324 B), gebaut aus main **c0aef4b**
(enthält 3.34.0 Kompakt + 3.35.0 Handy/EXE-Schönheitsfehler + Fehlhör-Liste „hint“). Tausch **10:23** am Büro-PC (Peters Freigabe 06.12. 21:16: Einspielen schon
ab 09:30, Ordi geschlossen). Sicherung der bisherigen EXE (3.33.19): `KaiScribe.exe.vor3.35.0-20261207-102326.alt` neben der EXE (Rückweg `kaiscribe_x_tauschen.ps1 -Schritt zurueck`).
`X:\RaKScribe\` (Übergangs-EXE) gibt es nicht mehr, daher nur eine Sicherung.

## Ablauf
- **Bau:** Am Büro-PC nicht möglich (09:33: echte KaiScribe 3.33.19 + Autostart laufen dort, der UI-Test teilt ihren Mutex → `KSBAU=belegt`, nichts angefasst).
  Das Repo ist weiterhin öffentlich → GitHub-Weg laut Brief: `build-exe.yml` mit `version=3.35.0` (Lauf 47781954833), Release 3.35.0, Digest = SHA oben.
- **Windows-UI-Test:** Lauf 47782297269 war rot an EINER Prüfung („Text beim Drüberfahren am Lämpchen sichtbar“): sie prüfte noch das alte Schild `kp_tipp`,
  das 3.35.0 bewusst durch die Statuszeile unten ersetzt hat (Prüfung in Teil 1 nie gelaufen). Prüfung angepasst (8cb1226, nur `tests/windows/exe_ui_test.py`,
  EXE unverändert), UI-Test erneut gegen dieselbe EXE (Lauf 47784739141): **142/142 grün**. Neue Screenshots: Dokumente › KaiScribe-Kompakt › Screenshots › 3.35.0 (11 Bilder, K_*.png).
- **Tausch:** `kaiscribe_x_tauschen.ps1` 2.1 (am Büro-PC lag noch 2.0, neu aus dem Quell-Dienst geholt, SHA geprüft) `-Schritt exe -Tag 3.35.0 -Trotzdem` (nur wegen der Zeitsperre, Peters Wort):
  `KS_TAUSCH=ok`, Fenster „KaiScribe 3.35.0 - Röntgen am Kai“, 0 Netz-/Fehlerzeilen seit dem Neustart, kein ESET-Dialog, `[INIT]` ohne Fehler
  (Fehlhör-Liste 2026-11-23a: 147 auto-, 0 hint-Regeln; Befund-KI anthropic/claude-sonnet-5-5). config.ini unverändert (`KOMPAKT = kp` ist der eingebaute Standard).
- **Wächter:** Nachfolger gestartet (`Wächter-Prozess 3.35.0 gestartet (CASWS14/cas, pid 71388, Nachfolger; Senf kp, rg; IB Lab kp, rg)`), Lebenszeichen alle 60 s.

## Abnahme an Testpatient 451898 (Kürzel kp, Kopie der Live-EXE als Gast, Werkzeug `tools/buero/kompakt_abnahme.py`)
Es gab keinen freien Testeintrag; je einer wurde per `cas_w.ps1` (nur 451898, PatNr-Prüfung) angelegt und danach per `storno.ps1` storniert.
**Nichts vidiert**; 20261207001/-002/-003 stehen auf Status „!“ (0 vidiert, 0 OPENLETTERS). Lauf 1 und 2 waren Fehler im Test, nicht im Programm
(Lauf 1: `text_ins` = Vollansicht-INS statt Kompakt-Diktat; Lauf 2: „Übernehmen“ 1 s nach der Ergänzung, vor dem Auto-Umbau; dazu zwei Erkennungsfehler im Auswerter).
Lauf 3 (20261207003, `KKABN=ok`):
- `[KOMPAKT] Ansicht: Kompakt (Start, zuletzt kp)`, Fenster 560×500, Kopf „RH 3 · Kniegelenke bds.“, vorbefüllt (`Vorschlag 20261207003: 7 Zeilen – Gerüst 2`), Lämpchen gelb („Senf … wartet“).
- Echtes Audio-Diktat ohne Cursor: `[BEFUNDFELD] Ergänzung: 178 Zeichen eingebaut (Titel und Text unverändert)`, danach `[KOMPAKT] Nach Diktat neu strukturieren`, `Restructure fertig`.
- Übernehmen → `[CAS] EOL: Befund (737 Zeichen) an CAS-Diktat 20261207003 übergeben`, Brieftext `20261207003.rakscribe.txt` abgelegt, JobFinished an CAS, Status D → D (nicht vidiert).
- Die drei roten Zeilen der E2E-Standardprüfung („Befund rechts nach INS“, „Text gleich“) passen nicht auf den Kompakt-Ablauf (kein INS), das Ergebnis steht in der KKABN-Zeile.
- Beobachtung: Der Umbau meldete `⚠ „Kniegelenk rechts in zwei Ebenen, …“ nicht sicher im neuen Befund – bitte prüfen (+1)`; der Satz blieb als eigene Zeile im Befund
  (nichts geht verloren, inhaltlich steht er dann zweimal). Das war eine Meldung unten, keine „⚠ Prüfen:“-Zeile im Text, darum hielt Übernehmen nicht an. Kein Fehler, aber Stoff für Peters Rückmeldung.

## Was NICHT belegt ist (ehrlich)
- **Senf grün / IB-Lab-Satz am 451898:** Für Testeinträge kommt kein Senf (Lämpchen wird grau „nicht zuständig“) und es gibt keine IB-Lab-Daten. Abgedeckt nur durch den Windows-UI-Test Fall K (142/142, synthetisch) – am echten Praxisweg erst beim ersten echten kp-Fall.
- **Cursor-Diktat / Strg+Z / Übernehmen mit stehender „⚠ Prüfen“-Zeile am Praxisweg:** nicht gelaufen (Übernehmen-Anhalten ist im UI-Test Fall K „Prüfzeile Warnung“ grün).
- **rg bleibt Vollansicht:** Heute gab es noch keinen Auftrag mit Kürzel rg in einem Log (keine `[KOMPAKT] Ansicht`-Zeile für rg). Per Code gilt Kompakt nur für `KOMPAKT = kp`; im UI-Test laufen alle anderen Fälle als Vollansicht. Echter Beleg = erste rg-Logzeile (Folge-Kontrolle).
- **CASWS10 (Peters Platz):** Nur lesend belegt: dieselbe EXE liegt auf X: (SHA ok), Wächter-Lebenszeichen `CASWS10-cas` zeigt 3.33.16 „beendet“ seit ~69 h (PC aus). Beim nächsten Start/Autostart zieht er 3.35.0 von X:. Nichts an CASWS10 umgestellt. RAKCLIENT04-plaza ebenso 3.33.16 „beendet“.
- Google-Kosten: 3 echte Läufe (3× je ~14 s Audio STT + Gemini/Claude-Umbau, Cent-Beträge), Lauf 1 ohne Audio; sonst 0 $.

## Rückweg
Fenster: ⋯ → „Vollansicht“ (1 Klick, wird gemerkt). Ohne Tausch: `KOMPAKT = aus` in die config.ini neben der EXE (wirkt beim nächsten Start).
Ganz zurück auf 3.33.19: `kaiscribe_x_tauschen.ps1 -Schritt zurueck`.

## Dateien/Commits
`8cb1226` (UI-Test-Prüfung), `020de3c`/`f392298`/`2fb1537`/`e7005fe` (`tools/buero/kompakt_abnahme.py`). Belege: `~/cj/work/kaiscribe-kompakt-n2-einspielen/` (t*_auftrag.txt, t*_antwort.txt),
am Büro-PC `%LOCALAPPDATA%\hermes\work\kk_abnahme\aus_k1.txt`. Web-Deploy-Lauf 47689919047 (06.12. 19:11) war rot – nicht Teil dieses Jobs, aber ansehen (Folgelauf 47687631157 war grün).

## Abschluss
Kompakt ist bereit: KaiScribe 3.35.0 läuft seit heute 10:23 am Büro-PC und liegt auf X:, am Mittwoch früh startet Peters Platz CASWS10 damit (zieht die neue Datei beim Start).
Für kp sieht Peter das kleine Fenster mit einem Feld, schon vorbefüllt, Lämpchen oben rechts (Details beim Draufzeigen unten), Diktat kommt als Ergänzung dazu und wird automatisch neu geordnet.
rg und alle anderen bleiben bei der Vollansicht. Abnahme am Testpatienten 451898 ist durch (nichts vidiert, Einträge storniert), Windows-Test 142 von 142 grün.
Noch nicht am Echtfall gesehen: grünes Lämpchen mit Senf/IB Lab (gibt es nur bei echten Patienten) und ein rg-Diktat.
Zurück zur Vollansicht: ⋯ → „Vollansicht“.
