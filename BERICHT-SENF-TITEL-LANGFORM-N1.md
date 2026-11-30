# Bericht senf-titel-langform-n1 (KaiScribe-Teil): Senf-Untersuchungstitel wie der Befundtitel – 3.33.8

Mo 30.11.2026, Hetzner. Peter (RaK Senf): „Verbessere die Senf-Untersuchungstitel, z. B. ‚Röntgen der LWS in 2 Ebenen‘.“
Hauptbericht mit Tabelle/Einspielen der VM: ris-mods `BERICHT_senf_titel_langform_n1.md`.

## Eingebaut (main `e5f18d6`, Version `0fa4d1c` = 3.33.8, enthält 3.33.7)
- Die Senf-VM (ris-mods opus_senf vm_senf 1.17.0) schreibt je Ablage-Eintrag `titel` = {kürzel: Titel} aus Peters Befundtitel-
  Katalog (eine Tabelle, privat in ris-mods). `senf_anzeige.senf_titel()` sammelt sie, `cas_vorlagen.kuerzel_name(kurz, leistungen,
  titel)` nimmt sie **vor** CAS-Leistung/Region/Kürzel → SpeechMagic und Senf-Feld zeigen denselben Titel.
- Beispiel SpeechMagic: `————Senf————` / `Röntgen der LWS in 2 Ebenen:` / `Befund: …` / `Ergebnis: …` /
  `Röntgen des Beckens: unauffällig` / `————Senf Ende————`.
- Ohne `titel` (VM < 1.17) alles wie 3.33.7 („LWS:“); unbekanntes Kürzel → Kürzel als Titel. Abkürzungspunkt am Ende bleibt
  („Röntgen des Thorax p.-a.:“). Block-Logik, Befund/Ergebnis, Rahmen, Übernehmen/Wiedererkennen unverändert.

## Tests
`tests/offline/test_senf_titel.py` +9 Prüfungen (Vorrang, Liste, Mammo+Sono, unauffällig, Altformat, Rückfall, Wiederöffnen).
Alle 77 Python-Gates aus test.yml am Hetzner grün (tkinter-Attrappe). GitHub-CI nicht geprüft (kein gh am Hetzner).

## Ausrollen
Nicht gebaut, nicht eingespielt. `FOLGEJOB-KAISCRIBE-SENF-JE-UNTERSUCHUNG-N1-EINSPIELEN.md` gilt jetzt für 3.33.8 (nach Tausch #531,
ordifrei, Abnahme 451898 mit `titel` im synthetischen Eintrag).
