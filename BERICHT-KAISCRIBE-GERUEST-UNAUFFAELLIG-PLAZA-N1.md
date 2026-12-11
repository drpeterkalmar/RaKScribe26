# Bericht kaiscribe-geruest-unauffaellig-plaza-n1 (11.12.2026)

## Was gebaut ist (Phase 1, EXE-Kette, in main)
- **Gerüst beim Öffnen:** CAS-Diktat öffnen → rechts stehen alle Untersuchungen mit Langform-Titel + Normaltext,
  IB-Lab-Werte und Vorbefund wie nach einem Diktat, Ergebnis (b) nummeriert (bei einer Untersuchung ohne Nummer).
  Eingesetzter Text grau hinterlegt (nur Anzeige, nach CAS ohne Markierung). Mammo ausgenommen, DEXA unberührt.
- **Live-Check (Nachtrag Georg 18:21):** beim Diktieren links ändert sich rechts der betroffene Abschnitt nach
  Satzende/Pause (entprellt 1,5 s), diktierte Sätze farbig, Rest bleibt grau; lokal, KEIN Modellaufruf.
  Hand-Eingriffe rechts bleiben (bestehende Einfügen/Überschreiben-Regel).
- **Sprachbefehle** (Hörfehler-tolerant): „Alles unauffällig“ (opt. Seite), „<Region>: … Rest unauffällig“,
  „<Region> nicht durchgeführt“ (Abschnitt entfällt, Zeile auf Team-Tagesliste `X:\KaiScribe\Daten\team`: Leistung stornieren).
- **KI widerspricht „unauffällig“** (LAMA Varus/Valgus ≥5 mm, BLD ≥10 mm, …) → genau eine Zeile „<Modul>: <Wert> – bitte prüfen“.
- Hinweise stehen in der Hinweisleiste, nie im Text nach CAS. Rollback: `config.ini GERUEST_AUS = alle` (oder Kürzel).
- Code: `source_code/normalgeruest.py`, `RaKScribe.py`, `pipeline.py`, `config.py`, Regel-Register (Quelle Georg 11.12.2026).
- Fix in diesem Lauf: IB-Lab-Gerüst-Zähler (Statistik) auch im neuen Gerüst-Weg (test_cas_kontext war rot).

## Kosten je Befund
- Öffnen + Live-Check: 0 Modellaufrufe (Test `test_geruest_ui.py` prüft das).
- „Alles unauffällig“: Normal-Bypass, 0 Modellaufrufe (vorher: 1 Aufruf). „… Rest unauffällig“: 1 Aufruf wie bisher.
- Echte Zahlen aus dem Betrieb (nutzung, vorher/nachher) misst der Folgejob nach dem Einspielen.

## Tests
97 Python-Gates aus test.yml grün, Web pipeline_test 101/101, uebung_test 90/90, neue Tests
`test_geruest_unauffaellig.py` + `test_geruest_ui.py` (Fixtures Knie+Ganzbein+Schulter, Rest unauffällig, nicht durchgeführt,
LAMA Varus 7 mm, Mammo, Rollback).

## Offen → Folgejob `FOLGEJOB-KAISCRIBE-GERUEST-N2.md` (kaiscribe-geruest-n2)
1. EXE bauen + im Update-Fenster einspielen, Abnahme 451898 (nicht hier: Hetzner baut nicht, Ordi-Fenster nötig).
2. Übung: Browser-Ansicht Gerüst/Live-Check nachziehen + Paritäts-Gate erweitern (Browser-Check nur am Mac).
3. Phase 2 Plaza-Mitlauf (nur lesen, 1 Woche protokollieren) – noch nicht gebaut; Schalter `PLAZA_MITLAUF` liegt in config.ini.
Arbeitsdateien: `~/cj/work/kaiscribe-geruest-unauffaellig-plaza-n1/` (gates.sh, probe1.py).

## Abschluss
KaiScribe kann jetzt den ganzen Befund vorbereiten, bevor diktiert wird.
Beim Öffnen stehen rechts alle Untersuchungen mit Titel, Normaltext und Ergebnis (nummeriert). Eingesetzter Text ist grau.
Beim Diktieren ändert sich rechts nur die besprochene Region, das Diktierte wird farbig. Was grau bleibt, ist noch Normaltext.
Sprachbefehle: „Alles unauffällig“, „Schulter: … Rest unauffällig“, „Schulter nicht durchgeführt“ (Team bekommt Hinweis zum Stornieren).
Widerspricht IB Lab (z. B. LAMA Varus 7 mm), kommt genau eine Zeile „bitte prüfen“. Mammo bleibt wie bisher.
Live-Ansicht und „Alles unauffällig“ kosten nichts extra (kein KI-Aufruf).
Alle Tests grün. In der Ordi ist es noch nicht: Einspielen im nächsten Update-Fenster, danach Übung gleich.
Plaza-Abgleich (Phase 2) kommt danach, eine Woche nur still mitlaufend.
