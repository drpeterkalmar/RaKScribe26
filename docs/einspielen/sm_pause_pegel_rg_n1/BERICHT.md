# Bericht sm-pause-pegel-rg-n1 – Teil 1 (Bau), 15.12.2026

## Ursache
Georgs Grundrauschen am SpeechMike (RAKCLIENT04) liegt bei Peak 0,016–0,030 und damit um die feste Stille-Schwelle
`PEGEL_STILL = 0.02` (sm_einfuegen.py). Jede Messung ≥ 0,02 setzt die 2-s-Pause zurück → „es wird gesprochen (Peak 0.030)“
bei jedem Öffnen, nie „Pause erkannt“ (RH 39: 3× geöffnet, 1:40 min ohne Pause). Offline nachgestellt
(test_sm_einfuegen: „RH 39 nachgestellt, alte feste Schwelle“ → 100 s nie eingefügt).

## Änderung (3.35.21, mit Fix in 3.35.23 – enthält 3.35.20 Nur-Befund und 3.35.22 Phlebo)
- config.ini `PEGEL_STILL` (Standard 0.02) und je Kürzel `PEGEL_STILL_<kürzel>` (Komma/Punkt, > 0,06 gedeckelt, Unsinn
  ignoriert mit Warnung). Der Wächter liest die Werte alle 30 s neu aus `X:\KaiScribe\Programm\config.ini` → wirkt ohne
  EXE-Tausch und ohne Neustart; Log `[SM] Stille-Schwelle aus config.ini neu: …`, Startzeile `Stille-Schwelle 0.020, rg 0.035 + Rauschboden`.
- Adaptiv je Diktat: Rauschboden = 20.-Perzentil der Peaks der letzten 10 s (ab 6 Messungen); still = Peak <
  max(Schwelle, Boden × 1,6), höchstens 0,06. Feld ≥ RUHE_GLEICH_S unverändert bleibt Pflicht (unverändert).
- Log: `Pause erkannt (x s still, Peak ≤ p, Schwelle s, Rauschboden b)`, `es wird gesprochen (Peak p, Schwelle s, Rauschboden b)`.
- Commits 80f03e9 (Code), cdf59cf (Startzeile robust – CI test_sm_waechter_bleibt war auf 3.35.21 rot), Versionen 84bd1a3/0aeb289.

## Tests
- test_sm_einfuegen: 17 neue Prüfungen (Perzentil, Schwellen-Formel/Deckel, config-Parsing, RH 39 alt vs. neu, nur adaptiv,
  je Kürzel, 60 s Sprechen mit Lücken nie eingefügt, Pause nach Sprechen, Rauschen 0,07 nie, Neu-Lesen ohne Neustart).
- Lokal grün: 23 betroffene Offline-Tests (sm_*, senf_*, config, autostart, stt, lektor, uebung …).
  test_ibl_altfall ist schon auf main rot (Gerüst RH 159, nicht in CI, unabhängig).
- GitHub 0aeb289: Tests 49510760646 grün, Build 49510782994 grün, Windows-UI-Test 49511208212 grün.
- Release **3.35.23** (Vorabversion, latest bleibt 3.35.20): 57 333 952 Bytes,
  SHA256 a68d98e43e92004f6220a6ef0a2603575db5e3e763e9d94990e3eece939fd0b0. (3.35.21 ebenfalls Vorabversion, nicht einspielen.)

## Teil 2 (gebündelt, kein eigener Einspiel-Job)
Nachtrag an `kaiscribe-nur-befund-exe-n1-einspielen` (heute ab 17:35): 3.35.23 statt 3.35.20 einspielen, in
`X:\KaiScribe\Programm\config.ini` Zeile `PEGEL_STILL_rg = 0.035` (Sicherung, kp unverändert), Startzeile/Lebenszeichen prüfen.
Rückweg: Zeile löschen (wirkt binnen 30 s) bzw. Tausch auf 3.35.19.
Kontrolle nach 1 Ordi-Tag: Job `sm-pause-pegel-rg-n1-kontrolle` (16.12. ab 17:35, nach dem Einspiel-Job, Brief
FOLGEJOB-SM-PAUSE-PEGEL-RG-N1-KONTROLLE.md): Anteil eingefügt je Kürzel, keine Einfügung im Sprechen, Meldung ≤ 3 Zeilen in RaK Senf.

## Offen
- Skill-Referenz `rakscribe26-pipeline/references/sm-senf-waechter.md`: Text liegt in SKILL-NACHTRAG.md, am Hetzner nur
  Lesespiegel → beim nächsten Mac-Lauf einfügen.
- Kein Beleg am Büro-PC/Befund-PC in Teil 1 (Queue-Regel); 15.12.-Zahlen stammen aus dem Auftrag.

## Abschluss
Die Pausenerkennung im SpeechMagic-Fenster ist repariert und gebaut (KaiScribe 3.35.23, alle Tests grün).
Georgs Grundrauschen (bis 0,03) lag über der festen Schwelle 0,02 – darum kam der Senf heute nur in 3 von 15 Diktaten.
Neu: Schwelle je Arzt einstellbar (Georg 0,035) und der Wächter misst das Rauschen in jedem Diktat selbst.
Eingespielt wird heute Abend zusammen mit dem Nur-Befund-Update; morgen Abend kommt die Auswertung nach einem Ordi-Tag.
