# sm-waechter-haenger-n1 – SM-Wächter hängt beim Einfügen, Senf bei kp fehlt (KaiScribe 3.33.15)

### Abschluss Teil 1 (am 03.12. zugestellt)
Ursache: Der Senf-Wächter an deinem PC blieb um 09:19 (RH030) beim Einfügen hängen. Windows wartete ohne Frist auf ein anderes Programm, das die Zwischenablage hielt. Seitdem kam bei dir kein Senf mehr.
Neu in KaiScribe 3.33.15: Jedes Einfügen hat höchstens 10 s Zeit. Hängt es oder der ganze Wächter (über 60 s), startet er sich selbst neu und fügt nie doppelt ein.
Live: noch nicht. Um 10:43 wurde überall diktiert, die nötigen 20 min Diktat-Ruhe für den Tausch gab es nicht. Getauscht wird heute ab 17:30 (Tausch-Job von heute Abend, jetzt mit Ziel 3.33.15). Live-Beleg morgen früh.
👉 Peter: Melde dich heute einmal an deinem PC in Windows ab und wieder an, dann kommt der Senf schon heute wieder (Karte #681).

## Befund (nur lesend, Ordi-Hermes, RL X:\KaiScribe\Programm\rakscribe.log, maskiert)
- 09:19:09 RH030: „Pause erkannt … – füge ein“ (Peak 0,019, knapp unter der Schwelle 0,02; in derselben Sekunde drückte Peter wieder RECORD).
  Danach gibt es für kp keine einzige [SM]-Zeile mehr, auch keine „erkannt“. Bis 10:27 waren aber kp-Senf-Dateien RH031–RH066 fertig. rg lief normal weiter.
- **Beleg für den Ort des Hängers:** Der Merker `X:\KaiScribe\Daten\speechmagic\RH030.json` steht auf `"senf": "2026-12-03T09:19:09"` und wurde um 09:19:09 zuletzt geschrieben.
  `Waechter._einfuegen` schreibt den Merker unmittelbar **vor** `Win32.einfuegen`. Der Hänger lag also im Einfügen selbst, nicht beim Lesen der Senf-Ablage, nicht im Merker und nicht beim Pegel.
- In `Win32.einfuegen` laufen alle Fenster-Nachrichten über SendMessageTimeout (höchstens 0,5–5 s). Ohne Frist sind nur die Zwischenablage-Aufrufe:
  - `GetClipboardData` in `_clip_sichern`: Bei verzögerter Bereitstellung schickt Windows WM_RENDERFORMAT an das Programm, dem die Zwischenablage gehört, und wartet unbegrenzt.
  - `EmptyClipboard` in `_clip_text`/`_clip_zurueck`: Windows schickt WM_DESTROYCLIPBOARD an dasselbe Programm und wartet ebenfalls unbegrenzt.
  Antwortet dieses Programm nicht (Office, Browser und Fernwartung arbeiten mit verzögerter Bereitstellung), steht der Takt-Thread für immer. Er hält dabei die Zwischenablage offen.
  Welches Programm das um 09:19 war, ist nicht belegbar: Peters PC ist von hier nicht erreichbar, und das alte Log nennt keinen Schritt.
- Warum es den Tag über blieb: Der Prüf-Takt des Wächter-Prozesses fragt nur `is_alive()`, und der hängende Thread lebt. Außerdem sah er „Diktat offen“ (die Sitzung RH030 hing ja) und hätte deshalb nie auf eine neue EXE umgestellt. Der Mutex blieb belegt, also startete auch kein KaiScribe-Fenster einen neuen Wächter.
- **Zweites Muster** (Diktat geöffnet, bevor der Senf fertig ist): RH004 offen 08:08:21–08:08:47, Senf 08:13:08; RH028 offen ab 08:55:52, Senf 09:02:08. Bisher schrieb der Wächter dazu keine Zeile. Das ist jetzt behoben (siehe unten).
- **„Diktatnummer unklar“** (7× am 03.12., alle kp): 6 davon kamen 0–1 s nach einem „Diktat geschlossen“, und das nächste echte Diktat wurde danach jeweils normal mit Nummer erkannt (RH007, RH002, RH010, RHg189, RHg200, RH017).
  Das ist das kurze Zwischenfenster von SpeechMagic beim Schließen. Ein Diktat ging dabei nicht verloren, deshalb gibt es keine Verhaltensänderung.
  Ein Fall bleibt unklar: 08:37:27, ohne vorheriges Schließen. Zur selben Zeit war der Senf von RH016 fertig (08:37:31), zu RH016 gibt es keine „erkannt“-Zeile, und ob es kp gehörte, ist offen.
  Darum schreibt der Wächter jetzt beim Schließen eines solchen Fensters seine Dauer ins Log („ohne Diktatnummer wieder zu nach n s“): kurz = Zwischenfenster, lang = echtes Diktat ohne Nummer.
- Live auf X: ist **3.33.12** (SHA 7c37b972f441, 56 705 253 B, Tausch 01.12.). 3.33.13 und 3.33.14 waren nie live: Der Tausch-Job `kaiscribe-autostart-ueberall-n1-einspielen` wartet noch.
  Rückweg ist deshalb 3.33.12, nicht 3.33.14, wie im Brief stand.

## Änderung (KaiScribe 3.33.15)
`source_code/sm_einfuegen.py`:
- **Frist je Einfüge-Aufruf** (`EINFUEGEN_FRIST_S = 10`): `einfuegen`, `einfuegen_vor` und `marken_entfernen` laufen über `Waechter._api` in einem eigenen Arbeits-Thread.
  Ist der Aufruf nach 10 s nicht zurück, kommt es zum `Haenger` mit dem gerade laufenden Schritt (`Win32.schritt`, z. B. „Zwischenablage sichern (Format 13)“, „Zwischenablage leeren (setzen)“). Zusätzlich wird `api.abbruch` gesetzt, damit der hängende Aufruf danach kein WM_PASTE mehr schickt.
- **Bewertung nach dem Hänger** (`_haenger`): Der Wächter liest den Text per SendMessageTimeout, das kann nicht hängen.
  - Zeilen stehen drin → gilt als eingefügt, die Kontrolle läuft normal.
  - Nichts drin → Merker zurücknehmen; das zählt nicht als Versuch.
  - Text nicht lesbar → der Merker bleibt (lieber nichts als doppelt).
  Danach startet er neu. Log: `[SM] <Nr>: Einfügen hängt seit 10 s (<Schritt>) – abgebrochen, … ; Wächter startet neu`.
- **Vorab-Prüfung der Zwischenablage** (`Win32._ablage_haengt`): Besitzer und erster Betrachter der Zwischenablage (fremder Prozess) bekommen vor dem Öffnen ein WM_NULL mit 1 s Frist.
  Antwortet einer nicht, fasst der Wächter die Zwischenablage gar nicht an. Grund im Log: „Zwischenablage: <exe> antwortet nicht“. Danach folgt ein normaler Fehlschlag mit späterem Versuch.
- **Herzschlag** (`Herzschlag`, `HERZ_FRIST_S = 60`, Prüfung alle 5 s): Der Takt-Thread setzt bei jedem Durchlauf `puls`. Steht er länger als 60 s, kommt die Log-Zeile `[SM] Wächter hing seit HH:MM:SS (n s, bei: <wo>), Neustart` und der Neustart folgt.
  Im KaiScribe-Fenster (Selbsttest) wird nur geloggt. Dort wartet er stattdessen, bis der hängende Aufruf zurück ist, und fügt erst dann wieder ein.
- **Neustart** (`RaKScribe.sm_waechter_main.neustart`):
  1. offene Diktate in die Übergabe-Datei `%LOCALAPPDATA%\RaKScribe\speechmagic\uebergabe.json` schreiben (nur hwnd, Titel, Kürzel, Nr., Zeiten, Hänger-Zahl, kein Text)
  2. Nachfolger `--sm-waechter --nachfolger` starten
  3. Mutex freigeben
  4. Log schreiben (höchstens 2 s warten, das Log liegt auf X:)
  5. `os._exit(3)`, damit ist auch der hängende Thread weg und die Zwischenablage frei
  Der Nachfolger übernimmt dasselbe Fenster (gleiches hwnd und gleicher Titel, Übergabe höchstens 3 min alt) mit derselben Nummer: „…, vom Vorgänger übernommen“. Ohne Übergabe bleibt es wie bisher: Fenster, die beim Start schon offen sind, fasst er nie an.
  Nach 2 Hängern im selben Öffnen versucht er es erst beim nächsten Öffnen wieder. „Wächter-Thread steht“ beendet jetzt nicht mehr still, sondern startet ebenfalls neu.
- **Nie doppelt:** Der Merker auf der Platte bleibt. Vor jedem Einfügen liest er den Merker neu und vergleicht den Text (`neue_zeilen`), und der abgebrochene Aufruf schickt kein WM_PASTE mehr.
- **Hängender Wächter einer älteren EXE** (`alte_waechter`, `alte_waechter_beenden`, KaiScribe-Fenster jede Minute): Der Fall: ein `--sm-waechter`-Prozess dieser Sitzung, der vor der aktuellen EXE gestartet ist, obwohl die EXE schon mindestens 10 min liegt.
  Ein gesunder Wächter stellt sich in etwa 2 min selbst um. Ein solcher alter Wächter wird beendet (TerminateProcess) und als Nachfolger neu gestartet.
  Damit reicht ab 3.33.15 bei einem Hänger der alten Version „KaiScribe schließen und neu starten“. Als Tauschzeit gilt max(Bauzeit, Anlagezeit) der EXE.
  Grenze: Wurde die EXE vor dem Start des alten Wächters gebaut und greift Windows-Tunneling, erkennt das Fenster ihn nicht. Dann hilft Ab- und Anmelden.
- **Neue Log-Zeilen fürs zweite Muster:**
  - `[SM] <Nr>: Senf noch nicht fertig (noch keine Ablage | läuft noch) – warte` (einmal je Öffnen)
  - beim Schließen `Diktat geschlossen, Senf war noch nicht fertig – beim nächsten Öffnen` bzw. `…, Senf fertig, aber noch nicht eingefügt – beim nächsten Öffnen` (es gab keine Pause)
  Beim Wiederöffnen fügt der Wächter wie bisher ein.

## Tests
- Neu: `tests/offline/test_sm_waechter_haenger.py` (49 Prüfungen, in `.github/workflows/test.yml`). Er arbeitet mit Attrappen für das Fenster und für eine Zwischenablage, die blockiert. Geprüft wird:
  - Die Frist greift, der Takt läuft weiter, und der Schritt steht im Log.
  - Der Merker wird zurückgenommen, der Neustart wird einmal angestoßen, und es gibt kein WM_PASTE nach dem Abbruch.
  - Ohne Neustart: kein zweiter Versuch, solange der Aufruf hängt; danach genau einmal.
  - Hänger nach dem Einfügen: gilt als eingefügt, nichts doppelt.
  - Übergabe: Der Nachfolger fügt genau einmal ein. Eine alte Übergabe, ein anderer Titel oder 2 Hänger führen zu nichts.
  - Herzschlag: Log und Neustart einmal.
  - Echtes `Win32.einfuegen` mit blockierendem `GetClipboardData` ergibt einen Haenger mit Schritt „Zwischenablage sichern (Format 13)“.
  - Hängender Besitzer: Die Zwischenablage wird gar nicht geöffnet.
  - Die neuen Log-Zeilen; alte Wächter-PIDs.
- Ganze Offline-Reihe (alle 82 Python-Gates aus test.yml) mit tkinter-venv: **alle grün**. Die CI „Tests“ auf a235973 ist grün.
- Release **3.33.15** per build-exe.yml: Build grün. KaiScribe.exe und rakscribe26.exe haben je 56 887 889 B, SHA256 `c41d19602f5fb4e1eae8c8642346a807b5e2ad1f7bce1ba091d34987e59458c0`. Windows-UI-Test (EXE) auf a235973: grün (10:57).

## Ausrollen / offen
- **Tausch tagsüber nicht möglich:** Um 10:43 meldete der Büro-PC „Ruhe 0 min“ im Diktat-Ordner; es wird an allen PCs diktiert. Die Ruhe-Prüfung des Tauschskripts (20 min) habe ich laut Brief nicht ausgesetzt.
  Der Tausch geht deshalb ab 17:30 in den ohnehin wartenden Job `kaiscribe-autostart-ueberall-n1-einspielen`, mit Nachtrag „Ziel 3.33.15 statt 3.33.13/14, SHA wie oben, Rückweg 3.33.12“. Das ist EIN Tausch für alle drei Stände.
- **Peters PC heute:** Der hängende 3.33.12-Wächter stellt sich auch nach dem Tausch nicht selbst um, weil er „Diktat offen“ sieht. Abhilfe heute: Windows ab- und wieder anmelden (Karte #681).
  Nach dem Tausch genügt auch: KaiScribe schließen und neu starten. Das 3.33.15-Fenster beendet den alten Wächter 10 min nach dem Tausch.
- **Abnahme am Testpatienten 451898:** Tagsüber ist sie nicht möglich, weil am Büro-PC kein CasMed läuft und die Test-Anmeldung erst ab 20:10 geht. Sie steht im Nachtrag zum Tausch-Job: A1-Muster mit Senf-Datei und Diktat 451898 als kp. Erwartet wird „Versuch 1/10 … eingefügt“, „Kontrolle nach 3 s – steht drin“, kein „hängt“ und Start-Zeile `Wächter-Prozess 3.33.15`. Danach stornieren, nie vidieren.
- **Live-Beleg:** Folgejob `sm-waechter-haenger-n1-kontrolle` am Fr 04.12. ab 09:30 (nur lesen). Gesucht wird die erste `eingefügt`-Zeile für kp nach dem Start des neuen Wächters; dazu kommen alle Zeilen „hängt“, „hing seit“, „startet neu“, „ohne Diktatnummer wieder zu“ und „Senf war noch nicht fertig“.
- 👉 Skill-Referenz `rakscribe26-pipeline/references/sm-senf-waechter.md` beim nächsten Mac-Lauf um Frist, Herzschlag und Übergabe ergänzen (der Spiegel hier ist nur lesbar).
- RH030 selbst: Der Merker sagt „eingefügt“, der Senf steht aber vermutlich nicht im Diktat. Beim nächsten Öffnen von RH030 kommt er nicht von selbst.

Arbeitsdateien: `~/cj/work/sm-waechter-haenger-n1/` (d1/d2/l1-Aufträge und -Antworten, tests.sh, version.sh, logs/).

## Nachtrag Tausch
Do 03.12.2026 21:08–21:10 im Job kaiscribe-autostart-ueberall-n1-einspielen (gemeinsamer Tausch): **Tausch ja**, X: = **KaiScribe 3.33.16**, SHA256 f41b5dd1a7df65683de534899081089b5d229b15aae5254add83cfc4b59e739a, 56890187 B (KaiScribe.exe und rakscribe26.exe). Ruhe vorher 193 min, kein Abmelden. Rückweg 3.33.12 (`.alt`: `KaiScribe.exe.vor3.33.16-20261203-210834.alt`). Büro-Wächter hat sich selbst umgestellt: `Wächter-Prozess 3.33.16 gestartet (CASWS14/cas, pid 47292, Nachfolger …)`. Offen: die SM-Abnahme am 451898 ab 20:10 und die Mammo-Abnahme (eigene Folgejobs) – in diesem Job nicht gemacht. Peters PC (Karte #681, alter hängender 3.33.12-Wächter): Zustand nicht geprüft; 3.33.16 beendet ihn 10 min nach dem Tausch, sobald KaiScribe dort neu startet.

## Nachtrag Kontrolle 04.12.
Fr 04.12.2026 09:33–09:36, Job sm-waechter-haenger-n1-kontrolle, nur lesend über den Ordi-Hermes (RL gilt für alle PCs, maskiert). Aufträge und Antworten liegen in `~/cj/work/sm-waechter-haenger-n1-kontrolle/` (k1/k2).
- **Tausch:** ja, aber auf **3.33.16** (Nachtrag 03.12. 12:45). X:\KaiScribe\Programm\KaiScribe.exe hat 56 890 187 B, SHA f41b5dd1a7df…, Stand 03.12. 21:06. Die erwartete 3.33.15 (56 887 889 B / c41d19602f5f…) war bewusst nie live; 3.33.16 enthält ihren Fix unverändert.
- **Wächter-Starts heute:** `Wächter-Prozess 3.33.16 gestartet` an CASWS10/cas um 07:35:12 (Peters PC) und an RAKCLIENT04/plaza um 07:39:58. CASWS14/cas läuft seit 03.12. 23:55. Alle drei Lebenszeichen sind frisch, Zustand `laeuft`.
- **Zeilen ab 06:00 (24 Treffer):** 0× „hängt“, 0× „hing seit“, 0× „startet neu“, 0× „vom Vorgänger übernommen“, 0× „älteren KaiScribe-EXE“, 0× „Zwischenablage: … antwortet nicht“, 0× „aufgegeben“. Es gibt 2 Start-Zeilen, 5× „ohne Diktatnummer wieder zu“ (alle rg), 10× „Senf noch nicht fertig“ und 7× „Senf war noch nicht fertig“ (beides rg, RH002/004/005/007/008/010/015/017).
- **Live-Beleg kp: noch keiner.** Bis 09:33 kam heute **kein einziges kp-Diktat** im SpeechMagic. Das letzte `(kp) erkannt` ist vom 03.12. um 12:32 (RHg096, „Versuch 1/10 … eingefügt“). „kp“ steht heute nur in den 2 Start-Zeilen und in 1 Lektor-Zeile.
- **Zählung 04.12. bis 09:33:**

| | erkannt | drin | aufgegeben | hängt | kein Senf | Senf nicht fertig (bis jetzt) |
|---|---|---|---|---|---|---|
| kp | 0 | 0 | 0 | 0 | 0 | 0 |
| rg | 15 | 9 | 0 | 0 | 1 (RH010) | 5 (RH002/004/007/008/017) |

  Bei RH005 und RH015 war der Senf zuerst „noch nicht fertig“. Beim späteren Öffnen kam er doch noch ins Diktat (insgesamt 9× drin). Merker-Dateien mit Nummern vom 04.12. gibt es 8: die 7 drin-Fälle mit 04.12.-Nummer und dazu RH016 (09:35, nach der Abfrage). Die beiden übrigen drin-Fälle RHg127/RHg164 haben Nummern vom 03.12.
  Senf-Dateien `senf\20261204*.json`: 28, davon 27 `fertig` (RH031 läuft). Für RH002/004/007/008/010 gibt es keine Senf-Datei; diese Diktate wurden geöffnet, bevor es Senf gab, oder ohne Senf-Anlass. Die Dateien tragen kein Arzt-Kürzel, eine Aufteilung nach kp und rg ist deshalb nicht möglich.
- **„Diktatnummer unklar“:** 5×, alle rg. Die Fenster waren **57, 36, 63, 11 und 19 s** offen (07:38, 07:40, 08:07, 08:49, 09:18). Das ist lang und damit nicht das harmlose 1-s-Zwischenfenster, sondern ein echtes Diktat ohne erkannte Nummer (kein Senf). → Fix-Job **Kanban #699** (Spalte tun). Vermutete Ursache: Es wurde kein Startprozess mit -d/-n erfasst.
- **Einfügen hängt:** kam nicht vor, deshalb gibt es weder Schritt noch Programm noch Nachfolger zu berichten. Der Fix hat heute also noch keinen Ernstfall gehabt, aber 9 Einfügungen bei rg liefen ohne Fehler.
- **Mammo-Maske seit dem Tausch (03.12. 21:08):** `[MASKE] Record:` 0×, `[MASKE] INS: rechts stehen Änderungen von Hand` 0×.
- **Karte #681:** Peters Handgriff (ab-/anmelden) ist nicht mehr nötig, weil CASWS10 seit 07:35 einen frischen 3.33.16-Wächter hat. Die Karte ist noch **nicht** geschlossen, weil der kp-Beleg fehlt; sie steht jetzt auf „wartet“ (Notiz eingetragen).
  Folgejob **`sm-waechter-haenger-n1-kontrolle2`** ab heute 15:30 (nur lesen, Ressource ordi): erster kp-„steht drin“-Beleg. Findet er ihn, schließt er #681. Gibt es noch kein kp-Diktat, reicht er sich bis höchstens Mi 09.12. an den nächsten Ordi-Tag weiter.

## Nachtrag Kontrolle 09.12.
Mi 09.12.2026, Abfrage 11:34, Job sm-waechter-haenger-n1-kontrolle2, nur lesend über den Ordi-Hermes (RL gilt für alle PCs, maskiert `20261209(\d{3})` → RH$1). Auftrag und Antwort liegen in `~/cj/work/sm-waechter-haenger-n1-kontrolle2/` (k3_auftrag.txt, k3_out.txt).
- **Stand X:** KaiScribe **3.35.0** (56 979 324 B, SHA 6816cc381e7e, seit 07.12. 10:22). Sie enthält die Fixes 3.33.15/16 (Hänger) und 3.33.19 (#699) unverändert.
- **Wächter je PC (Startzeilen):** CASWS10/cas (kp) 07:27:28 pid 21036, ab **09:15:10 pid 4068** (vom Fenster neu gestartet, siehe unten). RAKCLIENT04/plaza (rg) 07:28:41, CASWS08/cas 07:29:25, CASWS14/cas seit 07.12. 10:24 (Nachfolger nach dem Tausch). Alle vier Lebenszeichen sind frisch (11:33–11:34), Zustand `laeuft`. 3.33.19 läuft nirgends mehr, überall der Nachfolger 3.35.0.
- **kp-Beleg: da.** Erstes `RH001: SpeechMagic-Diktat (kp) erkannt` um 08:05:43, `Versuch 1/10 – 9 Zeile(n) … eingefügt` um 08:07:28, `Kontrolle nach 3 s – steht drin` um 08:07:31.
- **Zählung 09.12. 06:00–11:34:**

| | erkannt | nachträglich | drin | aufgegeben | hängt | kein Senf | Senf nicht fertig (RH zuletzt) | [SENF]-Marke blieb |
|---|---|---|---|---|---|---|---|---|
| kp | 17 | 0 | 13 | 0 | 0 | 0 | 3 (RH002, RH090, RH098) | 2 |
| rg | 0 | – | – | – | – | – | – | – |

  Offen ist RH030 (08:46): Das ist der Absturz um 08:47:38, siehe unten. Bei 7 RH war der Senf zeitweise „noch nicht fertig“; 4 davon kamen beim späteren Öffnen doch noch ins Diktat (Zählung laut Ordi-Hermes). Senf-Dateien `20261209*.json`: 62, davon 60 fertig. Merker `speechmagic\20261209*.json`: 14, keiner „unbestaetigt“.
- **Hänger (Zweck dieser Kontrolle):** 0× „hängt“, 0× „hing seit“, 0× „startet neu“, 0× „vom Vorgänger übernommen“, 0× „Zwischenablage: … antwortet nicht“, 0× „aufgegeben“. Der Hänger vom 03.12. kam nicht wieder.
  **Aber:** Um 08:47:38 (RH030, „füge ein“) ist der Wächter an CASWS10 **nativ abgestürzt**: keine Zeile, Prozess weg. Weder Frist noch Herzschlag konnten greifen, weil sie im selben Prozess laufen. Peter hat KaiScribe um 09:15 neu gestartet, das Fenster startete daraufhin den Wächter neu. Der Absturz ist eine eigene Ursache (Lesen der Zwischenablage über pywin32). Den Fix hat **3.35.2** (sm-waechter-eingefroren-n1: sicheres Lesen und Wachhund von außen); eingespielt wird heute ab 17:30 (`sm-waechter-eingefroren-n1-einspielen`). Kein `absturz_*.log` (das gibt es erst ab 3.35.2), kein Notschalter `speechmagic_einfuegen_aus.txt`.
- **Karte #681 geschlossen:** kp hat 13× „steht drin“, kein Hänger. Der Absturz läuft getrennt unter sm-waechter-eingefroren-n1.

### #699 / Fehlerliste 07.12. Punkt 8 (Diktatnummer unklar)
- **„Diktatnummer unklar – nichts eingefügt“: kp 16×** (rg 0, weil rg bis 11:34 kein SM-Diktat hatte). **„Nummer nachträglich bestimmt“: 0×.** Ziel war ≤ 2 je Kürzel und Tag → **verfehlt.** Vergleich kp: 01.12. 67×, 03.12. 17× (ganzer Tag); heute 16× schon bis 11:34.
- **Diagnose-Verteilung:**
  - 12× `kein Startprozess (kp) in den 2 min davor erfasst; Takt bis 0.5 s` (einmal 0.6 s). Die eigene Startwache sieht gar keinen Startprozess; der Takt ist nicht schuld.
  - 4× `letzter Startprozess (kp) 46.0 / 63.3 / 96.1 / 98.8 s vor dem Fenster, schon vergeben`.
- **Fensterdauer (n s):** 21, 2, 20, 62, 53, 39, 3, 39, 112, 17, 92, 88, 15, 4, 34, 44. 11 von 16 sind ≥ 17 s, also echte Diktate ohne Senf. Die Fenster kommen oft in Ketten 0–8 s nach dem Schließen des vorigen (10:49–10:51, 10:53, 11:21–11:24, 11:31–11:32). Das spricht für Weiterschalten oder Wiederöffnen im laufenden SpeechMagic ohne neuen Startprozess mit -d/-n.
- **Fehl-Einfügungen: 0.** Es gibt keine RH mit „nachträglich“ (also kein Risiko aus dem neuen Pfad). Keine RH wurde mehrfach ohne „Diktat geschlossen“ befüllt, und keine Senf-Datei gehört zu zwei RH. Der Rückweg ist deshalb nicht nötig.
- **Startwache-Fehler / Takt-Fehler / Traceback seit 05.12. 08:28:** 0 / 0 / 0.
- **Folge:** Kanban **#699 → tun** (Notiz mit Zahlen). Fix-Job **`sm-diktatnummer-unklar-n2`** ist eingereiht (Ressource ordi, nach dem 3.35.2-Einspielen, frühestens Do 10.12. 12:00), Brief `FOLGEJOB-SM-DIKTATNUMMER-UNKLAR-N2.md`. Häufigste Diagnose und damit nächster Fix: „kein Startprozess erfasst“. Die Nummer muss ohne Startprozess eindeutig bestimmt werden, z. B. über Fenstertitel/Felder, die Brücke oder Dateien im Diktat-Ordner; nie raten.
- **Mammo-Cursor (mammo-maske-cursor-rechts-n1):** Nicht belegbar. Im RL stehen am 09.12. 0 Zeilen `[MASKE] Record:`, und auch in den heutigen Logs unter X:\KaiScribe\Daten gibt es keine. Ins gemeinsame RL schreiben derzeit nur die Wächter; die Fenster-Logs der Arzt-PCs sind von hier nicht sichtbar.

## Abschluss
Heute kam der Senf bei dir 13-mal von 17 erkannten Diktaten (3× war er noch nicht fertig).
Der Hänger vom 03.12. kam nicht wieder. Um 08:47 ist der Wächter aber abgestürzt (RH030). Das ist ein anderer Fehler, die Reparatur 3.35.2 wird heute ab 17:30 eingespielt.
Neu: 16-mal öffnete ein Diktat ohne erkannte Nummer, dort kam kein Senf. Falscher Senf kam nirgends hin.
Das wird ab morgen repariert (Karte #699). Wahrscheinlich passiert es, wenn du in SpeechMagic direkt zum nächsten Diktat weiterschaltest.
Du musst nichts tun.
