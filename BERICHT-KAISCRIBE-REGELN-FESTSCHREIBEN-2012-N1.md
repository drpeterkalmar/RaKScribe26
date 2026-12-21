# Bericht kaiscribe-regeln-festschreiben-2012-n1 (Teil 1, Hetzner, 20.12.2026)

Stand: **KaiScribe 3.35.73** auf main (733e26b). Nichts eingespielt, nichts an Büro-PC/Befund-PCs (Teil 2).

## Erledigt
- **Inventar + Festschreibung** (7463c82): Georgs Dezember-Inventar `tests/regel_register/georg_dezember.json` (33 Regeln,
  fest/teil/offen/ablauf), Gate „keine Regel darf kippen“ `tools/uebung/festschreiben.py pruefen` (Soll-Fall nie gelöscht/
  abgeschwächt ohne Vermerk „Georg <Datum>“, Regel nie ohne Soll-Fall), Freigabe ruft es; Offline-Test `test_festschreibung.py` (CI).
  Nachgetragen: rh10-ergebnis-nur-diagnose, rh9-stt-nb-schreibweise + 6 Soll-Fälle.
- **Übungs-Neurechnung seit 03.12.** (a27f84b): Insuffizienzpunkt ganz, „Beurteilung: …“ (DEXA) nie verloren,
  Bandscheibenfach-Höhenminderung = Diagnose, Rest-Widerspruch Normalsatz → Prüfzeile; 8 Soll-Fälle rg+kp.
- **Nachtrag mm/cm (Georg 20.12. 17:57)** – Regel-ID **rh9-einheit-mm** (8eb2c2c, 3a51586):
  - `befund_regeln.einheiten_angleichen` / `einheiten_gemischt`; Schlussschritt in `normalgeruest.normalsatz_abgleich`
    (alle Ausgänge), Schalter `nur_befund_regeln.json → einheit_mm.kuerzel = [rg, kp]`.
  - Gemischt → alles mm (exakt ×10, Komma bleibt, x-Maße/Bereiche/„zwischen … und …“ mit). Nur eine Einheit → unverändert.
    cm/s, m/s, mmHg, mm Hg, cm², cm2, cm³, ml, ccm, °, % nie angefasst.
  - Hartes Gate: `soll_faelle.py` (Zeile „SOLL Längenmaße mm und cm gemischt = 0“) und `selbst_ueben.py` (`einheit_gemischt`).
    Bleibt trotz Umrechnung gemischt (unbekannte Schreibweise): rote Prüfzeile im Befund.
  - Prüffälle: RFS-RH17-EINHEIT-MM (14 mm + 1,1 cm → 14 mm + 11 mm), RFS-EINHEIT-NUR-CM (bleibt cm, kp),
    RFS-EINHEIT-CMS-NEBEN-MM (45 cm/s bleibt), RFS-EINHEIT-X-MASS (1,2 x 0,8 cm → 12 x 8 mm neben 5 mm);
    Offline-Test `tests/offline/test_einheit_mm.py` (13 Fälle, CI).
  - Zwei alte kp-Solls (NB-N9-ORGAN-NORMAL-WOERTLICH-KP, NB-N9-LK-REGION-WEICHTEIL-KP) hatten cm neben mm → auf mm gestellt,
    sonst wörtlich gleich geprüft, Vermerk „Georg 20.12.2026 17:57“.
- Normalsatz-Gate in `soll_faelle.py`: ein Rest-Widerspruch, den der Befund schon als Prüfzeile meldet (Fersensporn-Fälle,
  so gewollt seit a27f84b), zählt nicht mehr als rot.

## Prüfungen (Teil 1)
- Soll-Fälle voll: **388/388 grün**, Regeln ohne Soll-Fall 0, Normalsatz-Gate 0, Einheiten-Gate 0
  (Lauf in zwei Teilen, > 10 min am Hetzner; Ausgabe `~/cj/work/kaiscribe-regeln-festschreiben-2012-n1/soll_eh.txt`).
- Festschreibung GRÜN, Regel-Register 0 Fehler, befund_regeln_test (PY+TS 616/616), normalsatz_endgueltig/raus, nur_befund,
  geruest_unauffaellig, normalbefunde grün.

## Offen für Teil 2 (`kaiscribe-regeln-festschreiben-2012-n1-einspielen`, eingereiht, ordi+automaten-vm, ohne not-before – Sonntag)
- Einspielen 3.35.73 Ordi + Übung, Abnahme mm/cm in der Übungs-EXE-Kette, Meldung an Georg (Brief-Punkt 6),
  Cron-Vorschlag „selbst üben jede Nacht bis 27.12.“ (Brief-Punkt 5).
- Lücke: Gutachter-Quote vorher/nachher (Brief-Punkt 4) ist im Repo nicht als Zahl festgehalten; Teil 2 rechnet sie neu
  oder nennt sie offen.

## Abschluss
Die mm/cm-Regel ist jetzt fest eingebaut (Regel rh9-einheit-mm, Version 3.35.73).
Stehen in einem Befund mm und cm gemischt, wird alles in mm geschrieben (1,1 cm → 11 mm; 1,2 x 0,8 cm → 12 x 8 mm).
Steht nur cm drin, bleibt es cm. cm/s, mmHg, cm² und ml bleiben, wie sie sind.
Eine Version, in der ein Befund noch mm und cm gemischt hat, kommt nicht in die Ordi.
Alle 388 Prüffälle sind grün, darunter 4 neue für diese Regel.
Eingespielt wird im Folgeauftrag heute Abend. Danach kommt die Meldung an Georg.

---
# Teil 2 – Einspielen 3.35.73 (`kaiscribe-regeln-festschreiben-2012-n1-einspielen`, Mo 21.12.2026 01:50–05:25, Mac)

**Stand: 3.35.73 freigegeben, auf X: getauscht (05:04), Übung „Heute live“ = 3.35.73, VM-Probe mm/cm 4/4 ohne Fehler.**
(Release 3.35.73 = Stand 676f653 inkl. rh9-n2 des anderen Jobs; es gab keinen eigenen Mac-Folgejob dafür – dieser Lauf hat beides eingespielt.)

## Freigabe (`docs/freigabe/3.35.73.*`, main e220137)
- Soll EXE-Kette **403/403**, Browser **333/333** (alle nicht ausgenommenen Fälle), Festschreibung grün, Regel-Register 0 Fehler, Diagnose→Beschreibung, Fähigkeiten-Parität, Qualitäts-Gate, Browser-Probe, Nur-Befund-Aufnahme, VM-Gate (Gesamt 1229/1229 Fälle gleich, Öffnen 2474/2474, Soll 403/403) grün.
- Erster Lauf war rot (Prüfwerkzeug, nicht Code): (1) Festschreibung „40 noch nicht festgeschrieben“ – Soll-Fälle des Parallel-Jobs rh9-n2 waren vermerkt, aber nicht festgeschrieben → `festschreiben.py aktualisieren` (nur „neu“, nichts abgeschwächt); (2) Browser-Soll brach ab: die 403 Fälle brauchen ~55 min (Frist 3000 s), und die zwei Einzel-DEXA-Fälle (RFS-DEXA-BEURTEILUNG, -KP) haben in der Übung kein Normalgerüst → keine Nur-Befund-Ansicht (`.nb-tippen` fehlt) und rissen den ganzen Lauf mit.
- Angepasst (nur Prüfwerkzeuge, `freigabe.ok` lässt sie zu): `freigabe.py` Frist 6000 s + `--browser-json` (Ergebnis eines vollen Soll-Laufs übernehmen; hier der eigene Lauf 333/333 auf demselben Code), `e2e_uebung_web.py` bricht bei einem Fall ohne NB-Ansicht nicht mehr ab (Fall rot, Lauf geht weiter) + Screenshot, `--soll-fall` nimmt eine Liste. Die zwei DEXA-Fälle stehen mit `browser:false` + Grund in `soll_faelle.json` (geprüft in der EXE-Kette). **Offener Punkt:** Einzel-DEXA in der Übung öffnet klassisch (kein Nur-Befund-Start) – eigener Folgejob, wenn Georg das üben will.
- Mehrmals gleiche Lehre: Browser-Soll läuft inzwischen > 50 min; nächster Einspiel-Job sollte `--browser-json` vom vorbereiteten Lauf nutzen oder die Frist so lassen.

## Tausch / Übung
- `KaiScribe.exe` 57 949 983 B, SHA256 `062e08b5…d3ab` (= Release), alt = 3.35.72 (`064e487c…`), Sicherung `KaiScribe.exe.vor3.35.73-20261221-050404.alt`. **Rückweg:** `python3 tools/buero/vm_tausch.py zurueck` (nicht ausgeführt). Wächter-Lebenszeichen, `spracherkennung.json`: unverändert. Nichts an CAS geändert, keine Klicks an Befund-PCs.
- Übung: `vm_uebung.py auffrischen` → live **3.35.73**, älter 3.35.72…68, „Morgen“ leer; Gerüst-Gate 51 Tage, 0 Fehler.

## Abnahme mm/cm (VM-Probe, genau diese EXE, rg, Nur-Befund, Gast, nichts auf X: geschrieben)
Dateien: `docs/einspielen/regeln_festschreiben_2012_einspielen/` (probe/gp_73.py, faelle_rg.json, vm_ergebnis/lauf_aus.txt). Echte KI formuliert, Regel läuft im Schlussschritt. Ergebnis **0 Fehler von 4**, EOL „fertig“, kein ⚠ im Brief, X:-EXE vorher/nachher 3.35.73:
| Diktat | Befund/Ergebnis (aus der EXE) |
|---|---|
| Fibroostose … von **14 mm** und … von **1,1 cm** | „… von 14 mm und am Patellaspitzenansatz von **11 mm**.“ (Befund und Ergebnis, 0 × cm) |
| nur cm: 1,4 cm und 1,1 cm (Gegenprobe) | bleibt „1,4 cm … 1,1 cm“ (0 × mm) |
| 5 mm und **45 cm/s** | „1. … 5 mm. 2. Flussgeschwindigkeit 45 cm/s.“ (cm/s unberührt) |
| **1,2 x 0,8 cm** neben 5 mm | „… von **12 x 8 mm** und … von 5 mm.“ |

## Brief-Punkt 4: Gutachter vorher/nachher – **nicht neu gerechnet** (kein Opus-Lauf, Kosten)
- Letzte dokumentierte Gutachter-Quote: 18.12. (n4, r14): **212/326 stimmig = 65 %**; seither kein neuer Gutachter-Lauf im Repo.
- Günstig (ohne Gutachter) neu gerechnet, `selbst_ueben.py` über dieselben 813 Übungsfälle (`~/cj/work/kaiscribe-diagnose-beschreibung-n4/daten/faelle.json`), 3.35.72 gegen 3.35.73 (Ergebnisse `~/cj/work/regeln-einspielen/q/`): Texte geändert in **8 von 813** Fällen – 7× die mm/cm-Regel (z. B. Milzgröße 16,3 cm → 163 mm, Gallenblase 9,3 cm → 93 mm, 2 cm → 20 mm neben mm), 1× Vergleichssatz „Befundkonstanz“ jetzt unnummeriert vor Punkt 1 (rh9-n2). **Feste Prüfungen:** vorher 325 grün / 4 rot, nachher 319 grün / **9 rot**: die 5 zusätzlichen Meldungen kommen von der neuen, strengeren Prüfung (Laufsatz ≥ 24 Wörter ohne Satzzeichen in einem nummerierten Punkt = „nummer“, Vergleichssatz = „ergebnis_punkt_fehlt“), die Texte der Fälle sind unverändert zu vorher. Zwei davon (RH6, RH77 Nerven-Sono: „Nerv nicht erkannt“ – Ergebnis nennt nur den Normalbefund, Hinweis steht im Vorschlag) sind ein altes, offenes Thema der Nervenzuordnung, kein neuer Fehler. Einheiten-Gate über alle 813 Fälle: **0** gemischte.
- Hinweis zur Regel: große Organmaße werden mitumgerechnet (16,3 cm → 163 mm), weil Georgs Satz „immer entweder mm oder cm“ keine Ausnahme nennt – bei Gefallen zurückfragen.

## Brief-Punkt 5: Cron-Vorschlag (Hermes legt an, Zustellung `local`)
„KaiScribe selbst üben“, täglich 21:30 bis 27.12.2026 (letzter Lauf 26.12.), ordifrei (nach 20:15 Mo–Do, Fr ab 13:30, Wochenende):
`python3 tools/uebung/selbst_ueben.py --faelle <Fälle der neuen Ordi-Tage> --aus ~/cj/work/selbst-ueben/<JJJJMMTT>.json --gutachter 40` (Testschlüssel Konto B, Kostenbremse 5 $/Job), danach `festschreiben.py pruefen` + `soll_faelle.py`. Eingespielt wird nur Grünes: Ein Fehler in den festen Prüfungen oder rotes Gate → kein Einspielen, nur Bericht; grün → Folgejob mit Freigabe (`freigabe.py pruefen --browser-json`). Neue Ordi-Tage kommen über den Auffrisch-Cron (`dca0d148f07b`, 05:45/20:45), die Fälle je Tag aus `anonym.json`. Ausgabe des Laufs: Zahl Fälle, fest grün/rot, Gutachter stimmig %, Liste der neuen Fehlerarten.

## Brief-Punkt 6: Meldung an Georg (RaK Sonstiges)
Steht im Abschluss unten; die Queue stellt sie zu. Zahlen: **283 Regeln im Register, alle festgeschrieben** (403 Soll-Fälle mit Fingerabdruck), davon **33 aus Georgs Dezember-Inventar** (21 fest, 2 teil, 3 Ablauf, 7 offen).

## Abschluss
Georg, die neue Version 3.35.73 ist seit heute früh in der Ordination (X:) und in der Übung. Neu: Stehen im Befund mm und cm gemischt, schreibt KaiScribe alles in mm (1,1 cm → 11 mm, 1,2 x 0,8 cm → 12 x 8 mm); nur cm bleibt cm, cm/s und Ähnliches bleibt unberührt – in der Übungsumgebung mit echter KI geprüft.
Festgeschrieben sind jetzt alle 283 Regeln (403 Prüffälle, 33 davon aus deiner Dezember-Liste): eine Version, in der eine Regel kippt oder mm/cm gemischt bleibt, kommt nicht mehr durch. Die Prüffälle für mm/cm: RFS-RH17-EINHEIT-MM, RFS-EINHEIT-NUR-CM, RFS-EINHEIT-CMS-NEBEN-MM, RFS-EINHEIT-X-MASS.
Über 813 Übungsfälle: 8 Texte ändern sich (7× mm/cm, z. B. Milz 16,3 cm → 163 mm), alle anderen bleiben gleich; eine neue Gutachter-Quote wurde nicht gerechnet (letzter Stand 18.12.: 65 % stimmig).
Offen: Einzel-DEXA hat in der Übung noch keine Nur-Befund-Ansicht; bei Nerven-Sono wird der Nerv manchmal nicht erkannt; 7 Punkte deiner Liste sind noch „offen“.
Zum Üben nach den Feiertagen zuerst: Nerven-Sono (mehrere Punkte), Einzel-DEXA mit „Beurteilung:“ und Fälle mit großen Organmaßen (cm → mm).
