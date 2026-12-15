# sm-diktatnummer-unklar-n4 – Fortsetzung, wenn der Text fast nur aus KaiScribe-Zeilen besteht (Kanban #699)

Von `sm-diktatnummer-unklar-n3-kontrolle` (Live-Kontrolle Di 15.12.2026, 08:02–12:25, Wächter 3.35.19 an CASWS08/CASWS10,
SM-Code = 3.35.17). Bau am Hetzner möglich (kein Büro-PC nötig), Einspielen abends wie gewohnt (Version beim Zusammenführen).

## Lage 15.12. (nur Zahlen, kein Befundtext)
- rg: 50 erkannt, **0× unklar** (14.12.: 16×). kp: 59 erkannt, **18× Fortsetzung** (alle „selbes Fenster, Titel gleich“,
  kein Startprozess; Wege: 2× ganzer Text, 3× ohne KaiScribe-Zeilen, 13× „Text zu 91–99 %“), **4× unklar** (Ziel ≤ 2).
- 0 Fehl-Einfügungen: Bei allen 14 Nummern mit Fortsetzung entsteht die .srd erst beim Schließen des letzten Fensters, in
  keinem Fortsetzungs-Fenster wurde eingefügt. Alle 4 „unklar“-Fenster waren das letzte Fenster derselben Kette (.srd der
  Vorgänger-Nummer 8–53 s danach).

| Zeit | Vorgänger | Grund | alt/neu Zeichen | ohne KS-Zeilen alt/neu | Anfang | Wörter | Reihenfolge (ohne KS) | Rahmen alt/neu | neu=Anfang von alt |
|---|---|---|---|---|---|---|---|---|---|
| 09:58:45 | RH048 | Text anders | 526/469 | **0/0** | 89 % | 85 % | 85 % (0 %) | ja/nein | ja |
| 10:37:30 | RH066 | Text anders | 90/157 | 90/157 | 29 % | 80 % | 80 % (80 %) | nein/nein | nein |
| 10:47:21 | RH061 | Text anders | 596/533 | **0/59** | 48 % | 87 % | 87 % (0 %) | nein/nein | nein |
| 11:52:36 | RH100 | Text vorher zu kurz (< 40) | – | – | – | – | – | – | – |

(RH = Nummer 20261215NNN.)

## Ursache (Vermutung aus den Zahlen, im Code prüfen)
- Fall RH048 und RH061: Der Text der vorigen Sitzung besteht **ganz aus KaiScribe-Zeilen** (`folge_eigen` → 0 Zeichen;
  kp übernimmt den Senf als Befund bzw. hat noch nicht diktiert). Dann greift weder Weg 2 noch Weg 3 (`alt_eigen ≥ 40`
  verlangt), und der ganze Text ist nicht wörtlich da (RH048: offener Rahmen, neu ist ein Anfangsstück von alt;
  RH061: Arzt hat 59 Zeichen dazu diktiert, Rest umgestellt).
- RH066: kurzer Text (90 Zeichen), Arzt diktiert weiter, Erkennung ändert den Anfang (80 % in Reihenfolge).
- RH100: vorher unter 40 Zeichen – kein Beleg möglich, bleibt (bewusst) unklar.

## Auftrag
1. In `source_code/sm_einfuegen.py` (`_folge_beleg`/`folge_mass`) einen vierten Beleg-Weg für „Text fast nur KaiScribe-Zeilen“:
   z. B. wenn `alt_eigen < FOLGE_MIN_ZEICHEN`: genügend eigene Zeilen dieser Sitzung (`s.eigene | s.senf_bekannt`, je
   ≥ `FOLGE_ZEILE_MIN` Zeichen, ohne Rahmen/Titel-Floskeln) stehen wörtlich im neuen Fenster (Senf ist patientenbezogen →
   starker Beleg), oder ganzer Text ≥ 85 % in Reihenfolge. Sicherungen (gleicher Prozess/Kürzel, kein Startprozess,
   Zeitfenster, zwei Lesungen) bleiben unverändert. Schwelle selbst begründen.
2. Diagnose-Zahl ergänzen: „eigene Zeilen alt N / davon in neu M“ (nur Zahlen).
3. Tests (Erweiterung `tests/offline/test_sm_fortsetzung_n3.py` oder neue `…_n4.py`): beide Fälle oben nachgebaut; nie raten
   bei fremdem Patienten mit gleichen Senf-Floskeln/Titeln (z. B. „unauffällig“, Sammel-Titel), bei anderem Prozess, Startprozess.
   SM-/Senf-Gates grün.
4. RH066 (kurz, Anfang umgeschrieben) nur angehen, wenn es ohne Risiko geht; sonst als Rest im Bericht.
5. Release wie gewohnt, Freigabe-Beleg, Einspielen abends; danach Live-Kontrolle `sm-diktatnummer-unklar-n4-kontrolle`
   (Mo–Do ab 11:30, nur lesen über die VM, Lese-Skript `~/cj/work/sm-diktatnummer-unklar-n3-kontrolle/k5.ps1`, TAG/TD anpassen).
   Ziel unverändert: ≤ 2× „unklar“ je Kürzel und Tag, 0 Fehl-Einfügungen → #699 schließen.

Bericht: `BERICHT-SM-DIKTATNUMMER-UNKLAR-N4.md`.
