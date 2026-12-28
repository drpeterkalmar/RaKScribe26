# Fehlhör-Liste – Änderungsprotokoll (misheard_words.json)

Neueste oben. Nachtlauf `tools/fehlhoer/nacht.py` (kaiscribe-fehlhoer-lernen-n1): auto = wird ersetzt, hint = nur rote Prüfzeile.

## 2026-12-28a (2026-12-28 04:00, vorher 2026-12-26b)
Grundlage: 107 Diktate mit Chirp-Text ({'kp': 14, 'rg': 93}), 2026-11-16 bis 2026-12-18; 0 Kandidaten. Neu auto 0, neu hint 1, auf hint 0, entfernt 0.
- rg: neu hint: „Füßchenspaltveränderungen“ → „Symphysenspaltveränderungen 3“ (1×, rg; Zahl/Grad/Wirbelhöhe)

## 2026-12-26a (persönliche Hörfehler, kaiscribe-hoerfehler-rg-n1)
Neuer Zweig `person.rg`: gilt nur für Dr. Riegler, ältere Fassungen ignorieren ihn. auto = wird ersetzt, hint = Wortlaut bleibt,
Prüfzeile nur im Schreibraum. Von Hand aus Wortlautliste, Übung und 93 Ordi-Diktaten; ab jetzt ergänzt der Nachtlauf
(`tools/fehlhoer/person_lernen.py`). Prüfung: `tests/offline/test_hoerfehler_person.py`.

## 2026-12-25a (kaiscribe-wortlaut-training, von Hand)
+1 auto (Regex): „keiner dorsaler/plantarer Fersensporn“ → „kleiner …“ (Georg, Wortlaut-Training, 2× gleich verhört).
Dieselbe Ersetzung im Nur-Befund-Weg (`nur_befund._STT_NB`).

## 2026-12-17a (kaiscribe-rh59-punkt-senf-kopplung-n1, von Hand)
+2 auto (Regex): „Sto sehr“ → „knöchern“ (Satzanfang „Knöchern“) – NUR direkt vor „durchbaut…“ (Georg 16.12.2026 RH59 Fuß,
Transcribe 1: „Sto sehr durchbauter Gelenkspalt“). Ohne „durchbaut“ danach bleibt alles (Testfall „Sto sehr gut“).

## 2026-11-23a (Ausgangsstand, 06.12.2026)
95 Regeln (78 auto, 17 llm), von Hand gepflegt bis 23.11.2026. Ab 06.12.2026 lernt die Liste nachts selbst (04:00):
Chirp-Rohtext je KaiScribe-Diktat ↔ vidierter Endtext, gleiche Ersetzung in ≥ 2 Diktaten, Urteil Sonnet 5.5 (maskiert).
