# kaiscribe-rh59-punkt-senf-kopplung-n1 — RH59 16.12. (rg, Fuß rechts, 3.35.30, Nur Befund): drei Fehler

**Auftrag:** Georg 16.12.2026 ~09:3x (Foto, ohne Patientendaten). **Version:** 3.35.37 auf main (59ac086, enthält 3.35.35/36).
**Live:** nein – Ordi bleibt 3.35.34 bis Georgs Ok aus der Übung (Regel aus diagnose-beschreibung-n1-uebung). Protokoll-
Lesen am Büro-PC erst ab 20:15 → Folgeauftrag `kaiscribe-rh59-punkt-senf-kopplung-n1-herkunft` (eingereiht, ab 17.12. 20:15,
Ressource ordi). Gelaufen auf dem Hetzner (kein Browser, kein VM-Zugriff).

## Nachgestellt (offline, gleicher Weg wie EXE/Übung: nur_befund.fall_rendern)
Diktat wie im Foto, Vorlage `fuß_in_2_ebenen`, rg, ohne KI → genau Georgs Bild: Normaltext mit „Anzahl und Stellung“ und
„bei ordnungsgemäßen Gelenkwinkeln“, „Sto sehr durchbauter Gelenkspaltpunkt mäßiggradige …“ an der Stelle der
Gelenkflächen, „Zustand nach Arthrodese … Materialbruchs.“ hinten nach den Weichteilen angehängt.
Skript: `~/cj/work/kaiscribe-rh59-punkt-senf-kopplung-n1/rh59_nach.py <repo> roh|sauber`.

## 1. „Punkt“ an Wort geklebt („Gelenkspaltpunkt“)
- **Ursache:** Die Punkt-Regel (t1-punkt, punkt-satzende) wandelt nur das **ganze Wort** „Punkt“ um – absichtlich, damit
  Druckpunkt/Messpunkt/Punktion bleiben. Transcribe 1 hat „Gelenkspalt Punkt“ zu einem Wort zusammengeschrieben, also griff
  sie nicht. Getrennt („Gelenkspalt Punkt mäßiggradige“) wäre es schon in 3.35.30 umgewandelt worden. Ob das Kleben wirklich
  im STT-Rohtext passierte (und nicht in einem späteren Schritt), prüft der Folgeauftrag im Lauf-Protokoll.
- **Fix:** `befund_regeln._stt_klebepunkt` ≡ `befundRegeln.ts sttKlebepunkt`, Teil von `stt_woerter` (direkt nach der
  Spracherkennung, Nur-Befund-Sätze) und `stt_woerter_befund`/`_edits` (letzte Sicherung vor EOL/CAS/Zwischenablage, dort nur
  am Satzende): Wort endet auf klein „punkt“, Stamm ≥ 5 Buchstaben ohne Fugen-s → „Gelenkspalt.“, ein klein geschriebenes
  Wort danach wird groß („Gelenkspalt. Mäßiggradige …“). Bleiben: echte Komposita (Druck-, Schmerz-, Mess-, Mittel-, Ansatz-,
  Trigger-, Bezugs-, Zeit-, Endpunkt …), „McBurney-Punkt“, „…punkt 3“.
- **„Sto sehr“ → „knöchern“:** sicher nur vor „durchbaut…“ → Verhörer-Liste 2026-12-17a (2 Auto-Regeln, Satzanfang groß;
  „Sto sehr gut“ bleibt). Protokoll in `misheard_aenderungen.md`.

## 2. Herkunft „Zustand nach Arthrodese … Materialbruchs“
- **Code-Stand 3.35.30:** Im Nur-Befund-Weg (rg) kommt Senf-Text nur über „Senf <n> übernehmen“ in den Befund – und dann
  wörtlich im Senf-Wortlaut („Zustand nach MTP-I-Arthrodese mit Platte und Zugschraube, ohne Lockerungszeichen“). Im Befund
  stand ein anderer Wortlaut („… des Großzehengrundgelenks rechts …“, „Kein Nachweis von Lockerungszeichen oder eines
  Materialbruchs“; „Materialbruchs“ steht in der STT-Fachwortliste phrases.json). Der Lektor ändert nur Rechtschreibung,
  der Beschreibungs-Schritt kam erst mit 3.35.35. **Einschätzung: diktiert, kein Senf-Verstoß.**
- **Beleg fehlt noch:** STT-Rohtext + Senf-Ablage RH59 liest der Folgeauftrag ab 20:15 mit dem neuen Werkzeug
  `tools/vm/_diag/rh_herkunft_diag.py 20261216 59` (nur lesen, maskiert). Stünde der Satz nicht im Rohtext → Ursache, Fix,
  Soll-Fall dort.

## 3. Kopplung Normalsätze ↔ Arthrodese (Grundgerüst)
- **Ursache:** Die feste Fuß-Regel (georg-fuss-winkel-1512) griff nur bei auffälligen Winkeln/Fußformen. Arthrodese stand nur
  als KI-Regel im Beschreibungs-Schritt (ab 3.35.35, nur Übung). Ohne KI (und in 3.35.30) blieben „Stellung … normal“ und
  „ordnungsgemäße Gelenkwinkel“ stehen; der Satz ohne passenden Normalsatz wurde hinten angehängt.
- **Fix (deterministisch, EXE klassisch + Nur Befund = Web):** `fuss_stellung_koppeln` ≡ `fussStellungKoppeln` (über
  `fuss_winkel_streichen`, also nach der KI im klassischen Weg und vor dem KI-Schritt im Nur-Befund-Weg). Nennen Diktat UND
  Befundteil des Fuß-Abschnitts (nicht verneint) Arthrodese/Versteifung, Osteosynthese (Platte, Schraube, Draht) oder
  Fehlstellung/Luxation:
  - „nach Form, Größe, Anzahl und Stellung der Phalangen …“ → „nach Form, Größe und Anzahl der Phalangen …“
  - „Das Fußgewölbe ist regulär ausgebildet bei ordnungsgemäßen Gelenkwinkeln.“ → „Das Fußgewölbe ist regulär ausgebildet.“
  - Vorfuß: „Die Stellung der Phalangen im Vergleich zu den Ossa metatarsalia ist ordnungsgemäß.“ fällt weg
  - Der Arthrodese-Satz steht mit seinen Material-/Durchbau-Sätzen direkt hinter dem Gewölbe-Satz (statt hinten angehängt).
  - Knie-Arthrodese ändert einen Fuß-Abschnitt im selben Befund nicht; „Keine Fehlstellung“ ändert nichts.
- RH59 jetzt (ohne KI): „Das Fußskelett ist nach Form, Größe und Anzahl der Phalangen, … normal. Das Fußgewölbe ist regulär
  ausgebildet. Zustand nach Arthrodese des Großzehengrundgelenks rechts mit Platte und Zugschraube. Kein Nachweis von
  Lockerungszeichen oder eines Materialbruchs. Knöchern durchbauter Gelenkspalt. Mineralgehalt … Normale Breite der Kompakta.
  Mäßiggradige Osteophyten-Randsaumbildungen am ehemaligen Gelenkspalt. Keine … Verkalkungen. Die Weichteile sind unauffällig.“
- Nicht geändert: die Reihenfolge im Ergebnis (Osteophyten vor Arthrodese) – eigene Regel, falls Georg das anders will.

## Tests
- Fixtures: `stt_satzzeichen` +6, `stt_woerter_befund` +2, `fuss_winkel` +5 (Kopplung) → PY ≡ TS 600/600; Verhörer 89/89 (PY ≡ TS).
- Regel-Register: neu `fuss-stellung-kopplung`, `punkt-satzende` erweitert; Soll-Fälle `RH59-FUSS-ARTHRODESE-KOPPLUNG`
  (Nur Befund, „Gelenkspaltpunkt“ + Arthrodese) und Gegenprobe `RH59-FUSS-OHNE-ARTHRODESE` → test_soll_faelle grün.
- Ganze Offline-Sammlung aus test.yml am Hetzner (tkinter-Attrappe): **118/118 grün**, Node pipeline 101/101, speechmike 159/159,
  audio, llm_anbieter, uebung 96/96 grün. test_diagnose_beschreibung (inkl. RH59-arthrodese-Aufzeichnung) grün.
- **Offen:** `tsc`/`eslint` (am Hetzner kein node_modules) → CI nach dem Push bzw. Freigabe-Beleg im Folgeauftrag;
  Freigabe-Beleg/VM-Gate/Browser-Weg für 3.35.37 → Folgeauftrag.

## Abschluss
RH59 (Fuß rechts): Alle drei Fehler sind behoben, in Version 3.35.37.
1. „Gelenkspaltpunkt“: Die Spracherkennung hatte „Punkt“ an das Wort geklebt. Jetzt wird daraus „Gelenkspalt.“ und der nächste Satz beginnt groß. Druckpunkt, Messpunkt und ähnliche Wörter bleiben. Aus „Sto sehr durchbaut“ wird „knöchern durchbaut“.
2. Der Arthrodese-Satz war nach dem Programmstand sehr wahrscheinlich diktiert und kam nicht aus dem Senf. Der Senf hatte einen anderen Wortlaut. Der Beleg aus dem Protokoll wird heute ab 20:15 nachgelesen.
3. Bei Arthrodese, Platte/Schraube oder Fehlstellung fällt jetzt „Stellung“ im ersten Satz weg, ebenso „bei ordnungsgemäßen Gelenkwinkeln“. Der Arthrodese-Satz steht direkt dahinter statt am Ende.
Alle Tests sind grün (118 Tests, dazu 2 neue Soll-Fälle RH59).
In der Ordi läuft weiter 3.35.34. Die neue Version kommt nach der Prüfung heute Abend in die Übung. In die Ordi kommt sie nach deinem Ok aus der Übung.
