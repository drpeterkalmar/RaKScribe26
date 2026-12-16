# kaiscribe-punkt-satzende-n1-einspielen – 3.35.34 auf X: (16.12.2026 21:18)

**Entscheidung nach den Nachträgen:** Statt 3.35.31 wurde **3.35.34** (a7ae196) eingespielt; sie enthält 3.35.31 (Punkt-Fix),
3.35.32 (Senf-Vorschlag) und Standardbefunde Teil 2. 3.35.35/3.35.36 (Diagnose → Beschreibung im Nur-Befund-Weg) sind von Georg
noch nicht freigegeben und wurden bewusst NICHT eingespielt (erst Übung „Morgen“, Job …-n1-uebung).

## Ablauf
- Freigabe-Beleg 3.35.34 (`docs/freigabe/3.35.34.*`): erster Lauf rot, weil in der Arbeitskopie die Web-Umgebung (node_modules)
  fehlte (Web-Bau rot) – behoben, zweiter Lauf **grün**: Soll EXE 103/103, Browser 92/92, Browser-Probe, Nur-Befund-Aufnahme,
  VM-Gate. Beleg auf main.
- Release-EXE 3.35.34 geladen: 57380911 B, SHA256 0e75321e…c136813 (stimmt mit dem Nachtrag überein).
- `vm_tausch.py exe` ohne `--trotzdem`, nach 20:10, Ruhe da (letzte Ablage vor ~210 min, Brücke ohne Diktat): getauscht,
  Sicherung `KaiScribe.exe.vor3.35.34-20261216-211806.alt` (Rückweg `vm_tausch.py zurueck` = bisherige 3.35.30).
- Übung: `vm_uebung.py auffrischen`: Heute live = 3.35.34, Gate grün (660/660 Fälle gleich); 3.35.36 bleibt ohne Beleg draußen.

## Offen
- **Probe mit echter Aufnahme** (Testpatient 451898) NICHT gemacht: Büro-PC aus, kein fertiger VM-Aufnahme-Weg. Ebenso die
  Senf-Abnahme RH 79 und die Kurzprobe neuer Vorlagen. Kanban #830 (tun).
- **Folgetag-Kontrolle** 17.12. ab 11:30 (punkt_cas_tag / punkt_sm_log): noch nicht möglich, auf #830.
- ris-mods `kuerzel_vorlage.tsv` wirkt erst beim nächsten Brücken-Bau (nicht gebaut).

## Abschluss
KaiScribe 3.35.34 ist seit 16.12. 21:18 auf X: live (Freigabe-Beleg grün, Sicherung für den Rückweg vorhanden). Sie enthält den
„Punkt“-Fix am Satz-/Absatzende, den Senf-Vorschlag und die neuen Standardbefunde. Die Ärzte-PCs holen sie beim nächsten Start.
3.35.35/3.36 (Diagnose → Beschreibung) bleibt bewusst draußen, bis Georg sie in der Übung freigibt. Die Probe mit echter
Aufnahme am Testpatienten ist noch NICHT erfolgt (Büro-PC aus), ebenso die Kontrolle am 17.12.; beides steht auf Kanban #830.
