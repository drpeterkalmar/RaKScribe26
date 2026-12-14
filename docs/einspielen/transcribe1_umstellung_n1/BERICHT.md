# Bericht kaiscribe-transcribe1-umstellung-n1 (Stand 15.12.2026 00:50)

## Erledigt
- Schalter je Befunder `chirp | transcribe1` (Schalter-Datei X:\KaiScribe\Daten\spracherkennung.json, alle 30 s neu gelesen,
  fehlt → chirp), Transcribe 1 im Endtext-Weg von KaiScribe und Kompakt (Modell gemini-transcribe-1, Ort eu, VERBATIM, de-DE),
  Rückfall auf chirp_3 bei Fehler/Timeout/leerem Text mit Logzeile `[STT] transcribe1→chirp Grund …`, 429 → ein Retry.
- Token über keys (eigenes Dienstkonto Praxis-Projekt rakscribe, Feld „transcribe1“ im Praxis-Schlüssel), nie rakscribe-test.
- nutzung.py: stt_s mit Art transcribe1 und Dauer je Aufruf (auch chirp).
- Mitlauf: schon mit Transcribe 1 erkannte Fälle nicht doppelt; Bericht 22.12. mit Echtbetrieb-Abschnitt (kp + rg).
- Spezialwortliste (tools/transcribe1/vokabel_bauen.py → phrases.json): zuerst belegte Fehlhörer, dann Fachbegriffe, 1000 Begriffe.
  Messung an 51 echten Diktaten (VM, 0,24 $): 85er WER 38,5 %, 300er 37,4 %, 1000er 37,5 % → Paket nimmt die 300er.
- Gemerged nach main als **3.35.19** (89d1352), EXE-Bau gestartet. Tests: test_stt + test_stt_transcribe1 grün.

## Abweichung vom Brief
- Der Brief wollte einen Praxis-Fix auf 3.35.15. Inzwischen läuft auf X: 3.35.18 (seit 15.12. 00:18). Ein Fix auf 3.35.15 wäre ein
  Rückschritt; deshalb kommt die Änderung als 3.35.19 (enthält 3.35.18). Zweig praxisfix-3.35.15-transcribe1 bleibt ungenutzt.
- Kostenbremse: Abnahme + Einspielen laufen als Folgeauftrag (FOLGEJOB-ABNAHME-EINSPIELEN.md), Büro-PC aus → über die VM.

## Offen (Folgeauftrag kaiscribe-transcribe1-umstellung-n2)
Bau/UI-Test 3.35.19 prüfen, Freigabe-Beleg, Gastkopie-Abnahme 451898 (L1–L4 + Rückfall + Umschalten), Tausch vor 06:30 bzw. ab 20:10,
Schalter kp+rg=transcribe1, Cron 12:30, Skill-Ablauf, Abschluss an RaK Senf, Zahl „vorher falsch – jetzt richtig“.
Bekannt rot, nicht von hier: Gate „EXE-Bau am Büro-PC“ in Tests (auch auf main 42f2dc0 rot).

## Abschluss
Transcribe 1 ist fertig gebaut und kommt als KaiScribe 3.35.19, für Peter und Georg gleich.
Noch nicht eingeschaltet: Die Abnahme am Testpatienten und der Tausch laufen gleich als eigener Auftrag, frühestens heute Nacht vor 06:30, sonst heute Abend ab 20:10.
Fachwortliste: 300 Wörter, zuerst die bisher falsch verstandenen. Fehlerquote an 51 echten Diktaten: 85er-Liste 38,5 %, 300er 37,4 %, 1000er 37,5 %.
Zurück auf Chirp geht ohne neue Version, nur mit dem Schalter, in Minuten („Chirp zurück“ in RaK Senf).
