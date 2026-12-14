# sm-diktatnummer-unklar-n3 – Fortsetzungs-Beleg „Text anders“ greift live nie (Kanban #699)

Folge von `sm-diktatnummer-unklar-n2-kontrolle2` (Mo 14.12.2026, Nachtrag „Live-Kontrolle 2“ in
`BERICHT-SM-DIKTATNUMMER-UNKLAR-N2.md`). Wächter 3.35.15 auf CASWS08/CASWS10/RAKCLIENT04, `source_code/sm_einfuegen.py` seit 0069ddc
(3.35.6) unverändert.

## Lage (14.12. 07:24–14:19, maskiert RH = 20261214)
- `erkannt – Senf`: kp 76, rg 84. **„Diktatnummer unklar“: kp 2, rg 16** (Ziel ≤ 2 je Kürzel). **Fortsetzung: 0** (seit 3.35.6 an
  keinem Tag eine einzige), „nichts zu tun“ 0, Fehl-Einfügungen 0, Notschalter nicht gesetzt.
- Gründe der 18 „unklar“: **14× `gleicher Prozess wie <Nr> (Text anders)`** (rg 12, kp 2), **4× ohne Kandidat** (rg; zweites
  Fenster derselben Kette ~60 s nach dem ersten „unklar“, das vorige Fenster war keine Sitzung). 0× „Titel anders, keine
  KaiScribe-Zeile“, 0× „Text vorher zu kurz“, 0× „Startprozess dazwischen“.
- Alle 18 sind dasselbe Diktat wie die Vorgänger-Nummer: „unklar“ kommt 8 s (NACHTRAG_S) nach „Diktat geschlossen“, und die
  `.srd` der Vorgänger-Nummer entsteht erst danach (5 s bis 2,5 min), z. B. RH004 zu 08:37:50 → unklar 08:37:58 → srd 08:38:03;
  RH061 10:28:45 → 10:28:53 → 2. Fenster unklar 10:29:57 → srd 10:31:08; RH115 13:23:35 → 13:23:43 → 13:24:42 → srd 13:24:47.
  Die Fortsetzung wäre also in allen 18 Fällen richtig gewesen.
- Nebenwirkung: 15× „[SENF]-Marke steht noch drin – Warnung“, davon 5 (RH035, RH061, RH065, RH072, RH096) mitten in so einer Kette.
- Daten/Skripte: `~/cj/work/sm-diktatnummer-unklar-n2-kontrolle2/` (k3/k4.ps1 + `_aus.u8`, gelesen über die VM mit
  `tools/vm/umzug_n3/vm.sh`; Büro-PC ist seit 12.12. aus, Ordi-Hermes antwortet nicht).

## Auftrag
1. Ursache von „Text anders“ finden, OHNE Befundtext zu lesen oder zu loggen. `_folge_beleg` verlangt, dass der GANZE Text der
   vorigen Sitzung (`s.text`, letzte Lesung) wörtlich (nur Leerraum normalisiert) im neuen Fenster steht. Kandidaten: SpeechMagic
   zeigt im neuen Fenster den Text anders (Zeilenumbrüche/Absätze, Senf-Rahmen oder Marke anders, abgeschnitten, Text noch nicht
   ganz geladen bei den 2 Lesungen ≥ 1 s, Erkennung läuft weiter und hängt Text an bzw. ändert das Ende).
2. Erst Diagnose ohne Patientendaten in den Log (z. B. Länge alt/neu, gemeinsamer Anfang in %, Anteil der Wörter von alt in neu,
   ob alt/neu Senf-Rahmen hat, ob neu ein Anfangsstück von alt ist), dann den Beleg so lockern, dass dieselbe Kette sicher
   erkannt wird, ohne Diktate zweier Patienten zu verwechseln (Startprozess-Sperre, Zeitfenster 2 s, gleicher Prozess bleiben).
   Auch das zweite Fenster einer Kette (Vorgänger war schon ein „unklar“-Fenster bzw. eine Fortsetzung) als Kandidat zulassen.
3. Tests mit Fixtures (Text mit anderen Umbrüchen, abgeschnitten, angehängt, Senf-Rahmen weg/da, fremder Text gleich lang),
   Testbefehl des Repos grün. Release wie gewohnt (Version erst beim Zusammenführen), Einspielen per Folgejob.
4. Live-Kontrolle als Folgejob an einem Mo–Do ab 11:30 (nicht freitags), nur lesen über die VM (`vm.sh`), Vorlage k3.ps1.
   Ziel: höchstens 2× „Diktatnummer unklar“ je Kürzel und Tag, 0 Fehl-Einfügungen. #699 bleibt bis dahin offen.
