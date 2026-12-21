# kaiscribe-kp-evolution-kontrolle (Mo 21.12.2026 15:00–15:15, Hetzner, nur lesen)

Brief `FOLGEJOB-KAISCRIBE-KP-EVOLUTION-KONTROLLE.md` + NACHTRAG n5 (Abschnitt auch in
`BERICHT-KAISCRIBE-DIAGNOSE-BESCHREIBUNG-N5-FREIGABE-MAC.md`). Nichts eingespielt, nichts getauscht, kein CAS, keine Klicks.

## 1. Lage X: – 3.35.73 (≥ 3.35.61 und ≥ 3.35.62)
`vm_tausch.py lage` 15:02: `X:\KaiScribe\Programm\KaiScribe.exe` 57 949 983 B, 21.12. 05:02, sha 062e08b54a33.
Wächter CASWS08/CASWS10/RAKCLIENT04 = 3.35.73 (laufen), CASWS14 3.35.15 beendet (seit ~9 Tagen).
Tausch-Verlauf (Sicherungen): erstmals ≥ 3.35.61 am 19.12. 21:01 (`vor3.35.67`), danach 3.35.69/70/72, heute 05:04 3.35.73.

## 2. Echter kp-Fall seit dem Tausch – keiner
Lesewerkzeug `probe/kpk_lesen.py` / `kpk_lage2.py` über `tools/vm/x_lauf_hetzner.py` (nur Zähler):
- Lauf-Dateien mit KaiScribe ≥ 3.35.61: **67** (kp 20, rg 47) – **alle vom Prüf-PC DEXA, Maske `nur_befund`**
  (Proben/Übungsläufe der Freigabe-Jobs), **0 aus der Ordi**.
- Letzter echter kp-Lauf im KaiScribe-Fenster: 12.12. (CASWS14, 14 Läufe); dessen Wächter ist seit ~9 Tagen beendet.
  Letzter echter rg-Lauf: 18.12. (CASWS10, 3.35.56).
- `rakscribe.log` heute: 987 Zeilen, nur `[SM]` (Wächter); `[KOMPAKT]` seit 18.12.: 1× „Ansicht: Kompakt“ am 18.12. (X: damals
  3.35.56, kein Vorschlag), seither 0. Traceback seit 18.12.: **0**.
- → Kompakt-Fenster gezeigt / Ergebnis je Untersuchung am echten Fall: **nicht prüfbar** (kein Fall).
- Nur als Hinweis (DEXA-Proben, keine echten Fälle): 20 kp-Läufe 3.35.61–66, Ergebnis-Abschnitte = Untersuchungen in 20/20
  (5× zwei Untersuchungen mit je eigenem `## Ergebnis`, 15× eine), 0 Traceback.

## 3. kp-Messung (`kp_mess.py`, VM `C:\RaK\tmp\kpevo`, Übungstage 14.–18.12.)
Übungs-Spiegel reicht nur bis 18.12. (danach kein kp-Tag) → „nachher“ an echten Fällen nach dem Tausch gibt es noch nicht.
Messung vorher 3.35.60 / nachher Kompakt-Kette (Paket neu), gegen Peters vidierten Befund, 269 kp-Fälle:

| | vorher (3.35.60) | nachher (Kette) |
|---|---|---|
| Ähnlichkeit Mittel | 32,8 % | 32,8 % |
| davon Mehrfach-Fälle (51) | 27,5 % | 27,5 % |
| ≥ 90 % / ≥ 80 % | 5 / 19 | 5 / 19 |
| Vorschlag geändert | – | 0 / 269 |

Erwartungsgemäß gleich: die Kette ändert, wie das **Diktat** eingearbeitet wird, nicht den Vorschlag vor dem Diktat, den die
Messung vergleicht. Die eigentliche Wirkung zeigt erst ein echter kp-Fall mit Diktat. Struktur der vidierten Mehrfach-Fälle
(ohne Mammo, 50): 27× kein Ergebnis-Abschnitt, 12× einer, 10× je Untersuchung einer.

## 4. Auffälliges / Rückweg
Nichts Auffälliges (kein Fehler, kein zusammengelegtes Ergebnis – mangels Fall aber auch kein Beleg).
Rückweg bleibt nur Vorschlag (neue Version/Freigabe nötig): `nur_befund_regeln.json` `kompakt_kette.kuerzel = []`,
kp aus `ergebnis_je_untersuchung`/`tagesliste_ordi`. Nicht eingespielt.

## 5. Nachtrag n5 (rg, ≥ 3.35.62)
Siehe `BERICHT-KAISCRIBE-DIAGNOSE-BESCHREIBUNG-N5-FREIGABE-MAC.md` Abschnitt n5: 0 echte rg-Läufe seit dem Tausch.

## Offen
Karte **#888** (wartet): beim ersten echten kp-/rg-Lauf aus der Ordi nachkontrollieren (`probe/kpk_lesen.py 2026-12-19`,
DEXA wird herausgefiltert). Lesewerkzeuge: `docs/einspielen/kp_evolution_einspielen/probe/kpk_*.py`,
Kopie `~/cj/work/kaiscribe-kp-evolution-kontrolle/vm/`.

## Abschluss
Auf X: läuft jetzt KaiScribe 3.35.73 (seit heute 05:04), die kp-Kompakt-Kette ist also drin.
Seit dem Tausch gab es aber noch keinen echten kp-Fall im KaiScribe-Fenster: alle 67 neuen Läufe sind Prüfläufe vom Prüf-PC.
kp hat das KaiScribe-Fenster zuletzt am 12.12. benutzt; auch rg hat seit dem Tausch keinen Befund damit gemacht.
Fehler im Protokoll seither: 0.
Die Übungs-Messung an 269 kp-Fällen zeigt vorher und nachher gleich 32,8 %, weil die Kette erst beim Diktieren wirkt.
Die echte Kontrolle folgt beim ersten kp-Fall aus der Ordi (Karte #888).
