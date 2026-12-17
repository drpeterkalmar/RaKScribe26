# Bericht sm-diktatnummer-unklar-n5 – letztes Fenster eines Diktats erkennen (Kanban #699)

Teil 1 (Bau, Do 17.12.2026 16:45–17:15, Hetzner, ohne Büro-PC). Ausgangslage aus der Live-Kontrolle 17.12. (3.35.34):
kp 8× „Diktatnummer unklar“, rg 0×, 0 Fehl-Einfügungen. Alle 8 waren das letzte Fenster desselben Diktats.

## Ursache je Typ (im Code bestätigt, `_folge_beleg` 3.35.25 ff.)
- **A (RH048, RH069):** Der eigene-Zeilen-Weg aus n4 galt nur, wenn der Text ohne KaiScribe-Zeilen < 40 Zeichen hat. Hier hat
  der Arzt dazu diktiert (168/252 Zeichen), und dieser diktierte Teil lag nach dem Umschreiben der Erkennung bei 86 % < 90 %.
- **B (RH039):** Der alte Text bestand nur aus dem Senf-Rahmen; der Arzt hatte den Inhalt bearbeitet (keine eigene Zeile mehr
  wörtlich) und dann übernommen (Rahmen weg). Kein Weg passte, obwohl 99 % des Textes in Reihenfolge wieder da waren.
- **C (RH044, RH047, RH058, RH084 ×2):** Reines Diktat, die Erkennung schreibt beim Abschluss um (70–84 %). Per Text nicht sicher
  zu belegen – aber die .srd der Vorgänger-Nummer entsteht genau beim Schließen dieses Fensters.

## Änderung (`source_code/sm_einfuegen.py`, `source_code/RaKScribe.py`)
- **A:** Die n4-Wege gelten jetzt unabhängig von der Länge des diktierten Teils (nach den Wegen „ohne KaiScribe-Zeilen wörtlich /
  ≥ 90 %“): a) eigene Senf-Zeilen zu ≥ 50 % wörtlich und zusammen ≥ 40 Zeichen, oder b) ≥ 1 eigene Zeile wörtlich + ganzer Text
  ≥ 85 % in Reihenfolge. Floskeln/Titel/IB-Lab-Bausteine zählen weiter nie. RH048 (4/4) und RH069 (1 von 2 + 92 %) greifen damit.
- **B:** neuer Weg `Rahmen weg, Text sonst gleich (NN % in Reihenfolge)` (`folge_rahmen_weg`): alt mit Rahmen, neu ohne;
  der Text von alt **ohne die zwei Rahmenzeilen** hat ≥ 200 Zeichen und steht zu ≥ 95 % in Reihenfolge im neuen Fenster, **und**
  der Rahmen-Inhalt von alt (ohne Floskeln, ≥ 40 Zeichen) steht ebenfalls zu ≥ 95 % darin.
  *Begründung der Schwelle:* Der Rahmen-Inhalt ist der Senf **dieses** Patienten (aus seinen Bildern erzeugt). Ein fremder
  Patient mit gleicher Vorlage hat anderen Senf → der Rahmen-Inhalt fehlt (Test: 8–9 %), auch wenn die Vorlage 80 % des Textes
  ausmacht. Nur Floskel-Senf („Knie re: unauffällig“) zählt nicht (< 40 Zeichen). 95 % lässt Platz für ein paar ergänzte/
  geänderte Wörter; 200 Zeichen schließen kurze Allerwelts-Texte aus. Ohne die Rahmenzeilen gerechnet, weil die bei „Rahmen weg“
  per Definition fehlen. Die eigentlichen Sicherungen bleiben: gleicher Prozess, gleiches Kürzel, kein Startprozess, ≤ 2 s,
  zwei Lesungen.
- **C – .srd beim Schließen:** Ein „unklar“-Fenster mit Kandidat (Vorgänger-Sitzung, gleicher Prozess, kein Startprozess) liest
  bei jedem Takt die Kennung (Größe, Änderungszeit) von `M:\Diktate\<Kandidat>.srd`. Seine „unklar“-Zeile kommt erst beim
  Schließen (Entscheidung im Bau: nicht nachträglich ergänzen, damit die Zählung einfach bleibt). Entsteht bzw. ändert sich die
  .srd binnen 2 s nach dem Schließen (Vergleich mit der Lesung bei offenem Fenster – unabhängig von der Uhr des Servers):
  `[SM] <Nr>: Fenster ohne Nummer (kp) war das letzte Fenster von <Nr> (.srd beim Schließen, …) – nichts eingefügt`.
  Ist der Senf dabei noch nicht eingefügt (RH044), bleibt der Merker unverändert und die Zeile sagt
  `Senf noch nicht eingefügt – kommt beim nächsten Öffnen`. Mehrere Fenster einer Kette (RH084): das frühere wartet, bis die Kette
  endet → `… war ein früheres Fenster von <Nr> (.srd beim Schließen des letzten)`. Ohne .srd → wie bisher „unklar“.
  **Nie einfügen auf Grund der .srd.** Lesen über `SrdLeser`: eigener Thread, Frist 0,5 s je Lesung, hängt das Laufwerk → kein
  Nachweis (wie bisher). Beim Wächter-Start (3.35.47) einmal `[SM] M:\Diktate lesbar – .srd-Nachweis fürs letzte Fenster an`
  bzw. `nicht lesbar – … aus`.
- Diagnose bei „Text anders“ zusätzlich `Rahmen-Inhalt N Zeichen zu P % in neu` (nur Zahlen).

## Wirkung auf den 17.12. (nachgerechnet)
Mit A+B: kp 5 statt 8 (RH048, RH069, RH039 als Fortsetzung). Mit C zusätzlich, falls M:\Diktate in der Wächter-Sitzung lesbar ist:
kp 0 (RH044 mit „Senf kommt beim nächsten Öffnen“).

## Nicht belegt (Teil 1 ohne Büro-PC)
- Ob `M:\Diktate` aus der Wächter-Sitzung an CASWS08/CASWS10 lesbar ist, war ohne Büro-PC nicht prüfbar. Der Code verträgt
  beides; ab 3.35.47 steht es beim Start im Log → Beleg im Einspielen (Teil 2).
- Wird der Wächter zwischen Fenster-Öffnen und -Schließen neu gestartet, fehlt die aufgeschobene „unklar“-Zeile dieses Fensters
  (selten; nur Zählung betroffen, nie Einfügen).

## Tests
- Neu: `tests/offline/test_sm_fortsetzung_n5.py`, 37 Prüfungen, grün, in `.github/workflows/test.yml`. Abgedeckt: Nachbau RH048
  (eigene 3/3, ohne KS ≥ 40, < 90 %), RH069 (2/1, 85-%-Weg), RH039 (Rahmen weg, Inhalt bearbeitet, ohne KS 0), Typ C (.srd neu,
  .srd neu geschrieben, .srd nach 1,5 s), RH084 (zwei Fenster), RH044 (Senf offen → beim nächsten Öffnen genau einmal).
  Nie raten: fremder Text mit gleicher IB-Lab-Zeile, fremder Patient mit langer Vorlage + anderem Senf, Floskel-Senf, < 200 Zeichen,
  .srd einer ANDEREN Nummer, .srd erst nach 5 s, .srd schon da und unverändert, Laufwerk nicht lesbar, anderer Prozess,
  Startprozess dazwischen, Nachweis aus; kein Befundwort im Log. SrdLeser: Frist, fehlende Datei, Ordner nicht lesbar, Zugriff verweigert.
- Alle 125 CI-Skripte aus `test.yml` am Hetzner grün (3 Portionen), dazu `test_import`; SM-Gates (13 Dateien) auch nach dem Rebase
  beim Zusammenführen grün.

## Release
- **3.35.46** (main 045f9d8, Code 718cabe) und **3.35.47** (main e611e91, Code 5e43fea: Start-Zeile M:\Diktate). Enthalten 3.35.45.
- EXE/Release/Freigabe-Beleg baut das Einspielen (wie bei den anderen heutigen Aufträgen; am Hetzner keine EXE).

## Einspielen / Kontrolle
- **Gebündelt** per Nachtrag in `sm-runtimeerror-rg-n1-einspielen` (queued, Tausch ab 17:30, nimmt die aktuelle main-Version →
  ein Tausch). Brief `FOLGEJOB-SM-DIKTATNUMMER-UNKLAR-N5-EINSPIELEN.md`.
- Eingereiht: `sm-diktatnummer-unklar-n5-kontrolle` (nur lesen über die VM, `--ressource automaten-vm`, nach dem Einspielen,
  not-before Mo 21.12. 11:30), Brief `FOLGEJOB-SM-DIKTATNUMMER-UNKLAR-N5-KONTROLLE.md`.
- Kanban #699: Notiz gesetzt, bleibt offen bis zur Kontrolle.

Arbeitsdateien: `~/cj/work/sm-diktatnummer-unklar-n5/` (sm_tests.sh, gates.sh, version.sh),
`~/cj/work/sm-diktatnummer-unklar-n5-kontrolle/` (k6.ps1 mit neuen Zeilen/Abschnitt 8, k7.ps1, lauf_*.cmd).

## Abschluss
KaiScribe 3.35.47 ist fertig und auf dem Hauptstand, alle Tests sind grün.
Heute kam bei kp 8-mal „Diktatnummer unklar“. Alle 8 waren das letzte Fenster eines Diktats, nichts wurde falsch eingefügt.
Neu erkennt KaiScribe 3 dieser Fälle sicher am Text: an den eigenen Senf-Zeilen oder wenn nur der Rahmen weg ist.
Die übrigen 5 ordnet es über die Diktat-Datei ein, die SpeechMagic beim Schließen schreibt. Eingefügt wird dabei nie etwas.
Wäre das heute schon gelaufen, hätte es 0-mal „unklar“ gegeben statt 8-mal.
Heute ab 17:30 wird zusammen mit dem anderen KaiScribe-Update eingespielt.
Erst dann sieht man, ob der Wächter den Diktat-Ordner lesen kann.
Die Kontrolle läuft am Montag ab 11:30.

## Nachtrag Einspielen (Do 17.12.2026, 23:05, gebündelt in `sm-runtimeerror-rg-n1-einspielen`) – NICHT getauscht
Auf X: liegt weiter 3.35.34; es gibt kein Release ≥ 3.35.40 und keinen Freigabe-Beleg für main (nur 3.35.50 mit anderem Code-Stand).
Details und nächster Handgriff: `BERICHT-SM-RUNTIMEERROR-RG-N1.md`, Nachtrag Einspielen. `M:\Diktate lesbar`-Beleg und Abnahme 451898 daher offen.
Kontrolle `sm-diktatnummer-unklar-n5-kontrolle` (Mo 21.12.) erst sinnvoll, wenn getauscht ist.
