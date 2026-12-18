# kaiscribe-tausch-1812-frueh – Ordi-Tausch auf KaiScribe 3.35.56 (Fr 18.12.2026, 04:00–06:20)

Auftrag: Georg 17.12. „Ich will aber morgen schon eine neue Version haben“ – eine Fassung aus allen fertigen Nacht-Commits,
alle Gates grün, neue Teile nur für rg, kp unverändert, Rückweg vorbereitet und getestet, Tausch bis 06:20.

## Ergebnis
- **X: = 3.35.56 seit 05:10:52** (`KaiScribe.exe` 57 737 052 B, SHA256 `e54c160ff885…bad2139`), vorher 3.35.34 (`0e75321e7a71`).
- Sicherung für den Rückweg: `KaiScribe.exe.vor3.35.56-20261218-051046.alt` (= 3.35.34); `vm_tausch.py lage` bestätigt
  „zurueck naehme … sha=0e75321e7a71“.
- Kein Tausch der Brücke/des Roboters (X: Brücke XQ 2.5.46 bleibt; siehe „Was noch aus ist“). Nichts an CAS, casdb nicht benutzt.

## Ablauf (Zeiten 18.12.)
| Zeit | Schritt | Ergebnis |
|---|---|---|
| 04:07 | Release 3.35.55 (= main 10d6fc6, Freigabe-Beleg 03:43 grün) gebaut | Build grün |
| 04:16 | **Windows-UI-Test der EXE 3.35.55: ROT** (fast alle Fälle) | Start-Fehler `'_tkinter.tkapp' object has no attribute '_nb'` |
| 04:20 | Ursache: `_nb` (Nur-Befund-Sitzung) gibt es erst ab dem ersten CAS-Fall; die neue Druckansicht (`_druck_an`, 3.35.48) und der Notausgang „Alte Ansicht“ lasen es vorher → Selbsttest-Zustand brach ab | Fix: Klassen-Startwert `_nb = None` + Gate `tests/offline/test_nb_startwert.py` (CI) |
| 04:25 | **3.35.56** auf main (611336c + 6ce28dc), Release gebaut | CI „Tests“ grün |
| 04:44 | Windows-UI-Test 3.35.56: 152/159 – die 7 roten waren veraltete Test-Erwartungen für gewollte Neuerungen: „Vorschlag“ statt „Senf“ (Peter 17.12., 3.35.41), Diagnose → Beschreibung (Georg 16.12., 3.35.35), rg-Mammo im Gerüst (§14, 3.35.51) | Erwartungen nachgezogen (2045d70), EXE unverändert |
| 05:01 | **Windows-UI-Test 3.35.56: 159/159 grün** (inkl. Fall N Nur Befund, Notausgang, kp-Regression) | |
| 04:29–04:50 | **Probe am Testfall-Satz (VM, Gast, genau diese EXE, nie CAS/vidieren)**: 24 echte rg-Fälle vom 14.12. (Thorax, Abdomen, Ösophagus, HWS/LWS/BWS, Knie, Hand, Fuß, Hüfte, Becken, Nervensono) → Gerüst → Testdiktat → Pause arbeitet ein → Leiste ⇄/↶/✓ → EOL → „fertig“, **Ziel Vidierliste** | 22/24 ohne Befund; 2 Nervensonos „Ablage kurz“ = gewollt (Testsatz nennt keinen Nerv → nur der Satz + Hinweis „Nerv nicht erkannt – bitte prüfen“, §15); 2 Fälle ohne Gerüst (phlebo2, abd = ohne Vorlage, alte Ansicht wie bisher); 0 Traceback; spracherkennung.json unberührt; 22 Test-Lauf-Dateien wieder gelöscht, keine Tagesliste-Einträge |
| 05:04 | **Freigabe 3.35.56: FREIGEGEBEN** (`docs/freigabe/3.35.56.*`) | Soll EXE 169/169, Diagnose→Beschreibung grün, Fähigkeiten-Parität grün, Qualitäts-Gate Okt/Nov grün, Browser 145/145, Browser-Probe + Nur-Befund-Aufnahme grün, VM-Gate 810/810 + Öffnen 1626/1626, Gerüst 3/3 |
| 05:06 | Tausch 1 (`vm_tausch.py exe`, ohne `--trotzdem`, Ruhe: letzte Ablage vor 687 min) | ok |
| 05:08 | **Rückweg getestet**: `vm_tausch.py zurueck` → X: wieder 3.35.34 (SHA zurückgelesen 0e75321e7a71) | ok |
| 05:10 | Tausch 2 → **3.35.56 live** | ok, SHA zurückgelesen |
| 05:12–05:27 | Übung `vm_uebung.py auffrischen`: **Heute live = 3.35.56** (= Ordi), Morgen leer, ältere 3.35.55/34/33/32/30 | siehe „Offen“ zum Öffnen-Gate |

Regel-Register, Gerüst-Gate und Soll-Fälle sind Teil der Freigabe-Prüfung (`freigabe.py pruefen`). Die frühere Fassung 3.35.55
ging NICHT in die Ordi (Windows-Test rot) – der Tausch hätte sonst eine EXE mit Startfehler im Selbsttest gebracht.

## Was in 3.35.56 gegenüber der Ordi (3.35.34) neu ist
**Nur rg (Schalter je Arzt, kp aus):** Diagnose diktiert → Beschreibung im Nur-Befund-Weg (3.35.35/36/43/50), Befund-Vorschau
(Druckansicht, ⋯ → „Vorschau“ oder Sprachbefehl „Vorschau“; 3.35.48), Nervensono §15 (allg. Nervensono öffnet leer, je Nerv
ein Abschnitt; 3.35.45), Mammo/Mamma-Sono im Nur-Befund-Gerüst §14 (3.35.51/53/54), Tagesliste Wortlaute aus der Ordi §9
(3.35.55, Abendliste 20:30 RaK Sonstiges), Nachbefund §16 (3.35.42 – in der EXE an, wirkt erst mit Brücke 2.5.48, s. u.),
RH59-Korrekturen (3.35.37/52).
**Beide (Peters eigene Aufträge 16./17.12. bzw. Fehlerkorrekturen, schon freigegeben):** SM-Wächter nach Fehler 3 neue Versuche
+ Fehlerprotokoll (3.35.40, Georgs Senf-Ausfall RAKCLIENT04), letztes Fenster eines Diktats (#699, 3.35.46/47), „Vorschlag“ statt
„Senf“ in sichtbaren Texten (3.35.41), SM-Senf-Block ⚠ oben / IB Lab unter der Untersuchung (3.35.39), Kompakt: auffälliges
IB Lab = Vorschlag (3.35.38), Senf + IB Lab gemischt (3.35.49), BI-RADS-Vorbelegung (3.35.44, macht ohne neue Brücke nichts).

Schalter in der Ordi (X:\KaiScribe\Programm\config.ini unverändert, Hash BA4FBA8166FD): NUR_BEFUND/NERVENSONO/NACHBEFUND nicht
gesetzt = Standard rg; `vorschau`, `mammo_geruest`, `tagesliste_ordi` = ['rg'] in `nur_befund_regeln.json`; SCHREIBRAUM = an
(wie bisher); `nur_befund.json` fehlt (= rg Nur Befund an).

## Was noch aus ist und warum
- **Nachbefund §16 wirkt noch nicht**: braucht Brücke RaK-Befund 2.5.48 (`befundstand`). Brücken-Tausch nicht gemacht – der
  Büro-PC ist aus, die Pflicht-Windows-Prüfung von ris-mods (`windows_pruefung.py`) ist damit nicht möglich (wie
  birads-vorbelegen-sm-n1-einspielen-f2). Ohne `befundstand` baut KaiScribe das Gerüst wie bisher aus allen Leistungen.
- Damit auch die BI-RADS-Vorbelegung aus dem SM-Wächter (3.35.44): ohne neue Brücke nur eine Log-Zeile.
- Schreibarbeitsplatz-Damenansicht: wartet weiter auf Georgs Einschulungs-Ok (nicht Teil dieses Tauschs).

## Rückweg
`docs/einspielen/tausch_1812_frueh/RUECKWEG.md`: (1) sofort ohne Tausch: ⋯ → „Alte Ansicht“ / Sprachbefehl „alte Ansicht“
(rg, zentral gemerkt), (2) Rücktausch `python3 tools/buero/vm_tausch.py zurueck` (getestet 05:08, nimmt 3.35.34), tagsüber nur
mit `--trotzdem` auf Peters/Georgs Wort, (3) einzelne Teile per config.ini (NERVENSONO/NACHBEFUND/NUR_BEFUND = aus).

## Offen
- **Übung, Öffnen-Gate nach dem Auffrischen rot**: Diktat-Parität 810/810 und Soll 169/169 grün, aber „Gerüst beim Öffnen“
  der gespeicherten Übungs-Gerüste (`geruest/prog.json`) ≠ frisch gerechnetes EXE-Gerüst in 738/1626 (Titelanzahl kp/rg). Das
  Freigabe-Gate mit frisch gerechnetem Paket war 1626/1626 grün; die Auffrischen-Crons endeten auch an den Vortagen mehrfach
  mit rc=1 (16.12. 05:30, 17.12. 05:30/19:30/21:35; Grund steht nicht im Werkbank-Log). Betrifft nur die Anzeige in der
  Übung, nicht die Ordi-EXE.
- Erste echte rg-/kp-Fälle heute: Morgenkontrolle (Log `[NURBEFUND]`, Wächter-Lebenszeichen 3.35.56, Traceback 0).
- GitHub-Release 3.35.55 (Startfehler im Selbsttest) bleibt als Beleg stehen, ist nicht auf X:.

Arbeitsdateien: `~/cj/work/kaiscribe-tausch-1812-frueh/` (Generalprobe gp_lauf.ps1/gp56_aus.txt, Tausch tausch1/2.txt,
zurueck_test.txt, UI-Test-Belege ui56/ui56b, Freigabe-Log, Auffrischen-Log).

Kanban: #783 und #830 Notiz; neu #852 (Morgenkontrolle 3.35.56) und #853 (Übung Öffnen-Gate), beide Spalte tun.

## Abschluss
KaiScribe 3.35.56 läuft seit 05:10 in der Ordi; jeder Arzt-PC holt sie beim nächsten Start von CAS/KaiScribe. Alle Prüfungen sind grün (169 Soll-Fälle, 159 Windows-Prüfungen, 810 Übungsfälle, Probe mit 24 echten rg-Fällen bis zur Vidierliste).
Neu nur für rg (kp bleibt wie bisher):
- Diagnose diktieren → KaiScribe schreibt die Beschreibung dazu, z. B. „Gonarthrose Grad 2“ (einfach wie gewohnt diktieren).
- Vorschau des fertigen Befunds: ⋯ → „Vorschau“ oder „Vorschau“ sagen.
- Nervensono: Untersuchung öffnet leer, je diktiertem Nerv ein eigener Abschnitt.
- Mammo/Mamma-Sono öffnen im Nur-Befund-Gerüst; die geänderten Wortlaute kommen jetzt auch aus der Ordi in die Abendliste (20:30, RaK Sonstiges).
Noch aus: „nur offene Untersuchungen“ beim Nachbefund – braucht eine neue Brücke, die erst mit dem Büro-PC geprüft werden kann.
Eine Version 3.35.55 hatte einen Startfehler; sie kam nicht in die Ordi, 3.35.56 behebt ihn.
Rückweg: ⋯ → „Alte Ansicht“ (oder „alte Ansicht“ sagen) schaltet sofort zurück; der Rücktausch auf die alte Version ist getestet.
