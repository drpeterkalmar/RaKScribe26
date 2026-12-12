# KaiScribe Teil C (kaiscribe-grundgeruest-bau-c) – 12.12.2026

Bau-Go Georg 12.12. Gilt nur für Kürzel **rg** (kp unverändert). Regeln zentral in `nur_befund_regeln.json` (Abschnitt
`schreibplatz`) und im Regel-Register (10 Schreibplatz-Regeln). Setzt auf Teil A + B auf.

## Gebaut
- §12 Schreibarbeitsplatz der Damen (Logik `source_code/schreibplatz.py`, Übung `Schreibplatz.tsx`):
  Zeile ↔ Ton in beide Richtungen (Wortzeitstempel), Herkunft nur „diktiert“ / „Standard“ (Senf = Standard),
  Sprachbefehle beim Abspielen übersprungen (Tondatei bleibt vollständig), überdiktierte Stellen „ersetzt“,
  Umformuliertes mit Original im Tooltip, gelbe Stellen + Knopf „Rückfrage an Arzt“, Tempo/Tasten, Sperre + Version
  bei Nachdiktat nach EOL, Farben nie nach CAS, SpeechMagic-Rückfall unverändert.
  **Schalter je Arbeitsplatz, Standard AUS** – für die Damen ändert sich nichts, bis Georg die Einschulung freigibt.
- §13 KI-Mithören als stiller Mitlauf: Rechenkern `tools/mithoeren/kern.py` (2. Hören ↔ 1. Transkript vergleichen,
  Damen-Korrekturen EOL → Endfassung, Zuordnung „gefunden/richtig“, Maskieren, Lektor nur auf maskiertem Text,
  Kennzahl + Kosten je Diktat). Kein Ton an Anthropic, kein Gemini.

## Prüfung
- Soll-Fälle je Regel: 5 neue NB-SCHREIB-* (Befundfeld + Schreibplatz wörtlich); Browser-Probe liest den Schreibraum.
- Offline: test_schreibplatz alles grün, test_regel_register 0 Fehler, test_mithoeren 6/6 grün.
- Freigabe-Beleg (freigabe.py mit VM-Gate) für den main-Stand inkl. Teil C: Folgejob `kaiscribe-grundgeruest-bau-c-mitlauf` Punkt 1.

## Spickzettel Schreibplatz (für die Damen, erst nach Einschulung)
| Taste | Wirkung |
|---|---|
| F2 / Fußschalter links | 1,5 s zurück |
| F3 / Fußschalter Mitte | Wiedergabe (halten) |
| F4 / Fußschalter rechts | 3 s vor |
| F7 / F8 | langsamer / schneller (0,6–1,5×) |
| Klick auf Zeile | Ton springt an diese Stelle |
| Knopf „Rückfrage an Arzt“ | gelbe Stelle geht an den Arzt zurück |
Farben: diktiert = gegen den Ton prüfen (nur Sinnfehler), Standard = nur lesen. Fußschalter-Belegung endgültig erst,
wenn der heutige Weg der Damen (CAS → SpeechMagic/Philips) am Schreib-PC belegt ist.

## Noch offen (Folgejob `kaiscribe-grundgeruest-bau-c-mitlauf`)
1. Freigabe-Beleg mit VM-Gate. 2. Mitlauf-Läufer auf der VM + 14 Tage täglich, danach Bericht mit Kennzahl.
3. Lektor für rg einschalten (Deckel 40 $/Monat bleibt), Kosten in den Tagesbericht – im ordifreien Fenster.
4. Ordi-EXE erst nach Georgs Ok aus der Übung (Abnahme 451898, nie vidieren).

## Abschluss
Teil C ist gebaut und liegt in der Übung, nicht in der Ordi.
Schreibplatz für die Damen: Zeile anklicken spielt den Ton dazu, Befehle werden übersprungen, gelbe Stellen mit
„Rückfrage an Arzt“, Tempo F7/F8, vor/zurück F2–F4 bzw. Fußschalter. Er bleibt ausgeschaltet, bis Georg die Einschulung freigibt.
KI-Mithören: Rechenteil fertig und geprüft (6/6). Der zweiwöchige stille Mitlauf startet mit dem Folgeauftrag (ab heute Abend),
dazu wird der Lektor für rg eingeschaltet (Deckel 40 $/Monat bleibt). Ergebnis nach 14 Tagen: wie viele Korrekturen der
Damen die KI gefunden hätte und was das je Diktat kostet.
Prüfungen: 5 neue Soll-Fälle, Schreibplatz- und Regel-Tests grün; der volle Freigabe-Beleg läuft im Folgeauftrag.
👉 Georg: Schreibplatz in der Übung ansehen und Einschulung freigeben, wenn passend.
