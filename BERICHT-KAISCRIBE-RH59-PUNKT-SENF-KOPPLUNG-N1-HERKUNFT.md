# kaiscribe-rh59-punkt-senf-kopplung-n1-herkunft – RH59 (16.12.): Herkunft, Freigabe, Übung, Ordi

**Gelaufen:** 17.12.2026 ab 22:32 am Hetzner (kein Browser). VM/X: nur lesend über `x_lauf_hetzner.py`.
**Arbeitsdateien:** `~/cj/work/kaiscribe-rh59-punkt-senf-kopplung-n1-herkunft/` (Ausgaben `rh59_herkunft.txt`,
`rh59_suche.txt`, `rh59_suche2.txt`, Lese-Skripte `rh59_suche*.py`, maskiert, ohne Patientendaten).

## 1. Herkunft (Lauf-Protokoll, Log, Senf-Ablage)
- **Es gibt keine Lauf-Datei RH59.** Vom 16.12. liegen nur RH15, RH20 und RH40 in `X:\KaiScribe\Daten\laeufe`.
  Laut Log (RAKCLIENT04, 3.35.30, rg, Nur Befund) lief der Fall so:
  - 10:10:30 Gerüst + FROG gesetzt.
  - 10:11:04–10:11:37: **ein** Abschnitt (32,6 s), mit **Pause** beendet. `transcribe1 ok (33 s Audio, 292 Zeichen)`,
    danach „Abschnitt eingearbeitet: 1 Ereignis, rot 0“.
  - 10:13:31 `[CAS] RH59: abgebrochen (fenster_zu)`.

  Die Nur-Befund-Lauf-Datei wurde bisher nur bei **Stopp** geschrieben. Bei Pause und danach „Fenster zu“ wurde sie nicht
  geschrieben, deshalb fehlt der wörtliche `stt_roh`. Danach (10:42) hat kp RH59 in SpeechMagic diktiert. Dabei hat der
  Wächter den Senf (4 Zeilen) eingefügt. Das ist ein eigener Weg und nicht das Bild aus Georgs Foto.
- **Frage 2 – Arthrodese-Satz: diktiert, kein Senf-Verstoß.** Belege:
  - Zwischen 10:11:04 und 10:13:31 gibt es keine Zeile für Senf-Übernahme, [KOMPAKT] oder [LEKTOR], und nur 1 Ereignis.
  - Der Senf (Ablage `C:\RaK\opus_senf\senf`, RH59, 10:01) lautet anders: „Kleiner plantarer Fersensporn rechts. Zustand nach
    Arthrodese des Großzehengrundgelenks **(MTP I)** rechts mit Platte und Zugschraube, **Material ohne erkennbare
    Lockerungszeichen**. Plumpe … Anbauten …“. Im Befund standen dagegen „Kein Nachweis von Lockerungszeichen oder eines
    Materialbruchs“, kein Fersensporn und kein „MTP I“.
  - Die Länge passt: Das Diktat wie im Foto („Sto sehr durchbauter Gelenkspaltpunkt … Zustand nach Arthrodese … Punkt kein
    Nachweis … Materialbruchs Punkt“) hat rund 290 Zeichen, Transcribe 1 lieferte 292.
- **Frage 1 – „Gelenkspaltpunkt“ / „Sto sehr“: aus der Spracherkennung (Transcribe 1).** Im Nur-Befund-Weg von 3.35.30 kommt
  zwischen Transcribe 1 und dem Feld keine KI vor (kein Modell, Lektor/Beschreibung nicht aktiv, keine Log-Zeile). Die festen
  Schritte trennen „Punkt“ nur ab, sie kleben nie zusammen. Getrennt geschrieben wäre „Punkt“ schon in 3.35.30 umgewandelt
  worden (siehe Vorbericht). Der Fix in `stt_woerter` (direkt nach der Spracherkennung) und die Verhörer-Regel 2026-12-17a
  greifen also an der richtigen Stelle. Ein zusätzlicher Fix im Lektor ist nicht nötig. Der wörtliche Rohtext ist nicht mehr
  nachlesbar (siehe oben), der Schluss ist deshalb indirekt.

## 2. Neu behoben: Lauf-Datei auch ohne Stopp (EXE, `source_code/RaKScribe.py`)
- `_nb_lauf_beim_schliessen`: Gibt es eingearbeitetes, noch nicht protokolliertes Nur-Befund-Diktat, wird die Lauf-Datei
  geschrieben, wenn das **Fenster zugeht** (`_schliessen`, wartet höchstens 3 s auf X:) oder der Auftrag **abgebrochen**
  wird (`_cas_beenden`, solange Nr und Feld noch da sind). Es wird nichts doppelt geschrieben (`_nb_protokolliert`).
- `_nb_fall_neu` leert `_nb_diktat`. Vorher wurde es nie geleert, so hätte das Diktat eines früheren Falls im selben
  Programmlauf in die Lauf-Datei des nächsten Falls geraten können.
- `x_lauf_huelle.ps1`: „x_verbunden“ prüft jetzt auch `X:\KaiScribe`. Bisher stand dort fälschlich False.
- Test: `test_nur_befund_exe_ui.py` Teil 11 (Pause → Fenster zu, Pause → Abbrechen, kein Doppel, Fallwechsel) grün.
  Ganze Offline-Liste aus test.yml (128 Dateien, tkinter-Attrappe) **128/128 grün**.

## 3. Freigabe, Übung, Ordi
- Main stand bei Jobbeginn auf **3.35.50**. Diese Version ist **freigegeben** (`docs/freigabe/3.35.50.md`, Stand 17.12. 21:08):
  Soll 147/147 inkl. `RH59-FUSS-ARTHRODESE-KOPPLUNG` und `RH59-FUSS-OHNE-ARTHRODESE`, Browser 125/125, Nur-Befund-Aufnahme
  im Browser, VM-Gate und Qualitäts-Gate grün. Den Beleg und das Auffrischen der Übung („Morgen“ = 3.35.50) hat
  `kaiscribe-diagnose-beschreibung-n2-uebung` schon erledigt. Hier war deshalb kein neuer Beleg und kein neues Auffrischen nötig.
- Die Fix-Version dieses Jobs (**3.35.52**, main 6a2dd76) ändert nur das Protokollieren. Sie bekommt ihren Beleg mit
  dem nächsten Freigabe-Lauf. Den Browser-Weg gibt es am Hetzner nicht. Die Typprüfung (tsc/eslint) ist hier nicht nötig,
  weil kein TS/Web-Code geändert wurde.
- **Ordi: kein Tausch, bleibt 3.35.34.** Georgs Ok aus der Übung liegt nicht vor (Karten #783 und #837 offen).

## Abschluss
RH59 (Fuß rechts, 16.12.): Die Herkunft ist geklärt.
1. Den Arthrodese-Satz hat Georg diktiert. Er kam nicht aus dem Senf: Der Senf hatte einen anderen Wortlaut (mit Fersensporn und „MTP I“), und es gab keine Senf-Übernahme.
2. „Gelenkspaltpunkt“ und „Sto sehr“ kamen direkt aus der Spracherkennung. Die Korrektur aus 3.35.37 greift genau dort.
3. Neu behoben (3.35.52): Der Fall wurde nur mit Pause diktiert und dann das Fenster geschlossen. Dabei wurde kein Lauf-Protokoll gespeichert. Jetzt wird es auch beim Schließen oder Abbrechen gespeichert.
In der Übung läuft „Morgen“ 3.35.50, voll geprüft (147/147 Soll-Fälle, beide RH59-Fälle grün).
In der Ordi läuft weiter 3.35.34. Getauscht wird nach deinem Ok aus der Übung.
👉 Georg: Übung „Morgen“ (3.35.50) ansehen und Ok für die Ordi geben, bis 19.12. (Karte #837/#783)
