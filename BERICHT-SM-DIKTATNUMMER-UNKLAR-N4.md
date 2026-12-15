# Bericht sm-diktatnummer-unklar-n4 – Fortsetzung, wenn der Text fast nur aus KaiScribe-Zeilen besteht (Kanban #699)

Teil 1 (Bau, Di 15.12.2026 mittags, Hetzner, ohne Büro-PC). Einspielen + Abnahme: Folgejob `sm-diktatnummer-unklar-n4-einspielen`
(Brief `FOLGEJOB-SM-DIKTATNUMMER-UNKLAR-N4-EINSPIELEN.md`, frühestens 17:35, nach den drei anderen KaiScribe-Einspiel-Jobs von heute).

## Ursache (im Code bestätigt)
- `_folge_beleg` kannte drei Wege: ganzer Text wörtlich, Text ohne KaiScribe-Zeilen wörtlich, oder davon ≥ 90 % in Reihenfolge.
  Weg 2 und 3 verlangen ≥ 40 Zeichen **ohne** KaiScribe-Zeilen. Übernimmt kp den Senf als Befund (RH048, RH061), sind das 0 Zeichen.
  Dann bleibt nur Weg 1, und der scheitert, sobald das neue Fenster etwas anders zeigt (RH048: letzte Zeilen noch nicht geladen,
  neu = Anfangsstück von alt; RH061: umgestellt und 59 Zeichen weiter diktiert).

## Änderung (source_code/sm_einfuegen.py, 3.35.25)
- **Vierter Weg, nur wenn der Text ohne KaiScribe-Zeilen < 40 Zeichen hat.** Gezählt werden die eigenen Zeilen der Sitzung
  (`s.eigene | s.senf_bekannt`), die als Zeile im alten Text stehen, je ≥ 15 Zeichen (`FOLGE_ZEILE_MIN`), **ohne Floskeln**
  (`folge_floskel`): Rahmen, Titel („Knie re:“, Sammel-Titel „IB Lab / Rho:“), „…: unauffällig/nicht beurteilbar“, „Senf: …“,
  „Vergleich: …“, Abgleich-/IB-Lab-Bausteine („IB Lab: …“, „⚠ …“, „Rho: …“). N = solche Zeilen in alt, M = davon wörtlich im neuen Fenster.
  Beleg, wenn
  - a) M ≥ 50 % von N (`FOLGE_EIGEN_ANTEIL`) und die M Zeilen zusammen ≥ 40 Zeichen → Log `eigene Zeilen M von N wieder da`, oder
  - b) M ≥ 1 und der ganze Text ≥ 85 % in Reihenfolge (`FOLGE_GANZ_ANTEIL`) → Log `Text zu NN % wieder da (fast nur KaiScribe-Zeilen, …)`.
- **Warum diese Schwellen:** Senf-Inhaltszeilen sind patientenbezogen (Befund in eigenen Worten der KI, oft mit Maßen/Seiten). Zeilen,
  die bei vielen Patienten gleich sind, zählen gar nicht. 50 % lässt Platz für „letzte Zeile noch nicht geladen“ (RH048) und „eine
  Zeile bearbeitet“ (RH061); 40 Zeichen = dieselbe Mindestmenge wie bei den anderen Wegen. 85 % liegt unter den Live-Werten 85/87 %
  (RH048/RH061) und gilt nur zusammen mit mindestens einer wörtlichen eigenen Zeile – ein fremder Patient mit gleicher Vorlage
  hat keine wörtlich gleiche Senf-Inhaltszeile. Die eigentlichen Sicherungen bleiben unverändert: gleicher Prozess, gleiches
  Kürzel, kein Startprozess seit 2 s vor dem Ende, Fenster höchstens 2 s vor/nach dem Ende, zwei Lesungen ≥ 1 s.
- **Diagnose:** Bei „Text anders“ steht jetzt zusätzlich `eigene Zeilen alt N / davon in neu M` (nur Zahlen, kein Text).
- **RH066** (90 Zeichen, Arzt diktiert weiter, Anfang von der Erkennung umgeschrieben, 80 % in Reihenfolge): nicht angefasst.
  Dafür müsste die 90-%-Schwelle für den diktierten Text sinken; das trifft auch fremde Texte gleicher Vorlage (Test C „gleicher
  Anfang“ in n3). Bleibt bewusst „unklar“, ebenso **RH100** (< 40 Zeichen, kein Beleg möglich).

## Tests
- Neu: `tests/offline/test_sm_fortsetzung_n4.py`, 35 Prüfungen, grün, auch in `.github/workflows/test.yml`. Abgedeckt:
  Floskel-Erkennung; Zählung N/M; Nachbau RH048 (übernommener Senf, neu = Anfangsstück, 2 von 3 Zeilen) und RH048 mit Rahmen
  alt ja/neu nein; Nachbau RH061 (umgestellt, eine Zeile bearbeitet, weiter diktiert); 85-%-Weg. Nie raten: fremder Patient mit
  gleichen Titeln/Floskeln/IB-Lab-Zeile, nur Sammel-Titel gleich, eine eigene Zeile bei sonst fremdem Text, anderer Prozess,
  Startprozess dazwischen, Text vorher < 40 Zeichen. Kein Befundwort im Log.
- SM-/Senf-Gates (12 Dateien, inkl. n2/n3-Fortsetzung) und `test_import` grün, auch nach dem Rebase beim Zusammenführen.

## Release
- **3.35.25** (main 6638c99, Code 4917f2c; enthält 3.35.24 „Punkt“ → „.“ und damit 3.35.20–3.35.23).
- Build Windows EXE grün, **Windows UI-Test (EXE) grün** (Lauf 49534005097).
- `KaiScribe.exe` = `rakscribe26.exe`, 57 339 396 B, SHA256 `b90f0416de278a740e6cce3bc09abbd604906dcef962fa6bf300c1205235facb`.
- Als **Vorabversion** markiert, „Latest“ bleibt 3.35.20 wie vorher (der Einspiel-Job setzt Latest nach dem Tausch).
- Freigabe-Beleg `docs/freigabe/3.35.25.json` fehlt noch: braucht Browser-Probe am Mac und VM-Gate → macht der Einspiel-Job.

## Einspielen / Kontrolle
- Eingereiht: `sm-diktatnummer-unklar-n4-einspielen` (Ordi, nicht vor 17:35, nach `kaiscribe-nur-befund-exe-n1-einspielen`,
  `kaiscribe-phlebo-bibliothek-an-n1-einspielen`, `kaiscribe-t1-punkt-n1-einspielen`). Nimmt schon ein Vorgänger 3.35.25, tauscht er
  nicht nochmal. Nachtrag an `kaiscribe-t1-punkt-n1-einspielen`: 3.35.25 ist grün gebaut und enthält 3.35.24 → ein Tausch statt zwei.
- Live-Kontrolle danach: `sm-diktatnummer-unklar-n4-kontrolle` (Brief `FOLGEJOB-SM-DIKTATNUMMER-UNKLAR-N4-KONTROLLE.md`), reiht der
  Einspiel-Job ein (Mo–Do ab 11:30, nur lesen über die VM, k5.ps1 mit TAG/TD).

Arbeitsdateien: `~/cj/work/sm-diktatnummer-unklar-n4/` (sm_tests.sh, gates.sh, version.sh, gh.py, rel.py).

## Abschluss
KaiScribe 3.35.25 ist gebaut, der Windows-Test ist grün.
Heute blieb bei kp 4-mal „Diktatnummer unklar“. In 2 Fällen bestand der Text nur aus dem übernommenen Senf.
Neu erkennt KaiScribe dasselbe Diktat auch an den eigenen Senf-Zeilen: mindestens die Hälfte muss wörtlich wieder da sein.
Allgemeine Zeilen wie Titel oder „unauffällig“ zählen dabei nie, damit nie ein fremder Patient erkannt wird.
35 neue Tests sind grün. Mit dem Fix wären es heute bei kp 2-mal „unklar“ gewesen, also im Ziel.
Die zwei restlichen Fälle (sehr kurzer Text) bleiben bewusst „unklar“.
Eingespielt wird heute Abend nach den anderen KaiScribe-Updates, die Kontrolle folgt am nächsten Werktag-Vormittag.

## Nachtrag Einspielen (Di 15.12.2026, 23:55, Job `sm-diktatnummer-unklar-n4-einspielen`)
- **Kein Tausch nötig.** Auf X: liegt schon **3.35.30** (getauscht 22:35 durch `kaiscribe-kompakt-lws-becken-n1`; Release
  `KaiScribe.exe` = `rakscribe26.exe` 57 368 810 B, SHA256 `7dcea36b…51fc4a`). Main 6638c99 und Code 4917f2c (3.35.25) sind Vorfahren
  des aktuellen main → 3.35.30 enthält den n4-Fix. `tests/offline/test_sm_fortsetzung_n4.py` auf dem aktuellen Stand: ALLE GRÜN.
- Freigabe: `docs/freigabe/3.35.30.md` GRÜN (Soll 82/82, Browser 76/76, VM-Gate grün) deckt die laufende EXE. Ein eigener Beleg 3.35.25
  entfällt, da diese Version nie getauscht wird. Release 3.35.25 bleibt Vorabversion, „Latest“ ist 3.35.30. Übung zeigt schon 3.35.30.
- Nicht belegt: Wächter-Startzeile `3.35.30/3.35.25 gestartet` je PC und die CAS-Abnahme 451898 (kp/rg) – laut Vorgängerberichten holen die
  PCs die EXE beim nächsten CAS-Start, Abnahme am ersten kp-Fall. Die Live-Kontrolle prüft das ohnehin lesend.
- Eingereiht: `sm-diktatnummer-unklar-n4-kontrolle`, nur lesen, **Mi 16.12. 11:30**. Kanban #699 Notiz gesetzt, nicht geschlossen.

## Abschluss
Die Diktatnummer-Verbesserung ist bereits live: Sie steckt in KaiScribe 3.35.30, die seit 22:35 auf dem Server liegt.
Ein weiterer Tausch war nicht nötig, darum gab es heute Abend keine Unterbrechung.
Die Tests dazu sind grün.
Die Arzt-PCs holen die Version beim nächsten Start.
Morgen um 11:30 zählt eine reine Lese-Kontrolle nach, wie oft „Diktatnummer unklar“ noch vorkommt (Ziel: höchstens 2 je Kürzel).
