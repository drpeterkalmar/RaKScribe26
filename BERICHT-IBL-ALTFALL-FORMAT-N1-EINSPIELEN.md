# Bericht ibl-altfall-format-n1-einspielen(-abend) – KaiScribe 3.33.17

- Tag (13:34): Release 3.33.17 grün, SHA256 01a5fb88efdafdba9de552de3147dd9948a2c2dd0759b1b27e686f17c059fe55, 56898487 B. Abnahme am Tag nicht möglich (kein CasMed).
- Abend 20:17–20:23 Abnahme 451898 (Ganzbein-Kürzel uex2, per SELECT gefunden), beide Einträge storniert, nichts vidiert, Testdateien → `.test-ibl-altfall-erledigt`:
  - IA: `IBLABN=ok FALL=IA FASSUNG=ja ALTFALL_LOG=ja GERUEST_LOG=nein LAMA_IM_BEFUND=nein LAMA_IM_BRIEF=nein NEUER_SATZ=nein ABLAGE=ja E2E_EXIT=0`
  - IN: `IBLABN=ok FALL=IN FASSUNG=ja ALTFALL_LOG=nein GERUEST_LOG=ja LAMA_IM_BEFUND=nein LAMA_IM_BRIEF=nein NEUER_SATZ=ja ABLAGE=ja E2E_EXIT=0`
- Tausch X: 20:46–20:47 (Ruhe 23 min), `KS_TAUSCH=ok`, neu SHA 01a5fb88efda, Sicherung `KaiScribe.exe.vor3.33.17-20261204-204627.alt` (Rückweg: `-Schritt zurueck` → 3.33.16).
- Nachweis: Fenstertitel „KaiScribe 3.33.17“, neuer Wächter 3.33.17 (CASWS14/cas, Nachfolger-Umstellung), 0 Traceback. Die RL-Startzeile nennt keine Version; erste `[IBL] Abholer-Fassung`-Zeilen im Betrieb noch offen (Takt mit echten Fällen, morgens prüfen).

## Abschluss
IB-Lab-Vorbefunde von vor den Regeländerungen (z. B. alter LAMA-Text) kommen nicht mehr in den Befund; in der IB-Lab-Zeile steht stattdessen „Altfall“.
Abnahme am Testpatienten bestanden (Altfall und neue Fassung), seit Fr 04.12. 20:47 auf allen PCs live (3.33.17).
