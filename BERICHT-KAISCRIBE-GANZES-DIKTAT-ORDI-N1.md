# Ganzes Diktat in der Ordi für rg (v3.35.125, kaiscribe-ganzes-diktat-ordi-n1, 30.12.2026)

Teil 1: Programm und Prüfung. **Noch nicht live.** Übung, Tausch und Abnahme: `FOLGEJOB-KAISCRIBE-GANZES-DIKTAT-ORDI-N1.md`.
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

## Abschluss
Ordi: noch nicht live. Das ganze Diktat ist fertig gebaut und am Rechner geprüft, aber noch nicht an einem echten Befundplatz. Einspielen ist für Mo, 4.1., ab 17:35 geplant, Reserve ist Di, 5.1.
Neu für dich: KaiScribe liest auch in der Ordi dein ganzes Diktat, mit deiner Wortlautliste und den gelernten Hörfehlern. Was du von Hand änderst, bleibt.
Wartezeit: Nach jeder Pause steht sofort ein Befund da, die geordnete Fassung kam im Test meist nach 3 bis 7 Sekunden. Nach 20 Sekunden ohne Antwort bleibt der erste Befund mit einem Hinweis stehen.
Noch unsicher: In etwa 1 von 20 Testfällen kam „Befund nicht sicher geordnet – bitte prüfen“. Diese Befunde bitte genau lesen.
Vorerst nur in der Übung: Grade aus Maßen (z. B. Weber, Meyerding), BI-RADS-Auswahl, Befundkonstanz bei der Mammographie, Befund aus der Vidierliste ändern.
Abschalten geht ohne neue Version: Schreib Hermes „ganzes Diktat Ordi aus“.
