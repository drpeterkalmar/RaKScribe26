# Bericht kaiscribe-kompakt-handy-n1 – KaiScribe Kompakt am Handy (Teil 1, 05.12.2026)

Peter (05.12.): „Bin ein paar Tage nicht in der Ordi. Bereite eine Testumgebung fürs Handy vor, ähnlich zum existierenden
original KaiScribe.“ → Version **3.35.0** (Commit 563ff25 auf main).

## Was gebaut ist
- **Web-Kompaktansicht** `https://drpeterkalmar.github.io/RaKScribe26/?ansicht=kompakt` (bzw. Vollansicht ☰ →
  „Kompaktansicht (Handy-Test)“, Wahl gemerkt; ohne Link bleibt die Web-App wie bisher). `web_app/src/Kompakt.tsx`:
  Kopfzeile „Test N · Untersuchung“ + Lämpchen (Antippen = Detail unter dem Kopf), gelber Testmodus-Balken, EIN Feld
  (Titel blau, ⚠-Zeilen rot, direkt editierbar mit Fingertipp-Cursor/Markierung), runder Aufnahme-Knopf, Übernehmen ·
  Neu strukturieren · Zurück · ⋯, BI-RADS/ACR-Leiste nur bei Mammo (gewählte Taste blau). Keine Popups.
- **Vorbefüllung = EXE-Logik:** `tools/kompakt_testfaelle.py` rechnet die 9 Testfälle mit `source_code/kompakt.py`
  (Senf-Basis, Normalgerüst, echte IB-Lab-Kette, Rho/Vara/Vorbefund, ⚠-Zeilen, kein Modell) → `web_app/src/kompakt_faelle.json`.
  Live in der Web-App gerechnet (Senf-Nachtrag, Leiste, Lämpchen, Kopf, Prüfzeilen) über `web_app/src/kompakt.ts`,
  gegen dieselben Fälle wie Python geprüft (`tests/offline/kompakt_gemeinsam.json`, 243/243 gleich).
- **Testfälle (synthetisch, keine Patientendaten, keine echten Nummern):** 1 Fuß li. FROG-Widerspruch · 2 Becken HIPPO ·
  3 Knie KOALA · 4 GWS SQUIRREL · 5 LWS Rho 8 · 6 Thorax ohne IB Lab · 7 Mammo unauffällig mit Vorbefund + Vara 18 ·
  8 Mammo auffällig BI-RADS 4, Vara 81, ohne Vorbefund · 9 LWS + Becken (2 Titel). Schalter im ⋯: „Senf kommt später
  (~20 s)“ (gelb → grün; Feld unberührt → neu aufgebaut, geändert → nur ⚠-Zeilen) und „Vara fällt aus“ (rot).
- **Diktat echt** über die bestehende Web-Kette (Handy-Mikro → chirp_3 → Modell, Praxis-Schlüssel wie im Original):
  Cursor/Markierung → wörtlich dort; sonst Ergänzung im passenden Abschnitt, danach automatisch „Neu strukturieren“
  (Schalter im ⋯, Standard an wie EXE). Nie automatisch kopieren.
- **Übernehmen** = Testmodus: kopiert in die Zwischenablage, Fußleiste „Testmodus – würde jetzt ins CAS übernommen“;
  mit ⚠-Zeile erst eine Warnung (zweites Antippen innerhalb 15 s = trotzdem).
- **Rückmeldung:** ⋯ → „Rückmeldung …“ → Mail an hermes@roentgen-am-kai.at, Betreff „KaiScribe Kompakt Handy-Test – <Fall>“
  mit Fall, Schaltern, Version, Notiz und dem (synthetischen) Befundtext; am iPhone zusätzlich „Teilen …“.
- **EXE-Schönheitsfehler aus den Screenshots (3.35.0, nur main, NICHT eingespielt):** Lämpchen-Detail in der Statuszeile
  unten (verdeckt den Titel nicht mehr, auch per Klick), Fenster 560×500 statt 560×720, ACR/BI-RADS-Leiste unter dem Kopf
  (⋯-Menü überdeckt sie nicht) mit markierter Taste, Menü „Feld leeren“ statt „Clear all“, IB-Lab-Satz im Befund ohne
  eigenen Absatz und ohne Orange (Farbe wird ohnehin nie kopiert), IB-Lab-Hinweis mit eigenem ⚠ nicht mehr doppelt.
  Gleiches in der Web-Ansicht.

## Prüfungen
- Offline: `test_kompakt.py` (+4 neue Prüfungen), `test_kompakt_ui.py` (+6), neu `test_kompakt_web.py` (in test.yml:
  Fälle = kompakt.py-Stand, TS ≡ PY, Testmodus/mailto/keine Popups). Alle 86 Offline-Gates am Mac gelaufen: 84 grün,
  `test_maske_ablauf.py` und `test_live_anzeige_aus.py` waren am Mac schon VOR dieser Änderung rot (gleiches Ergebnis auf
  8c8971f), auf GitHub grün.
- E2E `tools/e2e_kompakt_web.py`: **WebKit, iPhone 13, 390×844**, Netz komplett gespielt (OAuth, chirp_3, Gemini, Drive;
  jeder andere Aufruf abgebrochen und gezählt = 0) → **Google-Kosten 0 $**. 40 Prüfungen grün (WebKit und Chromium):
  Gate ohne Schlüssel, alle 9 Fälle = EXE-Vorschlag, Lämpchen grün/gelb/rot + Detail unter dem Kopf, Diktat an Cursor,
  Markierung ersetzt, Ergänzung + Auto-Neu-strukturieren, Zurück, Rückgängig, Übernehmen-Warnung + Testmodus, Leiste
  markiert/setzt BI-RADS, Menü überdeckt Leiste nicht, Senf später (unberührt/geändert), Vara-Ausfall, mailto,
  Vollansicht ↔ Kompakt gemerkt, keine Popups, keine Skriptfehler.
- Die bestehenden Web-E2E mit echtem Google (`tools/e2e_*_web.py`) bewusst NICHT gelaufen (Testgrenze Google 0 $); die
  Web-Kette selbst ist unverändert (nur neue Ansicht + `hinweis()` statt `alert` in Kompakt).
- Screenshots: Dokumente › KaiScribe-Kompakt › Handy (1_fuss_vorbefuellt, 2_lampe_detail, 3_lampe_gelb_senf_spaeter,
  4_mammo_vorbefuellt, 5_menue, 6_mammo_vara_rot, 7_mehrfach).

## Schlüssel am iPhone
Ob Peters iPhone den Praxis-Schlüssel für github.io schon hat, ist von hier nicht sichtbar (localStorage je Gerät und
Adresse; der Übungsdienst dexa:8555 zählt nicht). Kommt beim Link das Schlüssel-Fenster: „Schlüssel-Datei wählen →
Durchsuchen → Google Drive → Röntgen am Kai › Projekte › RIS-Mods › RaKScribe + Brücke › rakscribe-praxis-key.json“,
einmal genügt. Ohne Schlüssel: „Testfälle ohne Schlüssel ansehen“ (alles außer Diktat/Neu strukturieren). Keine
Bitwarden-App nötig (Peter nutzt sie seit 22.11. nicht).

## Teil 2 / offen
- Kein Büro-PC in Teil 1. Die EXE-Korrekturen brauchen den Windows-UI-Test (Fall K) und gehen mit dem schon wartenden
  Einspiel-Auftrag `kaiscribe-kompakt-n2-einspielen` (nach Peters „passt“, Karte #707, ab Mo 07.12. 17:30) live – dort als
  Nachtrag angehängt (3.35.0 statt 3.34.0 einspielen, Fall K mit den neuen Prüfungen, neue Screenshots). Kein eigener
  Einspiel-Auftrag (ein Einspielen je Programm).
- Erkenntnisse aus Peters Handy-Tests vor n2 in die EXE (Folgejob nur bei Bedarf).

## Abschluss
1. Probelink fürs iPhone: https://drpeterkalmar.github.io/RaKScribe26/?ansicht=kompakt
2. Es sieht aus wie Kompakt in der Ordi: ein Feld, schon vorbefüllt, Lämpchen oben rechts (antippen = Details).
3. Unter ⋯ → „Testfall …“ gibt es 9 erfundene Fälle (Fuß, Becken, Knie, Wirbelsäule, LWS mit Rho, Thorax, 2× Mammo, LWS + Becken) und die Schalter „Senf kommt später“ und „Vara fällt aus“.
4. Diktieren: großer roter Knopf = Start/Stopp. Vorher ins Feld tippen = Text kommt genau dort hin, sonst als Ergänzung in den passenden Abschnitt.
5. „Übernehmen“ schickt nichts ins CAS, es kopiert nur und zeigt „Testmodus“.
6. Rückmeldung: ⋯ → „Rückmeldung …“ (Mail an Hermes) oder einfach Screenshots hier in den Chat.
7. Schlüssel: Kommt das Schlüssel-Fenster, „Schlüssel-Datei wählen → Durchsuchen → Google Drive → Röntgen am Kai › Projekte › RIS-Mods › RaKScribe + Brücke › rakscribe-praxis-key.json“. Ohne Schlüssel kannst du die Fälle trotzdem ansehen.
8. Die Schönheitsfehler aus den EXE-Bildern sind behoben (Lämpchen-Text, Fensterhöhe, BI-RADS-Taste markiert, „Feld leeren“, IB-Lab-Satz im Befund). Live in der Ordi erst mit dem Einspielen nach deinem „passt“ (Karte #707).
9. Bilder vom Handy: Dokumente › KaiScribe-Kompakt › Handy.
