# chirp-fachwortliste-n2 – Nachmessung SpeechMagic-Fachwortliste für Chirp (Mi 09.12.2026) – Kanban #557

Vorlauf: BERICHT-CHIRP-FACHWORTLISTE-N1.md (24.11.). Regel aus dem Auftrag: kp nur bei ≥ 10 neuen kp-Fällen und messbarer
Verbesserung einschalten, sonst Schalter aus lassen.

**Kurz:** Seit 25.11. gibt es auf der VM nur **1 kp-Fall und 1 rg-Fall**, zu denen es lesbares KaiScribe-Audio und eine
Endfassung gibt. Das sind viel zu wenige. Deshalb gilt die Regel „zu wenige Fälle → Schalter aus“. CHIRP_SM bleibt aus.
Es gibt keinen Release, kein rg und keine Mail an Georg. Für Google habe ich nichts ausgegeben (0 €).

## A. Fälle (VM, nur Zähler)
Gelaufen über `tools/vm/x_lauf_hetzner.py` als rakauto. Die Diktate liegen unter `\\casmed\speech$\Diktate`, weil M: in dieser
Sitzung nicht verbunden ist.

KaiScribe-Lauf-Dateien (`X:\KaiScribe\Daten\laeufe`) mit Diktatnummer ab 20261125, aufgeschlüsselt nach Stand in lernen.db:

| Kürzel | Stand | PCM-Audio | Briefteil | Anzahl |
|---|---|---|---|---|
| kp | vidiert (final) | ja | ja | 1 |
| kp | vidiert (final) | nein (SpeechMagic/Philips) | ja | 2 |
| kp | Testpatient / Schattenzeile | ja | – / ja | 72 / 4 |
| rg | vidiert (final) | ja | ja | 1 |
| rg | vidiert (final) | nein | ja | 1 |
| rg | Testpatient | ja | – | 4 |

- Noch offene, nicht vidierte Fälle gibt es seit 25.11. keine.
- Die Lernschleife pflegt lernen.db jeden Abend um 21:30, Stand heute 21:30.
- Probelauf mit `cfw_messen.py ohne,sm5 0 20261125 _n2`, Deckel 0 Minuten, deshalb ohne Google-Aufruf. Ergebnis: **kp 0 Fälle,
  rg 1 Fall** (1,0 min Audio). Der eine kp-Fall mit Audio fällt bei der Referenzprüfung heraus (leere Referenz oder unter 1 s
  Audio).
- Ein bezahlter Lauf hätte bei 0 bzw. 1 Fall keine Aussage gebracht. Darum habe ich ihn nicht gestartet: 0 min gesendet, 0 €,
  keine Buchung im Testkosten-Buch. Die allgemeine Google-Testsperre ist unverändert.
- Warum so wenige: kp diktiert fast alles über SpeechMagic, und dessen Audio ist ohne Philips-Codec nicht lesbar (wie schon in
  n1). Die übrigen kp-Läufe sind Testpatient-Läufe.

## B. Entscheidung
- kp: 0 messbare Fälle, gefordert sind mindestens 10. **CHIRP_SM bleibt aus.** config.py und config.ini sind unverändert, es
  gibt keinen Release.
- rg: Bedingung ist kp live, also entfällt rg. Keine Mail an Georg.
- Ein weiterer Nachmess-Termin bringt auf diesem Weg wenig. Seit 25.11. kam im Schnitt weniger als ein brauchbarer kp-Fall pro
  Woche dazu. 10 Fälle wären also erst in Monaten erreicht. Wenn die Liste für kp wieder Thema wird, gibt es zwei Wege:
  - die SpeechMagic-Audios (Philips) lesbar machen, oder
  - kp-Fälle gezielt über KaiScribe diktieren lassen.

  Dafür lege ich keinen Folgejob an.

## Code
- `tools/vm/chirp_fachwort/cfw_messen.py`: 3. Argument „ab Nummer“, 4. Argument Dateinamen-Zusatz (Standard `_n2`, sobald
  „ab Nummer“ gesetzt ist). Ohne die Argumente arbeitet das Skript wie bisher. Fehlt M:, nimmt es `\\casmed\speech$\Diktate`.
  Die n1-Dateien `mess_*.jsonl` auf der VM sind unangetastet.
- `tools/chirp_sm/messen_mac.py`: reicht „ab Nummer“ und den Zusatz an das VM-Skript weiter.
- Tests: `test_stt` ist grün. `test_testkosten` hat 2 rote Prüfungen, aber in fremden Dateien (`tools/uebung/e2e_uebung_web.py`,
  `tools/lektor_probe.py`). Die sind schon auf main rot und stehen auf Kanban #578.
- Arbeitsdateien: `~/cj/work/chirp-fachwortliste-n2/` (Zähl-Probe). Auf der VM habe ich Probe und Attrappen-Token wieder
  gelöscht.

## Abschluss
Die Nachmessung der Fachwortliste war nicht möglich, weil es zu wenige neue Fälle gibt. Seit 25.11. haben nur 1 kp-Fall und
1 rg-Fall lesbares Audio und einen fertigen Befund. Für eine Entscheidung braucht es mindestens 10 kp-Fälle. Der Grund: kp
diktiert fast alles über SpeechMagic, und dieses Audio können wir nicht lesen. Die Fachwortliste bleibt deshalb für alle aus.
Es gibt kein neues Programm und keine Mail an Georg. Kosten: 0 €.
👉 nichts für Peter.
