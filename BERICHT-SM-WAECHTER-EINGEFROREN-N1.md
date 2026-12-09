# sm-waechter-eingefroren-n1 – SM-Wächter an CASWS10 um 08:47 weg (KaiScribe 3.35.2)

Peter 09.12. ~09:05 „Rh37 no mustard“, Nachtrag 09:16 „Kaiscribe neu gestartet. Im taskman lief nichts.“

## Befund (nur lesend über den Ordi-Hermes, RL gilt für alle PCs)
- RL `X:\KaiScribe\Programm\rakscribe.log`: letzte Zeile 08:47:38 `RH030: Pause erkannt (2.1 s still, Peak ≤ 0.010), Feld
  92.9 s unverändert – füge ein`. Danach nichts mehr: kein `Versuch 1/10`, kein `Einfügen hängt seit 10 s`, kein `Wächter hing
  seit`, kein `startet neu`. Heute schreiben nur die Wächter ins RL (41 Zeilen, alle `[SM]`), die Stille der anderen PCs ist
  also kein Beleg für eine gesperrte Datei.
- Merker `X:\KaiScribe\Daten\speechmagic\RH030.json` zuletzt 08:47:38 geschrieben → der Wächter war schon IM Einfüge-Aufruf
  (der Merker steht unmittelbar davor), genau dieselbe Stelle wie am 03.12. (damals ebenfalls RH030, 09:19:09).
- Lebenszeichen `CASWS10-cas.json` stand auf 08:47:27 (pid 21036, `laeuft`), die nächste Minute kam nicht mehr. CASWS08,
  RAKCLIENT04 und CASWS14 tickten normal.
- Peters Taskmanager um 09:16: kein KaiScribe-Prozess. → **Der Prozess war tot, nicht eingefroren.** Ein Python-Fehler hätte
  eine Zeile hinterlassen (Takt fängt alles, Frist-Thread wirft weiter) – ohne jede Zeile bleibt nur ein **nativer Absturz**
  (Zugriffsverletzung o. ä.) im Einfüge-Schritt. Frist (10 s) und Herzschlag (60 s) liegen im selben Prozess und sterben mit.
  Ein KaiScribe-Fenster, das den Wächter jede Minute nachstartet, lief an CASWS10 nicht. Der neue Wächter läuft seit 09:15:10
  (pid 4068), weil Peter KaiScribe neu gestartet hat.
- Ereignisanzeige an CASWS10 (Application Error um 08:47): **nicht lesbar** – vom Büro-PC aus wird der Name nicht aufgelöst,
  RPC ist zu, `\\CASWS10\c$` antwortet nicht. Am Büro-PC keine KaiScribe-Absturzeinträge in 14 Tagen.
- Die Hänger-Vermutung aus dem Brief (blockierender Aufruf hält den GIL) habe ich am Quelltext geprüft und verworfen: pywin32 312
  gibt bei jedem Zwischenablage-Aufruf den GIL frei (`Py_BEGIN_ALLOW_THREADS` um OpenClipboard/GetClipboardData/
  EmptyClipboard/SetClipboardData/CloseClipboard), ctypes über `WinDLL` ebenso, alle Fenster-Nachrichten laufen schon über
  `SendMessageTimeoutW` mit `SMTO_ABORTIFHUNG`. Der Nachtrag (Prozess weg) bestätigt das.

## Ursache am Code (Absturzstelle)
Im Einfüge-Schritt ist der einzige Teil, der fremde, beliebige Daten in Rohspeicher liest, `Win32._clip_sichern`: Es sicherte
**jedes** Format der Zwischenablage über pywin32 `win32clipboard.GetClipboardData`. In pywin32 312 (`win32clipboardmodule.cpp`):
- Text (`CF_UNICODETEXT`, `CF_TEXT`) wird mit `PyUnicode_FromWideChar(p, -1)` bzw. `PyBytes_FromString(p)` gelesen – also **bis
  zur nächsten Null**, nicht bis zum Blockende. Legt ein Programm Text ohne Abschluss-Null ab (kommt vor), liest das über das
  Ende des Speicherblocks hinaus; liegt dahinter keine gültige Speicherseite (große Blöcke), stürzt der Prozess nativ ab.
- `CF_HDROP` geht über `GlobalLock` + `DragQueryFileW` auf die fremden Daten.
- Private Formate (0x0200–0x02FF) und GDI-Objekt-Formate (0x0300–0x03FF) wurden NICHT ausgelassen: Deren Griffe sind kein
  `HGLOBAL`, pywin32 macht trotzdem `GlobalLock`/`GlobalSize` (dazu `GlobalSize` auf den Zeiger statt auf den Griff).
Welches Programm um 08:47 was in Peters Zwischenablage hatte, ist nicht belegbar (CASWS10 nicht erreichbar). Das passt aber zu
beiden Fällen (03.12. und 09.12.: erster Einfügen-Versuch, nachdem Peter länger in anderen Programmen gearbeitet hatte).
Die eigenen ctypes-Aufrufe (Fenster, Prozesse, Core Audio) habe ich auf Signaturen geprüft: alle Griff-Rückgaben haben
`restype` (HANDLE/HWND), Puffer sind groß genug; dort kein Befund.

## Änderung (KaiScribe 3.35.1 → 3.35.2, main e860b87)
1. **Zwischenablage ohne pywin32** (`sm_einfuegen.Ablage`): nur ctypes, alle Signaturen zeigerbreit (`c_void_p` für
   HANDLE/HGLOBAL, `c_size_t` für GlobalSize), Daten **genau GlobalSize Bytes** kopiert (`string_at(p, n)`, Text wird danach
   an der ersten Null abgeschnitten, nie darüber hinaus gelesen), nur Speicher-Formate (GDI, Owner-Display, privat 0x200–0x3FF
   ausgelassen), Formate > 64 MB nicht gesichert. Setzen: eigener `GMEM_MOVEABLE`-Block; nach erfolgreichem `SetClipboardData`
   gehört er Windows (nie freigegeben), nach gescheitertem wird er freigegeben. Ablauf, Fristen, Gründe im Log unverändert.
2. **Wachhund von außen** (`wachhund.py`, `KaiScribe.exe --sm-waechter-wachhund`, Mutex `Local\KaiScribe-SM-Wachhund`):
   eigener schlanker Prozess (startet vor den schweren Imports, ohne Tk/Audio/KI). Der Wächter startet ihn beim Start und jede
   Minute, falls er fehlt. Alle 20 s liest er das Lebenszeichen (jetzt auch lokal, das jüngere gilt – ein kurz fehlendes X:
   beendet nie einen gesunden Wächter):
   - Lebenszeichen > 150 s, pid lebt und ist der Wächter (KaiScribe/rakscribe26 + `--sm-waechter` + Startzeit ±30 s) →
     **genau diese pid** beenden (TerminateProcess, nie nach Muster) und Nachfolger starten.
   - pid weg (Absturz) bzw. an einen anderen Prozess vergeben, und kein Wächter hält den Mutex (2× gesehen, kein Wettlauf mit
     dem Selbst-Neustart) → neu starten; dazu der letzte „Application Error“ der EXE aus der Ereignisanzeige (Modul, Code, Offset).
   - Wächter beendet (Abmeldung, SM aus, neue EXE) → Wachhund endet. Neue EXE → Wachhund aus der neuen EXE.
   - Bremse: 180 s Ruhe nach jedem Start, höchstens 5 je Stunde.
   Das Argument enthält `--sm-waechter`, damit Brücke, Starter und Tauschskript ihn wie den Wächter nie als Fenster zählen.
   Zeiten: Absturz → neuer Wächter nach 20–40 s; ganz eingefroren → nach 90–170 s (Grenze 150 s laut Nachtrag).
3. **Absturz-Protokoll** (`absturz.py`): faulthandler (alle Threads) nach `X:\KaiScribe\Daten\protokolle\absturz_<PC>.log`
   (X: fehlt → `%LOCALAPPDATA%\RaKScribe\speechmagic\absturz.log`), dazu `sys.excepthook` und `threading.excepthook`
   (Traceback in die Datei, eine Zeile ins RL). Nur Stack/Zeit/PC/Version, kein Diktattext.
4. **Einfügen ohne Abschluss → beim nächsten Öffnen erneut** (Merker `unbestaetigt`): Der Merker wird vor dem Einfügen mit
   „unbestätigt“ geschrieben und nach dem Einfüge-Aufruf bestätigt. Steht beim nächsten Öffnen noch „unbestätigt“ (Absturz
   mittendrin), wird der Merker zurückgenommen und der Text entscheidet: Senf-Rahmen bzw. Zeilen schon drin → nur gemerkt (nie
   doppelt), sonst in der nächsten Pause erneut. RL: `… erkannt – …, Einfügen beim letzten Mal ohne Abschluss (senf; Absturz?)
   – fehlt es im Text, kommt es erneut`. RH037 und spätere Diktate von heute Vormittag kommen beim nächsten Öffnen ohnehin
   (kein Merker); **RH030 nicht** – sein Merker stammt von 3.35.0 ohne „unbestätigt“.
5. **Abnahme-Auslöser** `%LOCALAPPDATA%\RaKScribe\sm_testfall.txt` (`einfrieren` | `absturz`, ≤ 15 min alt, wird vorher
   gelöscht): stellt am Büro-PC genau den Fall vom 09.12. nach (einfrieren = PyDLL-Sleep hält den GIL, absturz =
   Zugriffsverletzung).

## Tests
- Neu `tests/offline/test_sm_waechter_absturz.py` (67 Prüfungen, in `test.yml`): Ablage mit echter Speicher-Attrappe (Text ohne
  Null → genau Blockinhalt; GDI/privat nie angefasst; zu groß; Freigabe nur bei Fehlschlag; zeigerbreite Signaturen),
  Win32.einfuegen über die Ablage (Zwischenablage des Arztes zurück), hängender Empfänger (Frist greift, anderer Thread läuft
  weiter), Absturz mitten im Einfügen (nächstes Öffnen fügt genau einmal ein; Rahmen schon drin → nichts; Normalfall → nichts
  doppelt), Wachhund-Entscheidung (steht/weg/Mutex/pid vergeben/jüngerer Wächter/Wachhund/alter EXE-Name/beendet), Bremse,
  Ereignisanzeige-Auszug, Absturz-Protokoll (X:, lokal, nichts), Lebenszeichen lokal, Auslöser.
- Ganze Offline-Reihe (89 Python-Gates aus test.yml, tkinter-venv): **alle grün** (auch beim Zusammenführen).
- CI auf e860b87: Tests grün, Build Windows EXE grün, Windows UI-Test (EXE) grün. Release **3.35.2**: `KaiScribe.exe` /
  `rakscribe26.exe` je 57 015 450 B, sha256 `8e9ad16f2587609a422e96cf7c448cabb535d437209618f99912378de77aa62f`.
  3.35.1 (erster Bau ohne Auslöser) wird nie live. Beide als **Vorabversion** markiert, „Latest“ bleibt 3.35.0 bis zur
  Abnahme (sonst zeigte die Übung 3.35.2 schon als „heute live“).

## Einspielen
- **Heute tagsüber nicht** (Updates nur Mo–Do ab 17:30, kein „gleich einspielen“ von Peter). Folgejob
  `sm-waechter-eingefroren-n1-einspielen` (Brief `FOLGEJOB-SM-WAECHTER-EINGEFROREN-N1-EINSPIELEN.md`) frühestens heute 17:30,
  Ressource ordi: Tausch auf 3.35.2 mit Sicherung/Rückweg 3.35.0, Umstellung je PC belegen, Abnahme 451898 ab 20:10 (Normalfall,
  Einfrieren, Absturz – je binnen der Fristen neuer Wächter, Senf beim Wiederöffnen genau einmal), danach „Latest“ = 3.35.2,
  sonst Rollback. Kontrolle Do 10.12. vormittags.
- Bis dahin läuft an CASWS10 der neue 3.35.0-Wächter (pid 4068 seit 09:15). Stürzt er heute noch einmal ab, startet ihn
  niemand neu, solange dort kein KaiScribe-Fenster offen ist.

Arbeitsdateien: `~/cj/work/sm-waechter-eingefroren-n1/` (d1/d2-Aufträge + Antworten, tests.sh, version.sh, rel.py,
pywin32-Quelle unter ext/).

## Nachtrag Einspielen (Mi 09.12.2026 abends, Job sm-waechter-eingefroren-n1-einspielen)
**Stand: LIVE ist 3.35.3** (= 3.35.2 mit korrigiertem Abnahme-Auslöser). „Latest“ = 3.35.3; 3.35.1 und 3.35.2 bleiben Vorabversionen.
X:\KaiScribe\Programm\KaiScribe.exe = 57 036 854 B, SHA256 `968dbcbb9f04…c302` (main f630e95; Tests 90 Gates, Build und Windows-UI-Test grün).
Rückweg: `KaiScribe.exe.vor3.35.3-20261209-210555.alt` (= 3.35.2), davor `…vor3.35.2-20261209-181408.alt` (= 3.35.0).
Arbeitsdateien (Aufträge + Antworten t1…t3, an/ae/aa/aa2): `~/cj/work/sm-waechter-eingefroren-n1-einspielen/`.

- **Tausch auf 3.35.2:** 18:14 durch `kaiscribe_x_tauschen.ps1` 2.1 (Ruhe 38 min gegeben; `-Trotzdem` nur gegen die Zeitsperre Mo–Fr 06:30–20:10, laut Brief „Updates Mo–Do ab 17:30“).
  Umstellung binnen 2 min: CASWS14 und CASWS08 je 1 Wächter-Paar 3.35.2 (Nachfolger) + 1 Wachhund-Paar. CASWS10 und RAKCLIENT04 waren abgemeldet und holen 3.35.2/3.35.3 beim nächsten Start.
- **Abnahme 451898 (Kürzel kp, Test-Anmeldung, synthetischer Senf, alles storniert, 0 vidiert; RH206 Fehlversuch, RH207–RH210):**
  - **N Normalfall (3.35.2, RH207): grün.** `Versuch 1/10 – 8 Zeile(n) eingefügt`, `Kontrolle nach 3 s – steht drin`, Merker ohne `unbestaetigt`, Senf genau einmal; Wiederöffnen: `steht schon im Diktat – nur gemerkt`, kein zweites „eingefügt“.
  - **E Einfrieren (3.35.2, RH208): grün.** „füge ein“ 20:28:21, danach Stille; Wachhund 20:30:24 (**123 s**, Grenze 150 s + 20-s-Takt): `Wächter pid … stand seit … (168 s), beendet und neu gestartet`, Nachfolger 20:30:34. Wiederöffnen: `… Einfügen beim letzten Mal ohne Abschluss (…; Absturz?) – fehlt es im Text, kommt es erneut`, genau 1× eingefügt, Senf 1×. Keine zweite Instanz.
  - **A Absturz (3.35.2, RH209): rot – Fehler im Auslöser, nicht im Wachhund.** `ctypes.string_at(1,1)` fängt die Zugriffsverletzung selbst ab (→ `OSError`, „Fehler OSError – nichts eingefügt“), der Wächter lief weiter. Das Absturz-Protokoll hatte die Verletzung samt Stack (`_testfall`, `einfuegen`) trotzdem.
    → Fix (`f630e95`): „absturz“ startet jetzt einen nativen Thread mit ungültiger Startadresse (hilfsweise `TerminateProcess` 0xC0000005); Gate ergänzt. Release 3.35.3, Tausch 21:06 (Ruhe 26 min, ohne `-Trotzdem`), UI-Test grün.
  - **A Absturz (3.35.3, RH210): grün.** „füge ein“ 21:10:32, Wächter weg; Wachhund 21:11:12 (**40 s**): `Wächter pid … ist weg (Absturz?) … – neu gestartet; Ereignisanzeige: Name des fehlerhaften Moduls: ntdll.dll; Ausnahmecode: 0xc0000409; Fehleroffset: …` (Auszug kommt also auf deutschem Windows), Nachfolger 21:11:17. `absturz_CASWS14.log`: `Windows fatal exception: access violation`, Stack `_testfall` ← `einfuegen` ← `lauf`. Wiederöffnen: `… ohne Abschluss … kommt es erneut`, genau 1× eingefügt, Senf 1×, Merker danach ohne `unbestaetigt`. Je 1 Paar, kein WER-Dialog, keine .dmp.
- **Beobachtungen (kein Rollback-Grund):**
  1. Ereignisanzeige meldet 0xc0000409 (Fail-Fast), nicht 0xc0000005: Im Protokoll folgt auf die erste Verletzung eine zweite beim Auflisten der Threads (`_pids`, abgeschnittene Zeile). Der echte Absturz vom 08:47 wird also vermutlich ähnlich aussehen; Ursachenzeile ab dem nächsten Mal im RL.
  2. **Vorbestehend, nicht neu:** Scheitert `einfuegen` mit einer Ausnahme (z. B. `OSError`, Zwischenablage nicht zu öffnen), gilt der Senf als eingefügt (`_bestaetigen` im `except` in `_einfuegen`) und kommt nie wieder – „lieber nichts als doppelt“. Kein Folgejob angelegt; falls Peter in den Logs „Fehler … nichts eingefügt“ sieht, ansehen.
  3. Nur der Wächter dieser Sitzung wurde eingefroren/abgestürzt, Live-Fenster und FREI blieben unberührt.
- **Kontrolle Do 10.12. vormittags:** Folgejob `sm-waechter-eingefroren-n1-kontrolle` (nur lesen, ab 09:30 über den Ordi-Hermes): je PC Wächter + Wachhund 3.35.3, alle `[SM] Wachhund`-Zeilen, `absturz_*.log`, kp erkannt/eingefügt/steht drin.

## Abschluss
1. Ursache: Der Senf-Wächter an deinem PC ist um 08:47 beim Einfügen für RH030 abgestürzt, nicht hängen geblieben. Er las dabei den Inhalt der Windows-Zwischenablage mit einem fremden Baustein, der über das Datenende hinaus lesen kann. Danach war er weg, und niemand hat ihn neu gestartet.
2. Neu in KaiScribe 3.35.2: Die Zwischenablage wird jetzt sicher gelesen. Ein eigener kleiner Wachhund prüft den Wächter alle 20 s und startet ihn neu: nach einem Absturz in unter 1 min, wenn er ganz steht, in höchstens 3 min. Ein Absturz hinterlässt jetzt eine Protokolldatei. Hat ein Einfügen nicht fertig werden können, kommt der Senf beim nächsten Öffnen, aber nie doppelt.
3. Eingespielt: ja, heute Abend als Version 3.35.3 (Update ab 17:30 laut Regel). Am Testpatienten geprüft: normales Einfügen, eingefrorener und abgestürzter Wächter – jeweils kam ein neuer Wächter von selbst (nach 40 s bzw. 2 min) und der Senf stand danach genau einmal im Diktat. Nichts vidiert, Einträge storniert.
4. Dein Handgriff: keiner. Der Absturz-Test war beim ersten Mal wegen eines Fehlers im Test rot und wurde mit 3.35.3 wiederholt (grün). Morgen früh Kontrolle der echten Diktate.
