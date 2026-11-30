# Bericht kaiscribe-nummern-zeller-n1 (Georg 30.11.2026): Ergebnis sofort lückenlos + „Zeller-Ortens-Sklerose“

Stand: auf main als **v__VERSION__**, **nicht eingespielt**. Einspielen + Abnahme an 451898 macht der Folgejob
(`FOLGEJOB-KAISCRIBE-NUMMERN-ZELLER-N1-EINSPIELEN.md`).

## 1. Automatische Neunummerierung (Georg: „Wenn wir Punkte ändern, musst du direkt die Punkte darunter auch ändern“)
- Regel `befund_regeln.nummern_edits/ergebnis_lueckenlos` ≡ `befundRegeln.nummernEdits/ergebnisLueckenlos`. Sie ändert
  nur die Nummern am Zeilenanfang im Abschnitt „## Ergebnis“, Zeichen für Zeichen; Cursor und Markierung bleiben stehen
  (`cursor_nach_edits`).
  - Georgs Foto: 1, 2, 3, 6, 8, 9 → 1–6. Ein Punkt übrig → ohne Nummer (v3.18.3); wieder ≥ 2 → nummeriert.
  - Einfügen in der Mitte und Verschieben rücken nach. Eine Fortsetzungszeile gehört zum Punkt davor.
  - Unverändert bleiben Befundtext, „L2/L3“, „12 mm“, Datum am Punktanfang und „5. Rippe …“ (Ordnungszahl).
  - Ein Absatz ganz ohne Nummern bleibt ebenfalls unverändert (wörtlicher Ordi-Baustein v3.7.2, IB-Lab-Absatz „LAMA
    ohne Ganzbein-Abschnitt“). Beide Fälle hatte erst die Gate-Suite gezeigt; sie sind jetzt Fixtures.
- EXE: `<<Modified>>`/KeyRelease löst den Lauf 300 ms entprellt aus (Tippen, Diktat-Ergänzung, INS, Reset, Restructure).
  - Während Aufnahme/Pause/Verarbeitung wird nicht nummeriert, denn eine laufende Ergänzung fügt an gemerkten Stellen
    ein. Der Lauf kommt dann 1 s später nach.
  - Vor EOL und für den CAS-Brief wird immer nummeriert; die Zwischenablage beim Kopieren ist immer lückenlos.
  - Strg+Z (Stand vor dem letzten KaiScribe-Schritt) ist unverändert.
- Web: Effekt 300 ms nach jeder Änderung (nicht während Aufnahme/Verarbeitung), der Cursor bleibt.
  `copyTextToClipboard` (Kopieren/EOL) gibt nur lückenlosen Text weiter.

## 2. „Neue Zeller-Ortens-Sklerose“
- Log ab 20:57 gelesen, nur lesend über den Ordi-Hermes (VM nicht erreichbar).
  - Diktat 20261130139, rg, CASWS10, KaiScribe 3.31.0, 14:19–14:24 (nicht vormittags). Neuer Befund per INS, keine
    Ergänzung.
  - **Der Begriff kam schon aus der Spracherkennung (Chirp):** Das Roh-Transkript endet mit „… Neoarthrosis interspinosa
    L2 bis S1. neue Zeller-Ortens-Sklerose“. Die KI hat ihn in den Befund nach „Mineralgehalt regelrecht.“ gesetzt.
  - Im übergebenen CAS-Brief (`.rakscribe.txt`, 14:24) steht der Satz nicht mehr, rg hat ihn vermutlich im Kontrollfeld
    gelöscht (nicht belegt).
- **Was diktiert war, ist nicht belegt.** Dafür müsste man das Audio abhören bzw. neu transkribieren. Das hieße
  Patientenaudio aus der Praxis holen bzw. Google-Kosten (Testgrenze 0 $), deshalb nicht gemacht. Damit gibt es **kein
  Hörfehler-Paar** in `misheard_words.json`, nichts geraten.
- **Unklar-Gate neu:** `befund_regeln.unklare_begriffe` ≡ `befundRegeln.unklareBegriffe`. Ein Namens-Begriff
  „Name-Name-Endung“/„Name-Endung“, dessen Name weder in `vorlagen_vorrang.json` → `unklare_begriffe.bekannt`
  (436 Namen/Fachwörter) noch als Vorlagen-Wortstamm vorkommt, wird nicht übernommen.
  - Stattdessen kommt eine rote Prüfzeile mit dem Satz wörtlich: „„Neue Zeller-Ortens-Sklerose.“ nicht übernommen –
    „Zeller-Ortens-Sklerose“ unbekannt (Hörfehler?), bitte prüfen“. Das Ergebnis bleibt danach lückenlos.
  - EXE: CAS-Band rot, ohne CAS ein Kurzhinweis 20 s; das Protokoll zeigt nur die Zahl. Web: Statuszeile ⚠.
  - Restructure ist bewusst ausgenommen: Was der Arzt selbst getippt hat, hat Vorrang.
  - 0 Fehlalarme auf allen Vorlagen, Ordi-Bausteinen, Fixtures und Repo-Texten.
  - Ein neuer echter Name kommt in `bekannt` dazu, mit Fixture.

## Tests
- `befund_regeln_test.py` PY + Node: 520/520, mit Fixtures `lueckenlos` (20 + 3 Cursor) und `unklare_begriffe` (5).
- `test_nummern_lueckenlos.py` (EXE-Ablauf mit Tk-Attrappe: Entprellung, Cursor/Markierung, Pause, Kopieren, CAS-Brief).
- `test_unklare_begriffe.py`.
- Windows-UI-Test: neue Prüfung im echten tk.Text.
- Regel-Register: `ergebnis-lueckenlos`, `unklar-eponym` (Pflicht).
- Alle Offline-Gates der CI grün (am Hetzner mit tkinter-Attrappe).
- Angepasst: `test_cas_auftrag`/`test_speechmike_ablauf`, weil ein von Hand angehängter 2. Ergebnispunkt jetzt als „2.“
  hinausgeht.
- Nicht lokal geprüft: `tsc`/`eslint` der Web-App (keine node_modules am Hetzner), das prüft die CI.
- Ein 400/500-Zufallsvergleich zeigt: Python = Web.

Arbeitsdateien: `~/cj/work/kaiscribe-nummern-zeller-n1/` (Fixture-Bauer, Gate-Skript, Leseanfrage + Antwort).

## Abschluss
Die neue Version ist gebaut, aber noch nicht in der Praxis. Das Einspielen mit Test am Testpatienten folgt heute Nacht.
- Löscht, verschiebt oder ergänzt man im rechten Befundfeld Ergebnispunkte, stehen sie gleich wieder 1., 2., 3. … Aus
  „1, 2, 3, 6, 8, 9“ wird „1–6“. Bleibt ein Punkt übrig, hat er keine Nummer.
- Was nach CAS geht, ist immer lückenlos nummeriert.
- „Zeller-Ortens-Sklerose“ hat schon die Spracherkennung so geliefert (Diktat 14:21, letzte Worte). Was gesagt war,
  lässt sich ohne Abhören nicht belegen.
- Solche erfundenen Namens-Begriffe kommen künftig nicht mehr in den Befund. Stattdessen erscheint eine rote Prüfzeile
  mit dem Satz.
