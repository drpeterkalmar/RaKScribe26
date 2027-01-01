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

## Abschluss
Vor dem ersten Fall siehst du künftig gleich deine gewohnte Ansicht: links die Fallliste, rechts ein leeres Befundfeld mit „Bitte Fall wählen“. Beim Anmelden öffnet sich der letzte Tag mit deinen Fällen.
In der Übung ist es noch nicht: Gebaut und getestet ist es, die große Schlussprüfung fehlt noch. Danach kommt es von selbst hinein, erst wenn du 15 Minuten nichts eingibst.
In der Ordi war es am Anfang genauso alt. Dort gilt es auf PCs, an denen zuletzt du diktiert hast; Diktieren ohne Patient geht über das Menü ⋯.
In die Ordi kommt es am 04.01. abends, wenn bis dahin alles grün ist, sonst am 05. oder 06.01.
