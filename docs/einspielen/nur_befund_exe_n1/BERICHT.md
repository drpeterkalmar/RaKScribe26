# Bericht kaiscribe-nur-befund-exe-n1 – Teil 1 (Bau), 15.12.2026

## Stand
- **3.35.20** auf main: Code 3f6c8f8, Version c58ab83 (enthält 3.35.19 / Transcribe 1).
- GitHub-Release 3.35.20: `KaiScribe.exe` = `rakscribe26.exe`, 57 316 682 Bytes,
  **SHA256 26dfab201c52358d377117bfcbb788f3a9db5bdf357eb5c0192d8d9b4addd072**.
- Build Windows EXE Lauf 49473602697: grün. **Windows UI-Test (EXE)** Lauf 49473970737 (c58ab83): grün
  (inkl. Fall N „Nur Befund“, Regression kp und rg-Mammo).
- Offline: Paritäts-Gate tests/offline/test_nur_befund_exe.py 27/27 NB-Fälle EXE ≡ Übung ≡ Soll wörtlich;
  test_nur_befund_exe_ui (EXE-Ablauf inkl. Notausgang) grün; Geruest-/Senf-/Import-Tests grün.
- CI „Tests“ auf c58ab83 war rot nur in `test_buero_bau` (Release-Download-Pfad in tools/buero/tausch_auftrag.py galt als
  „anonymer GitHub-Abruf“); Prüfung nimmt jetzt nur `…/RaKScribe26/releases/download/` aus (belegter Tauschweg seit 13.11.).
- Notausgang (Nachtrag Georg 2): `X:\KaiScribe\Daten\nur_befund.json` `{"rg": "aus"}`, ⋯ → „Alte Ansicht“, Sprachbefehl
  „alte Ansicht“; wirkt beim nächsten Fall bzw. sofort nach dem Einarbeiten. Offline + Windows Fall N getestet.

## Nicht in Teil 1 (Queue-Regel: nichts an Büro-PC/Befund-PCs)
Generalprobe ≥ 20 rg-Fälle auf der Automaten-VM, Freigabe-Beleg 3.35.20 (VM-Gate 618/618), Einspielen, Zurücklesen,
Meldung an Georg → Folgeauftrag **kaiscribe-nur-befund-exe-n1-einspielen** (not-before 15.12. 17:35, ordi+automaten-vm),
Ablauf in FOLGEJOB-EINSPIELEN.md.

## Offen
- Schreibraum-Ziel wird von Brücke/Roboter noch nicht ausgewertet (Befund geht wie bisher in die Vidierliste).

Zeile für Georg (aus Teil 2 zu melden): „Falls etwas klemmt: ⋯ → Alte Ansicht (oder ‚alte Ansicht‘ sagen), diktieren geht
sofort weiter.“

## Abschluss
Die Nur-Befund-Ansicht (wie Übung „Heute live“) ist als KaiScribe 3.35.20 fertig gebaut und getestet (Windows-Test grün,
27 von 27 Vergleichsfällen gleich wie die Übung). In der Ordi ist noch 3.35.19. Heute Abend ab 17:35 läuft die Generalprobe
mit über 20 echten rg-Fällen; nur wenn alles fehlerfrei ist, wird 3.35.20 bis 23:00 eingespielt.
Falls morgen etwas klemmt: ⋯ → Alte Ansicht (oder „alte Ansicht“ sagen), diktieren geht sofort weiter.

# Teil 2 – Einspielen (Di 15.12.2026 abends, Hetzner/VM)

## Abschluss
Morgen läuft bei dir in der Ordi KaiScribe 3.35.29 mit Nur-Befund-Ansicht (seit 22:25 auf X: getauscht; die Arzt-PCs holen sie beim nächsten Start von CAS/KaiScribe, du musst nichts tun).
Generalprobe mit 41 echten rg-Fällen vom 15.12.: 0 Fehler (36 mit Nur-Befund-Gerüst bis zur Ablage, 5 Sono-/Fuß-Fälle ohne Gerüst bzw. Startpatzer, im Nachlauf ebenfalls grün); Transcribe-1-Weg grün.
Georgs Standardbefunde 15.12. (1cbd2d4: 17 Röntgen + 5 Ultraschall) in Version 3.35.29 eingespielt: ja.
Der Schreibraum-Umschalter (094e030) ist in der EXE, steht aber auf „aus“ (config.ini SCHREIBRAUM nicht gesetzt) – bis der andere Job ihn scharf stellt, geht jeder Befund wie bisher in die Vidierliste.
Falls etwas klemmt: ⋯ → Alte Ansicht (oder „alte Ansicht“ sagen), diktieren geht sofort weiter.
Rückweg: Tausch zurück auf die Sicherung (jetzt 3.35.27, SHA 098ea5d1…); Sofort-Notausgang ohne Tausch: `{"rg": "aus"}` in X:\KaiScribe\Daten\nur_befund.json.

## Belegt
- Version **3.35.29** = Commit 14c3798 (enthält 3.35.28, Nur-Befund, 1c08236 Röntgen, 1cbd2d4 Ultraschall, 094e030 Schreibraum). Release-EXE 57 362 483 B, SHA256 99b4523268e6bc7662ffa49876005f05b4586e37680dda8e8d04b20964f7d721. CI Tests 14c3798 grün; Windows-UI-Test der EXE siehe unten.
- Freigabe-Beleg (Mac, Zweig freigabe-3.35.29, 643a45b): FREIGEGEBEN – Soll 79/79, Browser 76/76, Probe + Nur-Befund-Aufnahme grün, VM-Gate 618/618 + Öffnen 1238/1238 (69 Lücken nur Hinweis, Georg-Vorlagen unterscheiden sich nur in den 22 gemeldeten).
- Generalprobe (VM, Gast, genau diese EXE, `generalprobe/gp.py`, Ergebnis `gp_aus.u8`/`gp2_aus.u8`): je Fall Auftrag + CAS-Leistungen aus dem Übungsspiegel 15.12. (rg, 41 Fälle: HWS/BWS/LWS/Thorax/Knie/Fuß/Hand/Hüfte u. a., viele Sono) → Gerüst (aktiv) → Testdiktat → Pause arbeitet ein → Leiste ⇄/↶/✓ → EOL → Antwort „fertig“, Ziel vidierliste, Ablage ≥ 345 Zeichen; 0 Traceback. 36 Fälle Nur-Befund aktiv; ohne Gerüst (alte Ansicht, erwartet): 3× Oberbauch (usob) u. a. Startpatzer „kein ready“ (2) und Nr-Kollision „heute schon diktiert“ (3, mein Testskript) im Nachlauf mit eindeutigen Nummern grün.
  **Lücke:** der 15.12.-rg-Satz enthält kein Mammo/DEXA/Sono-allein; deren Regression (rg-Mammo → alte Ansicht, Notausgang) deckt der Windows-UI-Test Fall N ab (nicht auf der VM).
- Transcribe-1 (echtes STT, rg und kp, WAV): rg `transcribe1 ok … rg`, Ablage Befund ok; kp ok (ein erster kp-Lauf traf eine kurze Gemini-Störung „KI nicht verfügbar“, Wiederholung grün); Rückfall-Schalter rg=chirp ok.
- Tausch 22:25:47 `KS_TAUSCH=ok` alt 098ea5d16ef5 (3.35.27) → neu 99b4523268e6, Sicherung `KaiScribe.exe.vor3.35.29-20261215-222540.alt`; X:-SHA zurückgelesen = Release-SHA; `nur_befund.json` fehlt (= rg an); `spracherkennung.json` Hash 8EE35F92F6A8 vor/nach Probe gleich, nicht angefasst; config.ini unverändert (Hash BA4FBA8166FD); Brücke XQ 2.5.46 bereit (Selbst-Update, kein einrichten.cmd).
- GitHub „Latest“ auf 3.35.29 gesetzt (22:3x). **Danach hat der Job kaiscribe-kompakt-lws-becken-n1 3.35.30 zu „Latest“ gemacht** (Kompakt LWS/HWS, kp) – die Übung zeigt deshalb „Heute live = 3.35.30“, obwohl auf X: 3.35.29 liegt (X: unverändert). Das sollte dieser Job beim Einspielen von 3.35.30 selbst klären.
- Test-Lauf-Dateien (Nr 99991215…, 50 Stück) aus X:\KaiScribe\Daten\laeufe wieder gelöscht (die EXE schreibt sie auch im Gast-Modus dorthin).

## Morgenkontrolle 16.12. 06:15 (Hermes)
Erster rg-Fall: Log `[NURBEFUND] … Nur Befund an`, `Abschnitt eingearbeitet`, `EOL: Ziel`; Wächter-Lebenszeichen RAKCLIENT04/CASWS10 Version 3.35.29; kein Traceback.
