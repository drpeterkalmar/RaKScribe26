# Bericht kaiscribe-lektor-scharf-n4: erster voller Tag ohne einen einzigen Befund-Lauf → Schalter bleibt aus

Stand Mi 02.12.2026 ~20:10 (Hetzner, nach Ordi-Schluss). Nur gelesen, nichts geschaltet.

## 1. Kosten im Betrieb – wieder kein Beleg
`tools/vm/kaiscribe_nutzung_lesen.py` + `x_lauf_huelle.ps1` per scp auf die VM, `x_lauf_hetzner.py … --tage
2026-11-30,2026-12-01,2026-12-02` (19:35). Rohausgabe nur Zahlen: `~/cj/work/kaiscribe-lektor-scharf-n4/nutzung-20261202.txt` (Hetzner).
- **02.12.: keine einzige LAUF-Zeile** (an keinem PC, keine Version). NUTZUNG 02.12. nur RAKCLIENT04: 0 Befunde,
  0 Claude-Aufrufe, 5,0 min Chirp/Live. Tagesbericht 02.12.: 0 Befunde. Keine LEKTOR-Zeilen (Schalter aus).
- Die Abbruchregel des Auftrags greift: kein Tag/PC mit LAUF ≥ 3.32.0 tagsüber → (a) nicht belegbar.
- Nur zum Vergleich (zählt nicht):
  | Tag | PC | Version | Aufrufe | $ | ct/Aufruf | Cache |
  |---|---|---|---|---|---|---|
  | 30.11. | CASWS10 | 3.31.0 | 2 | 0,2535 | 12,7 | neu 2, treffer 0, ohne 0 |
  | 01.12. | CASWS14 | 3.33.12 (Abend, Abnahme) | 1 | 0,1246 | 12,5 | neu 1, treffer 0, ohne 0 |
- Beobachtung: `cache_ohne=0` hält, aber Einzelaufrufe schreiben jedes Mal den 1h-Cache (≈ 29k Token) und kosten
  damit ≈ 12,5 ct – fast doppelt so viel wie früher ohne Cache (6,7 ct). Die ≤ 2 ct gibt es nur, wenn binnen einer
  Stunde viele Diktate folgen (Treffer). Bei der bisher dünnen Nutzung (November: an vielen Tagen 0–7 Befunde, nur
  20./21./23.11. ≈ 25–50) ist (a) auch an einem echten Tag nicht sicher. n5 soll das nach Tagen getrennt rechnen.
- Monat 11/2026 gesamt laut Tagesbericht: 184 Claude-Aufrufe, 10,02 $ Anthropic (KaiScribe).

## 2. Konto-A-Rechnung (b)
Nicht neu gerechnet: ohne einen Tag mit 3.33.x-Nutzung gibt es kein ct-je-Befund aus dem Betrieb. Grobe Lage
unverändert (Schätzung, nicht belegt): KaiScribe bei 3.000 Befunden zwischen ≈ 50 $ (viele Treffer) und ≈ 375 $
(nur Neuschreibungen à 12,5 ct) – das zeigt, dass (a) die entscheidende Bedingung ist; Lektor ≈ 33 $ (Probe 26.11.).

## 3. Entscheidung: aus lassen
- `X:\KaiScribe\Daten\lektor.json` bleibt AUS, nichts geändert.
- Kanban #531: Notiz 02.12. 20:09 mit den Zahlen (Karte steht auf erledigt, keine Peter-Aufgabe).
- Neu eingereiht: `kaiscribe-lektor-scharf-n5`, not-before **Do 03.12.2026 17:30**, Ressourcen ordi + automaten-vm,
  prio 3. Auftrag: `~/cj/work/kaiscribe-lektor-scharf-n4/n5-auftrag.txt` (Hetzner). Neu darin: ct je Aufruf nach
  Tagen mit vielen/wenigen Befunden trennen; ist (a) an einem echten Tag klar verfehlt → aus lassen + Karte statt
  endlos neu einreihen; nach drei Ordi-Tagen ganz ohne Befund-Lauf Karte „KaiScribe wird nicht benutzt – prüfen“.
- Nicht in diesem Job: der gemeinsame Tausch auf 3.33.14 heute Abend (eigener Job; für den Lektor reicht ≥ 3.32.0).

## Abschluss
Der Lektor bleibt aus.
Heute (Mi 02.12.) wurde KaiScribe in der Ordi für keinen einzigen Befund benutzt. Darum gibt es noch keine echten Kostenzahlen mit der neuen Version.
Vergleich der letzten Tage: Einzelne Befunde kosten gerade etwa 12,5 Cent. Billig (unter 2 Cent) wird es erst, wenn viele Befunde kurz hintereinander kommen.
Die nächste Prüfung läuft morgen (Do 03.12.) ab 17:30 von selbst.
Du musst nichts tun.
