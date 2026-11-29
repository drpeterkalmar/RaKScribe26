# Tausch auf KaiScribe 3.33.0 (bzw. 3.32.0) nach Abmeldung der Büro-Sitzung

Vorgeschichte: `BERICHT-KAISCRIBE-LEKTOR-EINSPIELEN-TAUSCH-N2.md`. Voraussetzung: Peter hat die Sitzung `cas` am Büro-PC abgemeldet (Kanban #531, Karte Peter vorort); prüfen per query user / keine KaiScribe-Prozesse.

**Nachtrag 29.11.2026 (kai-sonntag-kaiscribe-n1):** 3.33.0 enthält 3.32.0 (Lektor, Schalter AUS) und dazu #566/#567/#541/#437.
Ist 3.33.0 abgenommen und als Release veröffentlicht (Folgejob `kai-sonntag-kaiscribe-n1-einspielen`, Teil A/B), dann direkt
auf **3.33.0** tauschen: `-Tag 3.33.0 -Sha 268f5adec585ce138b17c48505f15d01abc3c81b3ba890339474e7785f2c0e3e`. Sonst wie unten 3.32.0.
Nur einmal tauschen, nie zurück außer als Rollback.

1. Außerhalb der Ordi-Zeit: `kaiscribe_x_tauschen.ps1 2.1 -Schritt exe -Tag 3.32.0 -Sha a3aeeecea12ea9f4158d3c7272b28fb2fe21ad457f6459a3eb7ecbd14070f206` (EXE liegt geprüft in W\v3.32.0) – bzw. 3.33.0 wie oben. 20 min Ruhe, nichts hart beenden.
2. Wächter wieder da (nach Neuanmeldung/Autostart), .alt melden, RL ohne Fehler.
3. `X:\KaiScribe\Daten\lektor.json` AUS anlegen (`{"befunder": {"kp": false, "rg": false}, "monatsdeckel_usd": 40}`, UTF-8 ohne BOM), Beleg + `[INIT] Lektor:`-Zeile.
4. Optional: Wächter-Stopp-Datei vorschlagen (Tausch-Skript legt Datei, Wächter endet sauber). Hilft erst ab dem Tausch,
   NACH dem der neue Wächter läuft; ist in 3.33.0 noch nicht drin.
