# Folgeauftrag kaiscribe-sonnet56-n1-einspielen (Teil 2, Mac)

Herkunft: kaiscribe-sonnet56-n1 (Teil 1, 21.12.2026, Hetzner). Peter 21.12.2026 21:42 („Ok stell um“), gilt für **kp und rg**:
KaiScribe-Befundkette auf Sonnet 5.6 (low), Lektor auf Opus 5.6 (medium). Erst nach komplett grüner Freigabe außerhalb der
Ordi-Zeit einspielen, 5.5 bleibt Rückweg. Skill `rakscribe26-pipeline` gilt (Gates nie abkürzen). Zuerst lesen:
`BERICHT-KAISCRIBE-SONNET56-N1.md`. Ablauf wie zuletzt: `BERICHT-KAISCRIBE-SEITENREGEL-N1-EINSPIELEN.md`.

## Stand aus Teil 1
- Version **3.35.76** (Commit a6b5097) ist auf main. Release `3.35.76` ist gebaut: `KaiScribe.exe`, 57 969 303 B,
  SHA256 `ffae9d261f95e2193e172a694e50222468bedfc8e59031259020b9e3066211fe`. Windows-UI-Test: Actions-Lauf 50919702678 grün.
- Auf X: läuft 3.35.75 (`57de55cb…8b7d`).
- `X:\KaiScribe\Programm\config.ini` enthält `ANTHROPIC_MODELL = claude-sonnet-5-5`. **Solange diese Zeile gilt, läuft auch die neue EXE auf 5.5.**
- Der Lektor ist live bei rg an (`X:\KaiScribe\Daten\lektor.json`), bei kp aus. Das bleibt so. Er bekommt Opus 5.6 schon mit dem EXE-Tausch.

## Ablauf (Reihenfolge ist zwingend)
**Fenster:** Mo–Do 20:15–06:20, Fr ab 13:30, Wochenende. Geht es vor 06:20 nicht mit Beleg aus, dann erst am nächsten Abend tauschen
(mit `claude_job.py not-before` bzw. einem Folgejob); die Freigabe darf vorher laufen. Kein halber Stand.
1. **Freigabe 3.35.76** mit allen Gates (`tools/uebung/freigabe.py`): Soll EXE-Kette und Browser, Festschreibung, Regel-Register,
   Qualitäts-Gate gegen 3.35.75, Browser-Probe, VM-Gate. Dazu tsc/Vite-Build, am Hetzner nicht gelaufen. Live-Tests nur über
   `tools/testkosten.py` (Konto B, erfundene Diktate, Grenzen einhalten).
   Ist etwas wegen 5.6 rot: **nicht einspielen**, 5.5 bleibt, die Fälle im Bericht nennen. Reiner Werkzeugfehler: beheben und neu laufen lassen.
   Auf dem Vorstand 164d627 schon rot (am Hetzner, siehe Bericht): am Mac nachprüfen, nicht einfach durchwinken.
2. **Abnahme vor dem Tausch** auf der VM mit einer KOPIE der neuen EXE, die `ANTHROPIC_MODELL`-Zeile nur in der config.ini der Kopie
   auskommentiert. Testpatient, nie vidieren. Muster: `docs/einspielen/seitenregel_einspielen/probe/`.
   - Ein Fall, in dem das Modell wirklich aufgerufen wird. Der tägliche Nur-Befund-Weg von rg/kp ruft es nur im Beschreibungs-Schritt;
     Diktat mit neuer Diagnose ohne Beschreibung nehmen (z. B. „Rhizarthrose“, „Fersensporn“). Im Protokoll müssen
     `claude-sonnet-5-6` und die Dauer stehen, kein HTTP 400.
   - Lektor: `tools/buero/lektor_abnahme.py` L1 (eigene Schalter-Datei, nie die der Ordi anfassen), im Protokoll Opus 5.6 und Dauer.
     Das Werkzeug ist für den Büro-PC geschrieben, der ist aus: auf die VM übertragen.
   - Rückweg: derselbe Modell-Fall in der Kopie mit `ANTHROPIC_MODELL = claude-sonnet-5-5` läuft ohne Fehler auf 5.5.
3. **EXE auf X: tauschen**: `tools/buero/vm_tausch.py lage`, dann `exe 3.35.76 <sha256> <datei>`. Sicherung und Rückweg notieren.
4. **Erst danach die Einstellung:** `X:\KaiScribe\Programm\config.ini` sichern (`config.ini.vor-sonnet56-<Zeit>`), dann NUR die Zeile
   `ANTHROPIC_MODELL = claude-sonnet-5-5` auskommentieren. **Nicht auf 5-6 setzen:** ohne Zeile nimmt die neue EXE 5.6 und eine
   zurückgetauschte alte EXE von selbst 5.5. Eine alte EXE mit 5.6 bekäme HTTP 400 (Denken „disabled“ gibt es dort nicht).
   Kodierung und Zeilenenden erhalten, danach Vergleich: genau eine Zeile geändert. Weitere config.ini-Kopien
   (`X:\KaiScribe\config.ini`, Übung) auf dieselbe Zeile prüfen.
   Ein noch offenes KaiScribe mit alter EXE bleibt auf 5.5, bis es neu startet. Fenster an Befund-PCs nicht anfassen;
   prüfen (`lage`), ob an einem PC noch die alte EXE läuft, und im Bericht nennen.
5. **Übung** auf dieselbe Version: `tools/uebung/vm_uebung.py auffrischen`.
6. **Beleg nach dem Tausch** mit den Dateien von X:: EXE-Version und SHA auf X:, geltendes Modell, ein erfolgreicher Lauf am
   Testpatienten mit Sonnet 5.6 und Lektor Opus 5.6, gemessene Dauer. Danach die Testeinträge aufräumen.
   Fällt er rot aus: Rückweg ziehen.

## Rückwege
- Nur das Modell, ohne neue EXE: in der config.ini auf X: `ANTHROPIC_MODELL = claude-sonnet-5-5` wieder einschalten;
  Lektor: `"modell": "claude-opus-5-5"` in `lektor.json`. Beides wirkt mit 3.35.76.
- Ganze EXE: `python3 tools/buero/vm_tausch.py zurueck` (nimmt 3.35.75). Die auskommentierte Zeile darf dabei so bleiben.

## Abschluss
`BERICHT-KAISCRIBE-SONNET56-N1-EINSPIELEN.md` mit `## Abschluss` an Peter: höchstens 5 kurze Zeilen, keine Dateinamen: läuft es
auf 5.6 (kp und rg), Wartezeit vorher/nachher, was offen ist. Keine eigenen Telegram-Meldungen, der Abschluss wird zugestellt.
