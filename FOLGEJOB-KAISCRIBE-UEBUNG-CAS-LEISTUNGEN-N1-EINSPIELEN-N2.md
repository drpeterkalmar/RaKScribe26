# kaiscribe-uebung-cas-leistungen-n1-einspielen-n2 – EXE 3.35.8 auf X: tauschen + Übung „Heute live“ = 3.35.8

Folge von `kaiscribe-uebung-cas-leistungen-n1-einspielen` (Fr 11.12.2026). Bericht: `BERICHT-KAISCRIBE-UEBUNG-CAS-LEISTUNGEN-N1-EINSPIELEN.md`.
Erledigt: Release 3.35.8 (Latest, UI-Test grün, KaiScribe.exe 57.051.755 B, SHA256 `fbd802909ed226c3b9bcfa7258d1f28f1612069e36c3dbb39a24ef59ffbd45d1`),
Gast-Abnahme am 451898 grün (W0–W2 + S1, 4 Einträge storniert, 0 vidiert). Übungsdienst: „Morgen“ = 3.35.8 schon eingespielt.
Offen: der Tausch. `kaiscribe_x_tauschen.ps1` 2.1 sperrt Mo–Fr 06:30–20:10 (ohne `-Trotzdem` auf Peters Wort) – „Fr ab 13:30“ gilt nur für Tests/Bau, nicht für den Tausch.
**Frühestens Fr 11.12. 20:15**, sonst Wochenende/Mo–Do ab 20:15. Kein `-Trotzdem`.

1. Ordi-Hermes-Auftrag `docs/einspielen/uebung_cas_leistungen_n1/a2_auftrag.txt` (Tausch, Start prüfen, Wächter). Die Datei ist schon fertig (Fr-Text „nachmittags“ anpassen,
   Zeitangabe „Fr ab 13:30“ streichen). Senden mit `python3 run.py a2` aus einer Kopie des Ordners (Idempotenzschlüssel `ks358-a2` → für Wiederholung ändern, z. B. `ks358-a2b`).
   Vorher kurz Lage: ist die X:-EXE noch 3.35.7 (babd5562c882)? Dann tauschen. Ist sie schon 3.35.8: nur die Lage belegen.
   Abnahme muss nicht wiederholt werden (gleiche SHA). `X:\RaKScribe\rakscribe26.exe` gibt es nicht mehr (nur `KaiScribe.exe`); Rückweg `.alt`.
2. Danach Übung nachziehen: `lauf kaiscribe_uebung_auffrischen.sh` (Mac-Werkbank) bzw. `vm_uebung.py auffrischen --ohne-spiegel` aus frischer Arbeitskopie von origin/main.
   Beleg: `curl --resolve dexa.taild969f0.ts.net:8555:100.76.169.124 https://dexa.taild969f0.ts.net:8555/api/status` → `versionen.live` = 3.35.8.
3. Wenn möglich `tools/uebung/e2e_uebung_web.py --probe` (stumm, synthetisch) gegen 3.35.8.
4. Meldung (≤ 5 Zeilen) an Georg: Ordi-EXE 3.35.8 live seit …, Testpatient grün, Übung „Heute live“ = 3.35.8. Release ist schon „Latest“.
