# Einspielen 3.35.85 bis 3.35.89 (Stand 26.12.2026, 03:10)

Deckt alle drei Folgeaufträge ab (Regionswort, Vorschlag einarbeiten, Wortlautliste). **Übung live, Ordi noch nicht.**

## Erledigt
- **Freigabe 3.35.89** grün (`docs/freigabe/3.35.89.md`), Windows-EXE und UI-Test grün, Release „Latest“.
- **Übung** (VM) auf 3.35.89. Vorher/nachher: 176 von 176 gesicherten Dateien (Abgaben, Korrekturen, Wortlaut, Wahl) bitgleich.
  Sicherungen: `C:\RaK\kaiscribe_uebung\sicherung\vorher-20261225-33589`, `C:\RaK\einrichtung\uebung\sicherung_20261226_0248`.
- **Browser** (lokale Testbasis, PC und Handygröße): Wortlautliste `e2e_wortlaut_web.py` grün; „einarbeiten“ je Punkt, „✓ eingearbeitet“,
  „Rückgängig“, „alle einarbeiten“ = Soll (`docs/einspielen/regionswort_einspielen/probe/knoepfe.py`).
- **EXE 3.35.89 mit echter KI in der VM** (`…/vm_ergebnis/3.35.89*.json`, keine Fehler): RH23, RH3, RH11 wie im Bericht;
  Coxarthrose ohne „Ist im Normbereich.“; BWS-Ergebnis nur Skoliose; RH1 übernehmen, einarbeiten (Sprache, Leiste), Rückgängig;
  Retrolisthese ohne „Stellung zueinander“; kp wortgleich mit 3.35.84. Der erste Lauf von RH1-einarbeiten las zu früh ab (noch 1:1),
  der zweite (`_teil.json`) zeigt den eingearbeiteten Befund.

## Offen
- **Tausch auf X:** zweimal `KS_TAUSCH=belegt` (03:00, 03:02). X: hat weiter 3.35.84 (sha 836ee5ef7bf0). Am CASWS14 läuft der Wächter
  3.35.84 aus der X:-Datei. Nichts beendet, nichts verändert.
- **Abnahme am Testpatienten 451898 in der Ordi** nach dem Tausch (bisher nur VM, ohne CAS).
- Nicht gemacht: 5 zusätzliche Vorschläge über das ganze Diktat (kein fertiges Werkzeug); nicht eigens geprüft, dass eine
  bestätigte Wortlaut-Wahl auch mit „ganzem Diktat“ greift.
- 👉 KaiScribe am Büro-PC CASWS14 beenden bzw. den PC neu anmelden/herunterfahren, bis 27.12.
