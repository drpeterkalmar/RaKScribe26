# kaiscribe-t1-punkt-n1 — gesprochenes „Punkt“ → „.“ (Teil 1: Bau)

**Auftrag:** Peter 15.12.2026 (RaK Senf): „Bitte ‚.‘ statt ‚Punkt‘“ – LWS in 2 Ebenen, Befundzeile „…skonvexe Skoliose Punkt“, KaiScribe Kompakt, kp.
**Version:** VERSION_NEU (auf main, enthält 3.35.20–3.35.23). **Live:** noch nicht – Einspielen/Abnahme macht der Folgeauftrag
`kaiscribe-t1-punkt-n1-einspielen` (Peters Wort 15.12. 10:31: heute in der Ordi-Zeit tauschen, nicht bis 20:10 warten).

## Ursache
- Seit 14.12. erkennt Transcribe 1 (Modus VERBATIM) den Endtext für kp+rg. VERBATIM schreibt gesprochene Satzzeichen als
  **nacktes Wort** („Skoliose Punkt“, oft auch „Skoliose Punkt.“), Chirp 3 schrieb „{Punkt}“.
- `stt_satzzeichen` kannte nur die Marken in geschweiften Klammern.
- Belegter Durchrutsch-Pfad (offline nachgestellt): **Nur Befund** (`nur_befund.saetze`) wandelte „Punkt“ nur um, wenn
  danach Leerzeichen/Ende kommt – „Skoliose Punkt.“ blieb wörtlich stehen
  (`['LWS in 2 Ebenen Punkt.', 'Rechtskonvexe Skoliose Punkt.', …]`). Kurzsätze/Wächter zerlegen zwar an „Punkt“, übernehmen
  aber Teilsätze wörtlich; die KI sieht das Wort ebenfalls.
- **Lücke:** Das Lauf-/EXE-Log vom 15.12. (X:\KaiScribe\Programm\rakscribe.log, Lauf-Datei kp LWS) liegt nur am Büro-PC/X:;
  in Teil 1 war kein Zugriff erlaubt. Der Folgeauftrag liest die Zeile `[STT] transcribe1 ok …` und den Pfad (Nur Befund
  oder KI) nach – ohne Patientendaten.

## Fix
- **Eine zentrale Stelle:** `stt.endtext_worker` → `satzzeichen_woerter` → `befund_regeln.stt_woerter` für JEDEN Endtext
  (Transcribe 1, Rückfall chirp_3, chirp per Schalter). Live-Anzeige unverändert.
- **Absicherung:** `stt_satzzeichen` (Marken + nackte Wörter), `nachbearbeiten` → `stt_woerter_befund` (Wort am
  Zeilenende im fertigen Befund), `nur_befund.saetze`. TS-Zwilling `sttWoerter`/`sttWoerterBefund` (Web).
- Regeln: „Punkt“ → „.“, „Doppelpunkt“ → „:“, „Semikolon“/„Strichpunkt“ → „;“, „Fragezeichen“ → „?“, „Ausrufezeichen“ → „!“;
  Leerzeichen davor weg, Großschreibung danach wie diktiert, „. .“/„, .“/„Punkt.“ → ein Zeichen. Nie Teilwörter
  (Punktion, punktförmig, Druck-/Schmerz-/Messpunkt), nie nach Artikel/Präposition („am Punkt“, „am tiefsten Punkt“), nie vor
  einer Zahl („Punkt 3“), nie am Textanfang. „neue Zeile“/„Absatz“ bleiben wie bisher (die Zerleger kennen sie).
- **Komma:** „2 Komma 5 mm“ → „2,5 mm“; sonst „Komma“ → „,“. Steht ein **Zahlwort** daneben („zwei Komma fünf“), bleibt das
  Wort „Komma“ stehen – sicher ist dort nicht, ob ein Dezimalkomma gemeint ist, und eine Zahl darf nie zerstört werden.

## Tests
- Fixtures `stt_satzzeichen` +19 Fälle (nackte Wörter), neu `stt_woerter_befund` (2); PY 592 PASS + TS 543/543.
- `test_stt_transcribe1` (+4: zentral nach T1, chirp per Schalter, None, Nur Befund), Soll-Fälle, Nur-Befund-EXE/-UI,
  Kompakt, Übung/Parität, tsc + eslint grün; ganze Offline-Sammlung aus test.yml gelaufen.
- Unabhängig von dieser Änderung rot (auch auf dem Stand vor dem Fix): `test_maske_ablauf` (36 ✗), `test_sm_waechter_absturz`
  (Zeitmessung), `test_live_anzeige_aus` (Zeitabhängig, auf altem Stand mal grün, mal rot). `test_sm_waechter_bleibt` (Test-Attrappe
  ohne Pegel-Felder) hat parallel 3.35.23 behoben.
- Skill `rakscribe26-pipeline` (Pitfalls): Lehre „VERBATIM = nackte Satzzeichen-Wörter“ ergänzt.

## Abschluss
„Punkt“ wird jetzt zu „.“ – direkt nach der Spracherkennung und noch einmal im fertigen Befund (auch Doppelpunkt,
Semikolon, Fragezeichen, Komma; „2 Komma 5“ wird „2,5“). Wörter wie Punktion oder „am Punkt“ bleiben.
Version VERSION_NEU ist fertig gebaut und getestet. Das Einspielen läuft gleich anschließend als eigener Schritt
(heute in der Ordi-Zeit, mit Sicherung, nie während eines Diktats); die Arzt-PCs holen es beim nächsten CAS-Start.
