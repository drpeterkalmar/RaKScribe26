# kaiscribe-vorbefund-datum-mammo-n1-einspielen – KaiScribe 3.35.9 abnehmen, auf X: tauschen, Übung nachziehen

Folge von `kaiscribe-vorbefund-datum-mammo-n1` (Fr 11.12.2026, Georg: Datum der Voruntersuchung automatisch + Mammo aus dem
Vorbefund). Bericht: `BERICHT-KAISCRIBE-VORBEFUND-DATUM-MAMMO-N1.md`. Startet erst NACH
`kaiscribe-uebung-cas-leistungen-n1-einspielen-n2` (3.35.8-Tausch) – dessen Ergebnis nicht überschreiben, nur darauf aufbauen.

Stand: main f2a143f = **3.35.9**, CI grün, Release **3.35.9** (bewusst NICHT „Latest“ – „Latest“ steht wieder auf 3.35.8,
damit n2 und die Übung „Heute live“ heute Abend 3.35.8 sehen): KaiScribe.exe 57.072.342 B,
SHA256 `f59681843168c23f0f5a8a16153b7bbb4bd24a890a732b8116db709a7514df00` (Windows UI-Test siehe Bericht).
Neu in 3.35.9: `source_code/voruntersuchung.py` (nach der KI), `pipeline._vorbefund`, EXE reicht den CAS-Auftrag durch,
Mammo+diktierte Sono ohne falsche „Mammasonographie … nicht diktiert“-Zeile, Übungsdienst gibt Vorbefund + Kürzel.

## 1. Lage
- n2 fertig? `claude_job.py status | grep einspielen-n2` → done. Steht X: auf 3.35.8 (`fbd802909ed2…`)? Wenn n2 rot/nicht
  getauscht hat: X: steht noch auf 3.35.7 → trotzdem direkt auf 3.35.9 tauschen (3.35.9 enthält 3.35.8), das im Bericht sagen.
- Tausch nur Mo–Fr ab 20:15 bzw. am Wochenende (`kaiscribe_x_tauschen.ps1` 2.1, kein `-Trotzdem`).

## 2. Abnahme am Büro-PC, Testpatient 451898 (nie vidieren), wie 3.35.8
Vorlage: `docs/einspielen/uebung_cas_leistungen_n1/` (a1 = Gast-Abnahme, a2 = Tausch, `run.py`) → Kopie nach
`docs/einspielen/vorbefund_datum_mammo_n1/`, Version/SHA/URL auf 3.35.9 ändern, Idempotenzschlüssel `ks359-a1`/`ks359-a2`.
- Fälle `tools/buero/abend_abnahme.py`: **W0 W1 W2 S1 V1** (V1 neu: „Halswirbelsäule in zwei Ebenen. Unverändert zur
  Voruntersuchung Osteochondrose C5/6.“). Vorher `bruecke --test-db <Nr>` bzw. das Brücken-Log `[kontext] … Vorbefund …`
  des V1-Laufs lesen (nur ja/nein + Datum, kein Text): hat der Testpatient einen HWS-Vorbefund, MUSS im Brief
  „Voruntersuchung vom <dieses Datum>“ stehen; ohne Vorbefund darf KEIN Datum stehen und das KaiScribe-Log zeigt
  `[VORBEFUND] … Prüfzeile(n) Datum`. Beides ist grün, ein anderes Datum ist rot.
- 0 Traceback, Einträge stornieren, 0 vidiert, X: unverändert.

## 3. Tausch (ab 20:15) und Wächter – wie a2 von 3.35.8, nur Tag 3.35.9 / SHA oben.
Erst NACH erfolgreichem Tausch: `gh release edit 3.35.9 --repo drpeterkalmar/RaKScribe26 --latest` (Übung „Heute live“ folgt
„Latest“). Tausch rot/gesperrt → „Latest“ bleibt 3.35.8, Übung „Morgen“ = 3.35.9.

## 4. Übung
- `vm_uebung.py auffrischen --ohne-spiegel` aus frischer Arbeitskopie von origin/main (bzw. `kaiscribe_uebung_auffrischen.sh`).
  Beleg `/api/status`: `versionen.live` = 3.35.9 (nach dem Tausch), sonst „Morgen“ = 3.35.9.
  Der Übungsdienst selbst (`tools/uebung/uebung_dienst.py`, liest jetzt `haus.json` → Vorbefund des Falls) muss mit
  neu gestartet werden – prüfen, dass `/api/befund` den Vorbefund nutzt.
- **Georgs Fall nachstellen: Tag 09.12., RH1 (rg, Mammo-Screening + US, Vorbefund 05.12.2024), Text-Diktat** – eigener
  Text, z. B. „Mammographie und Sonographie. Im Vergleich zur Voruntersuchung Befundänderung. Sonographie rechts bei
  10 Uhr neue einfache Zyste 5 mm. BI-RADS 2.“ (mit `e2e_uebung_web.py --url … --kuerzel rg --tag 20261209 --faelle 1
  --kennzeichnen`; kann das Skript keinen eigenen Diktattext, Option `--diktat` ergänzen). Prüfen und nur ja/nein
  berichten (keine Fallinhalte): Datum „05.12.2024“ beim Vergleich, Mammographie-/Inspektionsteil aus dem Vorbefund (nicht
  der Normaltext „Symmetrisches Drüsenparenchym …“), Sono-Satz aus dem Diktat, rote Zeile „… Vorbefund vom 05.12.2024
  übernommen … – bitte prüfen“, keine Zeile „Mammasonographie … nicht diktiert“, kein Gruß/Befunder im Text.
  Gibt es in RH1 doch keinen Mammo-Vorbefund im Übungsfall (haus.json), das so berichten (dann kommt die Prüfzeile Datum).
- `e2e_uebung_web.py --probe` (stumm, synthetisch) gegen 3.35.9.

## 5. Abschluss (≤ 10 Zeilen, an Georg, ohne Patientendaten)
Version 3.35.9 live seit …, was neu ist (Datum der Voruntersuchung bei allen Untersuchungen; Mammo: Vorbefund als
Ausgangstext, nur Diktiertes ersetzt, rot „bitte prüfen“), was er in der Übung wählen muss (rg: „Heute live“ = 3.35.9;
falls noch nicht getauscht: ☰ → Version → „Morgen 3.35.9“), Grenze: bei mehreren Untersuchungen in einem Diktat bekommt
nur die mit dem Vorbefund das Datum, die anderen eine rote Prüfzeile (Kanban #770).
Peter (kp): Mammo-Maske unverändert, nur das Datum kommt jetzt auch im freien Diktat.
