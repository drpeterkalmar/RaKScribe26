# Ordi = Übung für rg (v3.35.141, kaiscribe-ordi-gleichstand-n1)

Ziel: gleicher Fall, gleiches Diktat → in der Ordi-EXE derselbe Befund, dasselbe Ergebnis, dieselben Hinweise und Bedienelemente wie in der Übung. Nur rg; kp in der Ordi unverändert.

## Bestandsaufnahme: was in der Ordi fehlte
| Funktion | Ordi jetzt | Rückweg (`ordi_funktionen.json`) |
|---|---|---|
| Sätze einordnen, „Nicht im Befund“ / „doch übernehmen“, Befehle, Rückgängig, Tippzeile | ja | saetze_einordnen |
| Nachdiktat an der Cursorstelle | ja | cursor_nachsatz |
| Nervenblatt-Antworten und neue Normwerte | ja | nerven_antworten |
| Brust: Herd gegen Normalsätze, Hinweis BI-RADS | ja | mammo_herd |
| Befundkonstanz Mammographie | ja | mammo_befundkonstanz |
| BI-RADS-Merkmale antippen, Knopf aus/ein | ja, sobald die Merkmaldatei auf X: liegt | birads_auswahl |
| Grad aus der Beschreibung, Vorschlagszeile | ja | klassifikation_erkennen |
| Von Hand eingefügter Normalsatz bleibt | ja | handsatz_bleibt |
| Untersuchung ohne Vorlage und DEXA: leeres Feld statt alter Ansicht | ja | ohne_vorlage |
| Handbuch und Spickzettel | ja (in der EXE) | – |
| Nachdiktat aus der Vidierliste | wartet auf die Abnahme von kaiscribe-nachdiktat-vidierliste-n1 | config.ini NACHDIKTAT |

Alles zusammen aus: `ganzes_diktat.json` `{"rg":"aus"}`. Bleibt absichtlich verschieden: Georgs Kompakt-Ansicht und Live-Anzeige, reine Übungsfunktionen (Lösung zeigen, Übungstage, Lernen).

Nebenbei behoben, auch in der Übung: Ein von Hand gelöschter Rho-Abschnitt kam nach dem nächsten Diktat wieder.

## Dauerprüfung
`tools/uebung/gleichstand.py` vergleicht Schalter, Übungs-Abfragen, Textquelle und Bedienelemente; läuft in der Freigabe und in der CI. Neue Übungsfunktion ohne Ordi = rot, außer mit begründeter Ausnahme (derzeit eine: nachdiktat).

## Prüfungen
- Ordi gegen Übung, rg, auf dem Endstand, auf Ebene der Rechenkette (ohne echte EXE-Oberfläche): 398 Läufe mit allen 309 Übungs-Soll-Fällen: 0 Abweichungen. 1.494 Läufe mit den übrigen Soll-Fällen: 1 Abweichung, und zwar nur in der internen Cursorstelle (alles schon befundet, kein Diktat); der Text ist gleich.
- kp alt (main) gegen neu, auf dem Endstand: 1.710 Soll-Fälle samt Handänderung und Nachdiktat: 0 Unterschiede (70 davon ohne Vorlage, alt wie neu in der alten Ansicht).
- Rechenzeit je Fall 38 → 48 ms (Hetzner unter Last, kp-Vergleich). Wartezeit am Ordi-PC nicht gemessen.
- Offline-Tests: rot nur test_ibl_altfall und test_untersuchungen_ruecklauf, beide auch auf main rot. test_uebung_paritaet grün. Der volle Durchgang lief vor der letzten Änderung, danach 17 betroffene Tests grün.

## Nachprüfung und Übung (kaiscribe-ordi-gleichstand-n1-einspielen, Stand 01.01.2027 20:02)
- 3.35.141 voll freigegeben, seit 01.01. 16:43 in der Übung. Am Live-Stand, nur lesend: 58 gespeicherte Diktate und 316 Soll-Fälle Ordi gegen Übung (rg) 0 Abweichungen; 1.710 Soll-Fälle grün. Von Hand gelöschter Rho-Abschnitt bleibt nach dem nächsten Diktat weg (rg Übung und Ordi, kp Übung).
- Windows-Oberflächentest: erst Testfehler (ROOT nicht definiert, Folgezustand nach dem Nachdiktat), danach zwei echte Programmfehler: Abbrechen in der Pause ließ die Aufnahme offen; stand schon Text im Feld, ersetzte ihn ein leeres Blatt (erst seit 3.35.141). Behoben in 3.35.142 (kaiscribe-abbrechen-pause-n1). 3.35.141 geht deshalb nicht in die Ordi.
- 3.35.142 (150251e, EXE sha256 313eedad4820a064c76eb77cd696bab77186de34a8c879147be27449b7b544fa): Windows-Oberflächentest grün (Lauf 53176238368, mit BI-RADS und Abbrechen), volle Freigabe samt Browser grün 01.01. 19:39. Gegenüber 3.35.141 nur die Programmoberfläche geändert, nicht die Rechenkette.
- **Offen:** 3.35.142 ist noch nicht in der Übung. Das Einspielen läuft seit 20:00 (nach 15 Minuten ohne Eingabe, 144 Dateien vorher gesichert); es prüft noch am Übungsserver und vergleicht danach die Prüfsummen. Ergebnis und Beleg am Live-Stand: kaiscribe-abbrechen-pause-n1-einspielen, ab 01.01. 22:00.
- Tauschaufträge 04.01. und 05.01. haben Version, sha256 und Ergebnis.

## Ablauf
Freigabe und Übung bis So 03.01.2027 20:00 (Folgejob), Ordi-Tausch Mo 04.01. ab 17:35 im vorhandenen Tauschjob, Reserve 05. und 06.01. Schritte, Rückwege, Dateien: FOLGEJOB-KAISCRIBE-ORDI-GLEICHSTAND-N1.md.

## Abschluss
Seit Freitag, 01.01., 16:43 läuft in der Übung die Version, mit der die Ordi für dich gleich rechnet wie die Übung: Sätze einordnen, Befehle, Cursor, Nerven, Brust, BI-RADS-Merkmale, Klassifikation, Handbuch.
Verglichen an der laufenden Übung: 58 gespeicherte Diktate und 316 Prüffälle, keine Abweichung.
Beim Test des fertigen Programms fanden wir zwei Fehler: Nach „Abbrechen“ in der Pause blieb die Aufnahme offen, und vorhandener Text konnte verschwinden. Beide sind behoben, alle Prüfungen sind grün.
Diese verbesserte Version wird seit 20:00 in die Übung eingespielt; die letzte Prüfung dort läuft noch.
Es fehlt: der Test am Testpatienten in der Ordi. Das Nachdiktat aus der Vidierliste kommt erst nach eigener Abnahme.
In die Ordi: Montag, 04.01., abends, Reserve 05. und 06.01.
