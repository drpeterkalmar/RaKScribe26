# Klassifikation aus der Beschreibung (kaiscribe-klassifikation-erkennen-n1, 26./27.12.2026)

Auftrag Georg Riegler 26.12.2026 17:02 bis 20:21. Fertig in 3.35.100 (1712b04). Geltung: rg in der Übung; kp aus (schaltet nur Peter), Ordi aus, Mammo und DEXA ausgenommen. Kein KI-Aufruf.

## Automatisch (Gruppe A)
| Einteilung | Regel |
|---|---|
| Genant | 20–25 % = 1, 26–40 % = 2, über 40 % = 3; BWK 4 bis LWK 4, sonst nur Vorschlag. Umgekehrt „Genant 2“ → Beschreibung |
| Meyerding | nach Prozent; aus mm nur LWS ab 18 Jahren: bis 6 mm = I, ab 7 mm nur Vorschlag; Alter unbekannt: nur Vorschlag |
| Weber | A/B/C nach Höhe der Fraktur; bei C zusätzlich „Die tibiofibulare Distanz ist erweitert wie bei Syndesmosenruptur.“ |
| Salter-Harris, Castellvi | nur aus vollständiger Beschreibung |
| Neer | Segment zählt nur über 1 cm oder über 45°; Zahl der Fragmente ist kein Typ |
| Rockwood | Zunahme des korakoklavikulären Abstands: unter 25 % II, 25–100 % III, darüber V; IV und VI nach Lage. Typ I nie, mm nur Vorschlag |

„ohne Genant“ (jeder Name) lässt den Grad weg, auch nachträglich.

## Vorschlagszeile (Gruppe B)
Garden, Pipkin, Judet, Mayo, Eaton, Lichtman, SLAC, SNAC, Keros, Le Fort, Berndt/Harty, Freiberg, Postacchini, BAMIC, Pedret, Hawkins, Hach, CEAP. Seltene Diagnosen (Barton, Garden I, SNAC III, Epiphysiolysis capitis femoris, Perthes, Impaktion, Impingement, Scheuermann) mit Beschreibung und Klassifikation. Ohne Klick steht nichts davon im Befund, zweiter Klick nimmt es zurück.

AO/OTA bleibt draußen (Georg 20:21), für später vorgemerkt. Diktierte Codes bleiben wörtlich.

## Prüfungen
- 1.055 Soll-Fälle grün, davon 155 neue. Alle 149 Offline-Tests einzeln grün; ein Fall war schon auf main falsch gekennzeichnet und ist dort behoben. Web-Tests (ohne Browser), Typen- und Stilprüfung grün.
- Rückwärtstest: 566 vorhandene rg-Diktate. **0 falsche und 0 unerwartete automatische Einteilungen.** 12 Diktate bekommen eine Vorschlagszeile (viermal Meyerding aus mm; dreimal Epiphysiolysis; Barton, Mayo, Judet, Salter-Harris IV bei Triplane; einmal nur Schreibweise „Meierding“ → „Meyerding“ berichtigt).
- Nebenbei: Rechnen je Pause rund viermal schneller (gleiche Vorlagensätze werden nur einmal aufbereitet).
- „Durch beide Trochanteren“ wird nicht mehr zu „Trochantären“ (gilt für alle).

## Gegencheck Georg
- Rockwood: Prozentgrenzen laut PMID 38745547 und PMC5721483; Typ I zeigt im Röntgen nichts und wird nie gesetzt.
- Neer: 1 cm / 45° laut PMID 10853158 und PMC5086839.
- Garden III wird schon bei Abkippung nach medial vorgeschlagen.
- „Barton-Fraktur“ ohne Richtung: dorsale und palmare Form werden beide angeboten.
- Triplane-Fraktur: Vorschlag Salter-Harris IV.

## Bekannt, nicht behoben (schon vorher so)
- Muskelriss im Sono (M. gastrocnemius medialis): Ergebnis nennt trotz Ruptur „Regelrechte Darstellung“, mit falsch eingesetzter Seite.
- Venen-, Steißbein- und AC-Gelenk-Vorlagen behalten einzelne widersprechende Normalsätze.
- „Weichteilschwellung lateral.“ von Hand eingetragen, dann weiter diktiert: wird zu „Ansonsten weichteilschwellung lateral.“

## Stand Übung
Stand 27.12.2026, 05:20: noch nicht in der Übung, dort läuft 3.35.98.
- Freigabe um 02:06 rot, zwei Gründe. (1) 5 veraltete Vergleichstexte zur Wirbelsäule, behoben (2eb4f38). (2) 37 rote Browser-Fälle.
- Die 37 lagen am Prüfwerkzeug, nicht am Programm: Es führte Klicks auf die Vorschlagszeile nicht aus (33 Fälle, auch KE-WEBER-C-DISTANZ-2), gab jedem Fall das Alter 60 und meldete kp-Fälle als rg an.
- Behoben in 258d4df: Klicks werden ausgeführt, Alter je Fall, Vorschlagszeile wird mit dem Soll verglichen. Drei kp-Fälle laufen nicht mehr im Browser, weil kp dort Kompakt sieht; sie bleiben in der EXE-Kette. Programm-Code und Version unverändert.
- Nachgeprüft: Übungsdienst 155/155 KE-Fälle = Soll (ohne Browser); im Browser 69/69 KE-Fälle grün.
- Volle Freigabe samt Einspielen läuft seit 05:15 am Mac (`/tmp/freigabe-3.35.100c.log`), danach Live-Probe, Klick-Probe und Lehrbuch-Status im Folgejob `kaiscribe-klassifikation-erkennen-n1-abschluss2` (ab 07:15).

## Lehrbuch → Regeln (Status `aktiv` erst nach dem Einspielen)
klassifikationen-automatisch-oder-nur-auf-nennung: ke-grundsatz,ke-genant,ke-genant-rueck,ke-meyerding,ke-weber,ke-weber-c-distanz,ke-salter-harris,ke-castellvi,ke-neer,ke-rockwood,ke-ohne,ke-vorschlag-garden,ke-vorschlag-einteilungen,ke-selten-beschreibung,ke-scheuermann

## Abschluss
Die Klassifikation aus der Beschreibung ist noch nicht in der Übung. Dort läuft weiter 3.35.98.
Die erste Prüfung war rot. Es lag am Prüfwerkzeug und an fünf veralteten Vergleichstexten, nicht am Programm. Beides ist behoben, die 69 nachgeprüften Fälle samt Klick auf die Vorschlagszeile sind im Browser grün.
Die volle Prüfung läuft seit 05:15. Ist sie grün, wird 3.35.100 eingespielt, sobald in der Übung 15 Minuten Ruhe ist.
Danach folgt die Klick-Probe in der echten Übung. Ab 07:15 wird nachgesehen, dann kommt die endgültige Meldung.
