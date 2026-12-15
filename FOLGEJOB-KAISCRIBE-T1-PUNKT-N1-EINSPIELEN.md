# kaiscribe-t1-punkt-n1-einspielen – KaiScribe VERSION_NEU („Punkt“ → „.“) freigeben, auf X: tauschen, abnehmen

Folge von `kaiscribe-t1-punkt-n1` (Bericht `BERICHT-KAISCRIBE-T1-PUNKT-N1.md`). main = **VERSION_NEU**, enthält 3.35.20–3.35.22
(Nur-Befund, SM-Wächter-Pausenschwelle, Phlebo-Satzbibliothek) – nichts davon zurückdrehen.

**ZEIT (Peter 15.12.2026 10:31, RaK Senf): „Bitte alles gleich fixen, ich arbeite heute bis abends und würde gerne noch
optimieren.“** = Peters ausdrückliches Wort für den Tausch in der Ordi-Zeit. NICHT bis 20:10 warten. Nie während eines
Diktats tauschen (laufende Aufnahme/Wächter-Diktat prüfen, sonst kurz warten). Kein Gemini-Notschalter.

## Ablauf
1. **Freigabe-Beleg** (Pflicht, Georg 12.12.): `tools/uebung/freigabe.py pruefen` für VERSION_NEU → `docs/freigabe/VERSION_NEU.json`
   grün. Release VERSION_NEU per `build-exe.yml` (workflow_dispatch) bauen, Windows-UI-Test grün.
2. **Sicherung + Rollback**: wie beim letzten Tausch (NB-Aufnahme 3.35.18/3.35.19 über die VM: `vm_tausch.py`, Rückweg
   `vm_tausch.py zurueck`). Alte EXE auf X: sichern, dann tauschen. Arzt-PCs holen das Update beim nächsten CAS-Start.
3. **Browser-/UI-Probe** (ein Browser, `--mute-audio`) und **Probe mit echter Aufnahme**: Testpatient 451898 (nie vidieren,
   sofort stornieren), Diktat mit „… Skoliose Punkt. Kein Gleitwirbel Punkt“ über Transcribe 1 (Schalter kp/rg): im Befund
   „.“, kein Wort „Punkt“; dazu „Punktion“ bzw. „am Punkt“ bleibt; Regression W0/W1/S1 wie gewohnt.
4. **Log-Beleg nachholen (Lücke aus Teil 1):** im Log `X:\KaiScribe\Programm\rakscribe.log` bzw. der Lauf-Datei
   (`X:\KaiScribe\Daten\laeufe`) den kp-Fall LWS vom 15.12. vormittags suchen: STT-Art (`[STT] transcribe1 ok` / Rückfall)
   und welcher Pfad den Satz wörtlich übernahm (Nur Befund / KI / Wächter). Keine Patientendaten in Bericht/Commit.
5. Übung (dexa:8555) nur mit grünem Beleg neu spiegeln (`vm_uebung.py auffrischen`).
6. Bericht `BERICHT-KAISCRIBE-T1-PUNKT-N1-EINSPIELEN.md`; `## Abschluss`: welche Version live ist (Peter: „kurz melden“).
