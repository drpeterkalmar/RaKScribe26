# kaiscribe-ergebnis-aufzaehlung-n1-einspielen – Ergebnis als Aufzählung (Georg 19.12.2026, RH72/RH78) in Ordi + Übung

Von `kaiscribe-ergebnis-aufzaehlung-n1` (Sa 19.12.2026, Hetzner, Bericht `BERICHT-KAISCRIBE-ERGEBNIS-AUFZAEHLUNG-N1.md`, Code auf main).
Stehende Regel Georg 18.12.: Gates grün → SOFORT ins nächste Einspielfenster (Wochenende offen), Übung gleiche Version.

## Was drin ist
Nur-Befund (rg, Schalter `ergebnis_aufzaehlung` in `nur_befund_regeln.json`; kp unverändert): ein „in einer Wurst“ diktierter
Ergebnis-Satz (Komma-Kette oder Nebenbefund ohne Komma) wird im Ergebnis je eigenständiger Aussage ein Punkt (1. 2. 3., je
Untersuchung eigene Zählung). Regel `nb-ergebnis-aufzaehlung`, Code `normalgeruest.ergebnis_einheiten`.

## Ablauf (wie kaiscribe-diagnose-beschreibung-n12-einspielen / 3.35.66)
1. Version erst jetzt vergeben (nächste 3.35.x nach dem dann aktuellen main), Release-EXE über CI bauen.
2. Gates: Freigabe (Soll-Fälle 282+, Browser-Übung, VM-Gate, Öffnen) grün; Windows-UI-Test der EXE grün.
   Browser-Soll der Übung muss die neuen Fälle enthalten: `RH72-ERGEBNIS-AUFZAEHLUNG`, `RH78-NEBENBEFUND-EIGENER-PUNKT`,
   `RH72-PUNKT-NEUE-ZEILE`, `ERGEBNIS-KOMMAKETTE-EINZEL`, `ERGEBNIS-EIN-PUNKT-KOMMA`, `RH78-KP-UNVERAENDERT`, geändert
   `RH43-ERGEBNIS-JE-UNTERSUCHUNG` (Knie-Ergebnis jetzt 2 Punkte).
3. VM-Probe mit genau dieser EXE: RH72 (Knie bds. + OSG bds., Diktat aus Soll-Fall) → Knie 5 Punkte, OSG 3 Punkte,
   K&L-Klammer am Arthrose-Punkt; RH78 (Hüfte re.) → 3 Punkte (Coxarthrose / Os acetabuli / Fibroostosen Trochanter major).
4. Übung (Web) live mit derselben Fassung (Versionswahl „Heute live“), Korrigieren-Ansicht zeigt dieselbe Aufzählung.
5. Tausch X: mit Sicherung + getestetem Rückweg (`vm_tausch.py lage`), nur außerhalb der Ordi-Zeit, Büro-PC exklusiv.
   Wartet gerade eine Tausch-Kette (`kaiscribe-3-35-59-tausch-wiederholen-*`, Stand 19.12. 18:20 Ziel 3.35.67, CASWS08 belegt),
   deren Ziel auf die neue Version setzen (enthält 3.35.67) statt eine zweite Kette zu starten.

VERBOTEN wie immer: CAS ändern, C-MOVE/C-GET/C-STORE, Header, CAS-DB schreiben. Keine Patiententexte in Commits/Berichten.
Meldungsruhe: nichts selbst an Telegram; die Kurzmeldung in „RaK Sonstiges“ übernimmt die Queue über den `## Abschluss`.
