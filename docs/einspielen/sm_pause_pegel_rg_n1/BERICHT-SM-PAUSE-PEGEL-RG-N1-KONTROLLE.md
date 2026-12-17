# Bericht sm-pause-pegel-rg-n1-kontrolle – Ordi-Tag 16.12.2026 (+ 17.12. bis 11:18), nur gelesen

Gelesen am 17.12. um 11:18 über die DEXA-VM (rakauto, `k1.ps1`/`k2.ps1` hier, Auswertung `ana.py`; Rohdaten ohne Befundtexte unter
`~/cj/work/sm-pause-pegel-rg-n1-kontrolle/k1_aus.u8`, `k2_aus.u8`). Nichts geändert, auch die config.ini nicht.

## Vorbedingung – teilweise erfüllt
- Eingespielt wurde **nicht 3.35.23**, sondern 3.35.29 (15.12. 22:25, Job kaiscribe-nur-befund-exe-n1-einspielen), ab 16.12.
  früh als 3.35.30 im Wächter (Startzeilen 07:40 CASWS10, 07:43 RAKCLIENT04/plaza, 07:57 CASWS08), seit 16.12. 21:16 3.35.34
  (Startzeilen 17.12.). Der Code aus 3.35.21/23 (Rauschboden je Diktat) steckt drin: `Stille-Schwelle 0.020 + Rauschboden`.
- **Die Zeile `PEGEL_STILL_rg = 0.035` fehlt**: config.ini unverändert seit 15.12. 20:22 (Hash BA4FBA8166FD, keine PEGEL-Zeile,
  keine Sicherung). Grund: Der Einspiel-Job hat den Nachtrag nur für die EXE umgesetzt („config.ini unverändert“ in seinem Bericht).
- Ausgewertet wurde trotzdem: Der 16.12. zeigt die Rauschboden-Erkennung allein (Schwelle 0,020 für alle). Kein
  Einspiel-Folgejob, weil die Zeile laut den Daten nicht nötig ist (siehe Entscheidung).
- Hinweis: Das rg-Lebenszeichen heißt `CASWS10-cas.json` bzw. `RAKCLIENT04-plaza.json` (beide 3.35.34, läuft).

## Zahlen (je SM-Diktatnummer; Öffnungen inkl. Fortsetzungen)
| Tag | Kürzel | Diktate | Öffnungen | eingefügt (3-s-Kontrolle „steht drin“) | Senf fertig, nie eingefügt | Senf nicht fertig / fehlt |
|---|---|---|---|---|---|---|
| 15.12. (3.35.19) | rg | 44 | 52 | 15 | **5** (Peak 0,030/0,031/0,039 Rauschen; 2× 0,17–0,19 Sprache) | 24 |
| 16.12. (3.35.30) | rg | 17 | 18 | 3 | **0** | 14 (8 nicht fertig, 6 fehlt) |
| 16.12. | kp | 78 | 114 (27 Fortsetzung) | 56 | 2 (Peak 0,035/0,044, Boden noch nicht gemessen) | 20 |
| 17.12. bis 11:18 (3.35.34) | rg | 13 | 15 | 1 | 0 | 12 |
| 17.12. bis 11:18 | kp | 37 | 54 | 30 | 1 | 6 |

Die Zahlen im Auftrag („rg 15 Diktate, 3 eingefügt, 2 nie“) passen nicht zu meiner Zählung im RL für den ganzen 15.12.;
oben steht die eigene Zählung.

**rg-Anteil eingefügt 16.12.: 3 von 17 (18 %), aber 3 von 3, wenn der Senf beim Diktieren fertig war.** Die Pause ist bei rg
kein Hindernis mehr: An keinem rg-Diktat steht „Senf fertig, aber noch nicht eingefügt“, und es gab keine einzige
Meldung „es wird gesprochen“ (am 15.12. noch Peak 0,030–0,039 = Rauschen).
Die fehlenden 14 haben eine andere Ursache: Im Log steht „Senf noch nicht fertig (noch keine Ablage)“ bzw. „kein Senf zum Einfügen
(fehlt)“. Muster: rg-Auftrag in KaiScribe (Nur Befund, „Senf nein“) wird abgebrochen (`fenster_zu`/`knopf`), danach steht
`[SENF] Auftrag zu, Senf noch nicht da` und das SpeechMagic-Diktat hat keine Ablage (RH 004, 015, 016, 043, 094). → Karte **#835** (tun).

## Schwellen (Pause erkannt, 16.12.)
- rg: 3× Peak ≤ 0,005–0,017, Schwelle 0,020, Boden 0,000 (2× noch ohne Boden).
- kp: 61×, Peak ≤ min 0,007 / Median 0,016 / max 0,042; Schwelle 52× 0,020, 9× durch Boden angehoben 0,022–0,040;
  Boden 0,000–0,025 (Median 0,006), 12× noch ohne Boden.

## Pflicht-Sicherheit: keine Einfügung beim Sprechen – erfüllt
- 16.12.: 64 Einfügungen, alle „Feld ≥ 2,1 s unverändert“ (Minimum 2,1 s ≥ RUHE_GLEICH_S 2 s), alle 3-s-Kontrollen „steht drin“
  (0× `NICHT eingefügt`/`nicht mehr im Text` nach 3 s). 17.12.: 36 Einfügungen, gleich.
- Spätere Kontrollen (10/30 s): 9× „Senf weg, Diktat weitergeschrieben (SpeechMagic hat beim Erkennen überschrieben)“ + 1×
  „sonst verändert“, alle kp. Das ist die neue Einteilung seit 15d5982; am 15.12. waren es 23× „Senf weg“ bei 131 Pause-Zeilen,
  jetzt 10 bei 64. Kein Anstieg, und es betrifft das spätere Überschreiben durch SpeechMagic, nicht das Einfügen beim Sprechen.
- Grenzfälle Peak ≤ p > 0,03: rg 0; kp 4 (16.12.) + 1 (17.12.):
  RH 042 0,033 (Feld 9,0 s), RH 071 0,042 (25,0 s), RH 130 0,035 (27,6 s), 17.12. RH 076 0,033 (95,9 s) – unauffällig.
  **RH 121 (16.12. 14:30:21)**: Peak ≤ 0,037 bei angezeigter Schwelle 0,025, Feld 3,2 s, nach 3 s „steht drin“, nach 10 s
  „Diktat weitergeschrieben“. Das ist weit unter Sprachpegel (0,1–0,8) und das Feld blieb 3,2 s ruhig. Nach den Kriterien also
  kein Einfügen beim Sprechen. Auffällig ist nur, dass der Peak über der zuletzt angezeigten Schwelle liegt: Die Schwelle wird mit
  dem Boden laufend neu berechnet, sie war während der Pause höher. Das war auch bei RH 071 so.

## Entscheidung (selbst)
- rg bleibt bei Schwelle 0,020 + Rauschboden, **`PEGEL_STILL_rg` wird nicht gesetzt**. Es gibt keinen rg-Fall mit Senf fertig und
  Pause nicht erkannt, also nichts, was 0,035/0,045 lösen würde. Jede höhere Schwelle wäre nur zusätzliches Risiko. Kein Rückbau
  nötig, weil es keinen Hinweis auf Einfügen beim Sprechen gibt.
- Die < 80 % bei rg kommen von fehlenden Senf-Ablagen → Karte #835 (tun, Frist 22.12.) mit Belegen.
- Kein Einspiel-Folgejob, keine Folgekontrolle der Schwelle.

## Abschluss
Senf im SpeechMagic bei Georg: Seit dem Update kommt der Wächter mit Georgs Grundrauschen zurecht. Am 16.12. blieb kein rg-Diktat mehr hängen, weil die Pause nicht erkannt wurde (15.12. noch 5).
16.12.: rg 3 von 17 Diktaten eingefügt, aber 3 von 3, wenn der Senf beim Diktieren schon fertig war. kp 56 von 78. Kein einziges Mal wurde beim Sprechen eingefügt.
Bei rg fehlt meist noch der Senf selbst (der KaiScribe-Auftrag wurde vorher abgebrochen). Das wird als nächstes behoben (#835). Die Zusatz-Einstellung 0,035 ist nicht nötig und bleibt weg.
