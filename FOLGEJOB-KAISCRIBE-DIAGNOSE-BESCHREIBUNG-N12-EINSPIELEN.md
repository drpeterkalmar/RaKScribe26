# kaiscribe-diagnose-beschreibung-n12-einspielen – Übungs-Fixes n11 + n12 in die Ordi

Von `kaiscribe-diagnose-beschreibung-n12` (Sa 19.12.2026, Bericht `BERICHT-KAISCRIBE-DIAGNOSE-BESCHREIBUNG-N12.md`). Stehende Regel
Georg 18.12.2026: Grünes ins nächste Einspielfenster (Mo–Do 20:15–06:20, Fr ab 13:30, WE; 06:30–20:10 nie). Übung bekommt dieselbe
Version. Läuft NACH `kaiscribe-diagnose-beschreibung-n10-einspielen` (lief schon, als n12 fertig war – deshalb kein Nachtrag dort).
EINE Version, kein Doppel-Tausch: Hat n10-einspielen (oder ein anderer Job) schon eine Version getauscht, die den n12-Commit
(„n12: Hüft-Titel …“ auf main) enthält → nur Probe unten nachholen. Wartet noch ein anderer KaiScribe-Einspiel-Job auf das Fenster →
zusammenlegen (eine Version für alle). Enthält n10-einspielens Version die n11-Fixes nicht, gehören die VM-Proben e–g aus dem
n11-Nachtrag (Rho-Satz Becken, LK inguinal, Prothese ohne Fremdkörper) hier dazu.

## Ablauf (wie `FOLGEJOB-KAISCRIBE-DIAGNOSE-BESCHREIBUNG-N10-EINSPIELEN.md`)
1. Version erst jetzt vergeben (nächste 3.35.x nach dem dann aktuellen main), Release-EXE über CI bauen.
2. Gates: Freigabe (Soll-Fälle EXE + Browser-Übung, Regel-Register, Fähigkeiten-Parität, Diagnose→Beschreibung, Gerüst-Gate,
   VM-Gate, Öffnen, `test_nur_befund_exe.py` – jetzt ganz grün) grün; Windows-UI-Test der EXE grün.
3. VM-Probe am Testpatienten (nie vidieren, Testeinträge sofort stornieren), Nur-Befund:
   h) CAS „Becken“, rg: „Hüftgelenk beidseits in 2 Ebenen. Geringgradige Coxarthrose rechts.“ → Titel „Hüftgelenk beidseits in
      2 Ebenen“, Hüft-Normaltext (nicht „Beckenskelett/Beckenschaufeln“), Hinweis „Vorlage nach gesprochenem Titel …“
      (NB-N11-RHO-BECKEN, NB-N12-HUEFT-TITEL-BECKEN-KP)
   i) CAS „Becken“, rg: nur „Geringgradige Coxarthrose rechts.“ (ohne Titel) → Becken-Vorlage bleibt.
4. Tausch X: mit Sicherung + getestetem Rückweg (`vm_tausch.py lage`), nur außerhalb der Ordi-Zeit, nie während eines Diktats,
   Büro-PC exklusiv. Übung gleiche Version („Heute live“).
5. Meldung (über `## Abschluss`): Version + 1 Satz: Sagt der Arzt zu Beginn „Hüftgelenk … in 2 Ebenen“, obwohl im Auftrag
   „Becken“ steht (oder umgekehrt), nimmt KaiScribe die Hüft- (bzw. Becken-)Vorlage.

VERBOTEN wie immer: CAS ändern, C-MOVE/C-GET/C-STORE, Header, CAS-DB schreiben. Keine Patiententexte in Commits/Berichten.
Meldungsruhe: nichts selbst an Telegram; Zustellung übernimmt die Queue über den `## Abschluss`.
