# Übung: große Untersuchungen ohne Rückfall auf den alten Befund (kaiscribe-gross-schnell-n1, #949)

## Stand 26.12.2026, 12:55
- 3.35.92 ist seit 11:56 live in der Übung (rg): der alte Befund gilt nie mehr als fertig, das Ergebnis kommt nach; große Diktate
  werden in Teilen gleichzeitig gerechnet; Handänderungen bleiben. Paritäts-Tor grün (1227 Fälle), Rückweg 3.35.89 im Menü.
- Kontrolle in der echten Übung (12:34, aufgezeichnete Antworten) war ROT: dort wurde NICHT geteilt. Ursache: RH23, RH11, RH3 sind
  Fälle von kp; galt der Fall-Arzt, waren Georgs Schalter (Ansagen teilen u. a.) aus. Der Soll-Fall trug fälschlich rg.
  Behoben in `tools/uebung/befund_kette.py` (28cf542): beim Einarbeiten zählt das angemeldete Kürzel, nur rg; kp und Ordi unverändert.
  Offline mit den echten Falldaten: RH23 3 Teile, RH11 2 Teile, RH3 2 Teile; Aufteilung und Fragen wortgleich mit den aufgezeichneten.
- Einspielen dieses Nachtrags läuft am Mac von selbst (`gs_rest.sh`, nach 3.35.93, erst nach 15 Min. Ruhe), danach Kontrolle in der
  echten Übung. Abschluss: Folgeauftrag `kaiscribe-gross-schnell-n1-abschluss`.

## Messung (erstes Diktat, echte KI, Testaufbau mit rg-Schaltern)
| Fall | vorher | nachher (2 Läufe) |
|---|---|---|
| RH23 ganze WS | 35 s, alter Befund | 19,8 / 8,6 s, geordnet |
| RH11 LWS + Becken | 32 s, alter Befund | 9,3 / 10,7 s, geordnet |

## Durchsicht aller Funktionen (Browser, PC und Handy, Testaufbau)
Grün: in einem Zug diktieren, weiterdiktieren (auch nach „Fertig“ und während des Ordnens), „Streiche …“, „Neu ordnen“, Vorschlag
übernehmen/einarbeiten (Knopf und Sprache, einzeln und alle), Rückgängig, Handkorrektur bleibt, Farbe, Lösung zeigen, KI-Ausfall.
Nebenbei behoben: Vorschlag-Knöpfe am Handy abgeschnitten.

## Sicherung
Vorher-Kopie VM `C:\RaK\einrichtung\sicherung_grossschnell_20261226`. Vergleich 12:36: X:-Ablage (177 Dateien) unverändert, Diktate und
Abgaben unverändert; einziger Unterschied `RH23.json`/`RH11.json`: Zeitstempel `gesperrt_seit` durch das Öffnen im Test (RH23 im Detail geprüft).

## Abschluss
Georg, ab heute 11:56 bleibt bei großen Untersuchungen nie mehr der alte Befund als fertig stehen: Es steht „wird noch geordnet …“, das Ergebnis kommt von selbst.
Schneller wird es mit einem Nachtrag, der heute Nachmittag von selbst eingespielt wird, sobald 15 Minuten niemand übt. Bis dahin dauern RH23 und RH11 noch so lang wie bisher.
Wartezeit im Test: RH23 vorher 35 s, nachher 9–20 s. RH11 vorher 32 s, nachher 9–11 s.
Im Test gehen am PC und am Handy: weiterdiktieren, „Streiche …“, „Neu ordnen“, Vorschläge übernehmen und einarbeiten, Rückgängig, Handkorrektur, Farbe, Lösung zeigen.
Nichts Geprüftes ist offen, außer der Kontrolle des Nachtrags in der echten Übung.
