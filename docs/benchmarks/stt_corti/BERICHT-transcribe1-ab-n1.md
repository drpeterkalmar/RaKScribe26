# Gemini Transcribe 1 gegen chirp_3 — transcribe1-ab-n1 (13.12.2026)

Peter 13.12.2026: „ja“ zum Test. Kein Umbau von KaiScribe.

- Modell `gemini-transcribe-1` (GA, Dez. 2026), Vertex Multi-Region `eu`, Testprojekt `rakscribe-test`, Modus VERBATIM, `de-DE`.
- Material wie Corti/Voxtral: 6 Sprachnachricht-Diktate (`web_app/public/*.ogg`, ohne Patientenbezug) und 9 synthetische Befundtexte (edge-tts). Je 3 Läufe.
- Wertung identisch mit `voxtral_ab.bewerte`. chirp_3 = Altwerte vom 04.10. (keine neuen Google-Kosten für chirp).
- Kosten: 0,16 $ für den Job (Ausnahme `GCP_JOB_AUSNAHMEN` in `tools/testkosten.py`, harte Grenze 0,50 $).
- Daten: `drei_transcribe1_20261213-2147.json`. Der erste Lauf `…-2146.json` ist unvollständig (429), nicht werten.

## 6 Sprachnachricht-Diktate

| Variante | Läufe | WER Ø % | Fachwort | Zahlen | Verneinung | Seite falsch | s je Audio-min |
|---|---|---|---|---|---|---|---|
| chirp_3 +85 (Produktion, 04.10.) | 18 | 5.5 | 126/135 | 12/18 | 3/3 | 0/18 | 5.6 |
| transcribe1 ohne Liste | 18 | 9.8 | 114/135 | 18/18 | 3/3 | 3/18* | 1.9 |
| **transcribe1 +85 (Chirp-Liste)** | 18 | 5.7 | **132/135** | **18/18** | 3/3 | 0/18 | **1.9** |
| transcribe1 +Liste inkl. SM | 18 | 7.4 | 129/135 | 18/18 | 3/3 | 0/18 | 1.8 |

\* Wertungs-Artefakt: „flachbogenrechtskonvexe“ (Zusammenschreibung) trifft das Seiten-Muster nicht; die Seite ist richtig.

## Synthetik (9 Texte × 3)

| Variante | WER Ø % | Fachwort | Zahlen | Verneinung | Seite falsch |
|---|---|---|---|---|---|
| transcribe1 +85 | 6.0 | 171/183 | 39/39 | 39/39 | 0/27 |
| corti +85 (08.12., 1 Lauf) | 7.9 | 56/61 | 10/13 | 13/13 | 0/9 |
| voxtral ohne (08.12.) | 19.9 | 37/61 | 13/13 | 12/13 | 0/9 |

## Bewertung

- Mit Fachwortliste: Fehlerquote wie Chirp, Fachwörter besser, **alle Zahlen/Wirbelhöhen richtig** (Th4/Th8; Chirp 12/18), ca. 3× schneller, Listenpreis ca. 0,0032 $/min statt 0,016 $/min.
- Ohne Fachwortliste deutlich schlechter → in KaiScribe nur mit Liste.
- Offen: Live-Modus (`gemini-transcribe-live-1`) nicht gemessen; echte Praxisdiktate nicht gemessen (nur Schattenlauf auf der VM nach Peters Go).
- Regel „Google Cloud nur Chirp, nie Gemini“ gilt weiter, bis Peter umentscheidet.
