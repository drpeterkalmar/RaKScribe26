# Bericht kaiscribe-uebung-ordi-setting-einspielen (09.12.2026, 17:31–~18:10)

## Abschluss
Die Übung zeigt die Fälle jetzt so wie in der Ordination: dasselbe Gerüst (Titel, Messwerte und Sätze aus IB Lab) steht beim Öffnen im Befund, kp in der Kompakt-Ansicht, rg in der vollen.
„Lösung zeigen“ gibt es weiter (auch am Handy), aber ohne Vergleich und ohne Prozentzahl.
Zum Üben bereit: 04.12. (81 Fälle, 19 mit IB-Lab-Gerüst) und 03.12. (102 Fälle, 5 mit IB-Lab-Gerüst); beide Kürzel sehen dieselbe Liste.
Ältere Tage (23.–27.11.) bleiben ohne Gerüst, weil sie vor der Umstellung gespiegelt wurden.

## Was gemacht wurde
- `einspielen` (ohne `--konten`): Kern 1.2.0 → **1.3.0**, alle 7 Versionen (3.33.15–3.33.19, 3.35.0, 3.35.2) neu gebaut; `_ks/kompakt.py` liefert 404.
- 09.12. (18 Fälle), 07.12./05.12./08.12. (leer) zu klein; 04.12. gespiegelt (kp 5 + rg 76 = 81) und zusätzlich 03.12. (kp 58 + rg 44 = 102).
  GERUEST je Tag prog/3.35.0/3.35.2: `fehler` 0, `ibl_neu_fehler` 0; 04.12.: mit_geruest 75, ibl 19, ibl_neu_gerechnet 75; 03.12.: mit_geruest 84, ibl 5, ibl_neu_gerechnet 36. Versionen vor 3.34 nutzen das prog-Gerüst (`geruest_version` = prog).
- Beleg über Tailscale: Kern 1.3.0; kp und rg melden sich an, gleiche Liste (81); je ein HIPPO-Fall mit Gerüst-Satz (ja), `ansicht` kp = kompakt, rg = voll; kein vara/loesung/kuerzel im Fall-JSON; Fälle mit LAMA, FROG, SQUIRREL, HIPPO vorhanden;
  Kopf `X-Uebung-Version` → `geruest_version` 3.35.0 / 3.35.2 / prog (für 3.33.19); Probe-Abgabe ohne `zahlen`, `/api/loesung`: `vergleich` false, Lösung nicht leer.
- Browser lokal (synthetisch, stumm): `e2e_uebung_web.py --probe` und `--probe --handy` → FEHLER 0 (G1, 3, 6, 7, 7b grün). Ein erster Desktop-Lauf brach einmal mit „Element nicht aktiv“ (Klick-Zeitfehler) ab, der Wiederholungslauf war grün.
- Test-Skript-Fix: `e2e_uebung_web.py` las noch die (nicht mehr vorhandene) Ähnlichkeitszahl → `IndexError`; behoben.
- Auffrisch-Lauf: „VERSIONEN aktuell“, AUFFRISCHEN tage=6, keine `GERUEST FEHLER`.
- Screenshots (synthetisch): `docs/einspielen/uebung_ordi_setting/`.
- Auf der VM liegt 1 Probe-Abgabe von kp (Kennzeichen `probe`) am 04.12.

## Offen
- Nichts Blockierendes. 26./27.11. und früher haben kein Gerüst (Senf-Ablage dort vermutlich nicht mehr da).
