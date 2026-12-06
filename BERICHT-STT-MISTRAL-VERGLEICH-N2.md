# stt-mistral-vergleich-n2 – Voxtral gegen chirp_3 (So 06.12.2026) – Kanban #561

## Abschluss
- Deine Fachwörter erkennt Google (chirp_3) noch etwas besser. In deinen 6 Sprachnachricht-Diktaten hat chirp_3 4 Hörfehler,
  das beste Mistral-Modell (Voxtral Small Transcribe 3 mit unserer Fachwortliste) 5, Voxtral Mini Transcribe 3 mit Liste 6.
- Ohne Fachwortliste ist Mistral 2- bis 3-mal schlechter (9–11 Hörfehler), das ältere Mini-Modell sogar 26 und mit 3 Seitenfehlern.
- Zahlen und Wirbelhöhen schreibt Mistral besser: 18 von 18 richtig, chirp_3 12 von 18 („DH4“ statt Th4). Seitenfehler 0.
- Echte Praxisdiktate habe ich NICHT an Mistral geschickt: Die neuen Transcribe-3-Modelle sind „Vorschau“, dort nutzt Mistral
  Daten laut Hilfeseite auch fürs Training, und das Training ist bei der API nur per Schalter aus.
- Empfehlung: nicht wechseln. Erst neu messen, wenn Transcribe 3 regulär ist, dann mit Fachwortliste. Die Messung kostete 0,43 €.
- 👉 console.mistral.ai → Admin → Privacy: „Data usage for improving our services“ ausschalten, bis 20.12.

## Kurz für Peter (≤4 Zeilen)
1. Fachwörter: chirp_3 4 Hörfehler | Voxtral Small 3 + Liste 5 | Voxtral Mini 3 + Liste 6 | ohne Liste 9–11 (6 eigene Diktate, je 3 Läufe).
2. Zahlen/Höhen: Voxtral 18/18, chirp_3 12/18; Seite und Verneinung bei beiden fehlerfrei (Voxtral nur mit den neuen Modellen).
3. Echte Diktate (Teil B) nicht gemessen: Transcribe 3 ist „Public Preview“ → Training-Abschaltung gilt dort laut Mistral nicht.
4. Empfehlung: **nicht wechseln** (Regel C: „erst mit Fachwortliste“, und selbst dann knapp hinter chirp_3).

## Details
**Zugang und Datenschutz (06.12., Doku per curl gelesen):**
- Schlüssel aus Vaultwarden „Mistral API KaiScribe“, `/v1/models` 200. Neu verfügbar: `voxtral-mini-transcribe-3`
  (0,0035 $/min) und `voxtral-small-transcribe-3` (0,004 $/min), beide laut docs.mistral.ai „Premier **Public Preview**“;
  `voxtral-mini-latest` = `voxtral-mini-2602` (regulär).
- help.mistral.ai „Do you use my user data to train…“: „the training opt-out does not apply to Labs and Public Preview models,
  whichever subscription plan“. Für Pay-as-you-go: „right to opt out“ (Schalter Admin → Privacy → „Data usage for improving our
  services“, getrennt vom Vibe-Schalter). Das DPA (legal.mistral.ai, 2.3) erlaubt Training als Verantwortlicher, „unless Customer
  is or has opted-out“. → Bezahlt heißt nicht automatisch „kein Training“; auf Karte #561 steht kein Beleg für den Schalter.
- Daher nach Auftrag nur Teil A. `voxtral_ab.py --echt` verweigert jetzt Preview-Modelle zusätzlich zur AVV-Sperre.
- MISTRAL_AVV_BESTAETIGT=2026-12-06 (DPA Teil der Bedingungen) ist auf #561 vermerkt; für Teil B fehlt nur noch der Schalter
  plus ein reguläres (nicht Preview) Transcribe-3-Modell.

**Messung Teil A** (`tools/stt_mistral/voxtral_ab.py --modell … --laeufe 3`, 6 Oggs mit Peters Stimme + 9 Synthetik-Texte
macOS Anna, je 3 Läufe; chirp_3 = Altwerte 04.10., keine Google-Aufrufe):
- `context_bias`: die Transcribe-3-Modelle nehmen Phrasen mit Leerzeichen und **401 Einträge** (85 chirp + 316 SpeechMagic,
  live geprüft, 2.185 Prompt-Token). `voxtral-mini-2602` lehnt Mehrwort-Einträge ab (HTTP 400 „must not contain commas or
  whitespace“) → neue Option `--einzelwoerter` (110 bzw. 398 Einzelwörter), nachgemessen.
- WER roh (wie N1) und WERfair (ohne reine Schreibweise: „Ellbogen Flexion“ = „Ellbogenflexion“, ph/f;
  `tools/stt_mistral/fair_auswertung.py`). Hörfehler = kurze, ähnlich geschriebene Ersetzungen, Summe je Satz (6 bzw. 9 Dateien).

| 6 Oggs (Peter) | WER roh | WERfair | Hörfehler | Termini | Zahlen | Verneinung | Seite falsch |
|---|---|---|---|---|---|---|---|
| **chirp_3 +85 (04.10.)** | 5,5 % | **3,3 %** | **4** | 126/135 | 12/18 | 3/3 | 0/18 |
| small-transcribe-3 ohne | 10,4 % | 9,8 % | 11 | 117/135 | 18/18 | 3/3 | 0/18 |
| small-transcribe-3 chirp85 | 10,7 % | 7,8 % | 9 | 126/135 | 18/18 | 3/3 | 0/18 |
| **small-transcribe-3 +401** | 5,8 % | 5,4 % | **5** | 132/135 | **18/18** | 3/3 | 0/18 |
| mini-transcribe-3 ohne | 13,8 % | 9,4 % | 9 | 117/135 | 18/18 | 3/3 | 0/18 |
| mini-transcribe-3 chirp85 | 8,6 % | 4,6 % | 6 | 132/135 | 18/18 | 3/3 | 0/18 |
| mini-transcribe-3 +401 | 8,3 % | 4,6 % | 6 | 135/135 | 18/18 | 3/3 | 0/18 |
| mini-2602 ohne | 29,4 % | 22,2 % | 26 | 81/135 | 18/18 | 3/3 | **3/18** |
| mini-2602 +398 Einzelwörter | 15,0 % | 9,2 % | 8 | 120/135 | 18/18 | 3/3 | 0/18 |

| 9 Synthetik (Anna) | WER roh | WERfair | Hörfehler | Fachwort | Zahlen | Seite falsch |
|---|---|---|---|---|---|---|
| small-transcribe-3 ohne / +401 | 11,1 / 4,1 % | 6,9 / 4,3 % | 6 / **1** | 152 / 180 von 183 | 39/39 | 0 |
| mini-transcribe-3 ohne / +401 | 8,5 / 5,7 % | 6,4 / 4,8 % | 6 / 3 | 159 / 168 von 183 | 39/39 | 0 |
| mini-2602 ohne / +398 | 20,7 / 8,6 % | 13,3 / 9,0 % | 19 / 11 | 111 / 165 von 183 | 39/39 | 0 |

- Opcodes angesehen (WER > 20 % bei mini-2602 ohne): echte Fehlhörer („tenosynoritis“, „supraospinatussehne“, „Befund Nervus
  ulnaris → paos teni abusul naris“, „unauffällig → nur noch fertig“), kein Format-Artefakt.
- Restfehler beste Variante (small +401): „Cobb-Winkel → Kopfwinkel“, „Aggravation → Akkravation“, „Befund → Baustein“, sonst
  Schreibweise („BI-RADS → BIRADS“, „der“ eingefügt). chirp_3: „Th4/Th8 → DH4/DH8“, „Scaphoidtaille → Scaphoid Taille“.
- **Vorsicht zugunsten chirp_3:** Die Oggs-Referenzen wurden in N1 teils aus chirp-Texten gebaut (z. B. „Befund“ statt evtl.
  gesprochen „Baustein“). Der Abstand 4 ↔ 5 ist damit eher kleiner als gemessen. Für Synthetik gibt es keine chirp-Werte.
- Determinismus: small-transcribe-3 schwankt leicht zwischen Läufen (7 von 45 Datei×Varianten), mini nur 2, mini-2602 0.
- Geschwindigkeit: 5–15 s je Audio-Minute (chirp 5,6); small mit Liste ~10–12 s.
- Kosten: 413 Aufrufe, 114 Audio-min, **0,43 €** (Kostenbuch `docs/benchmarks/stt_mistral/kostenbuch.jsonl`, Deckel 5 €).
  Betrieb bei Peters Minuten (444 min/Monat Endtext): ~1,60–1,80 $/Monat.

**Teil B (echte Diktate, 67 kp/rg-Fälle auf der VM):** nicht gestartet, siehe oben. Damit gibt es auch keine getrennten
kp-Zahlen aus der Praxis; die 6 Oggs sind Peters eigene Stimme und stehen oben als „Peters Fälle“.
Realtime (optional) nicht gemessen, weil A nicht klar besser ist.

**Entscheidung (Regel C):** **nicht wechseln.** Voxtral erreicht chirp_3 nur mit Fachwortliste annähernd (5–6 statt 4 Hörfehler),
Zahlen besser, Seite gleich. Für einen Wechsel fehlt der Beleg an echten Diktaten (B), und der ist erst sinnvoll, wenn
Transcribe 3 regulär ist und der Training-Schalter aus ist → `FOLGEJOB-STT-MISTRAL-VERGLEICH-N3.md`.

**Geändert:** `tools/stt_mistral/voxtral_ab.py` (`--modell a,b`, `--varianten`, `--einzelwoerter`, Preis je Modell, 429-Wiederholung,
Bias-Grenze 500, Preview-Sperre für `--echt`), `tools/stt_mistral/fair_auswertung.py` (neu), Gate `tests/offline/test_voxtral_ab.py`
(20 Prüfungen grün). Kein Umbau von KaiScribe.
