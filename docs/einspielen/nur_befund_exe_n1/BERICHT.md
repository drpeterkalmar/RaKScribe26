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
