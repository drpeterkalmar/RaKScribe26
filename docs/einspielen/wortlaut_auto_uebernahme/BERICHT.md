# Wortlaut-Liste: Eindeutiges automatisch in die Satz-Bibliothek, Rest als Kurzliste (wortlaut-auto-uebernahme-n1) – 12.12.2026

Go Georg 12.12.2026 „ja mach mal so“ (auf seine Frage „kann man das meiste in unsere Standardbefunde einpflegen und die
widersprüchlichen rausfiltern?“). Grundlage: Ergebnis wortlaut-jahresauswertung-n1 (699 Zeilen, 35.213 Befunde, maskiert).

## Einteilung nach Georgs Regel (699 Zeilen)
| Klasse | Zeilen | Regel |
|---|---:|---|
| **A automatisch übernommen** | **168** | ≥ 10 Befunde, kein ⚠, nichts Neues an Aussage, nie schärfer, kein Widerspruch (feste Prüfung + KI-Gegenprüfung + Handdurchsicht) |
| **B Kurzliste Georg** | 325 (davon **50** im Blatt) | 179 ⚠ · 57 Mammo/DEXA (nie automatisch) · 26 neue Aussage (Grad/Seite/Empfehlung/Verneinung/K&L) · 63 von der KI-Gegenprüfung zurückgewiesen (48 uneinheitlich, 6 schärfer als Originale, 5 Widerspruch zu Normaltext/Baustein, 4 Widerspruch zu einer Regel) |
| C Archiv (2–9 Befunde) | 195 | weder übernommen noch vorgelegt, bleibt in den Regionsblättern |
| kein ganzer Satz | 11 | Bruchstücke („Oberkiefer:“, „Bitte wenden.“, Ergebnis ohne Beschreibung) – bleiben im Archiv |

Automatisch je Region: Hüfte/Becken 27 · LWS 25 · HWS 20 · Fuß 13 · Wirbelsäule gesamt 11 · Abdomen 11 · Thorax 10 · BWS 9 ·
Nerven-Sono 7 · Schulter 6 · Hand 6 · Ganzbein 6 · Schädel/Gesicht 5 · Knie 4 · Knochenalter 3 · Weichteil-Sono 2 ·
Gefäß-Duplex 1 · Ellbogen/Unterarm 1 · Sonstige 1. 120 davon mit gekoppeltem Ergebnis-Wortlaut, 48 „kein Ergebnispunkt“.

Sheet (gleiche Datei, nur Georg + Peter): https://docs.google.com/spreadsheets/d/1dR4O_cGMOJHkn_o-xInH4fVa_YTbqxPiYofa8lX-fXE/edit
- neues Blatt **„Kurzliste Georg“** (2. Blatt): 50 häufigste B-Zeilen, Spalten wie bisher + „Warum vorgelegt“ (32 davon Mammo/DEXA,
  17 ⚠, 3 neue Aussage – nach Häufigkeit). Die übrigen 275 B-Zeilen stehen weiter in den Regionsblättern.
- neues Blatt **„Automatisch übernommen“** (3. Blatt): 168 Einträge mit **Satz-Nr**, Standard-Beschreibung, gekoppeltem Ergebnis,
  Häufigkeit, aktiv ja/aus. Erklärung-Blatt um 3 Zeilen ergänzt. Georgs bisherige Eingaben bleiben erhalten.

Beispiele: Hüfte/Becken „ISG-Arthrose re.“ → „SI-Gelenksarthrose rechts.“ (945 Befunde) · Abdomen „Status post CHE.“ →
„Die Gallenblase wurde entfernt.“, Ergebnis „Zustand nach Cholezystektomie.“ (190) · LWS „Strähnige Kalksalzminderung.“ →
Ergebnis „Osteopenie.“ (324).

## Gebaut (eine Bibliothek für alle, mit Teil B abgestimmt)
- `satz_bibliothek.json` (Repo-Wurzel, auch im EXE-Bündel und in der Übungs-Fassung): je Eintrag Nr, Region/Struktur/Befund,
  Standard-Beschreibung + gekoppelter Ergebnis-Wortlaut, Quelle „Wortlaut-Jahresauswertung, n Befunde, auto 12.12.2026“,
  Schalter `aktiv`, und die Satz-Schablonen der eigenen Originale, die GENAU dasselbe sagen (405 Muster).
- `source_code/satz_bibliothek.py`: Satz → Standard-Wortlaut nur bei passendem Muster; Seite/Grad/Höhe/Wert nur aus dem Satz,
  nie geraten; was der Standard nicht unterbringt (Ort-Zusatz, „Jahre“, 2. Seite, „ossär“, „inzipiente“, „bilateral“) → Satz bleibt
  wörtlich; mehrdeutig → wörtlich. Grad-Endung passend zum Standard-Nomen.
- Einbau in Teil B (`nur_befund.standardisieren`): Senf-Punkte (§8) und „Unverändert zur Voruntersuchung“ (§9) nutzen den
  Standard-Wortlaut; Vorbefund ohne Ergebnis → gekoppelter Ergebnis-Wortlaut (z. B. Osteopenie), „kein Ergebnispunkt“ fällt weg;
  Senf-Punkt ohne eigenes Ergebnis bekommt das gekoppelte. Jede Änderung landet wie bisher in der Tagesliste (alt → Standard).
  Nebenbei behoben: Senf-Punkt mit Ergebnis = Beschreibungssatz löschte seinen Ergebnis-Punkt.
- Rücknahme (Regel E): Sprachbefehl **„Satz N falsch“** (auch „Satz Nummer N ist falsch“, „… stimmt nicht“) → gilt sofort im
  Befund (Satz bleibt wörtlich), Meldung in der Statuszeile, Übungsdienst schreibt `satz_bibliothek_aus.json` (nie löschen).
  Meldung an Hermes: `python3 tools/wortlaut/bibliothek_schalter.py aus N --grund "…"` (setzt `"aktiv": false`, bleibt drin).
  **Ausgeschaltete Einträge: keine** (Stand 12.12.).
- Werkzeug `tools/wortlaut/uebernahme.py` (pruefen / bibliothek / blatt), wiederholbar, Nummern bleiben stabil.
- Regel-Register: `satz-bibliothek-auto`, `satz-bibliothek-satz-falsch`; Spickzettel um „Satz 17 falsch“ ergänzt.

## Prüfung
- Je Eintrag ein Soll-Fall (`satz_bibliothek_tests.json`, 168: echtes Original → Standard + Ergebnis wörtlich, von Hand
  durchgesehen; 166 ersetzbar, 2 bleiben wörtlich) + Regel-/Sperr-Prüfungen: `tests/offline/test_satz_bibliothek.py` grün.
- Neue Soll-Fälle Kette: NB-BIB-UNVERAENDERT, NB-BIB-SATZ-FALSCH, NB-BIB-SENF → `test_soll_faelle` ALLE GRÜN (53 Fälle).
- Browser-Probe Übung `e2e_uebung_web.py --soll` **53/53 grün**, `--probe` 0 Fehler; Paritäts-Gate EXE≡Übung grün;
  test_nur_befund, test_uebung (2 Import-Listen nachgezogen, eine war seit Teil C rot), test_schreibplatz, test_regel_register,
  befund_regeln_test (PY + TS 520/520), uebung_test.mjs 96/96 grün.
- Freigabe-Beleg mit VM-Gate (`freigabe.py pruefen`) + Übung auffrischen: Folgejob `wortlaut-auto-uebernahme-n1-freigabe`.
  Ordi-EXE erst nach Georgs Ok aus der Übung („Nur Befund“ läuft in der Ordi ohnehin noch nicht).

## Kosten
- KI-Gegenprüfung: Claude Opus 5.5 (medium), 32 Aufrufe, nur maskierte Einzelsätze, **3,34 $**. Kein Gemini.
- Job selbst: Claude Opus 5.5 (Coding-Queue, Konto A) – Verbrauch rechnet die Queue.
- Laufzeit KaiScribe: 0 $ (lokal, ohne Modell).

## Grenzen
- Die Bibliothek wirkt bisher auf Senf- und Vorbefund-Sätze (Teil B). Diktierte Sätze formuliert weiter die KI; die Bibliothek
  dort als Vorgabe einzubauen wäre ein eigener Schritt (nach Georgs Rückmeldung zur Liste).
- Gleichbedeutend ist ein Original nur, wenn die KI-Gegenprüfung UND die Platzhalter-Prüfung zustimmen – seltene Schreibweisen
  bleiben wörtlich (lieber zu wenig ersetzt als etwas verloren).

## Abschluss
Die Wortlaut-Liste ist jetzt kurz: 168 eindeutige Sätze sind automatisch in der Satz-Bibliothek, 50 Zeilen liegen für Georg vor.
Blatt „Kurzliste Georg“ (nur Widersprüchliches und neue Aussagen, nach Häufigkeit) und Blatt „Automatisch übernommen“ (mit Satz-Nummer):
https://docs.google.com/spreadsheets/d/1dR4O_cGMOJHkn_o-xInH4fVa_YTbqxPiYofa8lX-fXE/edit
Automatisch je Region: Hüfte/Becken 27, LWS 25, HWS 20, Fuß 13, Wirbelsäule 11, Abdomen 11, Thorax 10, BWS 9, Rest 42.
Beispiele: „ISG-Arthrose re.“ → „SI-Gelenksarthrose rechts.“ · „Status post CHE.“ → „Die Gallenblase wurde entfernt.“ (Ergebnis
„Zustand nach Cholezystektomie.“) · „Strähnige Kalksalzminderung.“ → Ergebnis „Osteopenie.“
Mammo/DEXA kommen nie automatisch. Ist ein Satz falsch: „Satz N falsch“ diktieren oder melden – er wird ausgeschaltet, nicht gelöscht.
Alle Tests grün, Übung im Browser 53 von 53. Die Übung bekommt den Stand nach dem Freigabe-Beleg, die Ordi erst nach Georgs Ok.
KI-Kosten 3,34 $ (Claude Opus 5.5).
👉 Georg: Blatt „Kurzliste Georg“ durchsehen (ja/nein/ändern), bis 19.12.
