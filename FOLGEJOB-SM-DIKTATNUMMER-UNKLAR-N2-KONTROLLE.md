# sm-diktatnummer-unklar-n2-kontrolle – Live-Kontrolle KaiScribe 3.35.6 (Fortsetzung statt „Diktatnummer unklar“), nur lesen

Folge von `sm-diktatnummer-unklar-n2` + `…-einspielen` (Bericht `BERICHT-SM-DIKTATNUMMER-UNKLAR-N2.md`, Kanban #699).
Rahmen: NUR LESEN über den Ordi-Hermes (`~/.local/bin/hermes peer run ordi "<auftrag>"`, dann
`PATH=$HOME/.local/bin:$PATH python3 ~/.hermes/scripts/ordi_run.py warte <run>`), nichts ändern/beenden/starten. Das RL
`X:\KaiScribe\Programm\rakscribe.log` gilt für ALLE PCs (im Auftrag sagen; rotiert bei ~1 MB → ggf. `rakscribe.log.1`).
Keine Befundtexte/Namen, Maskierung `2026MMTT(\d{3})` → RH$1. Vorlage der Lese-Aufträge:
`~/cj/work/sm-diktatnummer-unklar-n2/a1_auftrag.txt`, `a2_auftrag.txt`. Meldungsruhe wie üblich.
Erst ausführen, wenn 3.35.6 laut Einspiel-Nachtrag live ist; sonst nur festhalten, dass nichts eingespielt wurde, und
Kanban #699 eine Notiz geben. Frühestens am nächsten Ordi-Tag nach dem Einspielen ab 11:30.

1. Je PC Wächter-Version (Lebenszeichen `X:\KaiScribe\Daten\waechter\*.json`), kp an CASWS10 und rg an RAKCLIENT04 auf 3.35.6?
2. Für den Tag je Kürzel zählen: RH erkannt; `Fortsetzung desselben Diktats`; `… nichts zu tun`; `Diktatnummer unklar` (jede
   Zeile mit Diagnose wörtlich, inkl. `gleicher Prozess wie <Nr> (Grund)`); `Diktat geschlossen, [SENF]-Marke steht noch drin`.
3. Fehl-Einfügungen ausschließen: für jede RH mit Fortsetzung – stehen alle `eingefügt`-Zeilen bei genau dieser RH, und wurde
   die .srd dieser RH (`M:\Diktate\<Nr>.srd`, CreationTime) beim Schließen des LETZTEN Fensters der Kette geschrieben (±2 s)?
   Eine Fortsetzung, nach der in derselben Kette die .srd einer ANDEREN Nummer (desselben PCs/Kürzels) entsteht → sofort
   Notschalter `X:\KaiScribe\Bruecke\speechmagic_einfuegen_aus.txt` (nur mit Begründung im Bericht) bzw. Rückweg und Folgejob.
4. Ziel: `Diktatnummer unklar` ≤ 2 je Kürzel und Tag, 0 Fehl-Einfügungen. Erreicht → Kanban #699 `fertig` mit Beleg.
   Nicht erreicht → Diagnosen auswerten (Grund „Text anders“/„Titel anders, keine KaiScribe-Zeile“/„Text vorher zu kurz“/
   „Startprozess dazwischen“ zählen) und Fix-Folgejob mit den Zahlen; #699 bleibt offen.
5. Nachtrag „Live-Kontrolle“ in `BERICHT-SM-DIKTATNUMMER-UNKLAR-N2.md`, Abschluss ≤ 10 Zeilen.
