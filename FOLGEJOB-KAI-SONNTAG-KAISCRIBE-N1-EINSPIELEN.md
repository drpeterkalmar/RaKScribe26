# Teil 2 zu kai-sonntag-kaiscribe-n1: KaiScribe 3.33.0 abnehmen (451898), Release, Tausch über den Lektor-Tausch-Weg

Bericht Teil 1: `BERICHT-KAI-SONNTAG-KAISCRIBE-N1.md`. Code auf main `a0a0f6c` (v3.33.0, enthält 3.32.0 Lektor mit Schalter AUS
und alles davor). Test-Build (Vorabversion) **test-46234555092**: `KaiScribe.exe` 56.895.617 B, sha256
`268f5adec585ce138b17c48505f15d01abc3c81b3ba890339474e7785f2c0e3e`. Tests + Build grün; Windows-UI-Test lief bei Teil-1-Ende
noch (Lauf 46234689237) → zuerst prüfen (Werkzeug `~/cj/work/kai-sonntag-kaiscribe-n1/ghruns.py a0a0f6c…`).

## Regeln (Auftrag Peter 29.11.2026)
- Ordifreie Fenster: jetzt bis Mo 30.11. 06:30, dann Mo 17:30 bis Di 01.12. 06:30. Büro-PC nie Mo 06:30–09:30.
- **Kein Abmelden fremder RDP-Sitzungen** – die Sitzung „cas“ meldet Peter ab (Kanban #531).
- Release nur nach echtem Lauf am Testpatienten 451898 (nie vidieren, alle Testeinträge sofort stornieren), sonst Rollback.
  CAS nur über die Oberfläche, nie DB. Nichts löschen auf CAS-Server/Romexis/marc. Keine Patientendaten nach außen.
- VM teilt sich mit den Forschungs-Jobs (automaten-vm): keine Last parallel. Meldungsruhe (Queue meldet).
- Folgeaufträge nur mit `--engine claude-b --effort medium --fixed-effort`.

## A. Abnahme mit der KaiScribe-KOPIE 3.33.0 als Gast am Büro-PC (vor jedem Tausch, X: bleibt unberührt)
Testkopie wie bei den letzten Abnahmen (ris-mods `e2e/diktat_e2e.py`, Werkzeuge `tools/buero/abend_abnahme.py`,
`markierung_abnahme.py`). Befunder kp, Testpatient 451898.
1. **#566 Kombi Becken + Hüfte** (Fall F1, CAS bü + hür, Diktat „Beckenübersicht und Hüfte rechts in zwei Ebenen. Beginnende
   Coxarthrose rechts.“): **mindestens 5 Läufe**, jeder Lauf genau EIN Titel „Becken sowie Hüftgelenk in 2 Ebenen rechts“.
   Kommt die KI-Doppelantwort vor, muss im Log `[CAS] Kombi beckenübersicht_und_hüfte: KI lieferte 2 Titel → 1 Befund` stehen
   und der Brief trotzdem einen Teil haben. Zählen: Läufe / davon Nachlauf gegriffen / Titel je Brief.
2. **#567 Markierung überdiktiert** (diktat_e2e E4b): im Ergebnis „Beginnende Gonarthrose“ markieren, „Mäßige Gonarthrose“
   darüber sprechen → Brief „Mäßige Gonarthrose … (Arthrose Grad 3 nach Kellgren & Lawrence)“, im Befund genau EIN
   K&L-Standardsatz Grad 3 („… mäßiggradige Gelenksspaltverschmälerung mit multiplen Osteophyten …“), Log
   `[EINFÜGEN] K&L nachgezogen`. Zusätzlich je ein Lauf „Geringe“ → Grad 2 und „Hochgradige“ → Grad 4 (Messtexte laut Regel).
3. **#437 W47 HWS-Titel**: Diktat „HWS in zwei Ebenen. Unauffällig.“ (CAS HWS) → nur KI-Weg zählt; bei reinem Normalbefund
   (Bypass) bleibt der Titel bewusst wie die Vorlage. Mit Befund, z. B. „HWS in zwei Ebenen. Osteochondrose C5/6.“ → Titel
   „HWS in 2 Ebenen“. Gegenprobe „Halswirbelsäule in zwei Ebenen. Osteochondrose C5/6.“ → Titel ausgeschrieben.
4. **#541 Wächter startet Fenster** (nur prüfbar, wenn in der eigenen Testsitzung ein Autostart-Haken der Testkopie gesetzt
   werden kann, sonst offline belegt lassen): nur `KaiScribe.exe --sm-waechter` der Kopie starten, kein Fenster → nach
   ≈ 120 s `[AUTOSTART] Wächter: kein KaiScribe-Fenster in dieser Sitzung → minimiert gestartet` und Fenster minimiert da;
   außerdem `[AUTOSTART] … (Wächter)`, wenn der Starter veraltet war. Peters Autostart/Starter der Sitzung „cas“ NICHT anfassen.
5. Regressions-Stichprobe: F2 getrennt diktiert = zwei Teile; Knie ohne KOALA; Ergänzung ohne INS (K1).
Alle Testeinträge stornieren, nichts vidieren. Ist etwas rot: nicht freigeben, Ursache beheben (Folgejob), Karte notieren.

## B. Release
Grün → Test-Build test-46234555092 zum Release **3.33.0** befördern (nicht neu bauen, gleiche SHA), Windows-UI-Test grün.

## C. Tausch auf X: – hängt am bestehenden Lektor-Tausch-Weg (#531)
Stand Teil 1: der SM-Wächter 3.31.0 in der RDP-Sitzung „cas“ hält `X:\KaiScribe\Programm\KaiScribe.exe` (Bericht
`BERICHT-KAISCRIBE-LEKTOR-EINSPIELEN-TAUSCH-N2.md`). Erst prüfen (nur lesen): läuft die Sitzung „cas“ noch / hält der Wächter
die EXE noch?
- **Frei** (Peter hat abgemeldet): Tausch direkt auf **3.33.0** (enthält 3.32.0): `kaiscribe_x_tauschen.ps1 2.1 -Schritt exe
  -Tag 3.33.0 -Sha 268f5adec585ce138b17c48505f15d01abc3c81b3ba890339474e7785f2c0e3e`, 20 min Ruhe, nichts hart beenden;
  danach `X:\KaiScribe\Daten\lektor.json` AUS anlegen wie in `FOLGEJOB-KAISCRIBE-LEKTOR-TAUSCH-N3.md` (Punkt 3).
  Wächter danach wieder da (Nachfolger/Autostart), `.alt` melden, RL ohne Fehler.
- **Belegt**: nichts erzwingen, keine Sitzung abmelden. Release bleibt bereit; `FOLGEJOB-KAISCRIBE-LEKTOR-TAUSCH-N3.md` ist schon
  auf 3.33.0 umgestellt. Karte #531 bleibt bei Peter (vorort, Frist 02.12.).

## D. Kanban (nach Live-Beleg)
- #566, #567, #437: erst fertig, wenn 3.33.0 auf X: läuft UND die Abnahme A grün ist (`kanban.py fertig <id> --notiz …`).
  Nur Abnahme grün, Tausch noch blockiert → `warte --wartet-auf "Tausch 3.33.0 (Wächter hält EXE, #531)"`.
- #541: fertig erst nach der Morgenkontrolle (an einem Ordi-Morgen nach dem Tausch, ab 07:30, nur lesen):
  CASWS10/CASWS08 nach der Anmeldung ein Fenster-Start (`[INIT] Nutzungszähler`) kurz nach dem Wächter-Start bzw. die Zeile
  `[AUTOSTART] Wächter: … minimiert gestartet`, und `keine_antwort` 0 bei ≥ 1 echtem Brücken-Diktat
  (Leseskripte `~/cj/work/waechter-zaehlt-nicht-n1-kontrolle/auftrag4.txt`, `auftrag5.txt`). Dafür eigenen Kontroll-Folgejob.
- #607 (W48): bleibt bei Peter (Empfehlungen im Bericht Teil 1); nichts davon einbauen.

## Abschluss
≤ 4 kurze Zeilen: welche Karten erledigt, was offen + warum (Zahlen aus A, Version live ja/nein).
