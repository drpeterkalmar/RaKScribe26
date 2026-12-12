# Bericht kaiscribe-geruest-n2-einspielen (12.12.2026)

## Erledigt
- **Abnahme 3.35.13** (Gast-Kopie, 451898, 01:34–01:49, Belege `docs/einspielen/geruest_n2/a1_antwort.txt`): GA, GR, GN, W0, KG1 grün,
  Team-Zeile + `[GERÜST]`/`[PLAZA]`-Logzeilen da, alle Einträge storniert, 0 vidiert. GA/GR/GN mit rg (Vollansicht).
- **MC1 (Mammo) rot – keine Regression**: Wiederholung `mc2_antwort.txt`: mit 3.35.13 (2×) UND mit der laufenden 3.35.11 (Kontrolle) gleich rot –
  kp startet in der Kompaktansicht, `mammo_cursor_abnahme.py` wartet 30 s vergeblich auf die Maske. Ursache vermutlich Werkzeug ↔ Kompaktansicht bei kp
  (am 03.12. gab es Kompakt nicht); nicht geprüft. Gerüst für Mammo greift nicht (keine `[GERÜST]`-Zeile).
- **Tausch X:** 02:18 `KS_TAUSCH=ok` 3.35.11 → 3.35.13 (SHA 480e1f036e34 = getestete), Sicherung `KaiScribe.exe.vor3.35.13-20261212-021706.alt`,
  Fenster „KaiScribe 3.35.13 – Kompakt“, 0 Netzfehler, kein ESET-Dialog, Wächter-Paar neu. GitHub Latest = 3.35.13. Andere PCs (CASWS08/10, RAKCLIENT04) noch 3.35.7, je nächster Start.
- **Plaza-Skript** nachgeladen (Aufgabe bis 19.12., nächster Lauf Mo 14.12. 06:45), Export Fr 11.12.: 63 Aufträge, 314 Serien, Gerät = Modalität (alle CR), 0 Fehler.
- **Übung** auf „Heute live = 3.35.13“ nachgezogen, Paritäts-Gate grün (7 Tage, 615 gleich, 0 abweichend).

## Offen
- **Kosten je Befund vorher/nachher**: nicht auswertbar (Samstag, kein Diktatbetrieb nachher; GA/GN liefen ohne Modell, GR 1 Aufruf Sonnet). Auswertung mit dem Wochenlauf (`geruest-n3`, 19.12.).
- **RH57/RH9 (Tag 20261211)**: Tag in der Übung nie gespiegelt → nicht prüfbar. Nötig: `vm_uebung.py spiegeln 20261211 --max 200`, dann `paritaet`.
- **Browser-Probe Übung** rot (Mac-Probe): `dienst.ks_prog = str(ROOT / "source_code")` fehlt in `e2e_uebung_web.py`; danach hängt Fall RH12 (Gerüst) an „Befund aus Text“ – Ursache offen.
- MC1-Werkzeug an Kompaktansicht anpassen (z. B. Diktierender ohne Kompakt) – Mammo-Maske für kp in Kompakt ungeklärt.

## Abschluss
Die neue Version 3.35.13 läuft seit 02:18 in der Ordi (Gerüst vor dem Diktat). Die Abnahme am Testpatienten war für Knie, Schulter, Ganzbein und Wirbelsäule in Ordnung.
Nur der Mammo-Testlauf ging nicht durch – das war mit der alten Version genauso, also kein neuer Fehler. Der Plaza-Mitlauf ist geladen und schreibt ab Montag eine Woche mit.
Die Übung zeigt ebenfalls 3.35.13. Kosten je Befund lassen sich erst nach einigen Arbeitstagen vergleichen.
