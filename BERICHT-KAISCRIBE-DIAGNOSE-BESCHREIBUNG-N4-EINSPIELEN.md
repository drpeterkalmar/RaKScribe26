# BERICHT kaiscribe-diagnose-beschreibung-n4-einspielen (Sa 19.12.2026, Mac)

**Stand: 3.35.61 freigegeben und geprüft, noch NICHT auf X:** (X: = 3.35.56, sha e54c160ff885). Tausch blockiert: CASWS08 hat KaiScribe offen
(`KS_TAUSCH=belegt`, 02:48; Karte #859, Peter vorort).

## Version
Keine neue Version nötig: 3.35.61 (c944d01) enthält schon alles aus n4 (9bd2fed … eb8559d) und die kp-Kette – eine Version für beides,
wie im Brief. Release-EXE 57 774 021 B, SHA256 `cba54892…6846436` (frisch geladen, gleich).

## Gates
- Freigabe 3.35.61 **zweimal** gelaufen, beide FREIGEGEBEN: Soll-Fälle EXE 209/209, Diagnose→Beschreibung, Fähigkeiten-Parität, Qualitäts-Gate,
  Browser 176/176, Browser-Probe, Nur-Befund-Aufnahme, VM-Gate (1007 Fälle gleich, Öffnen 2032 gleich).
  Der zweite Lauf am **Tag-Stand** war nötig: `vm_tausch.py` prüft den Beleg gegen den Tag 3.35.61, auf main wurde danach `tools/uebung`
  geändert (Übungs-Programm, nicht in der EXE) → Beleg vom main-Stand passte nicht. Beleg liegt jetzt am Tag-Stand
  (`freigabe.py ok 3.35.61 --commit 3.35.61` = OK, `vm_uebung auffrischen` prüft ebenfalls gegen den Tag).
  **Nicht erneut `freigabe.py pruefen` auf main laufen lassen** – es überschreibt den Beleg mit dem main-Stand.
- Windows-UI-Test der Release-EXE: 159/159 (Lauf des kp-Einspielers, gleiche EXE).

## VM-Probe (Gast auf rakauto, genau diese EXE, rg, Nur-Befund, kein CAS, nichts auf X: geschrieben – X:-EXE und `spracherkennung.json` vorher = nachher; 0 Traceback)
| Fall | Ergebnis |
|---|---|
| NB-GEORG1812-FRAKTUR-DISLOKATION | EIN Ergebnispunkt „Distale Radiusfraktur mit geringer Dislokation …“ |
| NB-GEORG1812-TVT-ANSONSTEN | Befund beginnt mit TVT-Satz, danach „Ansonsten die V. femoralis …“, Ergebnis TVT; Text wörtlich = Soll |
| NB-GEORG1812-VEREINBAR-WIE-DIKTIERT | „vereinbar mit Tendinosis calcarea“ wörtlich |
| NS-N4-ZWEITENS | kein „Zweitens“ im Text, 2 Untersuchungen mit je Ergebnis; wörtlich = Soll |
| NB-N4-HALSGEFAESSE-OHNE-KOPF | Intima-Media-Satz in der Duplex der Halsgefäße, nicht im Abdomen; wörtlich = Soll |
Der Halsgefäß-Fall lief im ersten Durchgang in eine Wartezeit der Probe (Diktate 120 s nicht „eingearbeitet“, EOL abgebrochen), im Einzel-Wiederholungslauf
mit 300 s Frist grün – Probe-Wartefehler, kein Fehler der EXE. Testpatient nicht nötig (Soll-Fälle als Ersatz, wie bei den Vorgängern).
Mammo gesperrt + „Unverändert.“ nur offline (Soll-Fall, in 209/209).
Dateien: `docs/einspielen/n4_einspielen/` (probe/, vm_ergebnis/).

## Offen
- Tausch auf X: – wiederholt sich über die bestehende Kette bzw. `kaiscribe-kp-evolution-freigabe-mac` (Fenster WE ganztags, nie während eines Diktats);
  sobald CASWS08 KaiScribe geschlossen hat. Rückweg unverändert `KaiScribe.exe.vor3.35.56-20261218-051046.alt` (sha 0e75321e7a71).
- Rückweg-Test nach gelungenem Tausch (`vm_tausch.py zurueck`, wieder 3.35.61); Übung gleiche Version (Heute live 3.35.61).

## Abschluss
KaiScribe 3.35.61 (enthält alle Antworten von Georg vom 18.12. und die Kompakt-Ansicht kp) ist freigegeben und auf der Test-VM geprüft, läuft aber noch nicht in der Ordi: Am PC CASWS08 ist KaiScribe offen, der Tausch ist blockiert und wird wiederholt.
So wird es benutzt:
- Fraktur + Dislokation (zwei Diktate): ein Ergebnispunkt „Distale Radiusfraktur mit geringer Dislokation …“.
- TVT: Befund beginnt mit dem TVT-Satz, danach „Ansonsten die V. femoralis …“, das Ergebnis ist die TVT.
- „Bild wie bei“ / „vereinbar mit“ bleiben genau so im Text, wie diktiert.
- Gesperrter Mammo-Befund: „Unverändert.“ reicht.
- Nervensono: kein „Zweitens“ mehr im Text, jede Diagnose ist ein eigener Ergebnispunkt.
- Mammo: „Zweitens …“ steht nie mehr im Text und wird ein eigener Ergebnispunkt; diktiertes „Unauffälliger Befund.“ ist das Ergebnis (kein „Ergebnis nicht diktiert“).
- Halsgefäß-Befunde (Intima-Media, Carotis, ACI) ohne Kopfwort landen in der Duplex der Halsgefäße statt im Abdomen/Thorax.
👉 CASWS08: KaiScribe schließen (Karte #859), damit der Tausch gelingt.
