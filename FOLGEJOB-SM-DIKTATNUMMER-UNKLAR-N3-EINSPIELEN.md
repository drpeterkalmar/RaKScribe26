# sm-diktatnummer-unklar-n3-einspielen – KaiScribe 3.35.17 (SM-Fortsetzung auch bei anderem Text) einspielen + Abnahme

Von `sm-diktatnummer-unklar-n3` (Mo 14.12.2026, Bau auf dem Hetzner, Kanban #699). Bericht `BERICHT-SM-DIKTATNUMMER-UNKLAR-N3.md`.
Release-Regel (Georg 12.12.): erst testen, dann freigeben. Der Tausch auf X: geht nur über `tools/buero/tausch_auftrag.py`, und der
braucht einen grünen Freigabe-Beleg `docs/freigabe/3.35.17.json` (`tools/uebung/freigabe.py pruefen`, dann `ok 3.35.17 --commit 3.35.17`).
451898 NIE vidieren, Testeinträge stornieren. Büro-PC ist seit 12.12. aus → Lesen über die VM (`tools/vm/umzug_n3/vm.sh`, Memory
„Live-Kontrolle: wer diktiert?“); Tausch/Abnahme über den Weg, den die letzten Einspiel-Jobs benutzt haben (Memory „Tausch-Abmelde-Ablauf“,
„Release vom Hetzner“, „Übung = EXE-Kette“).

> **MELDUNGSRUHE:** nichts selbst an Telegram. Was nur Peter/Georg kann → `kanban.py peter …` + Zeile „👉 …“.
> **Zeit:** Updates nur Mo–Do ab 17:30, freitags ab 13:30. Uhrzeit mit `date` holen. Weiche, Vara, IB Lab, Roboter NICHT anfassen.
> Das RL gilt für ALLE PCs – `[SM] … erkannt` ist kein Diktat am Büro-PC.

## SPERRE ZUERST PRÜFEN: 3.35.17 enthält 3.35.16
3.35.17 = 3.35.16 (Satz-Bibliothek + Teil C Schreibraum/Mitlauf) + dieser Fix. Für 3.35.16 gilt: **EXE-Tausch in der Ordi erst nach
Georgs Ok aus der Übung (Kanban #783, Frist 19.12.)** – siehe `docs/einspielen/wortlaut_auto_uebernahme/BERICHT_FREIGABE.md` §3.
- `python3 ~/.hermes/scripts/kanban.py zeig 783`: Georgs Ok für die Ordi steht drin (Verlauf/Spalte fertig) → weiter mit dem Ablauf.
- Kein Ok → **nicht tauschen.** Nur Schritt 1 (Freigabe-Beleg 3.35.17) und, wenn möglich, die Gast-Abnahme (Schritt 3 ohne Tausch,
  Gast-Kopie wie `abend_abnahme.py`). Dann Notiz auf #783 („Tausch 3.35.17 bringt zusätzlich den #699-Fix, wartet auf dieses Ok“)
  und auf #699, und diesen Auftrag mit `not-before` am nächsten Mo–Do 17:35 (fr 13:35) neu einreihen, höchstens bis Sa 19.12.;
  danach Karte #699 in Spalte tun mit Grund. Kein Hotfix-Zweig ohne neuen Auftrag (zwei Versionslinien in der Ordi vermeiden).

## Was eingespielt wird
GitHub-Release **3.35.17** (main b1a3aa9), Assets `KaiScribe.exe` / `rakscribe26.exe` – Größe + SHA256 im Bericht n3 (Abschnitt Release),
sonst `~/cj/work/sm-diktatnummer-unklar-n3/gh.py release 3.35.17`. CI auf b1a3aa9: Build + Windows UI-Test (EXE) siehe Bericht.
Rückweg: die laufende Version (Lebenszeichen 14.12.: 3.35.15 an CASWS08/CASWS10/RAKCLIENT04) über `.alt` des Tauschskripts.

Änderung (`source_code/sm_einfuegen.py`, Tests `tests/offline/test_sm_fortsetzung_n3.py`):
- Fortsetzung jetzt auch, wenn im neuen Fenster der Text **ohne KaiScribe-Zeilen** (Senf-Rahmen samt Inhalt, eingefügte Zeilen, Marken)
  wörtlich steht oder davon **≥ 90 % der Wörter in gleicher Reihenfolge**. Logzeile: `Fortsetzung desselben Diktats (…, gleicher Prozess,
  ganzer Text wieder da | Text ohne KaiScribe-Zeilen wieder da | Text zu NN % wieder da, …)`.
- Bei „Text anders“ nur Zahlen im Log: `(Text anders: alt A/neu N Zeichen, ohne KaiScribe-Zeilen …, Anfang gleich …%, Wörter …%,
  in Reihenfolge …% (ohne KaiScribe-Zeilen …%), Rahmen alt ja|nein/neu ja|nein, neu = Anfang von alt …, alt = Anfang von neu …)`.
- Zweites Fenster einer Kette: `SpeechMagic-Fenster (rg) ohne Diktatnummer wieder zu nach n s – <Nr> bleibt Kandidat fürs nächste
  Fenster (gleicher Prozess)`; das nächste Fenster wird gegen den Text von <Nr> geprüft.
- Unverändert: gleicher Prozess, gleiches Kürzel, kein Startprozess seit kurz vor dem Ende, 2 s Fenster, zwei Lesungen ≥ 1 s.

## Ablauf
0. `date`. Sperre oben prüfen. CI auf b1a3aa9 (Build + Windows UI-Test) grün? Rot → nicht einspielen, Ursache beheben.
   (Der Workflow „Tests“ auf main ist seit 12.12. rot an fremden Stellen – test_buero_bau `tausch_auftrag.py`, test_vorbefund_datum
   Kombi –, Kanban-Karte aus n3; kein Grund, den Tausch zu stoppen, solange Build + Windows UI-Test grün sind.)
1. Freigabe-Beleg: `tools/uebung/freigabe.py pruefen` für 3.35.17 (Soll-Fälle, Browser-Probe – Browser nur am Mac über die Werkbank –,
   VM-Gate). Grün → `freigabe.py ok 3.35.17 --commit 3.35.17` rc 0. Rot → nicht tauschen, Ursache beheben oder Folgejob.
2. Tausch per `tools/buero/tausch_auftrag.py 3.35.17 --commit 3.35.17 --groesse … --sha … --alt 3.35.15 --alt-sha … --job
   sm-diktatnummer-unklar-n3-einspielen --abnahme "…"` → an den Ordi/die VM wie die letzten Einspiel-Jobs. Umstellung belegen:
   je erreichbarem PC `[SM] Wächter-Prozess 3.35.17 gestartet (<PC>/<user>, …)`, Lebenszeichen `version 3.35.17`.
3. Abnahme 451898 (Vorlage n2-Einspielen: Senf-Testdatei, `cas_w.ps1`, `diktieren.ps1`, `tools/sm_probe.ps1`, `storno.ps1`), kp und rg:
   N (Normalfall: Senf genau einmal, Warnung genau einmal nach dem echten Schließen, Wiederöffnen nichts doppelt) und G (zwei
   Testeinträge direkt hintereinander aus CAS: beide eigener Startprozess, keine Fortsetzung über die Grenze). Der Live-Fall
   (Fensterwechsel im offenen Diktat) war am Büro-PC am 10.12. nicht auslösbar – Beleg bleibt die Live-Kontrolle. Rot → Rollback.
4. Grün → Release 3.35.17 „Latest“, Übung „Heute live“ nachziehen (Memory „Übung = EXE-Kette“).
5. Folgejob Live-Kontrolle einreihen: Brief `FOLGEJOB-SM-DIKTATNUMMER-UNKLAR-N3-KONTROLLE.md`, Name
   `sm-diktatnummer-unklar-n3-kontrolle`, nur lesen, `not-before` nächster Mo–Do 11:30 nach dem Tausch (nicht freitags).
6. Bericht als Nachtrag in `BERICHT-SM-DIKTATNUMMER-UNKLAR-N3.md` („Nachtrag Einspielen“), Kanban #699 Notiz (nicht schließen).
   Abschluss ≤ 10 Zeilen, einfache Sätze.
