# kaiscribe-fehlhoer-lernen-n1 – Fehlhör-Liste lernt nachts selbst (So 06.12.2026)

Auftrag Peter 06.12.: „Ja. Beides“ (Anlass „Chirp ist so schlecht“, Liste seit 23.11. unverändert).

## Abschluss
Die Fehlhör-Liste lernt ab heute jede Nacht um 04:00 von selbst.
Der erste Lauf über alle Diktate seit 10.11. hat 95 Diktate mit Chirp-Text verglichen (kp 14, rg 81).
Ergebnis: 0 neue Fehlhörer. Kein Hörfehler kam bisher in mindestens 2 verschiedenen Diktaten vor.
Einzelfälle gibt es schon, z. B. „Glutealsenen“ statt „Glutealsehnen“ oder „Hypostose“ statt „Hyperstose“.
Kommt so ein Fehler ein zweites Mal vor, wird er nachts automatisch korrigiert.
Unsichere Fälle (Seite, Zahl, „kein“, Maßeinheit) werden nie ersetzt. KaiScribe zeigt dann nur eine rote Prüfzeile.
Die Abnahme am Testpatienten 451898 ist grün. Die Liste landet neben KaiScribe auf X: und die Web-App ist aktuell.
Die roten Prüfzeilen gibt es in der Web-App schon. Am Ordi-PC kommen sie mit dem nächsten KaiScribe-Tausch.
👉 nichts für Peter.

## 1. Datenquelle (Regel 1)
- KaiScribe speichert den Chirp-Rohtext schon je Diktat, seit 3.18.5 (12.11.). Er steht in der Lauf-Datei
  `X:\KaiScribe\Daten\laeufe\<Nr>_….json` im Feld `stt_roh`, vor der Fehlhör-Liste, und wird nach 30 Tagen gelöscht.
- Die Lernschleife auf der VM (ris-mods `kaiscribe_lernen`, täglich 21:30) paart ihn mit dem vidierten/gedruckten Brief aus CAS
  (nur lesen). Das liegt in `C:\RaK\kaiscribe_lernen\daten\lernen.db` (90 Tage, Testpatient = „test“).
- **Nichts nachgerüstet**, keine neue Ablage. Audio wird nicht gelesen.
- Stand 06.12.: 95 endgültige Paare mit Chirp-Text, 16.11.–03.12. Vor dem 16.11. schrieben die Befund-PCs noch keine Lauf-Dateien.

## 2. Lernen (Regeln 2–6) – `tools/fehlhoer/kern.py`, VM-Teil `vm_sammeln.py`
- Auf der VM (rakauto, nur lesen): Chirp-Text → aktuelle Liste anwenden → gesprochene Satzzeichen/„äh“ entfernen → Wortausrichtung zum
  Endtext. Es zählen nur kurze Ersetzungen (≤ 3 Wörter), die ähnlich klingen (Zeichen-Ähnlichkeit ≥ 0,55). Nicht gezählt werden Beugung,
  Schreibvariante (Klavikula/Clavicula, Ödem/Oedem, Bindestrich) und Erweiterung durch Vorlage (Schulter → Schultergelenk).
- Kandidat = gleiche Ersetzung in **≥ 2 verschiedenen Diktaten**, gezählt je Kürzel und gesamt.
- Namensfilter über die CAS-Namensliste (375 Tsd. Werte, chirp-fachwortliste-n1). Hinaus gehen nur Wortpaare, Zähler und maskierte
  Kurz-Kontexte (Namen/Ziffern/Daten → Platzhalter). Eine letzte Sperre bei Ziffernfolgen/Daten greift auf der VM und vor dem Modell-Aufruf.
- Urteil je Kandidat: Claude **Sonnet 5.5 medium, Konto A** (claude_llm, Abo, Job `fehlhoer-lernen`): Fehlhörer / inhaltlich /
  Schreibweise / unklar. Ohne Urteil kommt keine neue Regel dazu, dann versucht es die nächste Nacht wieder. Kein Gemini.
- **auto** nur, wenn alles zutrifft: Urteil „Fehlhörer“, genau ein Ziel, kein Gegenbeleg, kein Konflikt mit bestehenden Regeln oder keep-Tests,
  keine Seite/Zahl/Grad/Wirbelhöhe/Verneinung (auch un-/-frei/-los)/Maßeinheit, nichts „schärfer“ (Fraktur, Ruptur …), kein korrekt erkanntes
  Fachwort. Sonst **hint**. Nicht aufgenommen werden: inhaltlich, Schreibweise, gehörtes Wort öfter stehen geblieben als korrigiert,
  Allerweltswort als Auslöser („zweite“, „bis 1“).
- Je Nacht höchstens 10 neue auto- und 20 neue hint-Regeln. Neue Regeln bekommen `source: "auto-lernen JJJJ-MM-TT (n×, kp/rg)"` und
  einen `lernen`-Block, die Version wird hochgezählt. Dazu kommt ein Testfall in `misheard_tests.json` (PY+TS) und ein Eintrag in
  `misheard_aenderungen.md`.
- **Rückfall (Regel 5):** Eine gelernte auto-Regel wird hint, wenn der Endtext danach in ≥ 2 Diktaten an der Stelle wieder abweicht.
  Eine hint-Regel fällt weg, wenn der Arzt das gehörte Wort ≥ 2× stehen ließ und es nie bestätigt wurde.
- Kalibrierung mit den 30 Einzelfällen (n = 1, maskiert, 1 Aufruf, 8 s): Sonnet erkannte die echten Hörfehler (Glutealsenen, Bandscheinfach,
  „ein separiere“ → einsehbare, Hypostose → Hyperstose, „ich Armraumforderungen“ → echoarme Raumforderungen). Vorlagen-Ergänzungen und
  Seitenzusätze wurden zu Recht „inhaltlich“, Getrenntschreibung „Schreibweise“.

## 3. mode „hint“ (neu, EXE + Web)
- `source_code/misheard.py` + `web_app/src/misheard.ts`: hint ersetzt nie. Im Prompt steht ein eigener Abschnitt „NICHT ersetzen“.
  Steht der gehörte Text im Diktat, kommt die rote Prüfzeile „Möglicher Hörfehler: „X“ – gemeint vielleicht „Y“? Bitte prüfen“
  (`pipeline._hoerfehler` bzw. `pipeline.ts`, `ctx.misheardHinweise`).
- Ohne hint-Regeln bleiben Gen-Prompt- und Call-0-Block byte-gleich, der Prompt-Cache bleibt also erhalten (eigener Test).
- Ältere EXE würden hint-Regeln im Nur-Text-Call-0 als „automatisch korrigieren“ lesen. Darum legt der Nachtlauf hint-Regeln erst dann nach X:,
  wenn im `rakscribe.log` die neue INIT-Zeile „… N hint-Regeln aus …“ steht. Das schaltet sich mit dem nächsten EXE-Tausch
  (`kaiscribe-kompakt-n2-einspielen`, baut von main) von selbst frei. Web: seit 36ca10f live (Bundle `index-DuVffOLF.js`).

## 4. Nachtlauf (Regeln 7–8) – `tools/fehlhoer/nacht.py`, Cron am Hetzner
- `0 4 * * *` und `15 5 * * * … --nur-wenn-offen` (Wiederholung nur bei Fehler). Der Router-Neustart 02:10–03:40 und der Kai-Abendlauf
  19:00–20:30 bleiben frei. Einrichten/Rückweg: `tools/fehlhoer/einrichten.sh [zurueck]`. Notschalter: `~/cj/work/kaiscribe-fehlhoer-nacht/aus.txt`.
- Ablauf: eigene Arbeitskopie auf origin/main → VM sammeln → Urteil → Einbau → Gates (`misheard_test.py`, `test_fehlhoer_lernen.py`; rot → nichts,
  Kanban „tun“) → Commit + Push unter der Push-Sperre → GitHub Tests → Pages. Danach legt `vm_verteilen.py` die Liste nach
  `X:\KaiScribe\Programm\misheard_words.json` (Sicherung `.vor-<version>`, atomar, zurückgelesen).
- X: wird nur außerhalb der Ordi-Zeit beschrieben: Sa/So ganztags, Mo–Fr 20:30–06:15. Mo 06:30–09:30 nie. Die PCs bekommen die Liste beim nächsten Start
  (die höchste Version gewinnt, bei Gleichstand die neben der EXE).
- Rückweg X:: `python3 ~/cj/work/kaiscribe-fehlhoer-nacht/repo/tools/fehlhoer/nacht.py zurueck`. Ohne Sicherung wird die Datei gelöscht,
  dann gilt wieder die gebündelte Liste.
- Fehlt der Lauf 2× in Folge → Kanban „tun“.

## 5. Abnahme (Regel 9)
- **Echter Cron-Lauf** So 06.12. 19:20 (Einmal-Zeile, danach entfernt): ok, 95 Diktate, 0 Kandidaten, Liste unverändert 2026-11-23a,
  X: „verteilt“ (Erstverteilung, Merker `.vor-keine`). Log `~/cj/work/kaiscribe-fehlhoer-nacht/nacht.log`, Stand `stand.json`.
- **Testpatient 451898** (Büro-PC, 19:47–19:56, `tools/buero/fehlhoer_abnahme.py`): KaiScribe-Kopie 3.33.19 mit der X:-Liste daneben.
  `[INIT] Fehlhör-Liste 2026-11-23a … aus …\fh_abnahme\exe\misheard_words.json`, Diktat „Szene Partie der Supraspinatussehne“ → Brief
  „Tendinopathie der Supraspinatussehne rechts.“. E2E 6/6 ok, Nr 20261206001 storniert, nichts vidiert, X:-Liste unverändert.
  `A1=ok FHABN=ok NEBEN_EXE=ja`.
- **Offline-Gates:** neues `tests/offline/test_fehlhoer_lernen.py` (in test.yml), alle 87 Python-Gates der CI und alle Node-Tests lokal grün,
  tsc + eslint sauber. GitHub Tests 340d490/36ca10f grün, Pages-Deploy grün. d73504e war rot (test_unklare_begriffe: Kontext-Stub ohne neues Feld)
  → in 340d490 behoben (`getattr`).

## Dateien
- `source_code/misheard.py`, `pipeline.py`, `RaKScribe.py`; `web_app/src/misheard.ts`, `pipeline.ts`, `App.tsx`; `web_app/misheard_hint_test.mjs`
- `tools/fehlhoer/` (kern, vm_sammeln, vm_verteilen, nacht, einrichten.sh), `tools/buero/fehlhoer_abnahme.py`
- `tests/offline/test_fehlhoer_lernen.py`, `.github/workflows/test.yml`, `misheard_aenderungen.md`
- Arbeitsdateien: `~/cj/work/kaiscribe-fehlhoer-lernen-n1/` (VM-Proben, Kalibrierung `min1.txt`, Ordi-Auftrag/-Ergebnis `ordi/`)

## Offen / Hinweise
- Rote Prüfzeilen am Ordi-PC erst mit dem nächsten EXE-Tausch. Bis dahin legt der Nachtlauf neue hint-Regeln nicht nach X:,
  in der Web-App wirken sie sofort.
- Wenig Daten: kp diktiert nur einen kleinen Teil über KaiScribe (14 Paare). Mit jeder Woche kommen mehr Paare dazu.
