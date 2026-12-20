# BERICHT kaiscribe-uebung-korrekturen-1912-n1-einspielen (So 20.12.2026)

**Stand: 3.35.70 freigegeben, auf X: getauscht (01:09), Übung „Heute live“ = 3.35.70.** Vorher X: = 3.35.69 (sha ddb2d76a4795, enthielt 581e3ee und 8a0f20a, aber noch nicht rh76-n2 a9a8c24).

## Ablauf
- 3.35.69 war schon in der Ordi (anderer Einspiel-Job), aber ohne rh76-n2 (Nachtrag) → neue Fassung 3.35.70 = main 373213f (VERSION erst beim Zusammenführen vergeben).
- Release-Build 50552885216 grün, **Windows-UI-Test 50553103146 grün**.
- `freigabe.py pruefen` (Commit 373213f, `docs/freigabe/3.35.70.md`): FREIGEGEBEN – Soll EXE-Kette 346/346, Browser 284/284 (inkl. Titelbefehle rg), Browser-Probe, Nur-Befund-Aufnahme, Qualitäts-Gate, VM-Gate grün.
- Tausch: `KaiScribe.exe` 57 875 771 B, SHA256 `cdb69e46…ea98`, Sicherung `KaiScribe.exe.vor3.35.70-20261220-010903.alt` (= 3.35.69, sha ddb2d76a4795). Rückweg: `python3 tools/buero/vm_tausch.py zurueck` (nicht ausgeführt, `lage` zeigt die Sicherung).
- Übung: `vm_uebung.py auffrischen` → live 3.35.70, älter 3.35.69…65, Gerüst-Gate ohne Fehler.

## VM-Probe (Gast auf rakauto, genau diese EXE, rg, Nur-Befund, kein CAS, nichts auf X: geschrieben; X:-EXE vorher/nachher = 3.35.70, `spracherkennung.json` unverändert)
8 neue rg-Soll-Fälle (RH36 Sono Abd/Lymphknoten/Titelbefehle „Titel:“, „Ersetze … durch“, „Nur Text“, RH8 LWS-Diagnosen je Punkt, RH2 Organbefund im Organsatz): **8/8 Endtext = Soll**. Ein Hinweis der Probe-Heuristik („Ergebnis nicht nummeriert“ bei RH36-SONO-ABD-LK) betrifft nur die Zählprüfung der Probe, der Text ist wörtlich Soll. Dateien: `docs/einspielen/uebung_korrekturen_1912_einspielen/`.
Offen: Titelbefehle in der Übung nicht von Hand im Browser geklickt (Leicht-Spur, kein Browser); die 8 rg-Fälle liefen im Freigabe-Browserlauf (284/284) grün.

## Abschluss
KaiScribe 3.35.70 ist in der Ordi (X:) und in der Übung „Heute live“. Neu: Ergebnis-Aufzählung auch nach „mit/ohne/bei …“, Grad je Gelenk getrennt, Listhese/Nearthrosis als Diagnose; Normalsatz entfällt, sobald eine Läsion beschrieben ist (rg + kp: Gutachter rg 81 → 84 %, kp 82 → 85 %, Widersprüche Normalsatz↔Diagnose 41 → 22); Steatose-Wortlaut, Nierenzyste im Nierensatz, LWS-Diagnosen je Punkt, Titel-Sprachbefehle. Alle Prüfungen grün (Soll 346/346, Windows-Test, VM-Probe 8/8). Gutachter Übung vorher/nachher laut Auftrag: rg 20/27 → 20/27, kp 10/18 → 7/18 (3 Abstufungen = Georgs Grad-Regel „mäßig“ → Grad 3, die der Gutachter als „erfunden“ wertet, plus RH91, danach behoben). Rückweg auf 3.35.69 ist vorbereitet.
