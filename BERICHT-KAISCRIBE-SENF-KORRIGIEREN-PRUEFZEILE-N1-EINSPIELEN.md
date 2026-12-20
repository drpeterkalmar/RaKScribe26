# BERICHT kaiscribe-senf-korrigieren-pruefzeile-n1-einspielen (So 20.12.2026, Hetzner-Teil)

Stand: **3.35.72 gebaut, Windows-UI-Test grün, noch NICHT getauscht.** Freigabe/Tausch/VM-Probe/Übung laufen im Mac-Folgejob `kaiscribe-senf-korrigieren-pruefzeile-n1-einspielen-mac` (Browser-Gates gehen am Hetzner nicht).

- 3.35.71 (main 9995ea1) gebaut, Windows-UI-Test rot: Erwartung „Leiste“ kannte das neue ⚠✕ (pruef_weg) nicht → Test nachgezogen (`tests/windows/exe_ui_test.py`), neue Version 3.35.72 (main 1f816df). 3.35.71 nicht verwenden.
- Build 3.35.72 grün, Windows UI-Test (Lauf 50652641975) grün. Enthält rh9 (80ceef4).
- Offen (im Folgejob): `freigabe.py pruefen`, Tausch X:, VM-Probe inkl. CAS-Auftrag „sofort angenommen“, Übung auffrischen, Abschlusstext.

## Abschluss
Die neue KaiScribe-Fassung 3.35.72 ist gebaut und der automatische Windows-Test ist grün. Der Tausch in die Ordi folgt noch heute Abend bzw. vor Montag 06:20 durch einen Folgeauftrag am Mac, weil dafür die Browser-Prüfungen nötig sind. Mit dabei: Senf/Punkt korrigieren, rote Prüfzeile erledigen, Vidierliste-Diktieren nimmt KaiScribe-Befunde sofort an, sowie die Lungen-/Emphysem-Korrekturen vom Übungslauf.

---
# Mac-Teil (So 20.12.2026 18:10–21:30)

**Stand: 3.35.72 freigegeben, auf X: getauscht (20:22), VM-Probe 11/11 grün, Übung „Heute live“ = 3.35.72.**

- **Freigabe** (`docs/freigabe/3.35.72.*`, main b692f32): Soll EXE-Kette 370/370, Browser 302/302, Browser-Probe, Nur-Befund-Aufnahme, Qualitäts-Gate, VM-Gate grün. Erster Lauf war rot: der Browser-Test fand den Fall RH58 in der Schreibraum-Liste nicht mehr, weil dort jetzt „⚠ “ vor Fällen mit Prüfzeile steht (neue Funktion, Test-Locator veraltet). Nur `tools/uebung/e2e_uebung_web.py` angepasst (cc84dc3), dann kompletter zweiter Lauf grün. Code der Version (source_code, web_app, templates) unverändert zum Tag 3.35.72.
- **Prüfkette angepasst:** `freigabe.ok` lässt Unterschiede nur in Testskripten (`e2e_uebung_web.py`) nach dem Tag zu (sonst hätten Tausch und Übung den Beleg wegen des Tests abgelehnt); `vm_tausch.py exe … --beleg-commit <sha>` neu (Standard bleibt das Tag).
- **Tausch:** `KaiScribe.exe` 57 933 930 B, SHA256 `064e487c…ffc47` (= Release), Sicherung `KaiScribe.exe.vor3.35.72-20261220-202224.alt` (= 3.35.70, sha cdb69e463d9a). Rückweg: `python3 tools/buero/vm_tausch.py zurueck` (nicht ausgeführt). Nichts an CAS geändert, keine Klicks an Befund-PCs.
- **VM-Probe** (Gast auf rakauto, genau diese EXE, rg, Nur-Befund; X:-EXE vorher/nachher 3.35.72, `spracherkennung.json` unverändert; Dateien `docs/einspielen/senf_korrigieren_2012_einspielen/`): 10 Fälle (7× Senf/Punkt korrigieren/streichen/Prüfzeile weg, 3× rh9 Emphysem/Klammer) **ohne Fehler**: Ergebnis-Punkte = Soll, kein ⚠ und kein „Senf“ im Befundtext, EOL „fertig“. Bei 2 Fällen (Senf korrigieren Hand, Punkt nicht da) weicht der KI-formulierte Wortlaut vom Attrappen-Soll ab (nur Hinweis, wie bei 3.35.70). **CAS-Auftrag auf Fall mit Lauf-Datei von heute: nach 0,9 s „angenommen“, keine Rückfrage** (Lauf-Datei in einem Gast-Ordner, nicht auf X:).
- **Übung:** `vm_uebung.py auffrischen` → live 3.35.72, älter 3.35.71…67; Gerüst-Gate ohne Fehler (51 Tage, 0 Fehler). Beim ersten Auffrischen blieb die Übung wegen der Beleg-Prüfung auf 3.35.70 und das Gerüst hatte Windows-Dateisperren (WinError 32); der zweite Lauf baute alles ohne Fehler. Das Paritäts-Gate gab einmal nach dem Auffrischen „ROT“ ohne Grund (keine Ausgabe), der Einzellauf `vm_uebung.py paritaet` direkt danach: **GRÜN** (1203/1203 Fälle, Soll 353/353).
- „Morgen“ ist leer: main hat schon 3.35.73 (anderer Job), ohne Freigabe-Beleg.
- Offen/Hinweis: die Anzeige der Prüfzeile beim Öffnen mit T kommt erst mit kaiscribe-pruefzeile-formatierer-n1. Browser-Probe der Übung von Hand (Georgs Ansicht) nicht geklickt, nur die automatischen Browserläufe.

## Abschluss
KaiScribe 3.35.72 ist in der Ordi (X:) und in der Übung „Heute live“; alle Prüfungen sind grün (Soll 370/370, Browser 302/302, Windows-Test, Probe auf der VM 10/10). Neu: „Korrigiere Vorschlag/Senf/Punkt 2: …“, „Ersetze Punkt 2 durch …“, „Streiche Punkt 2“, „Vorschlag außer 2 übernehmen“ – mehrere in einem Diktat. Die rote Prüfzeile geht mit Klick (⚠ bzw. ×) oder „Prüfzeile weg“. Sie landet nie im Brief, sondern als rote Kopfzeile in der Schreibraum-Ansicht und als Notiz in der Ziel-Datei (Anzeige beim Öffnen mit T kommt mit dem nächsten Auftrag). „Diktieren“ aus der Vidierliste klappt jetzt auch bei KaiScribe-Befunden: der Auftrag wird sofort angenommen (0,9 s im Test), nur ein roter Hinweis bei schon diktierten Fällen. Die Lungen-/Emphysem-Korrekturen (rh9) sind mit dabei. Rückweg auf die vorige Fassung ist vorbereitet.
