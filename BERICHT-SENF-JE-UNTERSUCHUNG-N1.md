# Bericht senf-je-untersuchung-n1 (KaiScribe-Teil): Senf je Untersuchung, Befund/Ergebnis, Senf-Rahmen – 3.33.7

Mo 30.11.2026, Hetzner. Auftrag Peter (RaK Senf) + Nachtrag 1 (13:25 „je Untersuchung Befund und Ergebnis untereinander“) +
Nachtrag 2 („Zu oft ‚Senf‘ – stattdessen ‚————Senf————‘ … ‚Senf Ende‘“). Hauptbericht mit Erzeugung/Einspielen: ris-mods
`BERICHT_senf_je_untersuchung_n1.md`. Arbeitsdateien: `~/cj/work/senf-je-untersuchung-n1/` (tests.sh = alle Python-Gates in Teilen,
tests_kurz.sh, version_kai.sh, mit_fake_tk.py).

## Eingebaut (main `e6eca72` = 3.33.7, enthält 3.33.6 + 3.33.5)
- `senf_anzeige.gliederung` baut **Blöcke je Untersuchung** aus den Zeilenköpfen der Ablage (`RH 102 · lws · …`): Titel + Zeilen;
  Block nur „unauffällig“ (`… · bü · bü: unauffällig` oder `… · unauffällig`) → EINE Zeile „bü: unauffällig“. Alles unauffällig bei
  Röntgen mit mehreren Kürzeln → je Kürzel eine Statuszeile (Mammo + Sono bleibt eine).
- Abgleich-Zeilen ohne Kopf gehen zum Block ihres Moduls (HIPPO → bü/hü/becken, KOALA/„KL n“ → knie, FROG → Fuß, LAMA → Ganzbein,
  SQUIRREL → GWS, PANDA → Hand, Rho → LWS, Vara → Mammo); fehlt der Block (IB Lab hat ihn ersetzt), entsteht er. Sonst wie bisher.
- Nachtrag 1: Zeile `Ergebnis: …` bleibt die letzte Zeile ihres Blocks (IB Lab/Vara davor). SpeechMagic-Grenze je Block: ≤ 3 Befund-
  zeilen + 1 Ergebnis; Blöcke ohne Ergebnis (Altformat) teilen sich wie bisher 6 Zeilen. 1200-Zeichen-Kürzung je Zeile unverändert.
- Nachtrag 2: SpeechMagic bekommt EINEN Rahmen `————Senf————` … `————Senf Ende————` statt `[SENF] ` vor jeder Zeile
  (`SM_SENF_RAHMEN = minus` → `----- Senf -----` … `----- Senf Ende -----`). Der Rahmen übernimmt alle Aufgaben der Marke:
  Strg+Alt+S löscht genau die zwei Rahmenzeilen; Warnung beim Schließen, wenn eine Rahmenzeile (oder `[SENF`) steht; Wiedererkennen
  (Merker + Text, Rahmenzeilen zählen nie als neu); später nachkommende Senf-Zeilen kommen VOR die Endzeile (`Win32.einfuegen_vor`,
  gegengelesen, Undo bei Abweichung), nie ein zweiter Rahmen. Altformat `[SENF] …` wird weiter erkannt und übernommen.
- Senf-Feld im KaiScribe-Fenster: gleiche Gliederung, **ohne** Rahmen (das Feld hatte nie eine Marke; es ist ein eigenes Widget und
  geht nie in den Brief). Bewusste Abweichung von „Feld gleich“, weil der Rahmen nur die Marke ersetzt.

## Tests
- Neu `tests/offline/test_senf_je_untersuchung.py` (in test.yml): zwei/drei Blöcke + Sonstiges, unauffälliger Block, Altformat,
  Voraufnahme im richtigen Block, IB Lab/Rho beim passenden Block und vor dem Ergebnis, Grenze je Block, Wiederöffnen.
- `test_sm_einfuegen.py`: auf den Rahmen umgestellt + neue Abläufe (Übernehmen genau 2 Rahmenzeilen, Abgleich vor die Endzeile, Warnung
  bei halbem Rahmen, Altformat, Rückfall minus, Win32 `einfuegen_vor`/`marken_entfernen` mit CR und CRLF, config).
- Alle 77 Python-Gates aus test.yml am Hetzner grün (tkinter-Attrappe). Node-Tests unberührt. GitHub-CI nicht geprüft (kein gh am Hetzner).

## Ausrollen
Nicht eingespielt, kein Release gebaut. Folgejob `FOLGEJOB-KAISCRIBE-SENF-JE-UNTERSUCHUNG-N1-EINSPIELEN.md` (nach Tausch #531,
ordifrei, Abnahme 451898 inkl. Gedankenstrich in SpeechMagic/CAS/Word, Brücken-Kontrolle #470 vorher/mit).
