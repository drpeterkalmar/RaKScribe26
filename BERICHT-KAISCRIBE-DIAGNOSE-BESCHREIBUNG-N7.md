# Bericht kaiscribe-diagnose-beschreibung-n7 — Stufe 5 „selbst üben bis stimmig“ (Fixes + Gutachter g3)

Arbeitsdateien: `~/cj/work/kaiscribe-diagnose-beschreibung-n7/` (Hetzner): feste Runden `r30…r33_fest.json`,
Gutachter `g3.json` (= `g3_t1` + `g3_t2`, `--alt g2.json` aus n6), Soll-Kandidaten `soll_neu_n7*.json`, Hilfen runde.sh/eins.sh/diff.py/zeig.py/gates.sh.

## Runden

| Runde | Was | Ergebnis |
|---|---|---|
| r30–r33 | feste Runden nach den Fixes | fest grün 326/326, fest rot 0, 2 begründet (§15 Nerv) |
| g3 | Gutachter nur geänderte Texte (Rest aus g2) | **253/326 stimmig = 78 %** (vorher 241), fest rot 0 |

g2 → g3: 12 Fälle „nicht stimmig“ → „stimmig“ (u. a. RH127, RH90, RH44, RH68, RH18 24.11., RH22 kp 14.12.), **keiner umgekehrt**.
Hauptfehler g3: widerspruch 53, format 28, abschnitt 20, fehlt 8, erfunden 7, beschreibung 6, seite 1.

## Erledigt (auf main: 389215c, 525b223)

- Nur-Befund-Diktat über mehrere Untersuchungen ohne Titel: „(Ansonsten) unauffälliger Befund.“ schließt eine Untersuchung ab,
  nächster Befund → nächste leere Untersuchung; rein sonographische Befunde → Sonographie.
- Röntgen-Widersprüche: nicht-dislozierte Fraktur ↔ Kortikalis-Normalsatz, Gelenkflächen-Stufe ↔ Gelenkflächen-Normalsatz,
  HWS-Schwesterabschnitt, Neuroforamen → Schrägaufnahmen.
- K&L-Standardsatz mit Seite/Kompartiment/Gelenk; Schluckakt-Befunde ersetzen Normalsätze; DEXA-Ergebnis im Kombi-Röntgen nur als Schluss-Teil.
- Soll-Fälle NB-N7-* + Fixtures; kp-Soll-Fälle grün.

## Offen → n8 (noch nicht stimmig aus der Zielliste)

- RH114 24.11. (Knie-Sono ohne Titel → generische Sonographie + Flüssigkeits-Normalsatz), RH132 24.11. (Lymphknoten ↔ „keine Raumforderung“),
  RH66 23.11. (Hand: DIP/IP-Arthrose, Erosion ↔ „Gelenkspalten normal weit“).
- RH92 23.11. (Neuroforamen-Satz im falschen Teil; Osteochondrose ↔ Normalsatz), RH60 23.11. (Hüfte beidseits/TEP links doppelt),
  RH88 23.11. (K&L-Grad erfunden, Coxarthrose re fehlt), RH94 23.11. (hochgradig → mäßiggradig).
- Weichteil-Normalsatz neben Weichteilbefund: RH140 23.11. (Gefäßsklerose), RH88 kp 03.12. (Tendinosis calcarea), RH22 kp 24.11. (Hämatom).
- Mammo „Sonst …“/fehlender Sono-Teil (RH140 03.12., RH94 04.12.) – §14, nur auf Georgs Wunsch.
- Gutachter erst nach 2–3 Fix-Runden wieder (`--alt g3.json`).

## Abschluss

Die Übung ist weiter: Der Prüfarzt (KI-Gutachter) findet jetzt 253 von 326 Befunden stimmig (78 %, vorher 241).
12 Befunde sind neu stimmig, keiner ist schlechter geworden. Feste Regelverstöße: weiterhin 0.
Neu: Diktate über mehrere Untersuchungen ohne Titel, Röntgen-Widersprüche bei Frakturen, Arthrose-Sätze mit Seite und Gelenk,
Schluckakt und DEXA im Hüftröntgen. Die Änderungen sind auf main und gehen mit dem nächsten Einspielen mit.
Offen für n8: etwa 10 Befunde aus der Zielliste (v. a. Normalsätze neben Weichteil- und Handbefunden, Knie-Ultraschall ohne Titel).
