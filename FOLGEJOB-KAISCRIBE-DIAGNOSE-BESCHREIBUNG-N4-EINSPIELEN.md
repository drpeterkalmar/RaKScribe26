# kaiscribe-diagnose-beschreibung-n4-einspielen – Georgs 5 Antworten (18.12.) + Übungs-Fixes n4 in die Ordi

Von `kaiscribe-diagnose-beschreibung-n4` (Fr 18.12.2026, Bericht `BERICHT-KAISCRIBE-DIAGNOSE-BESCHREIBUNG-N4.md`, Code auf main
ab 9bd2fed). Stehende Regel Georg 18.12.2026: „Du sollst das immer gleich in die Ordi einspielen. Alles!! Immer!!“ → alle Gates
grün → nächstes Einspielfenster (Mo–Do 20:15–06:20, Fr ab 13:30, WE; 06:30–20:10 nie). Übung bekommt dieselbe Version.

Main enthält auch `kaiscribe-kp-evolution-kompakt-n1` (kp über die gemeinsame Kette, Peter 18.12.) – deren Brief
`FOLGEJOB-KAISCRIBE-KP-EVOLUTION-KOMPAKT-N1-EINSPIELEN.md` gilt mit (VM-Probe kp a–d, Rückweg kp per Schalter). EINE Version für
beides. Hat ein anderer Job schon eine Version ≥ 9bd2fed getauscht: nur Probe unten nachholen, kein zweiter Tausch.

## Ablauf (wie `FOLGEJOB-KAISCRIBE-RH43-ERGEBNIS-JE-UNTERSUCHUNG-N1-EINSPIELEN.md`)
1. Version erst jetzt vergeben (nächste 3.35.x nach dem dann aktuellen main), Release-EXE über CI bauen.
2. Gates: Freigabe (Soll-Fälle EXE + Browser-Übung, Regel-Register, Fähigkeiten-Parität 41/41 „da“, Diagnose→Beschreibung,
   Gerüst-Gate, VM-Gate, Öffnen) grün; Windows-UI-Test der EXE grün.
3. VM-Probe am Testpatienten (nie vidieren, Testeinträge sofort stornieren), Kürzel rg, Nur-Befund:
   a) Handgelenk: „Distale Radiusfraktur.“ / „Geringe Dislokation des distalen Fragments nach dorsal.“ → EIN Ergebnispunkt
      „Distale Radiusfraktur mit geringer Dislokation des distalen Fragments nach dorsal.“ (Soll NB-GEORG1812-FRAKTUR-DISLOKATION)
   b) Duplex Beinvenen: „TVT der Vena poplitea rechts.“ → Befund beginnt mit dem TVT-Satz, danach „Ansonsten die V. femoralis, …“,
      Ergebnis = TVT (NB-GEORG1812-TVT-ANSONSTEN)
   c) Schulter: „… vereinbar mit Tendinosis calcarea.“ bleibt wörtlich (NB-GEORG1812-VEREINBAR-WIE-DIKTIERT)
   d) Nervensono: „Mäßiggradiges Karpaltunnelsyndrom links. Zweitens geringgradiges Sulcus nervi ulnaris-Syndrom links.“ →
      kein „Zweitens“ im Text (NS-N4-ZWEITENS)
   Mammo-gesperrt + „Unverändert.“ (NB-GEORG1812-GESPERRT-UNVERAENDERT) nur offline (Soll-Fall), kein Testfall mit Vara nötig.
4. Tausch X: mit Sicherung + getestetem Rückweg (`vm_tausch.py lage`), nur außerhalb der Ordi-Zeit, nie während eines Diktats,
   Büro-PC exklusiv. Übung gleiche Version („Heute live“).
5. Meldung (über `## Abschluss`, RaK Sonstiges): Version + je Punkt 1 Satz, wie benutzen:
   Fraktur + Dislokation ein Punkt; TVT mit „Ansonsten …“; „Bild wie bei“/„vereinbar mit“ wie diktiert; gesperrter Mammo-Befund:
   „Unverändert“ reicht; Nervensono ohne „Zweitens“ im Text.

VERBOTEN wie immer: CAS ändern, C-MOVE/C-GET/C-STORE, Header, CAS-DB schreiben. Keine Patiententexte in Commits/Berichten.
Meldungsruhe: nichts selbst an Telegram; Zustellung übernimmt die Queue über den `## Abschluss`.
