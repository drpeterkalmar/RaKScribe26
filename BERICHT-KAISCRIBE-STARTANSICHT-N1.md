# Startansicht ohne offenen Fall = Nur-Befund-Ansicht (v3.35.143, kaiscribe-startansicht-n1)

Ziel: Georg (rg) sieht schon vor dem ersten Fall seine gewohnte Ansicht statt der alten mit Diktatfenster (Foto 01.01.2027 18:26, „ja so bauen“ 18:29).

## Stand
Gebaut, auf main, im Browser und mit dem fertigen Windows-Programm geprüft. **Noch nicht in der Übung, noch nicht in der Ordi.** Volle Freigabe und
Einspielen in die Übung: Folgejob `kaiscribe-startansicht-n1-einspielen`. Beim Abschluss lief noch die Freigabe von 3.35.142, nie zwei gleichzeitig.

## Übung (rg)
- Kein Fall offen: links Fallliste, rechts leeres Befundfeld „Bitte Fall wählen“, Diktatfenster aus. Beim Öffnen springt nichts (Lage gemessen).
- Ohne Fall sind Knopf, F10, SpeechMike, EOL/F12, Abgeben und die Leiste ohne Wirkung und zeigen „Bitte Fall wählen“. „Diktatfenster zeigen“ geht weiter.
- Tageswechsel: wieder leer, der alte Befund steht nicht mehr da. Läuft eine Aufnahme, wird noch eingearbeitet oder ist EOL vorgemerkt, wechselt der Tag nicht.
- Nach EOL bleibt der abgegebene Fall offen wie bisher (Korrigieren, Lösung).
- Fälle ohne Gerüst öffnen wie bisher.
- Anmelden öffnet den jüngsten Tag mit rg-Fällen; gibt es keinen, wie bisher den ersten. Ein von Hand gewählter Tag bleibt beim Versionswechsel.
  Gilt nur für rg, weil kp laut Auftrag unverändert bleibt.

## Ordi-EXE: was vorher war
- Vor dem ersten Fall ebenfalls die alte Ansicht, ebenso nach einem Fall ohne Gerüst. Nach einem normalen Fall blieb die Nur-Befund-Ansicht stehen, aber ohne
  Hinweis, und eine Aufnahme ohne Fall lief ins ausgeblendete Diktatfenster.
- Jetzt wie in der Übung: leeres Feld mit Schild „Bitte Fall wählen“. Das Schild ist kein Text im Feld, es kann nie mit EOL hinausgehen.
- Vor dem ersten Auftrag kennt die EXE den Arzt nicht. Sie nimmt das Kürzel, das an diesem PC zuletzt diktiert hat. War das nicht rg, kommt die
  neue Ansicht erst mit dem ersten rg-Fall.
- Diktieren ohne Patient war möglich und bleibt: ⋯ → „Diktieren ohne Patient“, gilt bis zum nächsten Fall. Steht noch Text im Feld, sendet EOL wie bisher.
- „Alte Ansicht“ ohne offenen Fall wird jetzt auch gemerkt (vorher nur mit Fall).
- Nebenbei behoben: Wechsel von rg zu kp (Kompakt) blendete das Diktatfenster in die Kompakt-Ansicht ein.

## Prüfungen
- Browser (GitHub, neuer Lauf „Browser-Test Übung“, 53178590284): grün, A1–A13 (Anmelden, F10/Knopf/SpeechMike/EOL/F12 ohne Fall, Öffnen, EOL, Tag ohne
  Fälle, Fall ohne Gerüst, Handy-Breite, kp) und der ganze Ablauf Öffnen → Aufnahme → Diktat → EOL. Läuft künftig in jeder Freigabe mit.
- Windows-UI-Test mit der gebauten EXE (53181269550): 180/180, samt neuem Fall O. Der erste Lauf war an zwei Punkten rot: Fehler im Test (das Programm
  minimiert sich nach EOL), nicht im Programm.
- CI „Tests“ zu 3.35.143: grün. EXE-Ablauf `test_nur_befund_exe_ui.py` mit neuem Teil 15: grün.
- Lokal am Mac rot: `test_maske_ablauf.py`, ohne die Änderung genauso (36 Punkte); in der CI grün.
- Offen: volle Freigabe (Soll-Fälle rg und kp, VM-Gate) und Beleg in der echten Übung, beides im Folgejob. Am Ordi-PC nicht geprüft.

## Freigabe und Übung (kaiscribe-startansicht-n1-einspielen, 02.01.2027)
- 3.35.143 (c6ca0f9) voll freigegeben 02.01. 00:27 (Browser 1.204 Prüfungen ohne Fehler, VM-Gate 930/930 gleich); Beleg im Zweig `freigabe-3.35.143`.
  `test_uebung_paritaet` wurde beim ersten Lauf von außen beendet (rc=143), vollständig wiederholt: grün.
- Release 3.35.143 = Latest, EXE sha256 08722880e36c705f79184248d70daca37602b420906628dc3463f52da81ce8cf. Windows-UI-Test dieser EXE grün
  (Lauf 53220989444). Der automatische Lauf danach (53218094812) war rot, prüfte aber eine fremde Vorabversion (er nimmt immer das neueste Release).
- Übung seit 02.01. 01:05 live, 145 Dateien vorher/nachher gleich. Rückweg: 3.35.142.
- Beleg an der echten Übung (&probe, speichernde Aufrufe gesperrt): rg Anmelden, Fall öffnen, Tageswechsel, Handy-Breite grün; kp alte Ansicht, erster Tag.
  Angemeldet öffnet rg den 27.12. (jüngster Tag mit rg-Fällen).
- Tauschauftrag 04.01. (`kaiscribe-ws-regionswort-ergebnis-n1-tausch`) per Nachtrag informiert.

## Abschluss
Seit Samstag, 02.01., 01:05 ist die neue Startansicht in der Übung: Fallliste links, rechts ein leeres Befundfeld mit „Bitte Fall wählen“.
Beim Anmelden öffnet sich der neueste Tag, an dem du Fälle hast.
In die Ordi kommt sie am Montag, 04.01., abends; klappt das nicht, am 05. oder 06.01.
