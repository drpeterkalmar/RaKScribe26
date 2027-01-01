# Nervenschall: neue Normwerte (v3.35.139, kaiscribe-nerven-normwerte-n1, 01.01.2027)

Auftrag: Georg Riegler, 01.01.2027 10:51. Gilt nur in der Übung (rg). kp, Ordi-Fassung und Ordi-Tausch am 04.01.2027 unverändert.

## Abschluss
Deine neuen Normwerte sind eingebaut und geprüft, in der Übung sind sie noch nicht. Das Einspielen ist als nächster Auftrag eingereiht.
Dann gilt: Ulnaris im Sulcus unter 10 mm², Tibialis am Tarsaltunnel unter 16 mm². Tibialis in der Kniekehle und Cutaneus femoris lateralis haben keinen Normwert, dein Maß steht allein da.
Ab 16 mm² am Tarsaltunnel fällt der Satz „stellt sich regelrecht dar“ weg. Diktierst du einen anderen Normwert oder „verdickt“, bleibt das.
Offen: das Einspielen in die Übung. In der Ordi gelten noch die alten Werte; die neuen kommen dort mit dem Auftrag, der beides bis 07.01. angleicht.

## Was gilt
| Stelle | bisher | jetzt (Übung, rg) |
|---|---|---|
| Ulnaris, Sulcus | < 8 bis 9 mm² | < 10 mm² |
| Tibialis, Fossa poplitea | < 24 mm² | kein Normwert |
| Tibialis, Tarsaltunnel | < 14 mm² | < 16 mm² |
| Cutaneus femoris lateralis | keiner | keiner |

- Medianus < 12, Loge de Guyon < 6, Radialis < 6, Peroneus < 13 und die UPSS-Grenzen sind nicht geändert.
- Code: `nervensono._CSA_NORM_NEU` und `tarsal_ueber_norm`, beide hinter `nervensono.antworten()`. `templates.json` ist nicht geändert (die Ordi liest sie). Die Klammern der Vorlage erscheinen in der Übung ohne Maß ohnehin nicht.
- Vorher stand ein reines Maß ab der Grenze neben „Am posterioren Tarsaltunnel stellt sich der N. tibialis regelrecht dar“. Ab 16 mm² entfällt dieser Satz. Ein mitdiktierter Normwert verschiebt die Grenze.
- Am Sulcus bleibt „Anatomisch regelrechter Verlauf“ auch ab 10 mm² stehen: der Satz beschreibt den Verlauf, nicht die Breite. Ebenso bleibt „Am gesamten Oberarm regelrechtes Kaliber“.
- Diktiert Georg selbst „normbreit“ bei einem Maß ab der Grenze, bleibt sein Wort stehen. Einen Warnhinweis dazu gibt es nicht.
- Ein Normwert wird wie bisher nur ergänzt, wenn „Querschnittsfläche“, „Querschnitt“ oder „CSA“ diktiert ist, nicht bei „misst 15 mm²“.
- Wortlautliste: Die Seite zeigt beim Ulnaris jetzt < 10 mm². Georgs gespeicherter Stand ist nicht geändert, weil der tägliche Auszug auch in die Ordi geht.
- Nervenkarte und Nervenblatt (`docs/nerven/nervenkarte_georg.pdf`) nachgezogen, Frage zur Kniekehle entfernt.

## Prüfung
- Neues Dauer-Gate `tests/offline/test_nerven_normwerte.py` (in der CI): je Wert Fälle unter, auf und über der Grenze, mit und ohne Maß, Diktat geht vor, Gegenprobe der übrigen Nerven, kp, rg ohne Übung und Ordi-Weg mit alten Werten, Karte, Blatt und Wortlautliste gleich. Dazu sechs neue Soll-Fälle.
- 1.695 von 1.695 Soll-Fällen grün. Sechs bestehende Soll-Texte angepasst, darin nur der Normwert am Sulcus. Mit Georgs bestätigten Texten: 968 von 968.
- RH1 bis RH5 und RH7 bis RH9 alt gegen neu: einzige Änderung ist der Normwert am Sulcus in RH3, 14 mm² bleibt dort auffällig.
- kp und rg ohne Übung: 406 Läufe alt gegen neu zeichengleich, dazu 300 Läufe mit Maßen an den Grenzen, darunter der Ordi-Weg, zeichengleich.
- Alle übrigen Offline-Tests gelaufen. Rot sind test_ibl_altfall, test_untersuchungen_ruecklauf und test_testkosten; alle drei sind auf dem unveränderten main (e8edc99) ebenfalls rot.
- Nicht gelaufen am Hetzner: test_nur_befund_exe, test_uebung_paritaet, Browser, volle Freigabe (Folgeauftrag).
- Für kaiscribe-ordi-gleichstand-n1: Alles hängt an `nervensono.antworten()`. Geht der Schalter für die Ordi an, muss der Ordi-Teil von `test_nerven_normwerte.py` (erwartet dort noch die alten Werte) mitgezogen werden.
