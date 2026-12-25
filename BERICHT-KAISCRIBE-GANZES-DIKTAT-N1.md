# KaiScribe: Das ganze Diktat lesen (kaiscribe-ganzes-diktat-n1, 25.12.2026)

Version 3.35.86. Geltung: **Übung rg AN**, **Ordi AUS** (bis Georgs Ja), **kp unverändert AUS**. Mammographie/DEXA ausgenommen, Seitenregel unverändert.

## Was gebaut ist
- `source_code/ganzes_diktat.py`: Die KI liest das ganze Diktat und liefert je Untersuchung Befundsätze und Ergebnispunkte. Titel, Reihenfolge und
  Nummern macht der Code. Danach prüft der Code ohne KI die Punkte a–g (dazu: diktiertes Maß verloren, Fraktur gegen „Kortikalis glatt“).
  Bei einem Fehler genau ein Reparaturversuch, sonst der Stand mit weniger Fehlern + Prüfzeile im Schreibraum (nie im Diktat).
- Feste Beschreibungen von Georg gelten immer im Code: Emphysem (RH9), Tendinosezeichen (RH85), Pneumothorax (RH12), AC-Gelenk,
  Kurzform im Ergebnis (RH10), Maß im Ergebnis bei „… mm messende …“ (RH2).
- Ergänzen: Weiterdiktieren (auch nach „Fertig“), letzte Angabe gilt, „Streiche/Korrigiere …“, „Rückgängig“, Handkorrektur bleibt.
- Vorschlag: „übernehmen“ bleibt wörtlich, Änderungen dazu diktieren geht. Der Lauf kann einarbeiten (Beschreibung in den Befund, Diagnosen
  ins Ergebnis); der Sprachbefehl „Vorschlag [n] einarbeiten“ selbst kommt aus kaiscribe-vorschlag-einarbeiten-n1 und ist dort in Arbeit.
- Tempo: gerechnet wird schon in der Diktatpause. „Fertig“ löst keinen neuen Lauf aus. Frist 20 s je Aufruf, 30 s gesamt, dann bisheriger Befund + Prüfzeile.
- Schalter `nur_befund_regeln.json → ganzes_diktat` (`uebung: ["rg"], ordi: []`). Rückweg: Kürzel herausnehmen.

## Messung (Opus 5.6 low, echte rg-Abgaben der Übung)
31 Abgaben, davon 29 zuständig (1 leeres Diktat, 1 reine Mamma-Sono).

| | bisher | neu |
|---|---|---|
| Strukturfehler a–g in 29 Abgaben | 6 (in 4 Abgaben) | 0 |
| Wiederholung | – | 19 Abgaben 2-mal, 10 Abgaben 3-mal; Titel und Zahl der Punkte jedes Mal gleich |
| Zeit je Lauf | – | Median 4,8 s, 9 von 10 unter 15 s, langsamster 49,7 s (die App bricht nach 20 s ab und zeigt den bisherigen Befund) |

Die 6 alten Fehler: mm/cm gemischt (RH14, RH17); RH23 vom 23.12. dreimal; RH1 vom 23.12. (übernommener Vorschlag verändert).
Der Prüfer zählt nur Struktur. Inhaltliche Unterschiede stehen in der Fall-Liste.

**Modellvergleich (dieselben 13–14 Aufrufe):** Opus low 2,8 Cent, Median rund 5 s; Opus medium 3,9 Cent, 9 s; Sonnet medium 2,3 Cent, 7,5 s.
Auf den gemeinsamen Fällen (11–12) hatte keines einen Strukturfehler, low ist am schnellsten → Opus low.
**Kosten:** 2,8 Cent je Lauf. Schätzung bei 1.500 Befunden im Monat (Annahme: die Hälfte von 3.000): 42 $ bei einem, 84 $ bei zwei Läufen je Befund.
Ob KaiScribe gesamt unter 170 $ bleibt, muss die erste Woche in der Ordi zeigen; die jetzige Nutzung liegt weit darunter.

## Beanstandete Fälle seit 16.12. (neu = gerechneter Text, nicht angenommen)

| Fall | Georg | bisher | neu | erfüllt |
|---|---|---|---|---|
| RH76 | „linke“ weg, Arthrose beschreiben, Ulna-Minus eigener Punkt | Arthrose nicht beschrieben | alle drei, Seite rechts laut Untersuchung + Prüfzeile | ja |
| RH78 | Os acetabuli und Fibroostosen je eigener Punkt | zusammen | je ein Punkt | ja |
| RH83 | Unterschenkeldrittel zusammen | getrennt | zusammen | ja |
| RH85 | Tendinosezeichen beschreiben, Kalk = Tendinosis calcarea | erst später Regel | beides | ja |
| RH36 | Steatose beschreiben, kein Titel im Ergebnis, Lymphknoten statt Weichteile | Titel im Ergebnis | alle drei | ja |
| RH2 | Rest der Leber bleibt, 3-mm-Nierenzyste zur Niere und eigener Punkt | Leber-Rest fehlte | alle | ja |
| RH8 | L4/L5, beschreiben | wörtlich wiederholt | beschrieben, 3 Punkte, Anterolisthese dabei | ja |
| RH9 | Emphysem mit fester Beschreibung | ohne | mit Georgs Satz, Grad angepasst | ja |
| RH10 | Ergebnis nicht = Befundtext, Klammern | Befundtext im Ergebnis | Punkt 2 und 3 kurz, Punkt 1 (Atelektase) noch fast so lang wie im Befund | teilweise |
| RH12 a | Hemithorax nie als Text, „ansonsten“ danach | Ansage im Text | erfüllt | ja |
| RH12 b | Pneumothorax ins Ergebnis beim Thorax, dazu Beschreibung | fehlte | beides | ja |
| RH14 | Vergleichssatz ohne Nummer zuerst, nur mm | Nummer, mm/cm gemischt | erfüllt | ja |
| RH16 | Vorschlag + Diktat zu einem Punkt | zwei Punkte | ein Punkt; 5 mm nur im Befund | ja |
| RH17 Thorax | nur mm | 14 mm und 1,1 cm | 14 mm und 11 mm | ja |
| RH20 | Nummern | keine | nummeriert | ja |
| RH22 | Coxarthrose und SI-Gelenk beschreiben, K&L | fehlte | alle | ja |
| RH23 (20.12.) | Pneumothorax ins Ergebnis, Lockerungszeichen, Trochanter beschreiben, Seite | fehlte | Pneumothorax und Lockerung ja; Trochanter nur wörtlich; Seite nicht diktiert → Prüfzeile | teilweise |
| RH25 (20.12.) | Pseudarthrose zum Fraktursatz | eigener Satz | ein Satz, ein Punkt | ja |
| RH23 (Tag 23.12.) | kein BWS/LWS als Text | stand im Ergebnis | 7 Punkte, keine Ansage als Text | ja |
| RH3 (Tag 23.12.) | Hemithorax ist Ansage | doppelt, falscher Ort | getrennt, nichts doppelt | ja |
| RH11 (Tag 23.12.) | Beckenübersicht nie als Text, Bewegung nicht „normal“, kein „mit“ am Anfang | alle drei falsch | alle drei richtig | ja |
| RH1 (Tag 23.12.) | Vorschlag soll den Befund mitändern | nur 1:1 | „übernehmen“ bleibt 1:1; „einarbeiten“ ist hier vorbereitet, der Befehl kommt mit dem anderen Auftrag | noch nicht |

**22 Beanstandungen: 19 erfüllt, 2 teilweise (RH10, RH23 vom 20.12.), 1 noch nicht (RH1 vom 23.12., Vorschlag einarbeiten).**

Nicht gerechnet: RH25 (19.12., Mamma-Sono) und RH17 Mamma-Teil (Mamma läuft weiter über den bisherigen Weg); RH43, RH53, RH58, RH59, RH63,
RH74, RH75 und RH123 kamen aus der Ordi bzw. von anderen Tagen und liegen nicht als rg-Abgabe vor. Kombibefund Becken + Hüfte (RH43-Tag) ist an
RH16/RH22 belegt.

## Ergänzen und Vorschlag (live gerechnet, je 1-mal)
Nach „Fertig“ ergänzt · letzte Diagnose gilt · „Streiche Erguss“ · Vorschlag mit Änderung · „Befund neu ordnen“ · Handkorrektur bleibt: alle in Ordnung.

## Ehrliche Grenzen
- Das Testbudget (5 $) ist verbraucht (4,97 $). Der dritte Lauf fehlt für 19 von 29 Abgaben. Die festen Beschreibungen oben wurden an den
  gespeicherten KI-Antworten nachgerechnet, nicht mit neuen Aufrufen.
- Die übrigen Soll-Fälle liefen nur mit dem bisherigen Weg durch den Prüfer: 207 geprüft, 32 Meldungen im BISHERIGEN Weg (16 Normalsatz-Widerspruch,
  5 Einheit, 4 Diagnosename, 4 fester Satz, 3 einzelne). Mit dem neuen Weg sind sie nicht gerechnet.
- Kein Browser-Check am Hetzner (Farbe der geänderten Stellen, Knopf ⟲) → Folgeauftrag.

## Regeln im Widerspruch (nicht entschieden)
„Vorschlag übernehmen = 1:1“ gegen „je Diagnose ein Punkt“: RH1 vom 23.12. hat dadurch einen Punkt mit drei Diagnosen. Jetzt gilt 1:1; wer einzelne Punkte
will, sagt künftig „einarbeiten“.

## Abstimmung mit kaiscribe-vorschlag-einarbeiten-n1
`Protokoll.saetze` liest schon `Befehl.einarbeiten` und `herkunft == "einarb"` aus dem anderen Auftrag. Für rg in der Übung rechnet dann das ganze Diktat,
für alles andere dessen eigener Weg. Nach dem Zusammenführen beider: einmal RH1 (23.12.) mit „Vorschlag einarbeiten“ rechnen (Folgeauftrag).

## Prüfungen
`test_ganzes_diktat.py` (neu), `test_soll_faelle`, `test_regel_register`, `test_nur_befund`, `test_uebung`, `test_uebung_befund_kette`, Web-Tests: 0 Fehler. 11 neue Soll-Fälle `GANZ-*`.

## Abschluss
1. Neu: KaiScribe liest dein ganzes Diktat und ordnet es dann, nicht mehr Satz für Satz. Es ist fertig gebaut, aber noch nicht in der Übung. Das Einspielen ist als Nächstes eingereiht.
2. Struktur in 29 deiner Übungsdiktate: bisher 6 Fehler, neu 0. Jedes Diktat lief mindestens zweimal, 10 davon dreimal, immer mit gleicher Gliederung.
3. Deine Beanstandungen seit 16.12.: 22 nachgerechnet, 19 erfüllt. Teilweise: RH10 (ein Ergebnispunkt noch zu lang) und RH23 vom 20.12. (Trochanter nur wörtlich). Offen: RH1 (Vorschlag einarbeiten).
4. Nicht nachgerechnet: Mamma-Sono und acht Fälle, die nicht als Übungsdiktat vorliegen (z. B. RH43, RH63).
5. Wartezeit: meist rund 5 Sekunden, gerechnet wird schon in deinen Diktierpausen. Der langsamste Fall brauchte 50 Sekunden; künftig kommt nach spätestens 30 Sekunden der bisherige Befund.
6. Kosten: knapp 3 Cent je Lauf, geschätzt 40 bis 85 $ im Monat, wenn du alles damit diktierst.
7. Ergänzen: einfach weiterdiktieren, auch nach „Fertig“, oder „Streiche Erguss“ sagen. Die letzte Angabe gilt.
8. Vorschlag: „Vorschlag übernehmen“ bleibt wörtlich, Änderungen diktierst du dazu. „Vorschlag einarbeiten“ ist noch in Arbeit.
9. Frage an dich: Soll es nach deinem Test in der Übung auch in die Ordi, ja oder nein? Bis dahin bleibt es dort aus.
