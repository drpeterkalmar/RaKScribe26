# Rückweg Ordi-Tausch 18.12.2026 (kaiscribe-tausch-1812-frueh)

Alle Befehle am Mac im Repo RaKScribe26 (Hauptordner reicht, nur lesen/VM). Ausgabe nur Zeiten/Größen/SHA256/Versionen.

## 1. Sofort, ohne Tausch: Notausgang „alte Ansicht“ (nur rg betroffen)
- Am Arzt-PC: ⋯ → „Alte Ansicht“ oder Sprachbefehl „alte Ansicht“ → ab sofort Diktat | Befund wie bisher;
  wird zentral für das Kürzel gemerkt (`X:\KaiScribe\Daten\nur_befund.json` `{"rg": "aus"}`), gilt ab dem nächsten Fall auf allen PCs.
- Wieder an: ☰ → „Nur-Befund-Ansicht“ (setzt `rg` wieder auf `an`).
- Stand beim Tausch: `nur_befund.json` fehlt (= rg Nur Befund an, Standard).
- Getestet: Windows-UI-Test der EXE 3.35.56, Fall N „Notausgang ⋯ → Alte Ansicht … Schalter rg=aus“ und „nächster Fall alt;
  ☰ → wieder an“ (grün), offline `test_nur_befund_exe_ui.py` S7 (Sprachbefehl).

## 2. Rücktausch der EXE (alle Kürzel zurück auf die Fassung vor dem Tausch)
```
python3 tools/buero/vm_tausch.py lage        # zeigt, welche Sicherung „zurueck“ nähme (muss 3.35.34 = sha 0e75321e7a71 sein)
python3 tools/buero/vm_tausch.py zurueck     # nur außerhalb Mo–Fr 06:30–20:10; tagsüber nur auf Peters/Georgs Wort: --trotzdem
```
- Sicherung: `X:\KaiScribe\Programm\KaiScribe.exe.vor3.35.56-<Zeit>.alt` (= 3.35.34, sha 0e75321e7a71…).
- Die Wächter an den PCs stellen sich beim nächsten Start/bei „neue EXE liegt bereit“ selbst um.
- Getestet beim Tausch: Tausch → Rücktausch → erneuter Tausch, SHA jeweils zurückgelesen (siehe Bericht).

## 3. Einzelne neue Teile nur für rg abschalten (ohne Tausch, X:\KaiScribe\Programm\config.ini, wirkt bei KaiScribe-Neustart)
| Teil | Zeile in config.ini |
|---|---|
| Nervensono §15 | `NERVENSONO = aus` |
| Nachbefund §16 | `NACHBEFUND = aus` |
| Nur Befund ganz (inkl. Diagnose→Beschreibung, Mammo §14, Vorschau) | `NUR_BEFUND = aus` (oder Notausgang oben) |
Vorschau, Mammo-Gerüst und Tagesliste hängen an `nur_befund_regeln.json` (in der EXE, rg) – Rückweg dafür = Notausgang oder Rücktausch.
