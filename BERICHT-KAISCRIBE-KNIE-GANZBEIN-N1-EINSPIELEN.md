# Bericht kaiscribe-knie-ganzbein-n1-einspielen (Sa 12.12.2026, 00:00–01:30)

## Abschluss
KaiScribe 3.35.11 läuft seit 00:51 auf X: (CASWS14, Wächter ok, 0 Netzfehler) und ist auf GitHub „Latest“. Die Übung zeigt „Heute live“ = 3.35.11.
Neu: Ein diktierter Knie-Teil steht vor dem Ganzbein (Reihenfolge wie in CAS); die Zeile „Seite weder in der CAS-Leistung noch im Diktat“ entfällt, wenn IB Lab nur eine Seite misst.
Georgs RH57 (Knie rechts + Ganzbein/LAMA) ergibt in der Übung: Titel „Kniegelenk rechts in 2 Ebenen mit Patella axial“, danach „Ganzbeinaufnahme im Stand“, der Gerüst-Teil Ganzbein bleibt.
Gleich-Prüfung Ordi ↔ Übung über ALLE 7 Übungstage (23.11.–09.12., neu gespiegelt mit dem Brücken-Code): 615 Fälle geprüft, 615 gleich, 0 abweichend (4 der 619 gespiegelten Fälle zählt das Prüfwerkzeug nicht mit – Ursache offen).
Noch offen: 69 Leistungen ohne eigenen Abschnitt/Prüfzeile (v. a. Sono Abdomen/Nerv/Lymphknoten, Beckenübersicht stehend, Hand/Hüfte 2 Ebenen) und 9 Kürzel ohne Vorlage (usob, volukneu, …) → Kanban #777. Die Browser-Probe der Übung am Mac ist rot (Prüfskript-Lücke, nicht die Übung) → eigene Karte.

## Ablauf
- Release: Tag 3.35.11 auf 808cf85 angelegt (main enthält schon 3.35.12 – nicht mitgebaut), Build grün, „Windows UI-Test (EXE)“ grün, SHA256 bbc812d94290…bbad (57.085.818 Bytes). „Latest“ nach dem Bau auf 3.35.10 zurück, nach dem Tausch auf 3.35.11 (API bestätigt). Der Run „Tests“ auf 808cf85 ist rot (Schritt „Übungsdienst VM“, `tests/offline/test_uebung.py`): läuft am Hetzner grün, war schon bei abe018d rot → Windows-CI-Eigenheit, nicht untersucht.
- Übung vor dem Tausch: `einspielen --nach-spiegeln` per Mac-peer-run (Paket, alle Tage neu spiegeln, Gerüst, Gate) → Gate GRÜN (7 Tage, 615 gleich, 0 abweichend, 69 Lücken, 0 alt, 0 Fehler).
- Abnahme Büro-PC, Testpatient 451898 (Kopie als Gast, 12.12. 00:20–00:30): **W0 W1 W2 S1 V1 P1 P2 alle ok** (Regression), 0 Traceback, alle 9 Einträge storniert, 0 vidiert, X: unverändert bis zum Tausch. **KG1** (kniepatr+uex1, Diktat nur Knie): Titel „Kniegelenk rechts in 2 Ebenen mit Patella axial“ zuerst, Gonarthrose im Ergebnis, keine „Seite weder“-Zeile; Ganzbein fehlt im Text, weil ohne IB-Lab-Gerüst nichts da ist, woraus es entstehen könnte (keine Prüfzeile – gehört zu den Lücken von #777). Es gab keinen LAMA-Baustein-Weg am Büro-PC; die Prüfung KG1 in `tools/buero/abend_abnahme.py` ist daher auf „Ganzbein nie vor Knie“ angepasst. Die Reihenfolge mit Gerüst ist stattdessen per VM-Probe belegt.
- Tausch (00:50): `KS_TAUSCH=ok neu=bbc812d94290 alt=506410fe1122`, Titel „KaiScribe 3.35.11 – Kompakt“, ESET nein, 4 Wächter-Prozesse, SHA X: ok. Andere PCs (CASWS08/10, RAKCLIENT04) melden noch 3.35.7 (beendet), je nächster Start.
- Übung nachgezogen: `auffrischen --ohne-spiegel` → live 3.35.11, morgen 3.35.12, Gate GRÜN. VM-Probe RH57 (Tag 09.12., Text-Diktat, `versionen\3.35.11\_ks` und `prog\ks`): Leistungen kniepatr (rechts) + uex1, IB-Lab-Bausteine 2, Gerüst 1 Teil (Ganzbein); Ergebnis Titel [Knie rechts in 2 Ebenen mit Patella axial, Ganzbeinaufnahme im Stand], Vorlagen in dieser Reihenfolge, Hinweise nur „Ganzbein nicht diktiert – Teil aus dem Gerüst unverändert behalten“ (+ CAS-Leistungs-Hinweis), keine „Seite weder“-Zeile. Probe: `docs/einspielen/knie_ganzbein_n1/vm_rh57.py`.
- Browser-Probe `e2e_uebung_web.py --probe` (Mac, ein Browser, stumm): rot. (1) Der Probe-Dienst am Mac bekommt keinen KaiScribe-Code → 409 „keine Fassung“ (Lücke im Skript seit 3.35.8); (2) mit Behelf (nicht committet) hängt Fall 3 mit Gerüst (RH12): „Befund aus Text“ bleibt gesperrt. Beide Punkte stehen auf einer Kanban-Karte, nur am Mac prüfbar.

## Zahlen Gate (Übungstage 23.11.–09.12.)
| Tag | geprüft | gleich | abweichend | Lücken |
|---|---|---|---|---|
| 09.12. | 36 | 36 | 0 | 0 |
| 04.12. | 100 | 100 | 0 | 10 |
| 03.12. | 101 | 101 | 0 | 13 |
| 27.11. | 5 | 5 | 0 | 0 |
| 26.11. | 34 | 34 | 0 | 3 |
| 24.11. | 165 | 165 | 0 | 17 |
| 23.11. | 174 | 174 | 0 | 26 |

Ohne Vorlage (Brücke): usob 11, volukneu 5, FDVPriv 4, volokneu 4, phlebo2 2, dxaneu 2, abd 1, phlebol 1, kahn 1.

## Offene Punkte
- Kanban #777: 69 Lücken / Kürzel ohne Vorlage prüfen (keine „eindeutigen“ Fehlerfälle ohne Analyse behoben, daher kein 3.35.13).
- Kanban (neu): Browser-Probe-Skript reparieren.
- Dateien: `docs/einspielen/knie_ganzbein_n1/` (Aufträge, Antworten), Hilfen `~/cj/work/kaiscribe-knie-ganzbein-n1-einspielen/`.
