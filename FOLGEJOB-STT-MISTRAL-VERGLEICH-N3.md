# stt-mistral-vergleich-n3 – Voxtral an echten Diktaten (Teil B aus n2), erst wenn beides erfüllt ist

Vorlauf: BERICHT-STT-MISTRAL-VERGLEICH-N2.md (06.12.2026). Teil A: chirp_3 4 Hörfehler, Voxtral Small Transcribe 3 + 401er-Liste 5,
Mini Transcribe 3 + Liste 6; ohne Liste 9–11. Empfehlung „nicht wechseln“.

## Start nur, wenn
1. Kanban #561: Peter hat in console.mistral.ai → Admin → Privacy „Data usage for improving our services“ ausgeschaltet (Notiz
   mit Datum auf der Karte), UND
2. `docs.mistral.ai/models/voxtral-small-transcribe-3-0` (bzw. mini) steht NICHT mehr auf „Public Preview“ (Training-Opt-out
   gilt laut help.mistral.ai nicht für Preview-Modelle). Prüfen per curl; `PREVIEW` in `tools/stt_mistral/voxtral_ab.py`
   dann für das reguläre Modell anpassen (Gate anpassen).
Fehlt eins: nichts messen, Notiz auf #561, fertig.

## Messung
- VM-Skript nach Muster `tools/vm/chirp_fachwort/cfw_messen.py` (dieselben 67 kp/rg-Fälle, Referenz wie dort, chirp-Texte
  aus `%LOCALAPPDATA%\chirp_fw\mess_ohne.jsonl` = 0 Google-Kosten). Schlüssel als Datei, nach dem Lesen löschen. Audio nur
  von der VM an api.mistral.ai, zurück nur Summen (FH gesamt/Liste/selten/Seite/Zahl, kp und rg getrennt, je Fall
  besser/gleich/schlechter).
- Varianten: bestes Modell aus n2 ohne / mit 401er-Liste (`context_bias`). ~35 min × 2 ≈ 0,30 €; Deckel 5 €.
- Entscheidung nach Regel C aus n2 (wechseln nur bei FH ≤ chirp_3, Seite 0, Zahlen/Verneinung nicht schlechter).
Kein Umbau von KaiScribe. Meldungsruhe.
