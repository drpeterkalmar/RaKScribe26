# kaiscribe-rh43-ergebnis-je-untersuchung-n1 – Ergebnis je Untersuchung, Regionswort weg (Georg 18.12.2026, RH43)

Auftrag: Georg 18.12. (Foto CAS-Diktat RH43, Schultergelenke bds. + Kniegelenke bds., 3.35.56): „Das Ergebnis immer nach jeder
einzelnen Untersuchung und nicht gesammelt. Bei RH 43 steht dann im Ergebnis Schulter bds und Kniegelenk bds. Das soll dort nicht so hin.“

## Was gebaut ist (nur rg; kp per Schalter unverändert)
1. **Ergebnis je Untersuchung**: Titel → Befund → Ergebnis, dann die nächste Untersuchung. Kein Sammel-Ergebnis am Ende mehr –
   im Nur-Befund-Weg (`nur_befund.py`, `normalgeruest.py`) und im alten Weg (Gerüst-Abschluss, Live-Anzeige, Befehle).
   Schalter `ergebnis_je_untersuchung` in `nur_befund_regeln.json` (rg an, kp aus).
2. **Zuordnung nach Regionswort**: Diktat-Sätze gehen in den Abschnitt ihrer Region; Folgesätze ohne neues Regionswort
   (z. B. „Geringe AC-Gelenksarthrose.“) bleiben im vorigen Abschnitt.
3. **Regionswort weg** in Befund und Ergebnis, wenn der Titel Region+Seite schon nennt; Seite bleibt nur, wenn sie vom Titel
   abweicht (bds.-Titel, einseitiger Befund → „Rechts …“). Satz beginnt groß.
4. **Hinweisleiste**: je Abschnitt höchstens eine Zeile, kein Widerspruch mehr („ergänzt“ + „nicht ergänzt“).
5. **Nummerierung** ab 2 Punkten je Ergebnis, Zählung je Abschnitt.
6. Übung (Web) nutzt dieselbe Kette (`tools/uebung/befund_kette.py`, `paritaet.py`) → Parität EXE = Übung.

## Regel-Register / Soll-Fälle
- Neue Regeln: `georg-ergebnis-je-untersuchung`, `nb-regionswort-weg`, `nb-hinweis-je-abschnitt` (`tests/regel_register/regeln.json`).
- Neue Soll-Fälle: `RH43-ERGEBNIS-JE-UNTERSUCHUNG` (Diktat wie Foto), `RH43-DREI-EINE-PATHO` (3 Untersuchungen, nur eine
  pathologisch), `RH43-BDS-EINSEITIG` (bds.-Titel, einseitiger Befund), `RH43-KP-AUS` (kp unverändert).
- Nachgezogen (gewollte Änderung, von Hand gegen Diff geprüft): RH57-KNIE-DIKTIERT, KL-KNIE-GETIPPT-INS, GA-ALLES-UNAUFFAELLIG,
  GR-REST-UNAUFFAELLIG, GN-NICHT-DURCHGEFUEHRT, KI-WIDERSPRICHT, LIVE-CHECK (Knie + Ganzbein: Ergebnis jetzt je Abschnitt).

## Tests (Hetzner, Fake-Tk, 18.12. ~16:00–16:40)
Alle 130 Offline-Tests aus CI grün, darunter Soll-Fälle (173), Regel-Register, Qualitäts-Gate, Übungs-Parität
(`PARITAET GESAMT … GRUEN`), Nur-Befund EXE/UI, Gerüst-UI. Arbeitsdateien: `~/cj/work/kaiscribe-rh43-ergebnis-je-untersuchung-n1/`.

## Einspielen
Nicht in diesem Lauf (Hetzner: kein EXE-Bau/Windows-UI-Test/VM-Probe). Folgeauftrag
`kaiscribe-rh43-ergebnis-je-untersuchung-n1-einspielen` (Brief `FOLGEJOB-KAISCRIBE-RH43-ERGEBNIS-JE-UNTERSUCHUNG-N1-EINSPIELEN.md`)
ist eingereiht: Version vergeben, Release bauen, Windows-UI-Test, VM-Probe, Tausch X: im nächsten ordifreien Fenster mit Rückweg.
Offen: Browser-Check der Übung (nur am Mac möglich) – im Folgeauftrag enthalten.

## Abschluss
RH43 ist umgebaut: Jede Untersuchung hat jetzt ihr eigenes Ergebnis direkt unter ihrem Befund – kein Sammel-Ergebnis mehr am Ende.
„Schulter beidseits“ / „Kniegelenk beidseits“ stehen nicht mehr im Text, wenn der Titel das schon sagt; nur eine abweichende Seite bleibt („Rechts …“).
Der AC-Gelenk-Satz landet bei der Schulter, die Knie-Sätze beim Knie.
Die Hinweiszeile zeigt je Untersuchung höchstens einen Hinweis, keinen Widerspruch mehr.
Gilt für alle Mehrfach-Untersuchungen bei rg, im Programm und in der Übung gleich; kp bleibt wie bisher.
Alle 130 Prüfungen sind grün, 4 neue Musterfälle (u. a. RH43 nachgestellt) und 7 angepasste.
Das Einspielen in die Ordi (neue Version, Probe, Tausch mit Rückweg) läuft als eigener Auftrag im nächsten freien Fenster.
