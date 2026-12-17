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

## Nachtrag Live-Kontrolle (Do 17.12.2026, gelesen 11:33 über die VM)
- Wächter **3.35.34** an CASWS08 (07:27) und CASWS10 (07:25), enthält den n4-Fix (3.35.25); Lebenszeichen frisch, Notschalter aus.
  Gezählt 07:25–11:32. Skripte und Ausgabe: `~/cj/work/sm-diktatnummer-unklar-n4-kontrolle/k6.ps1` (= k5 + neue Wege, Spalte
  „eigene Zeilen“, Ketten je Nummer), `k7.ps1` (Vorgänger der „unklar“-Fälle); `k6_aus.u8`, `k7_aus.u8` (nur Zahlen/Zeiten).

| heute bis 11:32 | kp | rg | 15.12. kp/rg (bis 12:25) |
|---|---|---|---|
| erkannt – Senf | 45 | 16 | 59/50 |
| Fortsetzung desselben Diktats | 15 | 0 | 18/0 |
| – ganzer Text wieder da | 0 | – | 2 |
| – Text ohne KaiScribe-Zeilen wieder da | 4 | – | 3 |
| – Text zu NN % wieder da (90/93/94/96×2/97×2/98/99) | 9 | – | 13 |
| – **neu:** eigene Zeilen M von N wieder da (3 von 3, 1 von 2) | 2 | – | – |
| – **neu:** Text zu NN % (fast nur KaiScribe-Zeilen) | 0 | – | – |
| bleibt Kandidat fürs nächste Fenster | 8 | 0 | 4 |
| **Diktatnummer unklar** (alle „Text anders“) | **8** | **0** | 4/0 |
| [SENF]-Marke steht noch drin – Warnung | 12 | 0 | 5 |

- Tageszahlen „unklar“ kp/rg: 14.12. 2/23 · 15.12. 9/0 · 16.12. 7/0 · 17.12. (bis 11:32) 8/0.
- **Fehl-Einfügungen: 0.** Alle 15 Fortsetzungen „selbes Fenster, Titel gleich, gleicher Prozess, +0,1 s, kein Startprozess“. Bei allen
  14 Nummern mit Fortsetzung entsteht die .srd erst beim Schließen des letzten Fensters der Kette (z. B. RH054: Fenster bis 10:06:51,
  .srd 10:06:51,3; RH069: .srd 10:40:34,8 beim Zugehen des „unklar“-Fensters danach). Eingefügt wurde in einem Fortsetzungs-Fenster nur
  bei RH010 (08:16:00, Senf vorher nicht fertig; .srd 08:16:57) – richtig. Alle 38 Einfügungen (kp 36, rg 2) liegen vor der .srd ihrer Nummer
  (RH077: .srd um 11:32 noch nicht da). Kein
  Senf in einem Fenster mit eigenem Startprozess.
- Die 8× „unklar“ (alle kp, „Text anders“), neu mit „eigene Zeilen alt N / davon in neu M“:

| Zeit | Vorgänger | alt/neu | ohne KS alt/neu | Anfang | Wörter | Reihenfolge (ohne KS) | Rahmen alt/neu | neu = Anfang von alt | eigene Zeilen alt / davon in neu |
|---|---|---|---|---|---|---|---|---|---|
| 09:46:48 | RH044 | 181/202 | 181/202 | 88 % | 84 % | 84 % (84 %) | nein/nein | nein | 0 / 0 |
| 09:57:50 | RH047 | 810/659 | 810/659 | 21 % | 70 % | 70 % (70 %) | nein/nein | nein | 0 / 0 |
| 10:00:16 | RH048 | 433/429 | 168/222 | 30 % | 95 % | 95 % (86 %) | ja/ja | nein | 4 / 4 |
| 10:08:59 | RH058 | 372/300 | 346/274 | 8 % | 83 % | 80 % (78 %) | nein/nein | nein | 0 / 0 |
| 10:40:19 | RH069 | 527/479 | 252/359 | 49 % | 92 % | 92 % (86 %) | ja/ja | nein | 2 / 1 |
| 11:11:31 | RH039 | 649/637 | 0/637 | 0 % | 99 % | 99 % (0 %) | ja/nein | nein | 0 / 0 |
| 11:23:27 | RH084 | 647/552 | 647/552 | 50 % | 81 % | 81 % (81 %) | nein/nein | nein | 0 / 0 |
| 11:23:35 | RH084 | 647/565 | 647/565 | 50 % | 78 % | 78 % (78 %) | nein/nein | nein | 0 / 0 |

- **Deutung:** Der n4-Weg wirkt (2 Fortsetzungen, die vorher „unklar“ gewesen wären), deckt aber die heutigen Fälle nicht ab:
  - 2× (RH048, RH069): eigene Senf-Zeilen sind wörtlich da (4/4, 1/2), der Arzt hat aber dazu diktiert (≥ 40 Zeichen ohne KS) → der
    n4-Weg ist gesperrt, und ohne KS-Zeilen liegt der Text bei 86 % < 90 %.
  - 1× (RH039): Text nur im Senf-Rahmen, vom Arzt bearbeitet, dann übernommen (Rahmen weg) – 99 % gleich, aber kein Weg passt.
  - 5× (RH044, RH047, RH058, RH084 ×2): reines Diktat, die Erkennung schreibt beim Abschluss um (70–84 %), wie RH066 am 15.12.
  - **In allen 8 Fällen entsteht die .srd der Vorgänger-Nummer in derselben Sekunde, in der das „unklar“-Fenster zugeht** – es war
    jedes Mal das letzte Fenster desselben Diktats. Nur bei RH044 war der Senf da noch offen (vorher zweimal „noch nicht fertig“);
    sonst ging nichts verloren.
- **Ziel nicht erreicht** (kp 8 > 2), #699 bleibt offen (Notiz mit den Zahlen). Fix-Folgejob **`sm-diktatnummer-unklar-n5`** eingereiht
  (`FOLGEJOB-SM-DIKTATNUMMER-UNKLAR-N5.md`): n4-Weg auch bei mitdiktiertem Text, Weg „Rahmen weg, Text sonst gleich“ und die .srd beim
  Zugehen als Nachweis fürs letzte Fenster (nur Einordnung und offener Senf, nie Einfügen). Mit den ersten beiden wären es heute kp 5,
  mit allen dreien kp 0.

## Abschluss
Die Kontrolle von heute Vormittag (bis 11:32) zeigt: Es gab keine einzige falsche Einfügung.
Bei Georg (rg) gab es keinmal „Diktatnummer unklar“.
Bei kp hat KaiScribe 15-mal erkannt, dass dasselbe Diktat weiterläuft. 2-mal ging das nur dank der neuen Regel vom 15.12.
Trotzdem blieb es bei kp 8-mal „unklar“, erlaubt sind höchstens 2.
Alle 8 Fälle waren das letzte Fenster desselben Diktats. Nur einmal fehlte dadurch ein Senf, sonst war er schon eingefügt.
Ein weiterer Fix (n5) ist eingereiht: Er erkennt diese Schlussfenster zusätzlich daran, dass beim Schließen die Diktatdatei entsteht.
Die Karte bleibt offen, bis das Ziel live erreicht ist.
