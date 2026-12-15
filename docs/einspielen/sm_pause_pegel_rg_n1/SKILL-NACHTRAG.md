# Nachtrag für Skill rakscribe26-pipeline `references/sm-senf-waechter.md` (beim nächsten Mac-Lauf einfügen)

Ort: Abschnitt „Timing-Falle: Mikrofon-Erkennung“, nach dem Punkt „Inzwischen live: Pausenerkennung über den Aufnahme-Pegel …“.

```
- Ab 3.35.21 (sm-pause-pegel-rg-n1, 15.12.2026, Georg RH 39: Grundrauschen 0,016–0,030 → Diktat 3× geöffnet, nie
  „Pause erkannt“, rg 15.12. nur 3 von 15 eingefügt): Stille-Schwelle einstellbar in X:\KaiScribe\Programm\config.ini
  `PEGEL_STILL` (Standard 0.02) und je Kürzel `PEGEL_STILL_<kürzel>` (rg = 0.035 ab Einspielen), Komma oder Punkt,
  > 0,06 wird gedeckelt. Der Wächter liest die Werte alle 30 s neu (kein Neustart/Tausch nötig; Log
  `[SM] Stille-Schwelle aus config.ini neu: …`, Startzeile nennt `Stille-Schwelle …`).
  Zusätzlich adaptiv je Diktat: Rauschboden = 20.-Perzentil der Peaks der letzten 10 s (ab 6 Messungen);
  still = Peak < max(Schwelle, Rauschboden × 1,6), nie über 0,06. Die zweite Bedingung (Feld ≥ RUHE_GLEICH_S
  unverändert) bleibt Pflicht.
  Log: `Pause erkannt (x s still, Peak ≤ p, Schwelle s, Rauschboden b)` und
  `es wird gesprochen (Peak p, Schwelle s, Rauschboden b)`; `Rauschboden –` = noch < 6 Messungen.
  Auswertung je Kürzel: Anteil `Pause erkannt` an `erkannt`-Zeilen; liegt „gesprochen“-Peak knapp über der Schwelle
  (≤ 0,05) und kommt nie eine Pause → Schwelle des Kürzels in config.ini anheben (max 0,06), nicht im Code.
```
