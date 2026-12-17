# Bericht kaiscribe-diagnose-beschreibung-n3 – Stufe 5 „selbst üben bis stimmig“ (Stand 17.12.2026 ~20:00)

Werkzeug: `tools/uebung/selbst_ueben.py` (Nur-Befund-Weg mit derselben Logik wie EXE/Übung, Diagnose → Beschreibung über
llm_anbieter, maskiert; Gutachter Claude Opus nur auf maskiertem Text). Fälle: 813 Übungsfälle (rg + kp, Übungsdienst-Daten,
anonymisiert; Datei außerhalb des Repos: `~/cj/work/kaiscribe-diagnose-beschreibung-n3/daten/faelle.json`).
Davon prüfbar 258 (277 ohne Ergebnis, 274 Mammo/DEXA eigener Weg, 4 ohne Vorlage).

## Kurzstand je Runde

| Runde | fest grün / rot | Gutachter stimmig / nicht | Hauptfehler |
|---|---|---|---|
| r0 (vorher) | 73 / 463 | – | Ergebnispunkt fehlt 581, Diktat verloren 316, „unauffällig“ neben Pathologie 239 |
| r5 | 225 / 33 | – | Ergebnispunkt fehlt 15, „unauffällig“ neben Pathologie 10 |
| r6 | 216 / 42 (inkl. KI) | 147 / 111 | Widerspruch Normalsatz↔Diagnose, Format, Abschnitt |
| r9 | 227 / 31 | 182 / 76 | Widerspruch 67, Format 47, Abschnitt 39 |
| r10 | 227 / 31 | 178 / 80 | Widerspruch 68, Format 43, Abschnitt 37 |
| r11 (nur fest) | 234 / 24 | – | Ergebnispunkt fehlt 6, Weichteilsatz am Ende 6, Diktat verloren 5, doppelt 5 |

Ziel (0 Regelverstöße, Gutachter ≥ 98 % stimmig) ist **nicht erreicht**: Gutachter 69 % stimmig (r6: 57 %).
Rundendateien: `~/cj/work/kaiscribe-diagnose-beschreibung-n3/r*.json`, Gutachter-Fehler `r*_gutachter.tsv`.

## Was eingebaut ist (alles im Nur-Befund-Weg = Standard rg, kp aus)
Widerspruchstabelle Nur-Befund (Mineralgehalt, Reflux, Lymphknoten, Erguss, AC, Ulna, Hallux, Pfannendach, Facetten, IMT,
Divertikel, CHE …), Sono-Allgemeinsatz → diktierter Satz (danach „Ansonsten …“ statt Doppel-Normalsatz), Organ-Normalsatz
ersetzt, TEP ersetzt Nativ-Gelenk-Normalsätze, „…frei“-Wörter (z. B. konkrementfrei) nicht als Pathologie, Satzende nach
Einheit/römischer Zahl, „Zweitens“ nach „mm.“/„I.“, nicht zuordenbarer Satz geht nie verloren, Nervensono-Ergebnis ohne
fremden Nerv. Regel `nb-selbst-ueben-1712` + Soll-Fälle NB-N3-* im Regel-Register.
Tests: CI-Liste (Fake-Tk, Hetzner) 127/127 grün nach Rebase auf main bc6ec89.

## Vorher/Nachher (r6 → r10, maskiert)
1. Sono Hals, Diktat „semisuspekte Lymphknoten rechts cervical“: vorher „Sonomorphologisch unauffällige Verhältnisse …“ +
   Diagnose → nachher diktierter Befundsatz statt Allgemeinsatz, Ergebnis 1./2. Punkt wie diktiert.
2. Vorfuß, Diktat „Hallux valgus, Metatarsus primus varus, erosiv-arthrotisch“: vorher „Mineralgehalt … regelrecht,
   Konturen glatt“ → nachher Hallux-Satz an Stelle des Normalsatzes.
3. Wirbelsäule, Diktat „Knochendichtescreening auffällig“: vorher dreimal „Mineralgehalt unauffällig“ + Empfehlung als
   Ergebnispunkt → nachher Normalsätze ersetzt, Empfehlung kein eigener Punkt.
4. Wirbelsäule + Becken, gleiches Diktat: auch Becken-Mineralgehalt-Satz entfernt.
(34 Fälle wechselten von „nicht stimmig“ auf „stimmig“; ein 5. Beispiel aus Kostengründen nicht mehr ausgewertet.)

## Offen (Folgeauftrag kaiscribe-diagnose-beschreibung-n4)
- Gutachter-Hauptfehler: Widerspruch Normalsatz↔Diagnose (68), Format (43), Abschnitt (37), fehlt (19).
- feste Restfehler 24 (Phlebo 4, Röntgen 9, Sono 11), KI verworfen 11.
- Neue Runden mit Gutachter kosten ~1,5 $ je Runde (r10: 424 Aufrufe bisher gesamt 6,5 $).

## Abschluss
Stufe 5 „selbst üben“: 813 Übungsfälle durchgespielt, davon 258 prüfbar (Mammo/DEXA eigener Weg).
Feste Regelprüfung: vorher 463 Fälle mit Fehler, jetzt 24.
Gutachter (KI liest jeden Befund gegen): vorher 147 von 258 stimmig, jetzt 178 (69 %). Ziel 98 % noch nicht erreicht.
Häufigste Restfehler: Normalsatz passt nicht zur Diagnose, Formatierung, falscher Abschnitt.
Alle Verbesserungen sind im Nur-Befund-Weg (Georg an, Peter aus) und gehen mit der nächsten Version in die Übung „Morgen“.
Ordi erst nach Georgs Ok aus der Übung. Weiterüben läuft in der nächsten Nacht als Folgeauftrag.
