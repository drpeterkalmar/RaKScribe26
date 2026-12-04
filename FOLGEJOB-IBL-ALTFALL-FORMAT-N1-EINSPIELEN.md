# ibl-altfall-format-n1-einspielen – KaiScribe 3.33.17 (IB-Lab-Altfälle nie mehr ins Gerüst): Abnahme 451898 + Tausch

Teil 2 von `ibl-altfall-format-n1` (Georg, 04.12.2026, RH 159 vom 16.11.: „Warum stehen hier die IB LAMA drinnen?“).
Teil 1 (Bau) ist erledigt: `BERICHT-IBL-ALTFALL-FORMAT-N1.md`, Version **3.33.17** in main, Release-Tag `3.33.17` (ohne v).
Repo RaKScribe26. Ressourcen ordi. Start frühestens **Fr 04.12.2026 13:30**.

> Rahmen (unverändert aus dem Auftrag): Einspielen nur Fr ab 13:30 bzw. WE; KaiScribe-Tausch über `kaiscribe_x_tauschen.ps1`
> mit Ruhe-Prüfung, Sicherung + Rückweg; echter Lauf am Testpatienten 451898 (nie vidieren). Keine Namen/Pat.-Nr. ausgeben,
> Senf nie mit Vara-Zeile. Nichts löschen. MELDUNGSRUHE: nach außen nur der Abschnitt `## Abschluss` des Berichts.
> Abschluss ≤ 4 Zeilen (geht in RaK Senf).

## Was 3.33.17 tut (kurz)
- Je IB-Lab-Baustein liest KaiScribe beim CAS-Takt die Abholer-Fassung `programm` aus `X:\IBL-Vorbefunde\<AccNo>_<modul>.json`
  (Logzeile `[IBL] Abholer-Fassung aus der Ablage: LAMA v1: ibl-abholer 1.3.5`).
- Vor dem Regel-Stichtag des Moduls (LAMA/FROG < 1.3.15, HIPPO < 1.3.18, SQUIRREL < 1.3.14, PANDA < 1.3.10, KOALA < 1.3.19) →
  nichts in Gerüst, Befund, Prompt oder SpeechMagic-Senf. Logzeile `[IBL] Altfall vor Regeländerung – nicht übernommen: LAMA v1
  (ibl-abholer 1.3.5)`, Band `IB Lab: LAMA beidseits (Altfall)`, Hinweis `LAMA: Altfall vor Regeländerung – nicht übernommen
  (ibl-abholer 1.3.5)`, IB-Lab-Details zeigen den alten Text darunter.
- Stand X: am 04.12. 09:00: 1239 Ablage-Dateien dieser Module, der Großteil (Okt. bis ca. 21.11.) ist Altfall.

## 1. Release prüfen
- `Build Windows EXE` für 3.33.17 und danach `Windows UI-Test (EXE)` grün (Hilfe: `~/cj/work/ibl-altfall-format-n1/gh.py info`,
  `gh.py release 3.33.17` → SHA256 des Assets). Rot → selbst beheben bzw. neuen Bau, nicht tauschen.

## 2. Pflicht-Abnahme am Testpatienten 451898 (VOR dem Tausch, KaiScribe-KOPIE 3.33.17 als Gast)
- E2E-Werkzeug wie bei den letzten Abnahmen (ris-mods `e2e/diktat_e2e.py`, Muster `tools/buero/mammo_cursor_abnahme.py` /
  `rho_osteopen_abnahme.py`): Eintrag 451898 mit **einer Ganzbein-Leistung**.
- Testdatei in der Ablage: Kopie der Form vom 16.11. (Abholer 1.3.5, synthetische Werte wie `tests/offline/test_ibl_altfall.py`
  LAMA_ALT: Ergebnis „Valgische Beinachse links (Klassifikation IB Lab LAMA; Mechanische Achsabweichung (MAD) −1,1 mm).“) unter der
  Accession des 451898-Eintrags als `X:\IBL-Vorbefunde\<AccNo>_lama.json` (`format` „ibl-abholer/1“, `programm` „ibl-abholer 1.3.5“,
  `version` 1). Gibt es zu 451898 schon eine Ablage-Datei dieses Moduls, NICHT überschreiben – dann eine andere 451898-Accession.
- Soll (Kopie 3.33.17): Logzeilen `[IBL] Abholer-Fassung aus der Ablage: LAMA v1: ibl-abholer 1.3.5` und `[IBL] Altfall …`,
  KEIN `[IBL] Gerüst …`, Befund nach Diktat + INS ohne „Valgische“/„Varische“/„IB Lab LAMA“, Brieftext ebenso.
- Gegenprobe in derselben Sitzung: `programm` der Testdatei auf „ibl-abholer 1.3.23“ und Ergebnistext im neuen Format (wie
  LAMA_NEU im Test) → Gerüst mit dem neuen Ergebnissatz. (Zeigt, dass der Weg sonst unverändert ist.)
- Danach Testdatei umbenennen auf `.test-ibl-altfall-erledigt` (nichts löschen), Eintrag stornieren wie gewohnt (storno.ps1).

## 3. Tausch auf X: (nur wenn 1 + 2 grün)
- `kaiscribe_x_tauschen.ps1 -Schritt exe -Tag 3.33.17 -Sha <sha>` wie in `release-vom-hetzner` / Tausch #531 (Asset direkt von
  GitHub, Sicherung `KaiScribe.exe.vor3.33.17-….alt`). Ruhe-Sperre (20 min seit letzter Ablage) beachten – Fr-Nachmittag
  abwarten statt Hand-Tausch. Die Wächter stellen sich selbst auf den Nachfolger um.
- Ist am selben Tag ein anderer RaKScribe26-Tausch dran, nur EIN Tausch auf die höhere Version, die beide enthält.
- Rückweg: `kaiscribe_x_tauschen.ps1 -Schritt zurueck` (→ 3.33.16).

## 4. Nachweis im Betrieb (nur lesen)
- rakscribe.log nach dem Tausch: Startzeile 3.33.17 an mindestens einem PC; erste `[IBL] Abholer-Fassung …`-Zeilen ohne Traceback.
- Optional, wenn Georg RH 159/16.11. nochmal öffnet: `[IBL] Altfall … LAMA v1 (ibl-abholer 1.3.5)` statt `Gerüst: 3 Zeile(n)`.

## Abschluss (≤ 4 Zeilen, für RaK Senf)
Was jetzt anders ist (alte IB-Lab-Vorbefunde von vor den Regeländerungen kommen nicht mehr in den Befund, Hinweis „Altfall“ in
der IB-Lab-Zeile), seit wann (Uhrzeit Tausch), Abnahme ok. Keine Namen/Nummern.
