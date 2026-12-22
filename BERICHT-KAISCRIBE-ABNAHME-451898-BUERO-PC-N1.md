# Bericht kaiscribe-abnahme-451898-buero-pc-n1 – offene Abnahmen am Testpatienten (Büro-PC CASWS14, Di 22.12.2026)

## Ergebnis je Aufgabe
| Nr | Aufgabe | Ergebnis |
|---|---|---|
| 1 | Vorprüfung | 17:53 erreichbar, letzte Eingabe um 12:17, keine fremde Verbindung – niemand arbeitet dort |
| 2 | #825 Kompakt, Senf-Vorschlag | grün mit 3.35.76 (= Stand auf X:), storniert, Karte zu |
| 3 | Rest N5 / RuntimeError | durch echte Fälle belegt, kein Nachholen nötig |
| 4 | Fenster 12:11 → 12:19 weg | Start = normaler Autostart; Ende ungeklärt, kein Hinweis auf einen Absturz |
| 5 | #716 Testeinträge 05.12. | alle storniert, Karte zu |

## Aufgabe 2 – Senf-Vorschlag an 451898
- Lauf 18:07:39–18:08:06, Nr 20261222127, Leistung clavl, Kürzel kp. EXE war eine Kopie von X: (SHA gleich).
- Vorschlag = Senf: Titel, Befund und Ergebnis gleich Soll, 2 auffällige Zeilen gelb, Lämpchen grün, Hinweis „⚠ Vorschlag
  übernommen – bitte prüfen“.
- Übernommen ohne Diktat, dann EOL („ohne Aufnahme“, 269 Zeichen). Der Brieftext ist gleich.
- Storno 18:08:27 per Abfrage bestätigt: Status „!“, nicht vidiert, OPENLETTERS 0.
- **Grenze:** Die Senf-Ablage war künstlich und lag in einem eigenen Ordner, nicht auf X:. Für Testeinträge kommt kein echter Senf.
- **Der allgemeine Prüfrahmen endete mit `E2E_EXIT=1`.** Zwei seiner Prüfungen stehen auf NEIN: „Befund rechts nach INS“ und
  „Ablage … Text gleich“. Die erste setzt ein Diktat voraus, das es hier absichtlich nicht gab. Die zweite führt der Ordi auf
  den fehlenden INS-Vergleich zurück. Der Vergleich dieses Falls (`KPSENF=ok … TEXT=gleich`) ist grün.
- Skript: `tools/buero/kp_senf_abnahme.py` (Hülle um ris-mods `e2e/diktat_e2e.py`, schreibt nie nach X:).
- **Beobachtung:** Die Brücke startete um 18:07:48 eine zweite KaiScribe-Kopie („[rakscribe] gestartet“), obwohl die Testinstanz den
  Auftrag nach 0,5 s annahm. Sie wurde um 18:10 geschlossen. Vermutlich nur im Test möglich, weil die Testinstanz an der
  Einzelinstanz-Sperre vorbei läuft (nicht nachgeprüft).
  Sie änderte `%APPDATA%\KaiScribe\einstellungen.json` (18:07:48); was genau, ist nicht verglichen. Kein Pfad zeigt auf die Kopie.

## Aufgabe 3 – Rest aus den Altberichten
- `M:\Diktate lesbar`: CASWS08, CASWS10, RAKCLIENT04 mit 3.35.73 (Nachtrag 21.12. im N5-Bericht), CASWS14 heute 12:11:14 mit 3.35.76.
- Echte Fälle: rg 18.12. (92 Diktate) und kp 21.12. (47): 0× „unklar“, 107 Einfügungen, keine falsche.
- RuntimeError: Der Melder liest den Ordner alle 20 Minuten. Heute bis 18:00 hat kein PC eine Fehler-Datei angelegt.
  Die Ursache des Fehlers vom 17.12. bleibt unbewiesen.

## Aufgabe 4 – KaiScribe-Fenster am Mittag
- 12:08 PC an, 12:10 Anmeldung, 12:11:13 Start durch den Autostart (`--minimiert`, „wartet als Symbol in der Taskleiste“).
- 12:12:44 lief es noch. Danach keine Zeile mehr; um 12:19 war es weg.
- Kein Absturz-Ereignis in Windows, keine Absturz- oder Fehler-Datei, kein Speichermangel, kein Selbst-Update.
- **Ungeklärt.** Am ehesten von Hand geschlossen, denn bis 12:17 gab es Eingaben am PC. Das normale Schließen schreibt keine Logzeile,
  deshalb lässt es sich nicht belegen. Am Code wurde nichts geändert.

## Aufgabe 5 – Karte #716
- 20261205015–019 (mams, 20:41–21:05) sind alle storniert.
- Nicht Teil davon: 20261205014 (bü, Probestunde, #321, bewusst nicht storniert).
- Fremd und noch offen: 20261221157 (lws, 21.12., aus dexa-rot-infobox-n1). Nicht angefasst, eigene Karte angelegt.

## Zustand des PCs danach
- Läuft weiter, unsere Fernverbindung ist getrennt (18:14), CasMed blieb offen. Wächter laufen mit denselben Prozessen.
- X: unverändert, Schlüsselkopie gelöscht. Liegen bleibt nur der Testordner `%LOCALAPPDATA%\hermes\work\kps_abnahme`.
- Keine Updates, kein ESET-Eingriff, keine Aufgaben aktiviert, `buero_ersatz_aus.txt` nicht angefasst.

## Abschluss
Geprüft am Testpatienten: Der Senf-Vorschlag kommt in der Kompakt-Ansicht richtig an und steht nach der Freigabe genauso im Brief. Der Eintrag ist storniert.
Einen Fehler in KaiScribe habe ich nicht gefunden. Die Testeinträge vom 5.12. sind alle storniert.
Offen: Warum das KaiScribe-Fenster mittags zuging, ist nicht belegt (kein Hinweis auf Absturz). Ein Testeintrag vom 21.12. aus einer anderen Probe ist noch zu stornieren.
