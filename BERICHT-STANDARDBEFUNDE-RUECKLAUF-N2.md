# Bericht standardbefunde-ruecklauf-n2 (16.12.2026) – Standardbefunde Teil 2 nach Georgs Rücklauf

Folgejob von standardbefunde-roentgen-ruecklauf-n1. **Version 3.35.34** (main a7ae196, enthält 3.35.32; 3.35.33 ersetzt – CT Kiefergelenke/CT Unterkiefer hingen sonst an der neuen Röntgen-Vorlage). Sheet am 16.12. 14:30
neu gelesen: seit 15.12. 20:31 **keine Änderung** in einem Blatt. Die 8 Rückfragen sind also noch offen.

## Abschluss
Georg, deine Standardbefunde Teil 2 sind eingebaut (Version 3.35.34).
Neu (11): Röntgen Gesichtsschädel, beide Kiefergelenke, Kiefergelenk je Seite, beide Felsenbeine, Unterkiefer, Oberkiefer, Schädelbasis/Sella, Sternoklavikulargelenk – dein „ok“, Text wörtlich.
Ultraschall Oberbauch, beide Nieren, Oberbauch mit Nieren: dein Text wörtlich.
Deine Titel gelten jetzt: Clavikulaaufnahme, Kahnbeinserie, Beide Schultergelenke a.-p. unter Belastung, Becken a.-p. (im Stand) mit beidseitiger Hüftprothese, Schrägaufnahme/Neuroforaminaaufnahmen der HWS, Sonographie des Abdomens.
Mortise view heißt jetzt „Sprunggelenk in 2 Ebenen“, die doppelte Vorlage ist weg.
Fuß: Wird eine auffällige Winkelmessung diktiert (z. B. Hallux valgus, Plattfuß), fallen die zwei ersten Sätze weg.
Die Prüfungen sind grün (Soll-Fälle 103/103, Browser 92/92, Windows-Test). In Ordi und Übung kommt 3.35.34 heute ab 20:10 mit dem Abend-Tausch, nach einer letzten Freigabe-Prüfung.
Offen: deine 8 Rückfragen vom 15.12. (Liste unten). Bis zur Antwort bleibt dort der bisherige Text.
👉 Georg: Rückfragen 1–8 im Sheet (Kommentarfeld) beantworten, bis 18.12.

## Je Modalität
| Blatt | übernommen | neu | Titel neu | Rückfragen offen |
|---|---|---|---|---|
| Röntgen | – (15.12.: 17) | 8 (Z7–Z11, Z14, Z15, Z40) | 5 + Mortise → Sprunggelenk in 2 Ebenen | 7 (Nr. 1–7) |
| Ultraschall | – (15.12.: 5) | 3 (Z6, Z8, Z9) | Sonographie des Abdomens (weiblich/männlich/komplett) | 1 (Nr. 8, Schilddrüse) |
| übrige Blätter | – | – | – | – |
Nicht übernommen (kein Eintrag von Georg): Röntgen Nierenleeraufnahme, Präparatradiographie; 7 Ultraschall-Vorschläge ohne Eintrag.
Reste in den Freitext-Zellen Röntgen Z7–Z9, Z11 (übergelaufene NNH-Zeilen) ignoriert.

## Was geändert ist
- **templates.json** – neue Schlüssel `röntgen_gesichtsschädel`, `röntgen_kiefergelenke_beidseits`, `röntgen_kiefergelenk`, `röntgen_felsenbeine`, `röntgen_unterkiefer`,
  `röntgen_oberkiefer`, `röntgen_schädelbasis_sella`, `röntgen_sternoklavikulargelenk` (Vorschlag aus der Zeile wörtlich: Normaltext + Normal-Ergebnis),
  `sonografie_oberbauch`, `sonografie_nieren`, `sonografie_oberbauch_nieren` (Georgs Freitext wörtlich).
  - „Röntgen des <Seite> Kiefergelenks“: Titel „Röntgen des Kiefergelenks“, die Seite kommt aus der CAS-Leistung/dem Diktat
    („Röntgen des Kiefergelenks links“, Ergebnis „… des Kiefergelenks links.“). Kiefergelenk zählt dafür als paarige Region.
  - Tippfehler korrigiert: Oberbauch und Oberbauch+Nieren „Die Milz o. B..“ → „o. B.“; Nieren „Das Nieren-Becken normweit.“ →
    „Das Nierenbecken normweit.“ Sonst wörtlich (auch „Pancreas“, Gedankenstriche, Ergebnis „Unauffälliger Befund.“).
  - Titel (nur Titelzeile, Text unverändert): `clavicula` → Clavikulaaufnahme, `naviculareserie` → Kahnbeinserie,
    `schultergelenke_a-p_unter_belastung` → Beide Schultergelenke a.-p. unter Belastung, `beckenübersicht_mit_beidseitiger_hüftprothese`
    → Becken a.-p. (im Stand) mit beidseitiger Hüftprothese, `schrägaufnahme_der_halswirbelsäule` →
    Schrägaufnahme/Neuroforaminaaufnahmen der Halswirbelsäule, `sonografie_abdomen_weiblich/_maennlich/_komplett` → Sonographie des Abdomens.
    Schlüssel bleiben (Brücke, Soll-Fälle). Ein Titel mit „Beide …“ bekommt bei bds.-Leistung kein „beidseits“ dazu (PY ≡ TS).
  - `sprunggelenk_mortise_view` entfernt (Georg Z72 „Doppelt weg“); Diktat „Mortise“ → `sprunggelenk_in_2_ebenen` (detect.py ≡ detect.ts).
    Ein Mortise-Kürzel gibt es im CAS-Katalog nicht – nichts umzuhängen.
- **Erkennung** (vorlagen_vorrang.json, EXE = Web): Diktat bzw. Leistungstext beginnt mit Kiefergelenk(e)/bds., Felsenbein/Schläfenbein/
  Pyramiden, (Kiefer) Unter-/Oberkiefer, Schädelbasis/Sella, Schädel Gesicht/Gesichtsschädel, Sternoclavikular-, (Sono) Oberbauch
  (+ Niere), (Sono) beider Nieren; Clavikula/Klavikula → `clavicula`. OPG, DVT, MRT/CT bleiben bei ihren Vorlagen. Die drei
  Abdomen-Vorlagen werden nicht mehr über den (jetzt gleichen) Namen gewählt: „Sonographie des Abdomens“ = männlich wie bisher,
  „weiblich“/„komplett“ im Diktat bzw. die CAS-Leistung entscheiden.
- **CAS-Leistung → Vorlage ohne neue Brücke** (cas_vorlagen.neue_vorlage): Die Brücke in der Ordi ordnet diese Leistungen noch
  „allgemein“ bzw. „?“ zu. Erkennt der Leistungstext eine der 11 neuen Vorlagen („Kiefergelenk links“, „Sono Oberbauch + Nieren
  Retrop“ …), gilt sie – nur für diese 11, alle anderen Leistungen bleiben wie die Brücke sie zuordnet.
- **ris-mods** `katalog/kuerzel_vorlage.tsv` (b531c21b + 0df10e8e: Schlüssel röntgen_* wie 3.35.34, Sono Nieren soni/usnr, gepusht): 37 Kürzel auf die neuen Vorlagen (gesicht, schg; kiefgel2, kieb;
  kiefgel/l/r, kiel, kier; pyrb, schl, wfs2; uk*, ok*; schb, schäba, sel; stc*, stecla*; usob, soob; usobn, usob+). Generator-Prüfung
  gegen 3.35.33: falsch 0, ungeprüft 0. Wirkt erst mit dem nächsten Brücken-Bau (dann Windows-Prüfung Pflicht) – bis dahin macht
  KaiScribe dieselbe Zuordnung über den Leistungstext. us1–us5 stehen nicht im Leistungskatalog → keine Zeile (Diktat entscheidet).
- **Fuß-Regel** (Georg Z62/Z66): `befund_regeln.fuss_winkel_streichen` ≡ `befundRegeln.fussWinkelStreichen`, nach der KI in
  pipeline.py/pipeline.ts. Nennt das Diktat eine auffällige Winkelmessung/Fußform (Hallux valgus/varus, Digitus quintus varus,
  Metatarsus primus varus, Pes planus/cavus/…, Platt-/Senk-/Spreiz-/Knick-/Hohlfuß, abgeflachtes/erhöhtes Längsgewölbe,
  „…winkel … vergrößert/pathologisch“), nicht verneint, fallen im Befundteil „Das Fußskelett ist nach Form, Größe, Anzahl und
  Stellung … normal.“ und „Das Fußgewölbe ist regulär ausgebildet bei ordnungsgemäßen Gelenkwinkeln.“ weg (auch „beidseits“-Form).
  Mit IB-Lab FROG (auffällig) ersetzte KaiScribe beide Sätze schon bisher durch die FROG-Sätze – unverändert.
- **Lektor**: schreibt „Clavikulaaufnahme“/„Klavikula“ nicht um – Überschriften und Vorlagensätze sind im Lektor-Wächter
  gesperrt („Überschrift“, „Vorlagensatz“). Keine Änderung nötig.
- Regel-Register `georg-standardbefunde-ruecklauf-n2-1612`, `georg-fuss-winkel-1512`; Soll-Fälle STB2-* (15: Gerüst beim Öffnen je
  neue Vorlage mit der CAS-Leistung, wie die Brücke sie heute liefert; Mortise; Fuß-Winkel + Gegenprobe verneint); 8 bestehende
  Soll-Fälle auf Georgs Titel nachgezogen. Plan: `docs/standardbefunde/ruecklauf_teil2_2026-12-16_plan.md`.

## Prüfung 15.12. eingespielt?
Ja: 3.35.30 (enthält c58b103 + 1cbd2d4 = Georgs Texte vom 15.12.) seit 15.12. 22:35 auf X:, Übung 3.35.30 (Berichte
kaiscribe-kompakt-lws-becken-n1 / kaiscribe-phlebo-bibliothek-an-n1-einspielen). Nichts nachzuholen.

## Rückfragen an Georg (weiter offen, nicht geraten – bisheriger Text bleibt)
1. Becken + Hüfte (Röntgen Z53): „Beckenübersicht und Hüfte“ aus deinem Becken-Normaltext (Kommentar Z55) + deinem Hüftgelenk-Text neu zusammensetzen?
2. Normale Beckenübersicht (Kommentar Z55): Soll dein Normaltext „Becken a.-p. (im Stand) …“ den Text von „Beckenübersicht stehend“ (Z45) ersetzen?
3. Becken mit einseitiger Hüftprothese (Z56): dein Text sagt „beidseits“ – wie soll es bei einer Seite heißen?
4. Ganzaufnahme der Wirbelsäule (Z75): flache re-li-re-konvexe Skoliose wirklich als Normalbefund?
5. ISG (Z48): Titel „Iliosakralgelenk a.-p.“ (Einzahl) gewünscht? (Titel bleibt bis dahin „Iliosakralgelenke a.-p.“)
6. Skaphoidaufnahme (Z36): gleicher Befund wie Kahnbeinserie oder nur umbenennen?
7. Kombinationsbefunde HWS + Funktion / + Neuroforamen / beides (Z18), LWS + Funktion + Schrägaufnahmen (Z47), Kahnbeinserie + Handgelenk (Z32): aus den Einzeltexten zusammensetzen?
8. Schilddrüse (Ultraschall Z2): Volumen automatisch aus dem Diktat = neue Funktion; ohne Diktat Satz ohne Volumen?

## Belege
- Mac (Python 3.14-venv, Node 24): CI-Python-Reihe 114 Tests – rot nur test_sm_waechter_absturz, test_live_anzeige_aus,
  test_maske_ablauf, alle drei auf unverändertem main ebenso rot (Mac-Umgebung). befund_regeln PY+TS (580/580 TS), vorlagen_erreichbar
  (156 Vorlagen, 308 + 138 Fälle, EXE = Web), test_normalbefunde, widerspruch_matrix (Web = EXE), test_cas_leistungen,
  pipeline_test 101/101, kompakt_test 278/278, uebung_test 96/96, sync 27/27, tsc + eslint grün.
- GitHub 3.35.34 (a7ae196): Tests ✓ (49820307834), Build EXE ✓ (49820317170, Release 3.35.34 Latest), Windows UI-Test ✓ (49820795807), Pages ✓ (49821639138).
- GitHub 3.35.33 (2780d0b): Tests ✓ (49813207058), Build EXE ✓ (49813214673), Windows UI-Test ✓ (49813601904), Pages ✓.
- EXE 3.35.34: KaiScribe.exe 57 380 911 B, SHA256 `0e75321e7a7177d28567151aff7dc2e34116384a48ed534d0fb42b05dc136813` (Release-Asset).
  (3.35.33: 57 380 372 B, `349e4f16…caa6`, Kopie ~/dev/RaKScribe26-work/ruecklauf_n2/exe/KaiScribe.exe – nicht mehr einspielen.)
- Freigabe-Beleg: 3.35.33 grün (docs/freigabe/3.35.33.md: EXE 103/103, Browser 92/92, VM-Gate grün). Für 3.35.34 läuft
  `freigabe.py pruefen` als Schritt 1 im Einspiel-Job (dauert mit VM-Gate länger als dieser Lauf; ein Versuch hier brach an der
  10-Minuten-Grenze ab, Restprozesse beendet).

## Einspielen
Nachtrag an `kaiscribe-punkt-satzende-n1-einspielen` (startet 16.12. 20:10, Ordi exklusiv): 3.35.34 statt 3.35.32 –
erst Freigabe-Beleg 3.35.34, nur bei grün `vm_tausch.py exe 3.35.34`, Übung „Heute live“ = 3.35.34; bei rot 3.35.32.
Brücken-Bau (ris-mods-Kürzel) nicht in diesem Tausch – bis dahin ordnet KaiScribe über den Leistungstext zu.
