# Nervensonographie: jeder Befund im Absatz seiner anatomischen Stelle, eine gemeinsame Nervenkarte (v3.35.133, kaiscribe-nerven-anatomie-n2, 01.01.2027)

Auftrag: Georg Riegler, 31.12.2026 21:02 („alles ander auch einbauen“). Gilt nur in der Übung (rg). Der Ordi-Tausch am 04.01.2027 und dessen Version sind nicht berührt.

## Abschluss
Die Nervenkarte läuft seit 01.01.2027 etwa 06:15 in der Übung und ist dort geprüft.
Beim Nervenschall kommen jetzt 82 statt 49 von 100 Sätzen in denselben Absatz wie in deinen echten Befunden, dein Befundtext geht dabei nicht verloren (741 Sätze geprüft).
Das Ziel von 95 ist nicht erreicht. Am schwächsten sind die Leistennerven mit 57 (vorher 10).
Offen sind deine Antworten auf die neun Fragen vom Nervenblatt, bis dahin bleibt dort alles wie bisher. In der Ordi wurde nichts eingespielt.

## Was jetzt gilt
- Ein Satz wird in Aussagen zerlegt; Ort oder Muskel bestimmt den Absatz. Folgesätze ohne Ort bleiben bei der zuletzt genannten Stelle.
- Diagnosen stehen nur im Ergebnis, mit Seite. Maße stehen nur im Befund.
- Der Normalsatz zur selben Stelle weicht oder wird angepasst, alle anderen bleiben. Ein diktierter Satz wird nie vom nächsten verdrängt.
- Passt die Stelle nicht zum Nerv oder fehlt sie: Text wie diktiert, Hinweis neben dem Befund, nie geraten.
- Alle Regeln zum Ort lesen dieselbe Karte (12 Nervenvorlagen). Georgs frühere Regeln gehen vor.

## Messung (dieselben 741 Sätze, dasselbe Prüfprogramm)
| | Sätze | 3.35.129 | 3.35.132 | jetzt |
|---|---|---|---|---|
| **alle** | 741 | 49,3 % | 71,8 % | **82,5 %** |
| nur Auffälligkeiten | 357 | 61,3 % | 81,5 % | 87,4 % |
| Medianus | 216 | 48,6 % | 86,6 % | 90,7 % |
| Ulnaris | 148 | 58,8 % | 70,3 % | 89,2 % |
| Tibialis | 73 | 41,1 % | 49,3 % | 61,6 % |
| Plexus brachialis | 65 | 15,4 % | 81,5 % | 83,1 % |
| Peroneus | 61 | 67,2 % | 72,1 % | 83,6 % |
| Cutaneus femoris lateralis | 51 | 90,2 % | 88,2 % | 94,1 % |
| Radialis | 45 | 48,9 % | 60,0 % | 66,7 % |
| Ischiadicus | 30 | 30,0 % | 63,3 % | 66,7 % |
| Iliohypogastricus/Ilioinguinalis | 30 | 10,0 % | 20,0 % | 56,7 % |
| Femoralis | 19 | 52,6 % | 47,4 % | 78,9 % |
| Pudendus / Plexus cervicalis | 2 / 1 | 1 / 1 | 1 / 1 | 2 / 1 |

- Jetzt: 611 richtig, 101 anderer Absatz, 11 nur im Ergebnis, 18 vom Prüfprogramm nicht wiedergefunden. Diese 18 einzeln angesehen: keine Aussage verloren (anders formuliert, verteilt, im Hinweis, oder ein Normalsatz neben einem widersprechenden Befund weggelassen).
- Lernbefunde: 2.804 von 3.126 (89,7 %), vor diesem Auftrag 75,2 %. Einer der dort als „verloren“ gemeldeten fünf Sätze (Muskelatrophie bei beidseitigem Plexus) ist nicht bis zum Ende geprüft; ein nachgebauter Fall mit zwei Muskeln und Seite war richtig.
- Einschränkung: Gegen Ende wurden auch Fehler aus den Messbefunden angesehen. Die 82,5 % sind damit nicht mehr ganz unabhängig; mit der Karte allein, vor den Korrekturen, waren es 81,0 %.
- Kleine Gruppen (30 Sätze und weniger) schwanken stark.
- RH1 bis RH5 und RH7 bis RH9: Ausgabe zeichengleich mit dem in n2/n3 geprüften Stand. Zu RH6 lagen mir keine Fallereignisse vor, nicht gerechnet.

## Abweichungen, Stichprobe als Muster
| Muster | Wer liegt eher richtig |
|---|---|
| Nebenbefund ohne Nervbezug (Hernie, Lymphknoten, Plantarfaszie, Sehne, OP-Gebiet) | mehrdeutig; der alte Befund setzt sie einmal in einen Absatz, einmal ans Ende |
| Muskelsatz (Brachioradialis, Supinator, kleine Fußmuskeln) steht im alten Befund beim Nervenast | KaiScribe (Muskelabsatz); Frage 2 |
| Radialis: Folgesatz „ebendort“, „die Faszikelstruktur“ ohne Ort nach dem R. superficialis | alter Befund; ohne Ort nicht sicher zuzuordnen |
| Leistennerven: Leiste gegen seitliche Bauchwand | uneinheitlich, nur sechs Untersuchungen |

## Offen
- Neun Fragen aus Teil 1 (`docs/nerven/nervenkarte_georg.pdf`, Seite 2): unbeantwortet, bisheriges Verhalten bleibt.
- Anatomie weiterhin nicht in Fachbüchern nachgeschlagen (z. B. Abgang des R. dorsalis n. ulnaris, Frage 8). Die Karte folgt den Vorlagen und Georgs Befunden.
- Ziel 95 % verfehlt.

## Prüfung
- Neues Dauer-Gate: je Nerv jede Station der Karte mit erfundenem Fall (42 Stationen; fehlt eine, ist es rot), dazu sechs Fälle „keine Aussage verloren“ (`tests/offline/test_nerven_ort.py`).
- 1.655 von 1.655 Soll-Fällen, bestätigte Texte, Festschreibung, Widerspruchssperre voll: grün. 18 Soll-Texte angepasst (Vermerk Georg 31.12.2026 21:02); inhaltlich von mir geprüft, von Georg nicht einzeln gesehen.
- Alle Offline-Tests gelaufen, rot nur test_ibl_altfall und test_untersuchungen_ruecklauf, beide schon vorher auf main rot. Nicht gelaufen am Hetzner: test_nur_befund_exe, test_uebung_paritaet, Browser-Prüfung (Folgeauftrag, Mac).
- Ordi-Weg (ohne Übung), 406 Rechnungen alt gegen neu: 405 gleich, einmal fällt eine doppelte Seitenangabe weg.
- Messwerte ohne Texte: `tools/nerven/ergebnis_anatomie_n2.json`. Rohdaten nur in `~/cj/work/`, nicht im Repo.

## Einspielen und Beleg (01.01.2027)
- Live in der Übung: 3.35.135 (287fe8d, enthält 3c192d7), seit etwa 06:15, Freigabe 05:58. Eingespielt von `kaiscribe-nerven-diagnose-n3-einspielen` (123 Dateien Prüfsummen, 0 Abweichungen); keine zweite Freigabe. Rückweg: `vm_uebung.py zurueck` (3.35.131).
- Auf der VM mit der Live-Fassung, 08:02 bis 08:10, nur gelesen:
  - `test_nerven_ort` ohne den Quellvergleich der Karte: alle Stationen und alle Zusatzfälle (keine Aussage verloren, Seite nie geraten, Ordi bisheriger Weg), 0 Fehler.
  - RH1 bis RH5 und RH7 bis RH9: 8 von 8 zeilengleich mit den erwarteten Ausgaben.
- Browser am Mac mit dem Code der Live-Version (287fe8d), lokaler Übungsdienst, erfundene Fälle Medianus, Ulnaris, Tibialis: Web gleich Programm, 3 von 3. Am Live-Dienst selbst wurde nichts abgegeben.
- Die Messwerte oben stammen von 3.35.133 und wurden am Live-Stand nicht neu gerechnet.
