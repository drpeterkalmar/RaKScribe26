# Bericht kaiscribe-geruest-n3 – Plaza-Mitlauf, Wochen-Auswertung 14.–18.12.2026 (19.12.2026)

Nur gelesen (Automaten-VM, rakauto, X: lesend; `tools/vm/_diag/plaza_woche.py`, `plaza_knie_diag.py`). Keine Nummern
oder Patientendaten herausgegeben, nur Zähler, Regionen und Serientexte.

## Zahlen je Tag (nur Aufträge tagsüber 06:45–20:15 an CASWS10/RAKCLIENT04)

| Tag | Plaza-AccNo CR/DX (je Leistung) | über KaiScribe | mit Serien (CR) | stimmt | nur CAS | nur Plaza | Seite anders | Lesen ms (Median) | Liste-Alter s (Median) |
|---|---|---|---|---|---|---|---|---|---|
| Mo 14.12. | 98 | 2 | 0 | – | 0 | 0 | 0 | 4.8 | 47 |
| Di 15.12. | 85 | 6 | 5 | 5 | 0 | 0 | 0 | 5.9 | 89 |
| Mi 16.12. | 67 | 16 | 8 | 7 | 0 | 1 | 0 | 9.6 | 85 |
| Do 17.12. | 79 | 2 | 2 | 2 | 0 | 0 | 0 | 10.5 | 129 |
| Fr 18.12. | 48 | 10 | 8 | 8 | 0 | 0 | 0 | 5.0 | 92 |
| **Woche** | **377** | **36** | **23** | **22** | **0** | **1** | **0** | 5–10 | 47–129 |

- Gerät: nur `CR` (Plaza liefert keine StationName/Laterality, siehe n2). Alle 23 Aufträge mit Serien kamen vom CR.
- „Keine Serienliste“ tagsüber: 0 von 56 Zeilen. C-FIND 1,0–1,9 s je Runde, Takt 180 s, 0 Exportfehler.
- `[PLAZA] … Fehler` im rakscribe.log: 0 (56 `[PLAZA]`-Zeilen in den noch vorhandenen Logs; ältere rotiert).
- „Bild → Liste“ (Median 358–7314 s) misst in Wahrheit „letztes Bild → Auftrag in KaiScribe geöffnet“ (Befundungs-
  Abstand), nicht die Verzögerung der Liste – die Liste selbst ist median 1,5–2 min alt.
- Abends (Rechner DEXA, 15.12. 21:16–22:24 und 18.12. 23:10–23:57, 179 Zeilen): Probeläufe der Einspiel-Abnahmen
  (keine Lauf-Dateien, jedes Diktat „Knie“) – nicht mitgezählt.

## Abweichungen – Ursache je Art (Stichprobe = alle)
- **nur Plaza (1×, 16.12.)**: Beckenübersicht (+za24) im CAS, Plaza hat zusätzlich 2 HIP-Serien. Entweder echte
  Hüft-Zusatzaufnahme ohne Leistung oder Teil der Beckenübersicht → echte Abweichung, nur gezählt (kein Code-Fix).
- **nur CAS / Seite anders: 0.** Seite ist kaum prüfbar: nur Serienbeschreibungen mit „R/L“ (z. B. „T Hand a.p. R“,
  „T Hüfte axial R“) tragen eine Seite, viele CR-Serien haben leeren Text.
- **Ohne Serien (13 Aufträge)**: Mammographie/Mammasono/Nerven-Sono (Plaza-Abfrage holt nur CR/DX) und Röntgen-
  Aufträge, die vor der Aufnahme geöffnet wurden („offen“ ohne späteren Befund im Mitlauf). Keine andere AccNo gefunden.
- **nicht diktiert (9 von 23) = Zuordnungsfehler**: im Nur-Befund-Modus bleibt das linke Diktatfeld leer, der Mitlauf
  bekam leeren Text → jede CAS-Region galt als „nicht diktiert“. **Behoben** (siehe unten). Die Wochenzahl ist dafür
  nicht aussagekräftig.

## Code (Protokoll, keine Wirkung im Befund)
- `source_code/plaza_mitlauf.py`: Sono/Mammo/DEXA/MR/CT-Leistungen zählen nicht als CAS-Region (die CR/DX-Abfrage
  sieht sie nie → sonst falsches „nur CAS“); leerer Diktattext = kein Diktat-Abgleich statt „alles nicht diktiert“.
- `source_code/RaKScribe.py` (EOL): im Nur-Befund nimmt der Mitlauf den STT-Rohtext aus dem Nachvollzug.
- Test `tests/offline/test_plaza_mitlauf.py` G1–G5 neu, alle grün. Kommt mit dem nächsten regulären Einspielen in die
  Ordi (nur Protokoll; kein eigener Tausch nötig).
- VM-Aufgabe `\RaK\RaK Plaza-Mitlauf` verlängert bis **15.01.2027** (`plaza_start 2027-01-15`, nächster Lauf Mo 21.12.
  06:45, Export heute grün) – damit nach dem Einspielen auch der Diktat-Abgleich echte Zahlen liefert.

## Kanban
- Karte #865 (`--grund freigabe`, Peter + Georg): „Plaza-Mitlauf scharf schalten?“ mit den Zahlen.

## Offen
- Neue Auswertung nach dem 15.01.2027 (gleiches Skript, zusätzlich „nicht diktiert“ mit Rohtext).
- Rückweg jederzeit: `weiche_vm.py plaza_aus`.

## Abschluss
Plaza-Abgleich, Woche 14.–18.12.: In der Plaza lagen 377 Röntgen-Untersuchungen, 36 Aufträge davon liefen über KaiScribe.
23 davon hatten Röntgenbilder in der Plaza. Bei 22 passte die Region genau zum Auftrag.
Einmal gab es mehr Bilder als Leistungen (Beckenübersicht plus 2 Hüftbilder).
Eine Leistung ohne Bilder (z. B. „Schulter nicht gemacht“) kam diese Woche nie vor. Auch keine falsche Seite.
Die Seite ist aber kaum prüfbar, weil die Plaza sie nur manchmal im Bildtitel nennt.
Die Liste war im Schnitt 1–2 Minuten alt, das Lesen dauerte unter 0,01 Sekunden, es gab keine Fehler.
Ein Zählfehler ist behoben: Beim reinen Befund-Diktat galt jede Region als „nicht diktiert“.
Mein Vorschlag: noch nicht scharf schalten. Der Mitlauf läuft bis 15.01. weiter und ich zähle dann noch einmal.
👉 Georg/Peter: Plaza-Mitlauf scharf schalten (ja/nein)? Bis 15.01.2027.
