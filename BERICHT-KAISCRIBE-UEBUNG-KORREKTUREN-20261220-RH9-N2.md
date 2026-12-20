# Bericht kaiscribe-uebung-korrekturen-20261220-rh9-n2 (Georg 20.12.2026, Nachträge 5–15)

Zwei Läufe. Lauf 1 hat den Code gebaut, ist dann an der Kostenbremse abgebrochen (nichts committet). Lauf 2 hat den Stand
gesichert, die Gates nachgezogen und zusammengeführt.

## Eingebaut (rg; kp nur, wo die Hausform schon rg+kp war)
1. **Nummerierung an der Wurzel** (`rh9-nummer-wurzel`, RH20): Ein Diktat ohne Satzzeichen wird an klaren Grenzen in Sätze
   geteilt, und jede Aussage wird ein nummerierter Punkt. Das **harte Gate** `befund_regeln.ergebnis_nummern_fehler` läuft in
   `soll_faelle.py` und `selbst_ueben.py`: Ergebnis mit ≥ 2 Punkten ohne Nummer oder Laufsatz (≥ 24 Wörter ohne Satzzeichen)
   = rot. Stand über alle Soll-Fälle: **0**. RH78-Soll ist zusammengeführt (Vermerk Georg 20.12., Nachtrag 13.3).
2. **Vergleichssatz/Befundkonstanz** (`rh9-vergleichssatz`, RH14): `unveraendert` erkennt Befundkonstanz, Befund Konstanz,
   keine (wesentliche) Befundänderung, idem, im Wesentlichen unverändert, gleichbleibend, stationär, stabil, wie vorbefundet,
   auch mit „im Vergleich zur Voruntersuchung (vom …)“. Der Vergleichssatz steht unnummeriert zuerst, danach 1., 2. …
   (`_UNNUM_RE` Py+TS). Ein Vorbefund, der nur „Ergebnis:“ hat, liefert die Beschreibung; Grußzeilen fallen weg.
3. **Einheit** (`rh9-einheit-vermerk`): Die Umrechnung mm/cm selbst kam schon mit v3.35.73 (`rh9-einheit-mm`). Neu ist der
   Vermerk „Einheit umgerechnet: „1,2 cm“ → „12 mm““ in der Schreibraum-/Vidier-Zeile (`stt_risiko`, nur rg). Er ersetzt dort
   den Zahl-Fehler. Eine falsche Umrechnung bleibt ein Zahl-Fehler.
4. **Senf + Nachdiktat verschmelzen** (`rh9-senf-verschmelzen`, RH16, Schalter `senf_verschmelzen` nur rg) und
   **Zusatzaussage an den Bezugssatz** (`rh9-zusatz-bezug`, RH25: Pseudarthrose/Dislokation → Fraktursatz, keine Lockerung →
   TEP-Satz). Die Coxarthrose bleibt ein eigener Satz (Positiv-Soll).
5. **Mamma-Sono** (RH17): Fibroadenom und Zysten bekommen je einen eigenen Punkt mit mm.
6. **Coxarthrose/ISG** (RH22): K&L-Grad je Seite, ISG als eigener Punkt. Doppel-Marke `rh9-marke-rest`: „Symphysenspalt …“
   bleibt stehen, wenn nur das ISG diktiert ist. Doppelte Senf-Klammer „(KL 2)“ fällt weg.
7. **RH23** (`rh9-tep-lockerung`, Schalter `tep_lockerung` nur rg): Eine Aufhellungszone um eine TEP ergibt „… im Sinne von
   Lockerungszeichen“, und der Normalsatz „keine Lockerung“ wird entfernt. Pneumothorax im Ergebnis bleibt (Soll grün).
8. **Seite bei seitlosen Leistungen**: Das war schon vorhanden (`georg-hueft-op-seite`: CAS → Diktat → Titel ohne Seite +
   Prüfzeile, nie raten). Neu abgesichert mit den Soll-Fällen RH23-SEITE-AUS-DIKTAT und RH23-SEITE-FEHLT.

Register: 7 neue Regeln. Neue Soll-Fälle: RH14 ×6 (inkl. EINHEIT-VERMERK), RH16, RH17, RH20, RH22, RH23 ×3, RH25 ×2.
Nachgezogene Soll-Fälle, alle mit Vermerk „Georg 20.12.2026 …“ in `soll_geaendert`: 10 × Vergleichssatz unnummeriert,
3 × RH78, NB-N3-KNIE-TEP, 4 × NSE-RH22 (Symphysenspalt).

## Tests (Hetzner, Lauf 2)
Soll-Fälle **403/403 grün**: alle Gates grün, mm/cm gemischt = 0, Ergebnis-Punkt ohne Nummer/Laufsatz = 0, Abdeckung vollständig.
Diese Tests melden alle 0 Fehler: test_regel_register, test_nur_befund (K7/K8 auf den unnummerierten Vergleichssatz
umgestellt), test_qualitaet_gate (0 rot, 22 besser), test_normalsatz_endgueltig (Ausgang jetzt `_rendern_kern`, `_rendern` =
Hülle), test_faehigkeiten_paritaet, test_stt_risiko (neuer Teil 5).
Kein Browser-/VM-Test (Hetzner).

## Offen
- „Übung: Vorbefund beim Spiegeln für alle Arten (Zählung je Art)“: In diesem Lauf ist dafür nur die Kette gebaut (der
  Vorbefund wird in unsere Struktur übernommen). Eine Zählung je Art im Spiegel braucht VM-Daten und kommt mit dem Einspielen.
- Einspielen: Folgejob `kaiscribe-uebung-korrekturen-20261220-rh9-n2-einspielen` ist eingereiht (läuft nach
  `kaiscribe-senf-korrigieren-pruefzeile-n1-einspielen-mac`, Ressource Ordi). Ein Nachtrag an diesen Job ging nicht, weil er
  schon lief. Übung in derselben Version.
- Arbeitsdateien: `~/cj/work/kaiscribe-uebung-korrekturen-20261220-rh9-n2/` (Lauf-Dumps, nachziehen.py).

## Abschluss
Georgs Nachträge 5–15 (RH14–RH25) sind eingebaut und auf main. Alle 403 Soll-Fälle sind grün.
- Nummerierung: Auch ein Diktat ohne Satzzeichen ergibt nummerierte Punkte. Eine feste Prüfung findet 0 Befunde mit Punkt ohne Nummer.
- „Befundkonstanz“, „idem“, „stabil“, „keine wesentliche Befundänderung“ u. a. übernehmen den Vorbefund. Der Vergleichssatz steht ohne Nummer zuerst.
- Wird cm in mm umgerechnet, steht im Schreibraum „Einheit umgerechnet“.
- Senf und Nachdiktat zur selben Diagnose werden ein Punkt. „Keine Pseudarthrose/Dislokation“ hängt am Fraktur-Satz.
- Mamma-Sono: jede Läsion und Zyste ist ein eigener Punkt. Coxarthrose hat den K&L-Grad je Seite.
- Aufhellung um eine TEP gilt als Lockerungszeichen. Fehlt die Seite in Leistung und Diktat, kommt eine Prüfzeile.
- Eingespielt wird mit dem nächsten Einspiel-Job; die Übung bekommt dieselbe Version.
