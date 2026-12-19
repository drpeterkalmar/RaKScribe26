# kaiscribe-diagnose-beschreibung-n10-einspielen – Übungs-Fixes n10 in die Ordi

Von `kaiscribe-diagnose-beschreibung-n10` (Sa 19.12.2026, Bericht `BERICHT-KAISCRIBE-DIAGNOSE-BESCHREIBUNG-N10.md`, Code auf main ab
cc1d8d2). Stehende Regel Georg 18.12.2026: Grünes ins nächste Einspielfenster (Mo–Do 20:15–06:20, Fr ab 13:30, WE; 06:30–20:10
nie). Übung bekommt dieselbe Version. Läuft NACH `kaiscribe-diagnose-beschreibung-n8-einspielen` (3.35.64 = n7+n8+n9).
EINE Version, kein Doppel-Tausch: Hat ein anderer Job schon eine Version ≥ cc1d8d2 getauscht → nur Probe unten nachholen. Wartet
noch ein anderer KaiScribe-Einspiel-Job auf das Fenster → zusammenlegen (eine Version für beide).

## Ablauf (wie `FOLGEJOB-KAISCRIBE-DIAGNOSE-BESCHREIBUNG-N4-EINSPIELEN.md`)
1. Version erst jetzt vergeben (nächste 3.35.x nach dem dann aktuellen main), Release-EXE über CI bauen.
2. Gates: Freigabe (Soll-Fälle EXE + Browser-Übung, Regel-Register, Fähigkeiten-Parität, Diagnose→Beschreibung, Gerüst-Gate,
   VM-Gate, Öffnen) grün; Windows-UI-Test der EXE grün.
3. VM-Probe am Testpatienten (nie vidieren, Testeinträge sofort stornieren), Nur-Befund:
   a) Sono Bewegungsapparat, rg: „Kalzifikation in der Supraspinatussehne rechts. Zweitens geringgradige Bursitiszeichen …“ →
      Titel „Sonographie des Schultergelenkes rechts“, Supraspinatussehne nicht mehr im „… intakt“-Satz (NB-N10-SCHULTER-VORLAGE)
   b) Handgelenk bds., kp: „Handgelenksendoprothese rechts. Rhizarthrose …“ → keine Handwurzel-/Scapholunär-/Ulna-Normalsätze
      (NB-N10-HANDGELENK-PROTHESE-KP)
   c) Phlebographie bds., kp: „Links: Bei Z. n. Krossektomie. Leistenrezidiv …“ → EIN Punkt „Links: Bei Z. n. Krossektomie
      Leistenrezidiv …“ (NB-N10-PHLEBO-ZN-FRAGMENT-KP)
   d) Thorax + Rippen re., kp: „Keine knöchernen Auffälligkeiten. Zweitens unauffällige Thoraxübersicht.“ → „Keine knöchernen
      Auffälligkeiten“ steht nicht im Thorax-Befund, Hemithorax unauffällig (NB-N10-HEMITHORAX-KNOECHERN-KP)
4. Tausch X: mit Sicherung + getestetem Rückweg (`vm_tausch.py lage`), nur außerhalb der Ordi-Zeit, nie während eines Diktats,
   Büro-PC exklusiv. Übung gleiche Version („Heute live“).
5. Meldung (über `## Abschluss`): Version + je Punkt 1 Satz: Schulter-Ultraschall mit Schulter-Text; Prothesen ohne Nativ-
   Normaltext; Beinarterien eigener Abschnitt; „Bei Z. n. …“ kein eigener Punkt; Raumforderung/Pharyngozele im Ergebnis.

VERBOTEN wie immer: CAS ändern, C-MOVE/C-GET/C-STORE, Header, CAS-DB schreiben. Keine Patiententexte in Commits/Berichten.
Meldungsruhe: nichts selbst an Telegram; Zustellung übernimmt die Queue über den `## Abschluss`.
