# Bericht kaiscribe-sonnet56-n1-einspielen (Teil 2, Mac, Di 22.12.2026 04:05–06:00)

**Stand: KaiScribe 3.35.76 freigegeben, auf X: getauscht (05:44), Modellzeile auskommentiert (05:45), Beleg mit den Dateien von X:
grün (05:48), Übung „Heute live“ = 3.35.76 (05:58). kp und rg: Befundkette Sonnet 5.6 (low), Lektor Opus 5.6.**

## Freigabe (`docs/freigabe/3.35.76.md`)
- Soll EXE-Kette 424/424, Browser 341/341, Festschreibung, Regel-Register, Diagnose→Beschreibung, Fähigkeiten-Parität,
  Qualitäts-Gate, Browser-Probe, Nur-Befund-Aufnahme, VM-Gate (1040/1040 gleich, Öffnen 2098/2098, Soll 424/424) grün.
  tsc/Vite-Build lief im Browser-Test mit.
- Erster Lauf rot, nichts wegen 5.6: die drei neuen Regeln aus Teil 1 hatten keinen Soll-Fall. Ergänzt (nur neu, nichts
  abgeschwächt): `S56-DIAGNOSE-WOERTLICH`, `S56-FRAKTUR-AC-SATZ`, `S56-KONVEXITAET-SKOLIOSE`. Sie prüfen den Nur-Befund-Weg ohne
  Modell (Ausgabe wie Stand 3.35.75). Den Modell-Teil (klassischer Weg) und den Normalsatz nach Wirbelversatz („Die übrigen LWK …“)
  prüfen sie nicht; dafür bleibt die Messung aus Teil 1. Zweiter Lauf mit dem 338/338-Browser-Ergebnis des ersten Laufs
  (derselbe Code) plus den drei neuen Fällen einzeln im Browser.
- Am Hetzner rote Offline-Tests (ibl_altfall, ibl_nur_auffaellig, testkosten ×2, uebung SPERRE, untersuchungen_ruecklauf): am Mac
  ebenso rot und auf 164d627 gleich. Nicht behoben.

## Abnahme vor dem Tausch (VM, Kopie der EXE, `docs/einspielen/sonnet56_einspielen/`)
| Fall | Ergebnis |
|---|---|
| Nur-Befund „Rhizarthrose“ / „Fersensporn“ | `claude-sonnet-5-6`, 4,8 / 2,5 s, kein HTTP 400 |
| Lektor L1 (Knie, Seitenwiderspruch) | `claude-opus-5-6`, 7,0 s, 1 Prüfzeile, nicht im Brief |
| Lektor Diktat 2 (Tippfehler) | 4,3 s, 1 Korrektur vom Wächter zurückgehalten |
| Rückweg `ANTHROPIC_MODELL = claude-sonnet-5-5` | läuft auf 5.5, 1,7 s |
Der Lektor lief in der VM über eine Schalter-Datei der Kopie (`probe/gp_76.py` statt `lektor_abnahme.py`).

## Tausch
- `KaiScribe.exe` 3.35.75 (`57de55cb…`) → 3.35.76 (`ffae9d26…`), Sicherung `KaiScribe.exe.vor3.35.76-20261222-054446.alt`.
- `config.ini`: genau eine Zeile geändert (`# ANTHROPIC_MODELL = claude-sonnet-5-5`), Sicherung
  `config.ini.vor-sonnet56-20261222-054547`. Keine weitere config.ini auf X:. `lektor.json` unverändert (rg an, kp aus).
- An keinem PC war KaiScribe offen; die alte EXE läuft nirgends.
- Beleg danach (EXE + config.ini von X:, Testnummer 9999…, nichts auf X: geschrieben): 2/2 ohne Fehler. Sonnet 5.6 6,9 s
  (Beschreibung) und 11,3 s (ganzer Befund, klassisch), Lektor Opus 5.6 5,8 s mit 1 Prüfzeile.

## Rückwege
- Nur Modell: in der config.ini `ANTHROPIC_MODELL = claude-sonnet-5-5` wieder einschalten; Lektor `"modell": "claude-opus-5-5"`.
- Ganze EXE: `python3 tools/buero/vm_tausch.py zurueck` (nimmt 3.35.75; die Zeile darf auskommentiert bleiben).

## Beobachtet (nicht geändert)
Der Lektor startet nur im klassischen Diktatweg (`source_code/RaKScribe.py`, `process_dictation`), nicht in der Nur-Befund-Ansicht.
Wer in Nur Befund arbeitet, bekommt keinen Lektor, obwohl er bei rg eingeschaltet ist.

## Abschluss
Peter, KaiScribe läuft seit heute 05:45 für kp und rg auf Sonnet 5.6, der Lektor auf Opus 5.6; alle Prüfungen waren grün.
Wartezeit auf die KI: vorher rund 2 Sekunden, jetzt rund 7 (im Ordi-Test 3 bis 11). Im Alltag nur, wenn die KI eine Diagnose beschreiben muss.
Der Lektor braucht rund 6 bis 12 Sekunden im Hintergrund; er läuft aber nur in der alten Ansicht, nicht in „Nur Befund“.
Zurück auf 5.5 geht jederzeit ohne neue Version. Offen ist sonst nichts.
