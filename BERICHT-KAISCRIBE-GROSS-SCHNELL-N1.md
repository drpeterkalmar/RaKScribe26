# Übung: große Untersuchungen ohne Rückfall auf den alten Befund (kaiscribe-gross-schnell-n1, #949)

## Nachtrag 26.12.2026, 15:30: erledigt
- Nachtrag 28cf542 ist mit 3.35.93 (Stand 82ec869) seit **26.12. 14:43** live in der Übung (rg). Paritäts-Tor grün: 1227 Fälle gleich, 0 abweichend.
- Kontrolle in der echten Übung 14:44 (PC-Browser, aufgezeichnete KI-Antworten, keine KI-Kosten): `DURCHSICHT pc GRUEN`. RH23 wird in 3 Teilen,
  RH11 in 2 Teilen gerechnet, beide enden geordnet, keine Fehler im Browser. Die Wartezeit mit echter KI ist nur im Testaufbau gemessen (Tabelle unten).
- Abgaben 15:25 gegen vorher: X:-Ablage 177 Dateien unverändert. VM: nur `kette.json` (neue Fassung), `zaehler.json` und in RH23/RH11 allein
  das Feld `gesperrt_seit` (feldweise verglichen). Ordi und kp nicht geändert.
- Belege: Mac `gs_rest.log`, Hetzner `~/cj/work/kaiscribe-gross-schnell-n1/` (absch1.json, absch2.json, nach_aus.u8, xnach_aus.u8).

## Stand 26.12.2026, 12:55 (überholt, siehe Nachtrag)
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
Georg, seit heute 14:43 werden große Diktate in der Übung in Teilen gleichzeitig geordnet und sind dadurch schneller fertig.
Im Test mit der echten KI: RH23 (ganze Wirbelsäule) 9–20 s statt 35 s, RH11 (LWS + Becken) 9–11 s statt 32 s.
Geprüft: ja. In deiner echten Übung liefen beide Fälle am PC richtig durch, dort mit gespeicherten KI-Antworten, also ohne neue Zeitmessung.
Deine Diktate und Abgaben sind unverändert.
