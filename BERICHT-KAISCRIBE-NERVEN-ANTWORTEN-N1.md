# Nervenschall: Georgs Antworten zum Nervenblatt (v3.35.138, kaiscribe-nerven-antworten-n1, 01.01.2027)

Auftrag: Georg Riegler, 01.01.2027 09:29. Gilt nur in der Übung (rg). **In der Übung seit 01.01.2027 13:06** (3.35.138), am Live-Stand belegt (Abschnitt „Beleg“). kp, Ordi-Fassung und Ordi-Tausch am 04.01.2027 unverändert.

## Abschluss
Deine Antworten zum Nervenblatt sind seit heute 13:06 in der Übung, geprüft auf PC und Handy.
Thenarast, Scratch-Collapse-Test, N. interosseus anterior, Kennmuskeln und ein zweiter Nerv stehen nur noch da, wenn du sie diktierst.
Im richtigen Absatz stehen jetzt 83,9 statt 82,5 von 100 Sätzen. Das Ziel von 95 ist nicht erreicht.
Neu ist eine Vorlage für den N. saphenus, der Text ist ein Entwurf. Bitte in der Übung „N. saphenus rechts unauffällig“ diktieren und einmal lesen.
Der Normwert beim Tibialis in der Kniekehle steht in der Übung noch da. Er fällt mit dem nächsten Einspielen weg, das schon eingereiht ist.

## Was gilt
Regeln je Nerv: `docs/nerven/nervenkarte_georg.pdf`, Seite 2. Schalter `nervensono.antworten()` (Übung mit Georgs Textquelle). `templates.json` ist nicht geändert, der neue Text entsteht hinter dem Schalter.
- Zusätzlich behoben: Eine diktierte Leistenhernie stand neben „Inguinalregion keine Auffälligkeiten“ und fehlte im Ergebnis. Jetzt „Ansonsten …“ davor und Hernie im Ergebnis.
- Georgs Antworten 4 bis 6 sind nicht sicher den Fragen zuzuordnen; darum gilt für alle drei: nur wenn diktiert.
- Saphenus-Formulierungen aus wiederkehrenden Sätzen der Befunde und dem Stil der Vorlagen, ohne Zahlen und Namen.

## Messung (dieselben 741 Sätze, dasselbe Prüfprogramm)
| | Sätze | 3.35.133 | jetzt |
|---|---|---|---|
| **alle** | 741 | 82,5 % | **83,9 %** |
| Medianus | 216 | 90,7 % | 90,7 % |
| Ulnaris | 148 | 89,2 % | 89,2 % |
| Tibialis | 73 | 61,6 % | 68,5 % |
| Plexus brachialis | 65 | 83,1 % | 86,2 % |
| Peroneus | 61 | 83,6 % | 85,2 % |
| Cutaneus femoris lateralis | 51 | 94,1 % | 94,1 % |
| Radialis | 45 | 66,7 % | 66,7 % |
| Ischiadicus | 30 | 66,7 % | 73,3 % |
| Iliohypogastricus/Ilioinguinalis | 30 | 56,7 % | 60,0 % |
| Femoralis | 19 | 78,9 % | 78,9 % |

- Die Gewinne kommen teils schon aus 3.35.134 bis 137 (davor gemessen: 83,0 %). Nichts wurde auf die Messsätze hin eingestellt; die Abweichungen wurden aber angesehen, die Zahl ist nicht ganz unabhängig.
- 11 Sätze findet das Prüfprogramm nicht wieder. Einzeln angesehen: neun stehen anders formuliert da. „Unauffälliger Befund“ entfällt neben einem Befund. Eine Luxation ohne Seite bei beidseitiger Untersuchung steht nur im Hinweis neben dem Befund („Seite nicht genannt, bitte prüfen“), nicht im Text: Seite wird nicht geraten.
- Der Rest sind vor allem: Radialis-Befund steht im alten Text in einem anderen Absatz als der genannte Nervenast; Leistenhernie und Lymphknoten im alten Text bei der seitlichen Bauchwand statt in der Leiste; Nebenbefunde am Fuß am Ende statt beim zuletzt genannten Ort (so vorgegeben).

## Prüfung
- Neues Dauer-Gate `tests/offline/test_nerven_antworten.py`: je Punkt erfundene Fälle mit Gegenprobe, dazu kp, rg ohne Übung und Ordi-Weg unverändert.
- 1.689 von 1.689 Soll-Fällen, bestätigte Texte, Festschreibung, Widerspruchssperre grün. Soll-Texte angepasst: R. dorsalis, Kennmuskeln, Saphenus-Vorlage (Vermerk Georg 01.01.2027, von ihm nicht einzeln gesehen).
- RH1 bis RH5 und RH7 bis RH9 gegen 3.35.137: einzige Änderung ist der Satz zum R. dorsalis (einmal). Der Thenarast bleibt dort, weil er diktiert ist.
- Übrige Offline-Tests gelaufen; rot nur test_ibl_altfall und test_untersuchungen_ruecklauf, beide schon vorher auf main rot. Nach der letzten kleinen Korrektur (Nebenbefund neben „Unauffälliger Befund am N. …“) liefen die Nerven-, Soll- und Regelprüfungen neu, nicht alle 179.
- Am Hetzner nicht gelaufen: test_nur_befund_exe, test_uebung_paritaet, Browser, volle Freigabe. Volle Freigabe samt Paritätstest und Browser lief danach am Mac, grün um 12:42.

## Beleg am Live-Stand (kaiscribe-nerven-antworten-n1-beleg, 01.01.2027)
- **Eingespielt** mit der gemeinsamen Freigabe 3.35.138 (`kaiscribe-mammo-herd-normalsatz-n1-einspielen`), keine zweite Freigabe. Georgs Eingaben dabei: 125 Prüfsummen, 0 abweichend.
- **Mit der Live-Fassung am Übungsserver gerechnet** (nur lesen): alle 53 Prüfungen aus `test_nerven_antworten.py` grün, auch „kp unverändert“ und „Ordi-Weg unverändert“. RH1 bis RH5 und RH7 bis RH9 gleich dem erwarteten Text, 8 von 8.
- **Browser am Mac, echte Übung als rg**, PC und Handy, 14 von 14 grün: „N. medianus rechts unauffällig.“ ohne Thenarast-Satz, „N. saphenus rechts unauffällig.“ mit der neuen Vorlage ohne Muskelsatz und ohne Normwert, Web gleich Programm. Text eingetippt, nicht gesprochen. Schreibzugriffe waren gesperrt, nichts abgegeben, keine KI-Kosten.
- **Offen:** Georg liest den Saphenus-Text. Neue Normwerte (Tibialis Kniekehle ohne Normwert, 3.35.139) sind auf main, das Einspielen ist eingereiht (`kaiscribe-nerven-normwerte-n1-einspielen`).
- Werkzeuge: `~/cj/work/kaiscribe-nerven-antworten-n1-beleg` (vm.sh, nabweb.py, bau.py).
