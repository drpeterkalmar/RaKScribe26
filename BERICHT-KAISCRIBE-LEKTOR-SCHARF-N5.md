# Bericht kaiscribe-lektor-scharf-n5: erster echter Tag mit 3.33.12 – Kosten klar über der Grenze, Lektor bleibt aus

Stand Do 03.12.2026 ~20:45 (Hetzner, nach Ordi-Schluss). Nur gelesen, nichts geschaltet.

## 1. Kosten im Betrieb
`tools/vm/kaiscribe_nutzung_lesen.py` + `x_lauf_huelle.ps1` per scp auf die VM, `x_lauf_hetzner.py … --tage
2026-12-02,2026-12-03` (20:38). Rohausgabe nur Zahlen: `~/cj/work/kaiscribe-lektor-scharf-n5/nutzung-20261203.txt` (Hetzner).

LAUF-Zeilen ≥ 3.32.0 tagsüber gibt es jetzt: 03.12. RAKCLIENT04 09:15 (1), CASWS10 11:34 (1) und 11:48–11:49 (4,
Maske), alle 3.33.12. 02.12.: keine. Keine LEKTOR-Zeilen (Schalter aus).

| Tag | PC | Befunde | Aufrufe | $ | ct/Aufruf | Cache treffer/neu/ohne |
|---|---|---|---|---|---|---|
| 03.12. | CASWS10 | 1 | 3 | 0,1497 | 5,0 | 1 / 2 / 0 |
| 03.12. | RAKCLIENT04 | 1 | 1 | 0,1275 | 12,8 | 0 / 1 / 0 |
| **03.12.** | **alle** | **2** | **4** | **0,2772** | **6,9** | 1 / 3 / 0 |
| 02.12. | – | 0 | 0 | 0 | – | – |
| Vergleich 01.12. | CASWS14 (Abnahme) | 1 | 1 | 0,1246 | 12,5 | 0 / 1 / 0 |
| Vergleich 30.11. | CASWS10 (3.31.0) | – | 2 | 0,2535 | 12,7 | 0 / 2 / 0 |

Getrennt nach Tagen: **Tage mit vielen Befunden gab es seit dem Fix noch keinen** (die 25–50-Befund-Tage im November
liefen mit 3.28.2 ohne Cache, 6,7 ct). **Tage mit wenigen Befunden** (alle seit 30.11.): 5–13 ct je Aufruf.

Rechnung (Preise aus den Zählern zurückgerechnet, passt auf alle Zeilen: Input 2 $/M, Cache lesen 0,2 $/M, Cache
schreiben 1h 4 $/M, Output 10 $/M):
- Befund-Aufruf ohne Treffer ≈ **12,6 ct** (29,2k Token in den 1h-Cache schreiben), mit Treffer ≈ **1,6 ct**.
- Der einzige Treffer heute war ein kleiner Masken-Aufruf (5,6k Token), kein Befund-Prompt.
- Für ≤ 2 ct im Schnitt braucht es **≥ 25 Treffer je Neuschreibung** = eine Kette von Diktaten mit < 1 h Abstand.
- **Bedingung (a): `cache_ohne=0` erfüllt, ≤ 2 ct klar verfehlt (6,9 ct, Faktor 3,5).** Ursache: zu wenige Diktate je
  Stunde → der Cache verfällt zwischen den Befunden.

Nachtrag „Betrieb nach dem Fix – 03.12.“ in `docs/benchmarks/BERICHT-kosten-n1.md`.

## 2. Konto-A-Rechnung (b), 3.000 Befunde/Monat
| Posten | $/Monat | Grundlage |
|---|---|---|
| KaiScribe, Cache warm (bei 140 Befunden/Tag zu erwarten) | ≈ 50–60 | 1,6 ct Treffer + Neuschreibungen; **Hochrechnung, unbelegt** |
| KaiScribe, wie heute (13,9 ct je Befund) | ≈ 415 | echte Zahlen 03.12., aber nur 2 Befunde |
| Lektor (nur Nicht-Normalbefunde ≈ 84 %) | ≈ 33 | Probe 26.11., 1,31 ct/Aufruf; Deckel 40 $ |
| KaiFormat, Ordimail, Überweisungen, Senf-API | **unbekannt (Schätzung offen)** | keine Zähler, kein Zugriff auf die Abrechnung je Schlüssel (kein Admin-Schlüssel) |
| **Summe** | **≈ 83–93 $ + übrige** (warm) bzw. **≈ 450 $ + übrige** (wie heute) | ≤ 170 $ nur im warmen Fall und nur, wenn die übrigen Dienste < ≈ 77 $ bleiben |

Ist-Kosten heute zum Vergleich: KaiScribe November 184 Aufrufe = 10,02 $; Dezember bisher 5 Aufrufe = 0,40 $. Der
Lektor käme bei der Ist-Nutzung auf ≈ 2–3 $/Monat. Die Grenzen (a)/(b) rechnen mit 3.000 Befunden, die Ordi nutzt
KaiScribe aber für ein paar Befunde am Tag – deshalb ist (a) bei der Ist-Nutzung nie erfüllbar, obwohl der Betrag klein ist.

## 3. Entscheidung: aus lassen, Karte statt neu einreihen
- (a) an einem echten Ordi-Tag mit Befund-Läufen klar verfehlt → `X:\KaiScribe\Daten\lektor.json` bleibt **AUS**, nichts geändert.
- **Kanban #689 (tun)**: Ursache (Cache verfällt bei dünner Nutzung) + Vorschlag, (a) als absolute Grenze zu fassen
  (z. B. KaiScribe-Monatskosten Ist ≤ 30 $ und Lektor-Deckel 40 $), dann scharf schalten; (b) bleibt offen, bis die
  übrigen Konto-A-Dienste Zähler haben.
- Kanban #531: Notiz 03.12. 20:40 mit den Zahlen.
- **Kein n6 eingereiht** (Auftrag: bei klar verfehltem (a) Karte statt endlos neu einreihen). Die
  „drei Tage ohne Befund“-Karte entfällt: am 03.12. gab es Befund-Läufe.

## Abschluss
Der Lektor bleibt aus.
Heute (Do 03.12.) hat KaiScribe 3.33.12 in der Ordi zum ersten Mal echte Befunde geschrieben: 2 Befunde, 4 KI-Aufrufe, zusammen 28 Cent.
Das sind 6,9 Cent je Aufruf. Die Grenze war 2 Cent.
Der Grund: Es kommen zu wenige Diktate pro Stunde. Der Spar-Speicher verfällt nach einer Stunde, dann zahlt jeder Befund wieder den vollen Preis (ca. 12,6 Cent).
Billig wird es erst bei etwa 25 Befunden hintereinander. Insgesamt ist es trotzdem wenig: im ganzen November 10 $ für KaiScribe.
Die Gesamtrechnung für Konto A bleibt offen, weil die anderen Dienste keine Zähler haben.
Ich prüfe nicht mehr jeden Abend. Stattdessen gibt es eine Aufgabe, die Kostengrenze neu und sinnvoll festzulegen.
Du musst nichts tun.
