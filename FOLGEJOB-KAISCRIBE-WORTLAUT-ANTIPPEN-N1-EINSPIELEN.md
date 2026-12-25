# Folgeauftrag kaiscribe-wortlaut-antippen-n1-einspielen (Teil 2)

Herkunft: kaiscribe-wortlaut-antippen-n1 (Georg Riegler, Telegram RaK Sonstiges, 25.12.2026 19:17–19:31: „fällt weg ändern“, „kompliziert“,
„Nein ich will nicht hier reinschreiben“). Zuerst lesen: `BERICHT-KAISCRIBE-WORTLAUT-ANTIPPEN-N1.md`, `tools/uebung/README.md` Punkt 15,
Skill `rakscribe26-pipeline`. Gates nie abkürzen. Version: `VERSION` auf main (Commit „Wortlautliste: Sätze antippen“).
VERBOTEN: CAS ändern, C-MOVE/C-GET/C-STORE, Klicks an Befund-PCs.

**Gleiche Version, drei Themen:** 3.35.87 enthält auch 3.35.85 (Regionswort als Ansage, `FOLGEJOB-KAISCRIBE-WS-REGIONSWORT-ERGEBNIS-N1-EINSPIELEN.md`) und
3.35.86 (ganzes Diktat, `FOLGEJOB-KAISCRIBE-GANZES-DIKTAT-N1-EINSPIELEN.md`). Zuerst nachsehen, ob deren Einspiel-Aufträge laufen, warten oder fertig sind:
nur EIN Einspielen und EINE Abnahme-Runde; deren Abnahmepunkte mitnehmen, falls noch offen. Ihre Schalter (Ordi aus/an) nicht verändern.
Die Wortlautliste rechnet mit dem Ordi-Weg (ohne „ganzes Diktat“); prüfen, dass eine bestätigte Wahl auch im Übungsfall mit ganzem Diktat greift.

## 1. Vor der Übung
- **Georg übt gerade** (Tag 23.12.). Nur einspielen, wenn keine Sitzung aktiv ist: letzter Zugriff im Zähler/Dienst mindestens 20 min her, sonst warten.
- Sichern und Prüfsummen notieren: alle Abgaben und Korrekturen, `<B>\wortlaut\*.json`, gewählter Tag und Version je Kürzel.
- Georgs Zeilen holen (`python3 tools/wortlaut/training.py holen`) und lokal gegen den neuen Stand öffnen (`wortlaut_modul.stand_kurz`): jede Zeile
  muss Sätze und Normalsätze zeigen; Zeilen ohne Grad/Seite zeigen „nochmal“. Nur lesen, nichts zurückschreiben.

## 2. Übung einspielen
- Freigabe `python3 tools/uebung/freigabe.py pruefen` (Soll EXE + Browser, Festschreibung, Register, VM-Gate) grün. Rot → nicht einspielen, beheben.
- `python3 tools/uebung/vm_uebung.py einspielen`, danach `auffrischen`. Gesicherte Dateien vergleichen: unverändert, Tag und Version gleich.
- Abnahme im Browser mit eigenem Testkonto bzw. Testbasis, nie in Georgs Ablage: Beispielsatz da, Normalsatz umschalten (keine Aufnahme), einen
  Satz neu sprechen, neu laden, nächste Zeile bestätigt. PC- und Handygröße.
- Die Liste rechnet mit der live-Fassung, das Umschalten mit `prog\ks`: das Umschalten geht also schon vor dem EXE-Tausch.

## 3. Ordi
- Fenster Mo–Do 20:15–06:20, Fr ab 13:30, Wochenende/Feiertag. EXE-Release bauen lassen, Windows-UI-Test grün, SHA notieren,
  `tools/buero/vm_tausch.py lage` → `exe <version> <sha256> <datei>`; Rückweg notieren.
- Abnahme am Testpatienten 451898, rg, Nur Befund: „Mäßiggradige Coxarthrose rechts. Streiche den CCD-Winkel.“ → kein „Ist im Normbereich.“;
  „Flachbogig rechtskonvexe Skoliose. Harmonische Kyphose der Brustwirbelsäule.“ → Ergebnis nur Skoliose. kp: gleicher Text wie vorher. Nie vidieren.

## 4. Georgs Bestätigungen
- Der Nachtlauf 21:30 legt bei neuen Bestätigungen `kaiscribe-wortlaut-training-einspielen-<tag>` an (`training.py regeln`). Liegt einer vor, die Regeln
  gleich mitnehmen (dann Version, Gates und Tausch nur einmal) und jenen Auftrag als erledigt vermerken. Steht eine Zeile „ohne Soll-Fall“: Grund im Bericht.

## Bericht
`BERICHT-KAISCRIBE-WORTLAUT-ANTIPPEN-N1-EINSPIELEN.md`, `## Abschluss` an Georg, höchstens 6 Zeilen: was er jetzt antippt und sagt, ab wann es in
der Übung und in der Ordi gilt, was nicht geht. Keine Ursachen, keine Dateinamen. Erst schreiben, wenn es belegt live ist.
