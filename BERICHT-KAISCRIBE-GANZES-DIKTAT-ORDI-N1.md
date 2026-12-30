# Ganzes Diktat in der Ordi für rg (v3.35.126, kaiscribe-ganzes-diktat-ordi-n1 und -uebung, 30.12.2026)

Programm, Prüfung und Übung (Teil A). **In der Ordi noch nicht live.** Tausch und Abnahme (Teil B, C): `FOLGEJOB-KAISCRIBE-GANZES-DIKTAT-ORDI-N1.md`.
Auftrag: Georg Riegler, 26.12.2026 09:15 „Bezüglich Ordi ja“; Termin 07.01.2027.

## Was gilt
- Schalter `nur_befund_regeln.json → ganzes_diktat.ordi: ["rg"]`. kp bleibt aus, Mammographie und DEXA laufen wie bisher.
- Die EXE rechnet mit derselben Kette wie die Übung (`nb_sitzung.py`): nach jeder Pause sofort der Befund nach Regeln, das Ergebnis der KI kommt nach.
- Frist `ordi_frist_s` = 20 s (Karte #949): Danach gilt der Befund nach Regeln mit Prüfzeile. Das späte Ergebnis kommt nur, wenn seither nichts diktiert, nichts von Hand geändert und nichts gesendet wurde.
- Handsatz bleibt (`handsatz_bleibt.ordi: ["rg"]`), wie in der Übung.
- Georgs bestätigte Wortlaute und gelernte Hörfehler kommen aus `X:\KaiScribe\Daten\befund_texte_rg.json`. Geschrieben von `tools/uebung/befund_texte_export.py` aus dem Übungsstand; eine leere oder stark geschrumpfte Liste ersetzt die gute nie.
- **Rückweg ohne neue EXE:** Datei `X:\KaiScribe\Daten\ganzes_diktat.json` mit `{"rg":"aus"}`. Offline geprüft (Test R).
- Nicht in der Ordi, bis Georg es freigibt: Klassifikation aus Maßen erkennen (Weber, Meyerding …), BI-RADS-Auswahl, Befundkonstanz bei Mammographie, Nachdiktat aus der Vidierliste.

## Geprüft (nur erfundene Diktate)
- 1584 Soll-Fälle grün. Alle rg-Fälle laufen Ereignis für Ereignis durch die EXE-Sitzung und ergeben den Text der Übung; auch mit KI-Antwort nach jeder Pause (Fertig und weiter, Streiche, Neu ordnen, Vorschlag, Rückgängig, Handkorrektur). KI-Ausfall und Fristablauf ebenso.
- Georgs echte Wortlautliste (672 Zeilen): 295 Fälle, Ordi = Übung.
- Oberfläche der EXE: `test_nur_befund_exe.py`, `test_nur_befund_exe_ui.py` grün.
- **Echte KI**, 4,73 $ von 5 $: 215 Fälle, 194 Antworten. 144 sofort gut, 22 nach einer Korrekturrunde, 38 ohne KI-Aufruf, 11 fielen auf den Befund nach Regeln zurück. Antwortzeit: Mitte 3,3 s, 9 von 10 unter 7,2 s, längste 9,8 s.
- Dabei gefunden und behoben: „Muskelfaserriss …“ war diktiert, im Ergebnis stand „Regelrechte Darstellung“. Die Prüfung kannte „Riss“ nicht als Diagnose. Jetzt gewinnt die richtige Antwort (Test M). Mit denselben gespeicherten Antworten neu gerechnet: 10 Rückfälle statt 11, sonst kein Text verändert.
- Erfundene oder verlorene Diagnosen danach: keine gefunden.

## Nicht geprüft / bekannt
- Nichts am echten Büro-PC, keine Übergabe an CAS, keine echte Sprache.
- 12 weitere Fälle hatten keine gespeicherte KI-Antwort und liefen nur nach Regeln (Kostengrenze).
- In etwa 1 von 20 Fällen lehnt die Prüfung eine brauchbare KI-Antwort ab. Dann steht der Befund nach Regeln da, unten „⚠ Befund nicht sicher geordnet – bitte prüfen“.
- Schon vorher rot auf main: `test_ibl_altfall`, `test_untersuchungen_ruecklauf`.

## Teil A: Übung und Freigabe (30.12.2026)
**Version für den Tausch: 3.35.126.** Freigegeben: ja. Übungsfälle fehlerfrei: ja. Liste auf X: ja.

- **Neu in 3.35.126** (Commit 1aab2b5): Ein Normalsatz steht im selben Abschnitt nicht mehr doppelt. Neben „Befundkonstanz“ steht kein „Regelrechte Darstellung“ mehr. Vergleich über 233 Fälle mit gespeicherten Antworten: 14 Texte anders, alle gewollt.
- **Freigabe** 30.12. 11:10, ungekürzt: 1584/1584 Soll-Fälle, Browser 1092/1092, VM 935/935 und 1894/1894 beim Öffnen. Beleg: Zweig `freigabe-3.35.126`, `docs/freigabe/3.35.126.md`. Release 3.35.126 ist „Latest“.
- **Windows-UI-Test der EXE** grün im zweiten Lauf. Der erste Lauf hatte zwei Abweichungen, beide nur veraltete Erwartungen im Test: der Knopf „Neu ordnen“ ist neu, und ohne Schlüssel meldet die EXE jetzt „KI nicht erreichbar“ und rechnet nach Regeln weiter. Test nachgezogen (510e3f7), EXE unverändert.
- **In der Übung live** seit 30.12. 11:22, Rückweg 3.35.124. Georgs Wortlautliste vorher und nachher gleich (Prüfsumme), keine Eingabe überschrieben.
- **Wortlautliste** `X:\KaiScribe\Daten\befund_texte_rg.json` geschrieben 30.12. 11:47, Gegenlesen Exit 0: 672 Zeilen, 356 bestätigt, 45 Regeln, 0 Hörfehler. Gelernte Hörfehler aus dem Nachtlauf stehen nicht hier, sondern in der Fehlhör-Liste.
- **Tägliche Auffrischung:** VM-Aufgabe `\RaK\RaK KaiScribe Wortlautliste`, 06:40 (Nachtlernen ist 04:00), einmal von Hand gestartet: Ergebnis 0. Der erste Lauf von selbst ist am 31.12. um 06:40. Protokoll `C:\RaK\kaiscribe_wortliste\lauf.log`, Quelle `tools/uebung/wortliste_auffrischen.py`. Ändert sich `befund_texte_export.py`, muss die Kopie dort neu eingespielt werden.

### Georgs Übungsfälle seit 26.12.
- 5 Korrekturen, alle nur markiert ohne Textänderung. 19 Kommentare zur Wortlautliste vom 28.12., alle beantwortet, seither keine neuen.
- 14 Fassungen mit Diktat, alle ursprünglich mit älteren Versionen gerechnet:
  - 8 neu gerechnet mit echter KI oder Satzbibliothek (3.35.125): nichts Diktiertes verloren, keine falsche Beschreibung.
  - Die übrigen nur nach Regeln neu gerechnet (3.35.126, Kostengrenze erreicht): keine Diagnose fehlt im Text. Einmal steht die Kardiomegalie beim knöchernen Hemithorax statt beim Thorax, mit Prüfzeile. Das betrifft nur den Weg ohne KI.
- 12 Soll-Fälle mit echter KI (0,49 $): keine Diagnose verloren oder erfunden. Kosten des Auftrags gesamt 1,01 $, also 1 Cent über der Grenze von 1 $.
- Offen, Karte #985: Bei Funktionsaufnahmen der LWS (Osteochondrose, Listhese) und beim Thorax fällt manchmal ein Normalsatz weg. Das war schon in älteren Versionen so, nichts Falsches steht da.

## Abschluss
Die neue Version (3.35.126) ist geprüft und läuft seit heute in der Übung. In der Ordi ist sie noch nicht, der Tausch ist für Mo, 4.1., ab 17:35 geplant.
In deinen Übungsfällen seit 26.12. ging mit der neuen Version nichts Diktiertes verloren. Einen Teil davon haben wir ohne KI nachgerechnet.
Neu: Derselbe Normalsatz steht nicht mehr doppelt, und neben „Befundkonstanz“ steht kein „Regelrechte Darstellung“ mehr. Noch offen: Bei LWS mit Funktionsaufnahmen und beim Thorax fehlt manchmal ein Normalsatz.
Deine Wortlautliste liegt für die Ordi bereit und wird jeden Morgen um 06:40 aufgefrischt.
