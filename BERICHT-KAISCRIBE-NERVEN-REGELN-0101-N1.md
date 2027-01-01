# Nerven und allgemeine Regeln vom 01.01.2027 (v@@V@@, kaiscribe-nerven-regeln-0101-n1)

Auftrag: Georg Riegler, 01.01.2027 19:30, „bauen. als regel in der Übung und in der Ordi.“ Nur rg, Übung und Ordi mit derselben Rechnung; kp unverändert. **Noch nicht freigegeben und nicht eingespielt**, das macht `kaiscribe-uebung-0101-einspielen`.

## Was jetzt gilt
| Punkt | Umsetzung | Schalter |
|---|---|---|
| 9a, 11b Ansage | Alle Untersuchungen: „Sonographie des …“, „MRT des …“ wird auch ohne Satzzeichen ein eigener Satz, setzt nur die Überschrift und steht nie in Befund oder Ergebnis. Bei mehreren Untersuchungen wählt sie den Abschnitt. | ansage_nie_im_befund |
| 11a Nerv | Der am Anfang genannte Nerv bestimmt die Vorlage, auch wenn „Sonographie“ verhört ist. Klingt die Ansage gar nicht danach, steht ein Hinweis neben dem Befund. Befundwörter („Hypoplasie des Nervus …“) sind keine Ansage. | nerven_regeln |
| 11c Nerv unbekannt | Hinweis „Nerv nicht erkannt, bitte wählen“ und ein Knopf je Nerv in der vorhandenen Vorschlagszeile (Übung und Ordi). Zweiter Klick nimmt zurück. | nerven_regeln |
| 11d Freigabe | `soll_faelle.ergebnis_gate`: diktierte Auffälligkeit am Nerv ohne Ergebnis sperrt die Freigabe. | – |
| 9c, 10f, 11e Hörfehler | Nur im Nervendiktat: Osborne Faszie, mäßiggradig, Ellbogenflexion, Denervationsödem, Handgelenksextensoren, „Kein Nachweis einer Nervendehiszenz“, ebendort. Klammer auf/zu bei allen Untersuchungen. | nerven_regeln |
| 9b, 9d Osborne | Diagnose nur im Ergebnis. Nach Kompression oder Abflachung an der Osborne Faszie nennt der Normalsatz nur noch die mediale Tricepsmuskulatur. | nerven_regeln |
| 9e, 10b, 10e Muskeln | „vom N. … versorgt“ wird nie gekürzt; bei der Handmuskulatur kommt der untersuchte Nerv dazu, der widersprechende Normalsatz fällt weg. | nerven_regeln |
| 9f, 10f, 12c Seite | Keine Seite diktiert: Hinweis neben dem Befund und gelb im Schreibraum. | nerven_regeln |
| 10a Maße | Auch zwei und mehr Werte sowie „ca. 5 bis 6 mm²“ fallen ganz aus dem Ergebnis. | nerven_regeln |
| 10c Begriffe | Adaption, Adaptation, Koaptation bleiben wie diktiert und gehen bei offenem Nervenfall als Begriffe an die Spracherkennung (Übung und Ordi). | nerven_regeln |
| 10d Luxation | Nur im Befund. Allein: im Ergebnis mit „ohne sichere sonographische Zeichen eines Sulcus-nervi-ulnaris-Syndroms“. Ab 10 mm² im Sulcus oder bei Druckläsion, Abflachung, Einengung ohne Syndrom: kein Zusatz, Hinweis daneben. | nerven_regeln |
| 11 „kompatibel mit …“ | Nur im Ergebnis, am Punkt des Befunds. Denervationsödem neben einer Atrophie nur im Befund. | nerven_regeln |
| 12a, 12b Ergebnis diktiert | Alle Untersuchungen: abgeleitete Punkte nur, wenn sie noch nicht dastehen. „A und die B“ = zwei Punkte, fehlender Grad aus der Beschreibung. | ergebnis_diktiert |
| 12c Normwert | Gilt auch, wenn die Stelle im Satz davor genannt ist. | nerven_regeln |
| 5 Empfehlung | Alle Untersuchungen: nur im Ergebnis, auch als Nebensatz, nie verloren. Anlass („zur Verlaufskontrolle“) und DEXA-Satz unverändert. | empfehlung_ergebnis |

Rückweg je Schalter ohne neue EXE: `ordi_funktionen.json` (Tabelle in FOLGEJOB-KAISCRIBE-ORDI-GLEICHSTAND-N1.md). Code: `diktat_ansage.py`, `ergebnis_ort.py`, `nervensono.regeln_0101`.

## Die vier Fälle
Mit den gespeicherten Diktaten der Übung nachgestellt (nur gelesen). Vorher: alle beschriebenen Fehler traten auf. Jetzt: Ergebnis in allen vier Fällen wörtlich wie besprochen, die besprochenen Befundsätze ebenso.
- Zu 9: „durch die“ Osborne Faszie steht nicht im Transkript. Es wird nach „bei Ellbogenflexion“ eingesetzt, weil Georg den Satz so vorgegeben hat. **Der Ton wurde nicht nachgehört.**
- Zu 12: Die Handkorrektur ist im abgegebenen Text gespeichert; in den Ereignissen ist sie nicht erkennbar.

## Geänderte Soll-Fälle (nur wo die Regel heute geändert wurde)
| Fall | Grund |
|---|---|
| NA-LUXATION-SYNDROM, NA-ULNARIS-BEIDSEITS, NA-LUXATION-ALLEIN | 10d |
| ND-OSBORNE, ND-OSBORNE-BESTAETIGT | 9d |
| NC-ALLGEMEIN-OHNE-NERV-GEGENPROBE (nur der Hinweis) | 11c |
| WD-OPT-FRIST, WD-OPT-FRIST-FEHLT, ZD-ERGAENZEND-BLEIBT | 5 |

Dazu eine Prüfung in `test_nerv_aussagen.py` (Luxation, 10d). Neu: 35 Soll-Fälle `NR-…` mit Gegenproben, 13 Regeln `nr-…`, Dauertest `test_nerven_regeln_0101.py` (jede Nervenvorlage mit verhörter Ansage und mit mehreren Maßen). Alle Testtexte sind erfunden.

@@PRUEFUNG@@

## Grenzen
- Die Empfehlung ist ein eigener Ergebnispunkt. Für die Brust (ein Punkt mit der Läsion, Wertung) macht das der Schwesterauftrag.
- Steht eine Empfehlung nur im übernommenen Vorbefund, bleibt sie, wo sie ist. Bei Leistungen ohne Vorlage bleibt das Diktat unverändert als Text stehen.
- Bei zwei gebuchten Untersuchungen und der Ansage „Kniegelenk rechts in 2 Ebenen.“ MIT Punkt danach kann der folgende Satz ohne KI im falschen Abschnitt landen. Das war schon vorher so und ist nicht geändert; ohne Punkt ist es jetzt richtig.
- Der Knopf zur Auswahl des Nervs ist gerechnet und getestet, aber nicht im Browser oder in der EXE angeklickt.
- Ob die Spracherkennung mit den neuen Begriffen besser hört, ist nicht gemessen.

## Abschluss
@@ABSCHLUSS@@
