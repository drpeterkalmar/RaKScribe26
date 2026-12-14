# Bericht sm-diktatnummer-unklar-n2 – SM-Fenster ohne Diktatnummer bei kp (Kanban #699)

Do 10.12.2026, Hetzner-Nachtspur. Gebaut ist **KaiScribe 3.35.6** (main 0069ddc). Einspielen und Abnahme am 451898 macht
heute ab 17:30/20:10 der Folgejob `sm-diktatnummer-unklar-n2-einspielen`, die Live-Kontrolle der Folgejob
`sm-diktatnummer-unklar-n2-kontrolle`. Kanban #699 bleibt offen, bis das Ziel live erreicht ist.

## Ursache (nur lesend über den Ordi-Hermes, maskiert)
- Heute (10.12., 3.35.5) bis 12:04 gab es wieder **17× „Diktatnummer unklar“, alle kp** (09.12.: 16×).
- Das Fenster ohne Nummer erscheint **in derselben Sekunde wie unser „Diktat geschlossen“** des vorigen Diktats. Belegt ist das
  über den Zeitstempel der Merker-Datei, die beim Schließen geschrieben wird, sowie über die Zeile „unklar“ 8 s danach.
  Es kommt im selben residenten CASSpeechMagic, ohne Startprozess. „schon vergeben“ war immer der Startprozess des VORIGEN Diktats.
- **Beleg im Diktat-Ordner M:\Diktate:** SpeechMagic schreibt die `<Nr>.srd` eines Diktats beim echten Fertigstellen. Bei
  allen geprüften Ketten entsteht die .srd des vorigen Diktats erst, wenn das **letzte** Fenster ohne Nummer zugeht:
  - 09.12.: RH001 (08:18:01), RH013 (08:24:47), RH081 (2 Fenster, 10:51:16), RH082 (2, 10:53:50), RH098 (3, 11:24:17), RH095 (4, 11:32:55)
  - 10.12.: RH166 („geschlossen“ 08:02:19, Fenster zu 08:05:00, .srd 08:04:59), RH173, RH152, RT003, RH029 (2), RT042 (3, 11:16:35)

  Bei echten Schlüssen ohne Folgefenster (RH099, RH141, RH072, RT010) liegt die .srd auf der Sekunde von „geschlossen“.
- **Ergebnis:** SpeechMagic zeigt im laufenden Diktat dasselbe Diktat in einem neuen Fenster bzw. mit neuem Titel. Der Wächter
  hielt das für ein neues Diktat ohne Nummer. Ein Weiterschalten in ein anderes Diktat ohne CAS kam in den Daten nicht vor.
- **Nebenwirkung:** Bei jedem solchen Wechsel mit Senf-Rahmen im Text kam die rote Warnung „Senf-Rahmen steht noch drin“,
  obwohl das Diktat noch offen war (10.12. z. B. RH166, RH173, RT003, RH023, RT035, RT053).
- Andere Wege zur Nummer gibt es nicht. Der Fenstertitel nennt nur den Patienten. Die CAS-Registry hat keinen Wert „aktuelles
  Diktat“, nur die Programmzeilen mit `-d %sd% -n %numberinlist%`. Die Brücke ist für SpeechMagic nicht im Spiel.

## Änderung (3.35.6, `source_code/sm_einfuegen.py`)
- **Fortsetzung:** Ein neues Diktatfenster ohne Startprozess übernimmt die eben beendete Sitzung (Nummer, Merker, Zustand, also
  nie doppelt) nur, wenn alles zutrifft:
  - gleiches Kürzel und gleicher CASSpeechMagic-Prozess
  - höchstens 2 s vor oder nach dem Ende der vorigen Sitzung
  - seit 2 s vor dem Ende kein CASSpeechMagic-Startprozess, auch keiner mit unlesbarer Befehlszeile (dann öffnet CAS etwas)
  - der **ganze Text** der vorigen Sitzung (mindestens 40 Zeichen) steht auf zwei Lesungen mindestens 1 s auseinander im neuen
    Fenster. Bei anderem Titel muss zusätzlich eine von KaiScribe eingefügte Zeile darin stehen (Senf-Rahmen, Senf- oder
    IB-Lab-Zeile).

  Log: `<Nr>: SpeechMagic-Diktat (kp) erkannt – Fortsetzung desselben Diktats (neues Fenster|selbes Fenster, Titel gleich|anders, …)`.
- Kurzes Kettenfenster, das denselben Text zeigte und vor dem zweiten Beleg zuging: `… nach n s wieder zu – Fortsetzung von
  <Nr> (…), nichts zu tun` statt „unklar“. Die Kette läuft dann über das nächste Fenster weiter.
- Die **Warnung „Senf-Rahmen steht noch drin“** wartet etwa 2 s, bei laufender Prüfung bis zum Ergebnis. Folgt eine Fortsetzung,
  entfällt sie, und der Merker `senf_offen` wird zurückgesetzt. Sie kommt genau einmal beim echten Schließen. Fällt die Freigabe
  weg, kommt sie sofort.
- Ohne Beleg bleibt es wie bisher (lieber nichts als ins falsche Diktat). Die Diagnose nennt jetzt zusätzlich
  `gleicher Prozess wie <Nr> (Text anders | Text vorher zu kurz | Text nicht lesbar | Titel anders, keine KaiScribe-Zeile im
  Text | Startprozess dazwischen)`. Damit klärt die Live-Kontrolle jeden Restfall direkt.
- Offen bleibt, was der Fensterwechsel bei Peter genau ist (neues Fenster oder neuer Titel). Die Logzeile nennt es jetzt.

## Tests
- Neu `tests/offline/test_sm_fortsetzung.py` (25 Prüfungen, in test.yml):
  - Live-Fall, Titelwechsel im selben Fenster, übernommener Rahmen
  - Senf erst nach dem Wechsel fertig: kommt ins neue Fenster, genau einmal
  - Kette mit 4 Fenstern und kurzem Zwischenfenster, Überlappung
  - nie raten: Text anders, Text wechselt vor dem 2. Beleg, Startprozess dazwischen, anderer Prozess, zu spät, Text zu kurz,
    Titel anders ohne KaiScribe-Zeile, anderes Kürzel
  - Warnung erst beim echten Schließen bzw. beim Wegfall der Freigabe

  Gegenprobe: Mit abgeschalteter Fortsetzung sind 14 Prüfungen rot. Ohne Zwei-Lesungen- und Titelregel sind 4 rot (u. a. 6b,
  „Senf ins andere Diktat“).
- `test_sm_einfuegen.py`: An 3 Stellen wird die Warnung jetzt nach 3 s statt nach 1 s geprüft (Wartezeit).
- Alle 91 Python-Gates aus test.yml grün (venv mit tkinter, in 3 Portionen).
- CI auf 0069ddc: Tests grün, Build Windows EXE grün (Lauf 48535317881), **Windows UI-Test (EXE) grün** (48535711173).

## Release
- Release **3.35.6** = 3.35.5 + dieser Fix: KaiScribe.exe = rakscribe26.exe, 57 043 047 B, SHA256
  `6c827122e6bdb04cc358ae186dddf9041c823ce062f2ba86edbee2fc11296451`. Als Vorabversion markiert bis zur Abnahme, „Latest“ = 3.35.5.
  Rückweg nach dem Tausch: 3.35.5 (`.alt` des Tauschskripts).

Arbeitsdateien: `~/cj/work/sm-diktatnummer-unklar-n2/`. Dort liegen die Lese-Aufträge und Antworten a1/a2 (Diktat-Ordner,
RL, Registry), gates.sh, sm_tests.sh, version.sh, gh.py und rel.py.

## Weiter
- Folgejob `sm-diktatnummer-unklar-n2-einspielen` (Ressource ordi, frühestens heute 17:30): Tausch auf 3.35.6 mit Rückweg
  3.35.5. Abnahme am 451898 ab 20:10 für kp und rg (Normalfall, Fensterwechsel im SpeechMagic mit Fenster-Probe, Gegenprobe zwei
  Einträge hintereinander). Danach „Latest“. Brief: `FOLGEJOB-SM-DIKTATNUMMER-UNKLAR-N2-EINSPIELEN.md`.
- Folgejob `sm-diktatnummer-unklar-n2-kontrolle` (nach dem Einspielen, frühestens Fr 11.12. 11:30, nur lesen): Je Kürzel
  zählen, wie oft Fortsetzung, „nichts zu tun“ und „unklar“ samt Grund vorkamen. Fehl-Einfügungen über den .srd-Zeitpunkt
  ausschließen. Bei Ziel ≤ 2 je Kürzel und Tag und 0 Fehl-Einfügungen #699 schließen. Brief: `FOLGEJOB-SM-DIKTATNUMMER-UNKLAR-N2-KONTROLLE.md`.

## Abschluss (Bau, 10.12. vormittags)
Die SpeechMagic-Fenster „ohne Diktatnummer“ sind kein neues Diktat. SpeechMagic zeigt dasselbe Diktat nur in einem neuen Fenster weiter.
Belegt ist das an 13 Fällen von gestern und heute: Die Diktat-Datei entsteht erst, wenn das letzte dieser Fenster zugeht.
Heute bis Mittag kam die Meldung 17 Mal, gestern 16 Mal, immer bei kp.
Neu in KaiScribe 3.35.6: Steht im neuen Fenster derselbe Text, bedient KaiScribe dasselbe Diktat weiter. Sonst fügt es wie bisher nichts ein.
Die rote Warnung „Senf-Rahmen steht noch drin“ kommt nur noch beim echten Schließen, nicht mehr bei jedem Fensterwechsel.
Alle Tests sind grün, auch der Windows-Test der neuen Version.
Eingespielt wird heute ab 17:30, danach folgt die Abnahme am Testpatienten. Morgen ab 11:30 wird im echten Betrieb gezählt.
Dein Handgriff: keiner.

## Nachtrag Einspielen (Do 10.12.2026 20:25–20:52)
- CI auf 0069ddc grün (Tests, Build, Windows UI-Test). EXE per Ordi-Hermes direkt von GitHub geholt, SHA stimmt (6c827122e6bd).
- Tausch 20:25 (Ruhe 80 min, ohne `-Trotzdem`): X:\KaiScribe\Programm\KaiScribe.exe = 3.35.6, Sicherung `KaiScribe.exe.vor3.35.6-20261210-202539.alt` (= 3.35.5, Rückweg). Wächter 3.35.6 (pid 59352) + Wachhund (51300) liefen 20:26:49 an CASWS14, Lebenszeichen `version 3.35.6`, RL ohne Fehler. Andere PCs waren abgemeldet (stellen beim nächsten Start um).
- Abnahme 451898 (RH181–183, alle storniert, 0 vidiert, Merker/Senf-Dateien gelöscht):
  - N kp + rg: erkannt, Versuch 1/10 eingefügt, Kontrolle nach 3 s steht drin, Senf genau einmal; Warnung genau einmal 2,7 s / 3,1 s nach dem echten Schließen; Wiederöffnen „steht schon im Diktat – nur gemerkt“.
  - G: RH182 zu 20:49:31, RH183 auf 0,9 s später: beide eigener Startprozess, keine Fortsetzung über die Grenze, Senf nur im eigenen Diktat.
  - Probe: 7 Startprozesse, 7 Fenster, 0 Titelwechsel, 0 „Fortsetzung“, 0 „unklar“, 7 Warnungen bei 7 echten Schließvorgängen.
  - W (Fensterwechsel im offenen Diktat) am Büro-PC NICHT auslösbar. SM-Fenster hat nur Win32-Knöpfe: Word, Befund fertig, SpAT, Digital, namenloser Knopf (öffnet „Einstellungen“), Entwurf, Abbruch, Fertig stellen, Fortschrittsbalken; keine Menüs/Tabs. Minimieren/Wiederherstellen = gleiches hwnd, kein Titelwechsel. „Entwurf“ schließt das Diktat; dabei zeigte SM einen Fehlerdialog (NullReferenceException in saveSpeech, CASSpeechMagic.cs:1889), mit OK geschlossen, keine Dateien geschrieben. Word/SpAT/Digital/Befund fertig bewusst nicht gedrückt (schließen das Diktat). Beleg für den Live-Fall bleibt die Live-Kontrolle.
- Release 3.35.6 ist jetzt „Latest“ (Vorabversion-Markierung entfernt). Abnahme-Auftragstexte: ~/cj/work/sm-diktatnummer-unklar-n2-einspielen/.
- Offen: Live-Kontrolle `sm-diktatnummer-unklar-n2-kontrolle` (Fr 11.12. ab 11:30). #699 bleibt offen.

## Abschluss
KaiScribe 3.35.6 läuft seit 20:26 am Büro-PC und ist jetzt die aktuelle Version.
Die Abnahme am Testpatienten 451898 war für kp und rg in Ordnung: Der Senf kam genau einmal, die Warnung nur beim echten Schließen.
Zwei Einträge direkt hintereinander wurden getrennt erkannt, nichts wurde über die Grenze vermischt.
Den Fensterwechsel aus dem Live-Betrieb konnte ich am Büro-PC nicht nachstellen, SpeechMagic bietet dafür keinen Knopf. Den Beleg bringt die Live-Kontrolle morgen ab 11:30.
Alle Testeinträge sind storniert, nichts vidiert.
Die anderen PCs stellen beim nächsten Start um.
Dein Handgriff: keiner.

## Nachtrag Live-Kontrolle (Fr 11.12.2026 11:32–11:40, nur lesen, Job sm-diktatnummer-unklar-n2-kontrolle)
- Live seit 10.12. 22:02 ist 3.35.7 (EXE 57 044 172 B, SHA babd5562c882). Sie enthält 3.35.6, denn `source_code/sm_einfuegen.py` ist
  seit 0069ddc unverändert (auch in 3.35.8). Alle 4 Wächter laufen mit 3.35.7 und frischem Lebenszeichen (11:33): CASWS08, CASWS10 (kp),
  CASWS14, RAKCLIENT04 (rg). Start 07:26–07:27 mit Wachhund.
- **Heute nichts messbar:** Bis 11:35 sind 37 .srd entstanden (RH001–RH087), aber das RL hat am 11.12. nur 18 Zeilen, alle davon
  Wächter-Starts. Es gibt 0 `erkannt`, 0 Fortsetzung, 0 „nichts zu tun“, 0 „unklar“, 0 Senf-Warnung und 0 `eingefügt`, je kp, rg
  und andere. Die Hauptanwendung ist auf keinem PC gestartet: 0 `[INIT]`/`[KOMPAKT]`/`[SPEECHMIKE]` (am 10.12. 07:43 an CASWS10 noch
  66 `[INIT]`). Der Wächter loggt nur Diktate von kp/rg, und die Senf-Dateien unter `Daten\senf` schreibt die VM für alle. Daraus
  folgt: kp und rg haben heute nicht diktiert, diktiert haben andere Ärzte. Das passt zum Freitag 04.12., da hatte kp ebenfalls 0 Erkennungen.
- Tageszählung `erkannt – Senf` kp/rg (RL + RL.1): 01.12. 138/41, 02.12. 97/34, 03.12. 31/52, 04.12. 0/114, 09.12. 32/0,
  10.12. 56/3, 11.12. 0/0. „Diktatnummer unklar“ kp: 67, 37, 17, 0, –, 18, 21, 0.
- Fehl-Einfügungen: keine möglich, weil es keine Einfügung gab. Kein Notschalter.
- #699 bleibt offen. Folgejob `sm-diktatnummer-unklar-n2-kontrolle2` (ordi, nur lesen, ab Mo 14.12. 11:30) ist eingereiht. Brief:
  `FOLGEJOB-SM-DIKTATNUMMER-UNKLAR-N2-KONTROLLE2.md`. Neu darin: Vorprüfung „waren kp/rg da?“. Ist der Tag wieder leer, wird
  neu eingereiht, nach dem 3. leeren Ordi-Tag gibt es stattdessen eine Karte.
- Lese-Aufträge und Antworten: `~/cj/work/sm-diktatnummer-unklar-n2-kontrolle/` (k1/k2_auftrag.txt, k1/k2_out.txt).

## Abschluss (Live-Kontrolle 11.12.)
Heute ließ sich die Änderung nicht prüfen: kp und rg haben bis 11:35 nicht diktiert.
Es sind zwar 37 Diktate entstanden, aber von anderen Ärzten. KaiScribe selbst wurde heute auf keinem PC gestartet.
Alle 4 Wächter laufen mit der aktuellen Version 3.35.7. Darin steckt die Änderung aus 3.35.6 unverändert.
Es gab keine Einfügung, also auch keine falsche.
Die Kontrolle ist neu eingeplant für Montag, 14.12., ab 11:30. Die Karte #699 bleibt bis dahin offen.
Dein Handgriff: keiner.

## Nachtrag Live-Kontrolle 2 (Mo 14.12.2026 14:17–14:25, nur lesen, Job sm-diktatnummer-unklar-n2-kontrolle2)
- **Weg:** Der Büro-PC CASWS14 ist seit 12.12. 17:49 aus, der Ordi-Hermes antwortet nicht. Gelesen habe ich deshalb über die VM
  (`tools/vm/umzug_n3/vm.sh`, als rakauto mit X:/M:): RL + RL.1, Lebenszeichen, Metadaten in M:\Diktate. Nichts geändert.
  Am Büro-PC war nichts nötig, was nur dort ginge.
- **Vorprüfung:** `git log 0069ddc..origin/main -- source_code/sm_einfuegen.py` ist leer. Live laufen 3 Wächter mit **3.35.15**
  (CASWS08, CASWS10, RAKCLIENT04, Start 07:24–07:26, Lebenszeichen frisch 14:22). CASWS14 steht auf „beendet“ (12.12. 17:49).
  Damit steckt der Fortsetzungs-Code aus 3.35.6 unverändert drin.
- **kp und rg waren da:** `erkannt – Senf` kp 76, rg 84; 52 `[INIT]`; 125 .srd bis 14:19.
- **Zählung 14.12. (bis 14:19):**

  | | kp | rg |
  |---|---|---|
  | RH erkannt (Senf) | 76 | 84 |
  | Fortsetzung desselben Diktats | 0 | 0 |
  | … nichts zu tun | 0 | 0 |
  | Diktatnummer unklar | **2** | **16** |
  | Diktat geschlossen, [SENF]-Marke steht noch drin | 4 | 11 |
  | Versuch … eingefügt | 30 | 56 |

- **Diagnosen der 18 „unklar“:** 14× `gleicher Prozess wie <Nr> (Text anders)` (Nr. RH004, RH023 kp, RH035, RH061, RH042, RH080,
  RH065, RH077, RH072, RH096 kp, RH100, RH115, RH125, RH131), 4× ohne Kandidat (10:29:57, 11:15:24, 11:23:46, 13:24:42 = jeweils
  das 2. Fenster derselben Kette). Zusätzlich ist 8× „letzter Startprozess … schon vergeben“ vermerkt, die anderen 10× „kein Startprozess in den 2 min davor“.
  Gründe gezählt: „Text anders“ 14, „Titel anders, keine KaiScribe-Zeile“ 0, „Text vorher zu kurz“ 0, „Startprozess dazwischen“ 0.
- **Alle 18 sind dieselbe Kette:** „unklar“ kommt 8 s nach „Diktat geschlossen“ der Vorgänger-Nummer. Deren .srd entsteht erst
  danach (z. B. RH004 zu 08:37:50, unklar 08:37:58, srd 08:38:03; RH061 10:28:45 → 10:28:53 → 10:29:57 → srd 10:31:08). Die
  Fortsetzung hätte also gepasst, aber der Text-Beleg schlägt live immer fehl. Fortsetzung gab es seit 3.35.6 an keinem Tag.
- **Fehl-Einfügungen: 0.** Ohne Fortsetzung kann keine Kette eine Einfügung über die Nummer hinaus tragen. Jede `eingefügt`-Zeile
  steht bei ihrer eigenen Nummer vor deren .srd. Der Notschalter war nicht nötig und ist nicht gesetzt.
- **Ziel:** Für kp erreicht (2), für rg nicht (16). #699 bleibt offen. Fix-Folgejob `sm-diktatnummer-unklar-n3` ist eingereiht, Brief
  `FOLGEJOB-SM-DIKTATNUMMER-UNKLAR-N3.md`: „Text anders“ ohne Befundtext diagnostizieren, den Beleg lockern, auch das 2. Fenster einer Kette zulassen.
- Daten: `~/cj/work/sm-diktatnummer-unklar-n2-kontrolle2/` (k3.ps1/k4.ps1, Ausgaben maskiert `k3_aus.u8`, `k4_aus.u8`).

## Abschluss (Live-Kontrolle 2, 14.12.)
Heute haben kp und rg diktiert (bis 14:19: 76 bzw. 84 Diktate). Alle Wächter laufen mit 3.35.15.
Falsch eingefügt wurde nichts.
„Diktatnummer unklar“ kam bei kp 2-mal (Ziel erreicht), bei rg 16-mal (Ziel: höchstens 2).
Die Erkennung „dasselbe Diktat im neuen Fenster“ hat kein einziges Mal gegriffen. In allen 18 Fällen war es aber genau das.
Der Grund: Der Text im neuen Fenster sieht anders aus als vorher, und die Prüfung verlangt bisher wortgleichen Text.
Ein Fix-Auftrag ist eingeplant. Die Karte #699 bleibt offen.
Dein Handgriff: keiner.
