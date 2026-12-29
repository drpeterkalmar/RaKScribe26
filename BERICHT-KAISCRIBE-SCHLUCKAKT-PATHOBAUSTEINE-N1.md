# Bericht kaiscribe-schluckakt-pathobausteine-n1 – Satz-Bibliothek Schluckakt/Ösophagus (11.12.2026)

> Nachtrag 29.12.2026: Georg hat die Liste freigegeben. Einbau und heutiger Stand: `BERICHT-KAISCRIBE-SCHLUCKAKT-FREI-N1.md`. Der Text unten ist der Stand vom 11.12.2026.

Auftrag erst „Baustein je Krankheitsbild“. Nach dem Nachtrag von Georg (17:53) wurde daraus eine Satz-Bibliothek. Sie fügt mehrere
Pathologien in die Normalvorlage ein. Brief: `kaiscribe-schluckakt-pathobausteine-n1--kaiscribe-schluckakt-pathologie-n1.md`.

## Ergebnis
- **24 Pathologien** stehen mit Befundsatz und Ergebnis-Formulierung in `schluckakt_saetze.json` (Repo-Wurzel).
  - Wortlaut aus den eigenen Befunden, mit Häufigkeit und Kürzel.
  - Für 2 Bilder gibt es 0 eigene Treffer (diffuser Spasmus, Schatzki-Ring); dort steht ein Internet-Vorschlag mit URL.
- **Engine** `source_code/schluckakt.py`:
  - Normalvorlage + Diktat → Befund mit ersetzten bzw. eingefügten Sätzen, dazu ein nummeriertes Ergebnis nach Rang.
  - Verneinung wird erkannt. Grad/Größe/Seite/Höhe/Rosenbek-Score kommen nur hinein, wenn sie diktiert sind.
  - Prüfzeile bei Divertikel ohne Lage.
- **Noch nicht aktiv:** `"aktiv": false`, `anwenden()` gibt dann `None` zurück. Die Kette (pipeline/Übung/Web) ist nicht
  angefasst, das Regel-Register ist nicht geändert.
- **Gate** `tests/offline/test_schluckakt.py`: 35 Prüfungen grün, eingetragen in `.github/workflows/test.yml`. Fälle:
  Achalasie allein; Zenker + Penetration (mit „keine Aspiration, jedoch …“); Reflux + Hiatushernie + tertiäre
  Kontraktionen (Breischluck); Normal (Zeichen für Zeichen unverändert); Schalter aus.
- Übrige Gates grün: befund_regeln_test (PY+TS), test_regel_register, test_normalbefunde, test_pipeline_exe,
  test_toter_code, test_produktname.
  - `test_import` läuft am Hetzner nicht, weil es dort kein tkinter gibt (Umgebung, nicht diese Änderung). Er läuft in der CI.
- Vorschlagsliste für Georg mit Beispielbefund (3 Pathologien) und Quellen: `ergebnisse/schluckakt_pathobausteine_vorschlag.md`.
- `.gitignore`: `!schluckakt_saetze.json` (sonst wäre die Datei wegen `*.json` nicht im Repo).

## CAS-Auswertung (nur SELECT, maskiert)
- Weg: Automaten-VM als rakauto, `q.py`/rak_lesen (READ ONLY), Skript `sammeln.py`.
  - Gelesen wurden alle Besuche mit den L-Kürzeln video, oes, oesho, oesmadu, sa, SA, sak.
  - 9.995 Besuche, 9.905 Briefe (2002–2026), Laufzeit 5 min.
- Verfasser (DDWER): kp 926 (ab 2023), rg 254 (ab 2025), po 3.274, uk 3.552, ohne Kürzel 1.736, andere 163.
- Nach außen kamen nur gezählte, maskierte Sätze: Datum/Jahr/Nr./Name/Seite/Höhe/Größe/Zahl durch Platzhalter ersetzt.
  - Keine Diktatnummern, keine Patientendaten.
  - 15 Sätze mit Patientenbezug (Anamnese) sind nicht in die Bibliothek übernommen.
- Rohtexte blieben im Speicher der VM. Der VM-Arbeitsordner `C:\RaK\tmp\schluck_pb` ist gelöscht.
- Internet: WebSearch/WebFetch waren in diesem Lauf nicht freigegeben. Radiopaedia und Wikipedia sind per curl gelesen (URLs in der Liste).

## Offen / nach Georgs „passt“ (Folgejob)
- 👉 Georg: Liste ansehen und „passt“ sagen, bis 18.12. (Kanban #767).
  - Die Karte nennt versehentlich 25 Pathologien, richtig sind 24 (Notiz auf der Karte).
- Danach:
  - `aktiv` auf true und Regel-Register-Eintrag setzen.
  - Einbau in die Python-Kette: Leistung Schluckakt → `schluckakt.anwenden` vor der KI bzw. als Wächter danach; Wortlaute in den Gen-Prompt.
  - Web/TS gleichziehen und `schluckakt_saetze.json` in den EXE-Bau aufnehmen.
  - Einspielen im Update-Fenster, Abnahme 451898 + Übung.
- Frage am Rand: Soll nach Pathologien „Sonst unauffälliger Befund.“ (kp 281×) bzw. „Ansonsten …“ (rg 60×) als letzter
  Punkt dazukommen? Derzeit nicht.

## Arbeitsdateien
`~/cj/work/kaiscribe-schluckakt-pathobausteine-n1/`: `sammeln.py`, `p1–p3.*` (Abfragen), `voll2.json` (maskierte Zählung),
`web/` (Quellen).

## Abschluss
Für den Schluckakt gibt es jetzt eine Satz-Bibliothek mit 24 krankhaften Befunden. Sie ist kein eigener Baustein je Krankheitsbild.
Die Wortlaute stammen aus 9.905 eigenen Befunden (davon 926 von Peter, 254 von Georg). Wo eigene Texte fehlen, gibt es einen Internet-Vorschlag mit Quelle.
Mehrere Pathologien kommen in einen Befund, und die Normalvorlage bleibt das Gerüst. Jede Pathologie ersetzt genau ihren Normalsatz. Das Ergebnis wird nummeriert.
Grad, Größe und Seite kommen nur hinein, wenn sie diktiert sind.
Die Liste mit einem Beispielbefund (3 Pathologien) liegt in `ergebnisse/schluckakt_pathobausteine_vorschlag.md`.
Noch ist nichts eingeschaltet, KaiScribe arbeitet unverändert.
👉 Georg: Liste ansehen – „Passt das so? Dann schalte ich es frei.“, bis 18.12.
