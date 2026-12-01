# Tausch auf KaiScribe 3.33.0 (bzw. 3.32.0) nach Abmeldung der Büro-Sitzung

**ERLEDIGT 01.12.2026 17:43 (kaiscribe-tausch-531-jetzt): Tausch auf 3.33.12** (sha 7c37b972…6292), lektor.json AUS, Wächter 3.33.12 läuft. `BERICHT-KAISCRIBE-TAUSCH-531-JETZT.md`; Kontrolle: `FOLGEJOB-KAISCRIBE-TAUSCH-531-KONTROLLE.md`. Nicht noch einmal tauschen.

Vorgeschichte: `BERICHT-KAISCRIBE-LEKTOR-EINSPIELEN-TAUSCH-N2.md`. Voraussetzung: Peter hat die Sitzung `cas` am Büro-PC abgemeldet (Kanban #531, Karte Peter vorort); prüfen per query user / keine KaiScribe-Prozesse.

**Nachtrag 4 01.12.2026 (sm-waechter-nicht-eingefuegt-n1): Ziel möglichst 3.33.12** (= 3.33.11 Senf-Struktur + SM-Wächter fügt
öfter wirklich ein, `BERICHT-SM-WAECHTER-NICHT-EINGEFUEGT-N1.md`). Ist 3.33.12 vor dem Tauschabend als Release gebaut und am 451898
abgenommen (`FOLGEJOB-KAISCRIBE-SENF-JE-UNTERSUCHUNG-N1-EINSPIELEN.md`, Punkte 2.a–2.h), dann direkt auf 3.33.12 tauschen
(`-Tag 3.33.12 -Sha <aus dem Release>`). Sonst wie Nachtrag 3 auf 3.33.10, und 3.33.12 kommt als nächster eigener Tausch. Nur EINMAL je Abend.
Nach dem Tausch: im Log `Versuch n/10` und, falls ein Einfügen wiederholt wurde, `eingefügt (beim n. Einfügen)` bzw. der Grund
eines Fehlschlags (`Zwischenablage belegt von …` / `Feld schreibgeschützt`). Diese Zahlen kommen in den Bericht.

**Nachtrag 3 30.11.2026 23:30 (kaiscribe-nummern-zeller-n1-abnahme): Ziel ist jetzt 3.33.10** (Release, latest; enthält 3.33.5 + Ergebnis lückenlos + Unklar-Gate): `-Tag 3.33.10 -Sha 0b4e504cc2024ae803e47b4f2a659f813fd7705b8949f1cd395e28c0105c58a7` (56.695.443 B; liegt geprüft in W\v3.33.10). Abnahme 451898 grün (N1 rg/kp, N2, N3; BERICHT-KAISCRIBE-NUMMERN-ZELLER-N1.md). Ablauf sonst wie Nachtrag 2 (Go #531). Nur EINMAL tauschen, direkt auf 3.33.10.

**Nachtrag 2 29.11.2026 21:00 (kai-sonntag-kaiscribe-n2): Ziel ist jetzt 3.33.5** (Release, latest; enthält 3.33.0–3.33.4):
`-Tag 3.33.5 -Sha 891ea2d2809fc30e9808ac76a94b6347321acbab429045a158a4e5d7e9e1d434` (56.896.167 B; liegt geprüft in W\v3.33.5).
Abnahme 451898 grün (BERICHT-KAI-SONNTAG-KAISCRIBE-N2-KOMBI-TITEL.md). Lage 29.11. 20:44: Wächter, Live-KaiScribe, CasMed UND der
Ordi-Hermes-Gateway laufen alle in Sitzung 2 (cas, Mac-RDP), kein Autologon. Peters Bedingung (Go 18:45): ist der Ordi-Hermes in
dieser Sitzung → nicht abmelden. Daher erst nach Peters Go auf Karte #531 (Variante „Ablauf“):
  a. Vorab (Ordi, Sitzung bleibt): Skript + geplante Aufgabe „einmalig“ als cas (läuft ohne Gateway weiter): CasMed sanft schließen
     (Dialog → abbrechen, Ablauf endet ohne Abmelden), `logoff 2`; danach (Aufgabe als SYSTEM bzw. mit UNC \\casmed\casmed$ statt X:)
     Tausch wie im Skript (umbenennen → .alt, neue EXE, SHA-Prüfung), lektor.json AUS, Protokoll nach W\tausch_ablauf.log.
  b. Mac-Peer: `rdp_ordi.sh verbinden cas` (Bericht ergebnis_cas_autologin_neustart_f2_20261114.md) → Autostart: Gateway, Wächter,
     KaiScribe, CAS-Anmeldung, Formatierer. Prüfen: Wächter-PID, KaiScribe 3.33.5, ein Lauf am 451898, Brücke ok.
  c. Klappt b nicht: `-Schritt zurueck` (3.31.0), Wächter starten; geht auch das nicht bis 06:30: Peter (DM) eine Zeile.
  Nur ordifrei (Mo ab 17:30, nie Mo 06:30–17:30). Danach Kanban #566/#567/#437/#527 fertig, #541 Morgenkontrolle (Punkt 5).

**Nachtrag 29.11.2026 (kai-sonntag-kaiscribe-n1):** 3.33.0 enthält 3.32.0 (Lektor, Schalter AUS) und dazu #566/#567/#541/#437.
Ist 3.33.0 abgenommen und als Release veröffentlicht (Folgejob `kai-sonntag-kaiscribe-n1-einspielen`, Teil A/B), dann direkt
auf **3.33.0** tauschen: `-Tag 3.33.0 -Sha 268f5adec585ce138b17c48505f15d01abc3c81b3ba890339474e7785f2c0e3e`. Sonst wie unten 3.32.0.
Nur einmal tauschen, nie zurück außer als Rollback.

1. Außerhalb der Ordi-Zeit: `kaiscribe_x_tauschen.ps1 2.1 -Schritt exe -Tag 3.32.0 -Sha a3aeeecea12ea9f4158d3c7272b28fb2fe21ad457f6459a3eb7ecbd14070f206` (EXE liegt geprüft in W\v3.32.0) – bzw. 3.33.0 wie oben. 20 min Ruhe, nichts hart beenden.
2. Wächter wieder da (nach Neuanmeldung/Autostart), .alt melden, RL ohne Fehler.
3. `X:\KaiScribe\Daten\lektor.json` AUS anlegen (`{"befunder": {"kp": false, "rg": false}, "monatsdeckel_usd": 40}`, UTF-8 ohne BOM), Beleg + `[INIT] Lektor:`-Zeile.
4. Optional: Wächter-Stopp-Datei vorschlagen (Tausch-Skript legt Datei, Wächter endet sauber). Hilft erst ab dem Tausch,
   NACH dem der neue Wächter läuft; ist in 3.33.0 noch nicht drin.
