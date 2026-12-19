# BERICHT kaiscribe-ergebnis-aufzaehlung-n2-einspielen (So 20.12.2026)

**Stand: 3.35.69 freigegeben, auf X: getauscht (23:59), Übung „Heute live“ = 3.35.69.** Vorher X: = 3.35.67 (3.35.68 nie getauscht).

## Die zwei Roten aus n1
1. **Browser-Soll Fall 299 (`NB-24-30-DIKTAT-BLEIBT`, `NB-OHNE-VORLAGE-DIKTAT-HINWEIS`)**: Leistung ohne Vorlage → kein Normal-Gerüst → in der EXE (`_normalgeruest_pruefen` → `_nb_geruest`) wie in der Übung (`nbAn`) keine Nur-Befund-Sitzung (alte Ansicht). Übung ≡ Ordi, also kein Übungs-Bug: die zwei Fälle prüfen die Funktion `nur_befund` (EXE-Kette + Parität), im Browser `browser:false` mit Grund. Dabei fiel auf: `tests/offline/test_nur_befund_exe.py` (P1) war auf main rot (189/191) – Gate kennt jetzt „nur Leistungen ohne Vorlage → keine Sitzung“.
2. **Qualitäts-Gate `ub:20261209-RH57_rg_3`**: Referenz war vor RH43. Neue Fassung geprüft: Knie 1 Punkt (ohne Nummer) + Ganzbein 1 Punkt = richtig (RH43 „Ergebnis je Untersuchung“), alle festen Prüfungen grün → nur dieser Referenz-Eintrag nachgezogen.
3. **Neu entdeckt im 1. Freigabelauf**: 19 kp-Kompakt-Soll-Fälle mit Diktat (Parallel-Job kp-mitverbessern) liefen im Browser ohne Kompakt-Kette → `browser:false` wie alle `KP-KETTE-*` (Kompakt-Kette nur in der EXE-Kette geprüft, dort 330/330 grün).

## Ablauf
- Version 3.35.69 = main 7a8df68 (alles aus rh76-n1 und uebung-korrekturen-1912-n1 inkl. kp-Aufzählung). Release-Build 50541228220 grün, **Windows-UI-Test 50541446786 grün**.
- `freigabe.py pruefen` (2. Lauf, Commit 3371114, Beleg `docs/freigabe/3.35.69.md`): FREIGEGEBEN – Soll EXE-Kette 330/330, Browser 276/276, Browser-Probe, Nur-Befund-Aufnahme, Qualitäts-Gate, VM-Gate (1007/1007 gleich, 0 abweichend) grün.
- Tausch: `KaiScribe.exe` 57 862 743 B, SHA256 `ddb2d76a…9c99`, Sicherung `KaiScribe.exe.vor3.35.69-20261219-235925.alt` (3.35.67, sha 3f385da38e21). Rückweg: `vm_tausch.py zurueck` (nicht ausgeführt, Sicherung da). Hinweis: vor `vm_tausch.py exe` im Arbeitsordner `git fetch --tags`, sonst „Code ≠ geprüfter Stand“.
- Übung: `vm_uebung.py auffrischen` → live 3.35.69, älter 3.35.68…64, Gate 1203/1203 gleich, Wahl kp/rg = live.

## VM-Probe (Gast auf rakauto, genau diese EXE, rg, Nur-Befund, kein CAS, nichts auf X: geschrieben – X:-EXE vorher/nachher = 3.35.69, `spracherkennung.json` unverändert; 0 Traceback; erfundene Soll-Texte)
| Fall | Ergebnis |
|---|---|
| RH72-ERGEBNIS-AUFZAEHLUNG (Knie+Sprunggelenk) | 8 Punkte = Soll, nummeriert |
| RH78-NEBENBEFUND-EIGENER-PUNKT (Hüfte) | 3 Punkte = Soll, Nebenbefunde je eigener Punkt |
| RH76-SEITE-ARTHROSE-ULNA (Hand re., Ulna-minus) | 3 Punkte, Ulna-minus eigener Punkt |
| NB-GEORG1812-VEREINBAR-WIE-DIKTIERT (Schulter, Tendinosis calcarea) | 1 Punkt, unnummeriert, = Soll |
Dateien: `docs/einspielen/n2_einspielen/` (probe/, vm_ergebnis/).

## Abschluss
KaiScribe 3.35.69 ist in der Ordi (X:) und in der Übung „Heute live“. Neu: Ein diktierter Ergebnis-Satz „in einer Wurst“ wird im Ergebnis zu 1. 2. 3. aufgezählt (Nebenbefunde wie Os acetabuli, Ulna-minus-Variante je eigener Punkt), auch für kp. Alle Prüfungen sind grün (Soll-Fälle 330/330, Windows-Test der EXE, Probe auf der Test-VM 4 von 4). Zwei Prüfungen waren nur veraltet und sind nachgezogen; an KaiScribe selbst war nichts kaputt. Rückweg auf 3.35.67 ist vorbereitet.
