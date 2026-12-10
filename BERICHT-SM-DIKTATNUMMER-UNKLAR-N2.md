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

## Abschluss
Die SpeechMagic-Fenster „ohne Diktatnummer“ sind kein neues Diktat. SpeechMagic zeigt dasselbe Diktat nur in einem neuen Fenster weiter.
Belegt ist das an 13 Fällen von gestern und heute: Die Diktat-Datei entsteht erst, wenn das letzte dieser Fenster zugeht.
Heute bis Mittag kam die Meldung 17 Mal, gestern 16 Mal, immer bei kp.
Neu in KaiScribe 3.35.6: Steht im neuen Fenster derselbe Text, bedient KaiScribe dasselbe Diktat weiter. Sonst fügt es wie bisher nichts ein.
Die rote Warnung „Senf-Rahmen steht noch drin“ kommt nur noch beim echten Schließen, nicht mehr bei jedem Fensterwechsel.
Alle Tests sind grün, auch der Windows-Test der neuen Version.
Eingespielt wird heute ab 17:30, danach folgt die Abnahme am Testpatienten. Morgen ab 11:30 wird im echten Betrieb gezählt.
Dein Handgriff: keiner.
