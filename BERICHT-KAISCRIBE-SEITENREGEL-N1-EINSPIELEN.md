# Bericht kaiscribe-seitenregel-n1-einspielen (Teil 2, Mac, Mo 21.12.2026 20:41–22:30)

**Stand: KaiScribe 3.35.75 freigegeben, auf X: getauscht (22:12), Übung „Heute live“ = 3.35.75, VM-Probe 2/2 ohne Fehler.**
3.35.75 enthält 3.35.74 (Seiten-Regel, Schalter rg/kp „aus“) und die RH-23-Korrekturen (Ursula 18.12.) – EIN Tausch, Rückweg 3.35.73.

## Bau
- Es gab kein Release 3.35.74/3.35.75 und der Büro-PC ist aus (`kaiscribe_bau.py` → „Could not reach peer ordi“). Gebaut mit
  `build-exe.yml` (workflow_dispatch, release=true, Lauf 50885161269 grün): `KaiScribe.exe` 57 966 905 B, SHA256 `57de55cb…8b7d`.
- Windows-UI-Test (Actions-Lauf 50885568946, = die tkinter-UI-Tests gegen die echte EXE): **grün**.
- Hinweis: der GitHub-Lauf „Tests“ auf main ist seit 3.35.74 rot (nicht untersucht; Mac-Gates sind maßgeblich).

## Freigabe (`docs/freigabe/3.35.75.*`)
- Soll EXE-Kette **421/421**, Browser **338/338** (nicht ausgenommene Fälle), Festschreibung, Regel-Register, Diagnose→Beschreibung,
  Fähigkeiten-Parität, Qualitäts-Gate (Schalter aus ≙ 3.35.73, keine Verschlechterung), Browser-Probe, Nur-Befund-Aufnahme,
  VM-Gate (1029/1029 Fälle gleich, Öffnen 2080/2080, Soll 421/421) grün.
- Erster Lauf rot, nur Prüfwerkzeug: (1) Festschreibung „25 noch nicht festgeschrieben“ (neue SEITE-/1812-Fälle) → `festschreiben.py aktualisieren`
  (nur „neu“, nichts abgeschwächt); (2) Soll-Fall SEITE-AUS-KP-WIE-HEUTE war als Browser-Fall markiert, die Browser-Probe meldet sich aber
  als rg an (kp-Kompaktansicht kommt aus `geruest.json[kp]`, Diktat zählt dort nicht, reproduzierbar rot) → wie alle anderen 42 kp-Fälle
  `browser:false` + Grund (geprüft in der EXE-Kette, dort grün). Zweiter Lauf mit dem 338/338-Ergebnis des vollen Browser-Laufs (`--browser-json`, derselbe Code).
- Der Soll-Fall SEITE-AUS-RG-WIE-HEUTE (Schalter aus, rg) ist im Browser grün: Titel-Seite wie 3.35.73.

## Tausch / Übung
- `KaiScribe.exe` auf X: 3.35.73 (`062e08b5…`) → 3.35.75 (`57de55cb…`), Sicherung `KaiScribe.exe.vor3.35.75-20261221-221209.alt`.
  **Rückweg:** `python3 tools/buero/vm_tausch.py zurueck` (nicht ausgeführt; nähme 3.35.73). `spracherkennung.json` unverändert. Nichts an CAS, keine Klicks an Befund-PCs.
- Übung: `vm_uebung.py auffrischen` → live 3.35.75, älter 3.35.73…69, 52 Tage / 5527 Fälle, Gerüst 0 Fehler.

## VM-Probe (genau diese EXE, rg, Nur-Befund, Gast, echte KI; `docs/einspielen/seitenregel_einspielen/`) – 0 Fehler von 2
| Fall | Ergebnis |
|---|---|
| Leistung „Kniegelenk re. 2 Ebenen“ + Diktat ohne Seite („Kleiner Gelenkerguss.“) | Titel **„Kniegelenk rechts in 2 Ebenen“** = wie 3.35.73, Text wörtlich = Soll (Schalter wirkt nicht) |
| Leistung hüop (ohne Seite) + Diktat „Hüfte rechts Status post Hüfttotalendoprothese. kein Nachweis von Lockerungszeichen und als Materialbruch. Keine Nachweis einer periprothetischen Fraktur.“ | Titel „Hüftgelenk rechts in 2 Ebenen“; Befund beginnt „Status post Hüfttotalendoprothese.“, enthält „Kein Nachweis von Lockerungszeichen und eines Materialbruchs.“ und „Kein Nachweis einer periprothetischen Fraktur.“; kein „Zustand nach Hüft-Totalendoprothese“, kein „Rechts Status“; Ergebnis 1./2. = Soll; EOL „fertig“, kein ⚠ |
Der übrige Befundwortlaut stammt von der KI (weicht vom Attrappen-Soll leicht ab, nur Hinweis). X:-EXE vorher/nachher gleich, 0 Traceback. Testpatient/Nummer 9999…, nie vidiert, nichts auf X: geschrieben.

## Karte #875
Notiz eingetragen: Zwischenlösung „Seite immer diktieren; Umstellung nach Regelung der Leistungseingabe“, Stand 3.35.75, Schalter rg/kp aus, Stufen diktat/voll gebaut, Befund (Gerüst nimmt Titel-Seite aus der Leistung, diktierte Gegenseite ändert den Titel nicht → Stufe „diktat“ braucht Georgs Ansage).

## Abschluss
Georg, die neue Version 3.35.75 läuft seit heute Abend (22:12) in der Ordination (X:) und in der Übung.
Ursulas Anmerkungen vom 18.12. (RH 23 Hüft-TEP) sind umgesetzt: kein diktierter Satz geht mehr verloren, Zustand nach TEP steht nur einmal, „Hüftgelenk:“ steht nicht mehr doppelt zum Titel, „Kein Nachweis“, „eines Materialbruchs“, das Grad-Wort bleibt wie diktiert. RH 30 (HWS-Ergebnis doppelt) war schon behoben. Mit Echt-KI an einem Testfall geprüft.
Die Seiten-Regel ist gebaut, aber noch AUS – KaiScribe verhält sich bei der Seite wie bisher (geprüft: Knie ohne Seite im Diktat → „rechts“ aus der Leistung). Dazu eine Entscheidung nötig: Heute nimmt KaiScribe die Seite im Titel aus der CAS-Leistung; sagst du im Diktat die Gegenseite („Knie links“ bei Leistung rechts), ändert sich der Titel nicht. Deine Zwischenlösung „nur die diktierte Seite gilt“ schalten wir auf dein Wort ein.
Frage: Soll „Hüftgelenk:“ am Anfang der Vorlage Hüftprothese generell weg (auch ohne Diktat)?
👉 Georg: Ansage zur Seiten-Regel („diktierte Seite gilt“ ja/nein) und zu „Hüftgelenk:“ – Karte #875, bis 23.12.
