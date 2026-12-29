# Bericht kaiscribe-nachdiktat-vidierliste-n1 (29.12.2026)

Georg (rg) öffnet einen geschriebenen, nicht vidierten Befund aus der Vidierliste und diktiert nur die Änderung. **Gebaut und auf main, noch nicht in der Übung und nicht in der Ordi.** Das Einspielen in die Übung ist gebündelt mit `kaiscribe-senf-ansage-prueffaelle-n1-einspielen`.

## Was gebaut ist
- **KaiScribe** (`source_code/nachdiktat.py`): Der vorhandene Text steht beim Öffnen da. Über ihn läuft keine KI, kein Normalsatz, kein Titel und keine Nummerierung. Geändert wird nur die angesprochene Stelle: „Ersetze … durch …“, „Statt … …“, „Streiche …“, „Korrigiere/Streiche Punkt n“, neuer Satz.
- Nicht eindeutig, nicht gefunden oder Untersuchung unklar: nichts geändert, rote Prüfzeile.
- „Befund neu“ (Sprache und Knopf): Gerüst aus allen Leistungen, gleich wie beim Erstdiktat. „Rückgängig“ holt den alten Text zurück.
- EOL: keine Änderung = nichts geschrieben; vidiert = gesperrt; nur die vergessene Untersuchung = Nachbefund wie bisher; sonst Korrektur mit der Prüfsumme der gelesenen Fassung.
- **Brücke** (ris-mods, `bruecke/bestand.py`, main 96d8e885): gibt den Befundteil des Briefs mit Prüfsumme und Stand mit (nur lesend, nur dieser Eintrag, ohne Gruß und Unterschrift). Vor dem Ablegen fragt sie CAS neu. Vidiert, gedruckt, gesperrt, nicht lesbar oder inzwischen geändert: nichts abgelegt, Diktat gesichert. Die alte Fassung wird immer gesichert.
- **Formatierer**: vorhandener Weg „zurückgestellt“. Er ersetzt den Befundteil nur, wenn der Brief beim Öffnen noch die gelesene Fassung ist. Sonst bleibt der Brief, und die Schreibkraft sieht einen Hinweis in der Statuszeile.
- **Übung**: Ein abgegebener Fall lässt sich über „Aus Vidierliste öffnen“ wieder öffnen. `tools/uebung/nachdiktat_beispiele.py` legt einen eigenen Tag mit fünf erfundenen Fällen an und fasst vorhandene Tage nie an.

## Beim Prüfen gefunden und behoben
- Eine neu diktierte Diagnose konnte verschwinden, wenn es zur Leistung kein Gerüst gibt.
- Grad im Ergebnis geändert, Beschreibung im Befund nicht: jetzt rote Prüfzeile.
- Bei gesperrtem Befund zeigte die Übung nur „Fehler 409“, jetzt den Grund.

## Geprüft
- 26 neue Soll-Fälle (`ND-…`, Regel `nachdiktat-vidierliste`) sperren jede Version, wenn sie rot sind; 25 davon auch im Browser grün. In dieser Browser-Probe läuft auch EOL mit (alle Fälle außer kp und Mamma-Sono).
- Wortgleichheit an 60 Textformen, auch mit Eigenheiten der Schreibkraft: nur die Änderung, sonst Zeichen für Zeichen gleich.
- kp und Ordi ohne Schalter: Ergebnis bit-gleich wie ohne das neue Feld. EXE-Sitzung = Übung.
- Alle Soll-Fälle grün, mit Georgs bestätigten Texten 946 von 946. Paritäts-Gate, `tsc` und `eslint` sauber.
- Brücke 1643 Tests grün. Formatierer an der Word-Nachbildung: 3 Briefformen, je geändert, nicht lesbar, ersetzt, zweites Öffnen.
- Auf dem Mac weiter rot, auf main vor dieser Änderung genauso: `test_live_anzeige_aus`, `test_maske_ablauf`, `test_sm_waechter_absturz`. `test_deploy_guard` lief hier nicht (Paket `yaml` fehlt).

## Nicht geprüft
- Echter CAS-Brief und echtes Word: die Brücke und der Formatierer liefen nur an Nachbildungen. Folgeauftrag `kaiscribe-nachdiktat-vidierliste-n1-abnahme` (Testpatient, ab 02.01.2027).
- Volle Freigabe mit allen Browser-Fällen und Gerüst auf der VM: im Einspiel-Auftrag.

## Für den 04.01.2027
- Nötig: KaiScribe ab der Version dieses Berichts, dazu Brücke, Lese-Dienst und Formatierer ab der nächsten Nummer nach 2.5.57 (Stand main 96d8e885).
- Schalter: `bruecke.ini` `nachdiktat = rg` und `config.ini` `NACHDIKTAT = rg`. Beide stehen auf aus; ohne sie ist alles wirkungslos. Fehlt einer der Teile, bleibt es beim bisherigen Verhalten.
- Nur mitnehmen, wenn die Übung bis 03.01. abends fehlerfrei ist und die Abnahme am Testpatienten grün war.

## Ausgenommen
Mammographie, Mamma-Sonographie und Knochendichte: Verhalten wie bisher. Ebenso die klassische Ansicht und kp.

## Beleg in der Übung (30.12.2026, 3.35.124)
- Als rg an den Beispielfällen (Testeinträge): Text steht da, ersetzen, Satz dazu, streichen, „Befund neu“ + Rückgängig, vergessene Untersuchung, EOL; EOL ohne Änderung schreibt nichts. Ein abgegebener Testeintrag lässt sich wieder öffnen. kp hat die Funktion nicht.
- Zwei Beispieltage: 27.12. (für die Abnahme benutzt) und 26.12. (unberührt, für Georg). Gerüste gerechnet. Ordi, Brücke, Formatierer unverändert.
- Lehrbuch auf aktiv (nur Übung).

## Abschluss
Nachdiktieren aus der Vidierliste ist jetzt in der Übung. Nimm die fünf Beispielfälle am 26.12.
Öffnen, nur die Änderung diktieren, EOL. Beispiel: „Ersetze Quadrizepssehne durch Patellarsehne.“
Noch nicht dabei: Mammographie, Brust-Ultraschall und Knochendichte.
