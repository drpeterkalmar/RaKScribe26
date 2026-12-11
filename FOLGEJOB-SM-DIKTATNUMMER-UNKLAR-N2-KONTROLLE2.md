# sm-diktatnummer-unklar-n2-kontrolle2 – Live-Kontrolle SM-Fortsetzung (ab 3.35.6) am nächsten Ordi-Tag mit kp/rg, nur lesen

Folge von `sm-diktatnummer-unklar-n2-kontrolle` (Fr 11.12.2026): Dort war nichts messbar. Bis 11:35 gab es 37 .srd, aber
0 SM-Erkennungen. Die Hauptanwendung ist auf keinem PC gestartet (0 `[INIT]`-Zeilen), also haben kp und rg nicht diktiert.
kp hatte auch am Fr 04.12. 0 Erkennungen. Der Wächter loggt nur Diktate von kp und rg.
Bericht: `BERICHT-SM-DIKTATNUMMER-UNKLAR-N2.md`, Nachtrag „Live-Kontrolle“. Kanban #699.

Rahmen: NUR LESEN über den Ordi-Hermes (`~/.local/bin/hermes peer run ordi "<auftrag>"`, dann
`PATH=$HOME/.local/bin:$PATH python3 ~/.hermes/scripts/ordi_run.py warte <run>`). Nichts ändern, beenden oder starten. Das RL
`X:\KaiScribe\Programm\rakscribe.log` gilt für ALLE PCs (im Auftrag sagen). Es rotiert bei ~1 MB, dann ggf. `rakscribe.log.1` mitlesen.
Keine Befundtexte oder Namen. Maskierung `2026MMTT(\d{3})` → RH$1. Meldungsruhe wie üblich.
Fertige Lese-Aufträge, nur das Datum anpassen: `~/cj/work/sm-diktatnummer-unklar-n2-kontrolle/k1_auftrag.txt` (Lebenszeichen,
RL-Zeilen, Zählung je Kürzel, .srd mit ms) und `k2_auftrag.txt` (Tageszählung RL/[INIT]/srd, um zu sehen, ob kp/rg da waren).

0. Vorprüfung: Ist `source_code/sm_einfuegen.py` seit 0069ddc (3.35.6) unverändert bzw. enthält die live laufende Version den
   Fortsetzungs-Code? Prüfen mit `git log 0069ddc..origin/main -- source_code/sm_einfuegen.py`; am 11.12. waren 3.35.7/3.35.8 identisch.
   Läuft eine ältere Version als 3.35.6, nur festhalten und eine Notiz an #699 geben.
1. Je PC die Wächter-Version (Lebenszeichen `X:\KaiScribe\Daten\waechter\*.json`).
2. Waren kp/rg heute da? Kriterium: `erkannt – Senf` für kp bzw. rg > 0 oder `[INIT]`-Zeilen der Hauptanwendung. Wenn beide 0 sind:
   Kontrolle für den nächsten Ordi-Tag ab 11:30 neu einreihen (`~/cj/bin/cj submit … --ressource ordi --lane light`, dann
   `~/cj/bin/cj not-before <name> <ISO>`), Notiz an #699, fertig. Ist das schon der 3. leere Ordi-Tag, keine neue Kontrolle,
   sondern Karte `tun` „kp/rg diktieren nicht mehr über SM? prüfen“.
3. Sonst je Kürzel zählen: RH erkannt; `Fortsetzung desselben Diktats`; `… nichts zu tun`; `Diktatnummer unklar` (jede Zeile mit
   Diagnose wörtlich, auch `gleicher Prozess wie <Nr> (Grund)`); `Diktat geschlossen, [SENF]-Marke steht noch drin`.
4. Fehl-Einfügungen ausschließen: Für jede RH mit Fortsetzung prüfen, ob alle `eingefügt`-Zeilen bei genau dieser RH stehen. Die
   .srd dieser RH (`M:\Diktate\<Nr>.srd`, CreationTime) muss beim Schließen des LETZTEN Fensters der Kette entstanden sein (±2 s).
   Entsteht nach einer Fortsetzung in derselben Kette die .srd einer ANDEREN Nummer (gleicher PC/gleiches Kürzel): sofort den
   Notschalter `X:\KaiScribe\Bruecke\speechmagic_einfuegen_aus.txt` setzen (Begründung im Bericht) bzw. Rückweg, dazu ein Folgejob.
5. Ziel: höchstens 2× `Diktatnummer unklar` je Kürzel und Tag, 0 Fehl-Einfügungen. Erreicht → Kanban #699 `fertig` mit Beleg.
   Nicht erreicht → Gründe zählen („Text anders“, „Titel anders, keine KaiScribe-Zeile“, „Text vorher zu kurz“,
   „Startprozess dazwischen“) und einen Fix-Folgejob mit den Zahlen einreihen. #699 bleibt dann offen.
6. Nachtrag „Live-Kontrolle 2“ in `BERICHT-SM-DIKTATNUMMER-UNKLAR-N2.md`, Abschluss höchstens 10 Zeilen.
