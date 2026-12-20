# Tests KaiScribe – Überblick der Dauer-Gates

Alle Offline-Tests stehen in `.github/workflows/test.yml` (CI) und laufen auch lokal: `python3 tests/offline/<test>.py`
(Hetzner ohne tkinter: mit Fake-Tk-Wrapper). Vor jeder Freigabe in Übung/Ordi prüft `tools/uebung/freigabe.py pruefen`
zusätzlich Browser und VM.

| Gate | Datei | Was rot macht |
|---|---|---|
| Regel-Register | `tests/offline/test_regel_register.py`, `tests/regel_register/regeln.json` | Prüfwort einer freigegebenen Regel fehlt im Code/Prompt |
| Soll-Fälle je Regel | `tools/uebung/soll_faelle.py`, `tests/regel_register/soll_faelle.json` | Befundfeld ≠ Soll (wörtlich) oder Regel ohne Soll-Fall (außer eingefrorenem Altbestand) |
| Diagnose → Beschreibung | `tests/offline/test_diagnose_beschreibung.py`, `tests/offline/beschreibung_faelle.json` | aufgezeichnete KI-Fälle verletzen die feste Prüfung |
| Fähigkeiten-Parität klassischer Weg ↔ Nur Befund | `tests/offline/test_faehigkeiten_paritaet.py`, `tests/regel_register/faehigkeiten_paritaet.json` | eine „da“-Fähigkeit hält nicht mehr; „offen“-Liste darf nur schrumpfen |
| **Qualitäts-Regressionsgate** (neu 17.12.2026) | `tools/uebung/qualitaet_gate.py`, `tests/offline/test_qualitaet_gate.py`, `tests/regel_register/qualitaet_referenz.json` | ein Referenzfall ist schlechter als in der freigegebenen Fassung |
| STT-Risikoprüfung (neu 20.12.2026) | `tests/offline/test_stt_risiko.py`, `tests/regel_register/stt_risiko_faelle.json` | Seite/Verneinung/Zahl-Fehler wird nicht gefunden, Fehlalarm bei Gegenprobe, Anzeige außerhalb Schreibraum/Vidier |
| Satz-Bibliothek | `tests/offline/test_satz_bibliothek.py`, `satz_bibliothek_tests.json` | Standard-Wortlaut ≠ Soll, Regel A/Rest-Regeln verletzt |

## Qualitäts-Regressionsgate (kaiscribe-diagnose-beschreibung-n2, Georg 16.12.2026 „Nicht schlechter“)

Referenzsatz: alle Fälle der Fähigkeiten-Parität (Diktate des klassischen Wegs Okt/Nov), die aufgezeichneten
Diagnose→Beschreibung-Fälle (RH-Übungsfälle mit Claude-Antwort) und alle Nur-Befund-Soll-Fälle (rg/kp). Je Fall speichert
die Referenz, welche festen Prüfungen die **freigegebene** Fassung bestand (kein Steuerwort, kein Platzhalter, Befund nie mit
„Im Übrigen“ am Anfang, nichts Diktiertes verloren, Ergebnis nie „unauffällig“ bei Pathologie, Ergebnis ab 2 Punkten
nummeriert, Weichteil-Satz am Ende, keine doppelten Sätze) und den Text. Eine neue Version muss jede dieser Prüfungen je
Fall weiter bestehen. Mit `--gutachter` (in `freigabe.py`) beurteilt Claude (Konto A, nur diese synthetischen Diktate) jeden
geänderten Text gegen die Referenz; „schlechter“ zählt nur, wenn ein zweiter Lauf mit VERTAUSCHTEN Fassungen es bestätigt
(sagt der Gutachter auch dort „schlechter“ – für die alte Fassung –, widerspricht er sich → „uneinig“, nicht rot; 17.12.2026).
Fälle `ub:` = Übungsdienst-Ablagen Okt/Nov (`tests/regel_register/uebung_ablagen.json`, nur Diktat + Texte maskiert,
`python3 tools/uebung/vm_uebung.py ablage-referenz`); neue Fälle kommen mit
`qualitaet_gate.py --referenz-ergaenzen --quelle <freigegebene Fassung>/source_code` in die Referenz (bestehende bleiben).

Referenz bewusst neu schreiben (nur nach einer gewollten Änderung, Grund in den Commit):
`python3 tools/uebung/qualitaet_gate.py --referenz-schreiben --quelle <Arbeitskopie der freigegebenen Fassung>/source_code`
