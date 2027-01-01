# Ordi = Übung für rg (kaiscribe-ordi-gleichstand-n1)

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
- Ordi gegen Übung, rg, auf Ebene der Rechenkette (ohne echte EXE-Oberfläche): 398 Läufe mit allen 309 Übungs-Soll-Fällen: 0 Abweichungen. 1.494 Läufe mit den übrigen Soll-Fällen: 6 hatten anfangs kein Gerüst. Nach der Änderung „ohne Vorlage“ wurden davon 5 nachgerechnet: 4 gleich, 1 (alles schon befundet, kein Diktat) mit gleichem Text und nur anderer interner Cursorstelle. Der sechste wurde nicht einzeln nachgerechnet.
- kp alt gegen neu: 1.710 Soll-Fälle samt Handänderung und Nachdiktat: 0 Unterschiede. Gerechnet vor der Änderung „ohne Vorlage“; danach bestätigt nur der Oberflächentest die alte Ansicht für kp.
- Rechenzeit je Fall 32 → 43 ms (Hetzner, Streuung möglich). Wartezeit am Ordi-PC nicht gemessen.
- Offline-Tests: rot nur test_ibl_altfall und test_untersuchungen_ruecklauf, beide auch auf main rot. test_uebung_paritaet: kein Ergebnis. Der volle Durchgang lief vor der letzten Änderung, danach 17 betroffene Tests grün.

## Noch nicht geprüft (kaiscribe-ordi-gleichstand-n1-einspielen)
Oberflächentest der EXE unter Windows, Browserlauf, VM-Gate, volle Freigabe, test_uebung_paritaet, der sechste Fall ohne Gerüst, kp-Vergleich auf dem Endstand, RH-Fälle auf der VM.

## Ablauf
Freigabe und Übung bis So 03.01.2027 20:00 (Folgejob), Ordi-Tausch Mo 04.01. ab 17:35 im vorhandenen Tauschjob, Reserve 05. und 06.01. Schritte, Rückwege, Dateien: FOLGEJOB-KAISCRIBE-ORDI-GLEICHSTAND-N1.md.

## Abschluss
In der Ordi rechnet KaiScribe für dich künftig wie in der Übung: Sätze einordnen mit „doch übernehmen“, Befehle, Cursor, Nerven, Brust, BI-RADS-Merkmale, Klassifikation, Handbuch.
Verglichen: rund 1.890 Durchläufe, im Text keine Abweichung; ein Sonderfall ohne Vorlage wird noch nachgerechnet.
Neu: Ohne Vorlage und bei DEXA steht dein Diktat einfach als Text da, wie in der Übung.
Es fehlt: der Test des fertigen Programms unter Windows und am Testpatienten. Nachdiktat aus der Vidierliste kommt erst nach eigener Abnahme.
In die Übung bis Sonntag, 03.01., 20 Uhr; in die Ordi Montag, 04.01., abends, Reserve 05. und 06.01.
