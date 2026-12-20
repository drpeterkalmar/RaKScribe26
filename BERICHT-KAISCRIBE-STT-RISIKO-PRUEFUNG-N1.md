# STT-Risikoprüfung Seite / Verneinung / Zahl (kaiscribe-stt-risiko-pruefung-n1, Go Georg 20.12.2026)

## Abschluss
Die Prüfung ist gebaut und läuft nur dort, wo Georg sie wollte: als rote Zeile im Schreibraum (und in der Vidier-Ansicht, sobald sie dieselbe Ansicht nutzt) – nie im Diktierfenster, kein Pop-up, nichts im Befundtext oder in CAS.
Gezählt (Übungs-Bestand, maskiert): in den 3 gespeicherten Korrekturen kein Seiten-, Verneinungs- oder Zahlenfehler (0 / 0 / 0). Die Prüfung selbst findet im Bestand 5 Seiten-, 1 Verneinungs- und 1 Zahl-Fall.
Eine Zeile zeigt Satz + Grund + Knopf „Ton anhören“. Zuerst nur rg; kp ist per Schalter aus, bis Peter es freigibt.
Rechnerisch, ohne KI und ohne Ton an Dritte. Ins nächste Einspielfenster nach grünen Gates.
👉 Peter: kp-Anzeige erst auf dein Wort (Schalter `stt_risiko.kp_an` in nur_befund_regeln.json).

## Zählung (tools/uebung/stt_risiko_zaehlung.py, Rohausgabe)
Quellen: Übungs-VM (abgaben.json, 3 gespeicherte Korrekturen rg+kp, 12 Schreibplatz-Diktate) + 232 Soll-Fälle mit Diktat. **X:-Fall-Logs der Ordi sind vom Hetzner nicht erreichbar → offen** (nur lesen, maskiert; Auftrag per Mac/Ordi-Peer nachholen: `stt_risiko_zaehlung.py --korrekturen … --schreibplatz …`).
Echte Kunden-Korrekturen: die Übung hat bisher nur 3 gespeicherte Korrekturen (alle „Zusätzlich kleiner Gelenkerguss …“), also kaum Daten; die Prüfzahlen zeigen, was die Prüfung am Bestand melden würde (Soll-Fälle sind teils absichtlich fehlerhaft, z. B. RH76 Seite).
```
A Gespeicherte Korrekturen mit Textänderung: 3
  seite: 0
  verneinung: 0
  zahl: 0
B Bestand geprüft: {'rg': 163, 'kp': 69, 'schreibplatz': 12}
  seite: 5 rote Zeilen 
    NB-N9-HUEFTE-SEITE-TEP-KP (kp): „Hüft-TEP rechts mit langem Revisionsschaft, schraubenfixierter Pfanne und drei intakten Ce“ – Seite im Satz (rechts) passt zu keiner Leistung/keinem Titel (links) 
    NB-N9-HUEFTE-SEITE-TEP-KP (kp): „Hüft-TEP rechts mit langem Revisionsschaft, schraubenfixierter Pfanne und drei intakten Ce“ – Seite im Satz (rechts) passt zu keiner Leistung/keinem Titel (links) 
    RH76-SEITE-ARTHROSE-ULNA (rg): „Geringgradige radiokarpale Arthrose rechts (Arthrose Grad 2 nach Kellgren & Lawrence).“ – Seite im Befund (rechts) ≠ Diktat (links) 
    RH76-SEITE-ARTHROSE-ULNA-KP (kp): „Geringgradige radiokarpale Arthrose rechts (Arthrose Grad 2 nach Kellgren & Lawrence).“ – Seite im Befund (rechts) ≠ Diktat (links) 
    RH76.json: „Geringgradige radiokarpale linke Arthrose (Arthrose Grad 2 nach Kellgren & Lawrence).“ – Seite im Satz (links) passt zu keiner Leistung/keinem Titel (rechts)
  verneinung: 1 rote Zeilen 
    NB-N11-RHO-LWS-KP (kp): „Da keine Knochendichtemessung aus den letzten 2 Jahren vorliegt, wird eine weiterführende “ – Verneinung im Diktat „fehlt“ – im Befund vorhanden
  zahl: 1 rote Zeilen 
    NS-BLOCKADE-FOTO-1612 (rg): „Ultraschall-gezielte Blockade des N. suralis links mit 2 ml Xylonest (1%) und 1 ml Carbost“ – Wert „0,5 %“ steht nicht im Diktat
```

## Bau
- `source_code/stt_risiko.py`: Seite gegen CAS-Leistung/Titel und gegen den diktierten Rohtext; Verneinung (kein/ohne/nicht) gegen Rohtext; Zahl+Einheit (mm↔cm, Komma, „zwei Komma fünf“) gegen Rohtext; zweite Erkennung (Ereignisfeld `zweit`) nur wenn vorhanden. Nur diktierte Zeilen; Vergleich nur bei sicher zugeordnetem Satz (kein Raten).
- `schreibplatz.py`: `risiko()` → `ansicht()["risiko"]`; Fassung speichert die Leistungen; `uebung_dienst.sp_abgabe` reicht sie durch. Schalter `nur_befund_regeln.json → stt_risiko`.
- `Schreibplatz.tsx`: rote Zeile je Fund + „Ton anhören“ (Sprung zur Tonstelle). Kein Eingriff in Diktat/Befund/CAS (Gate prüft: nur schreibplatz.py nutzt das Modul).
- Gate: `tests/offline/test_stt_risiko.py` + `tests/regel_register/stt_risiko_faelle.json` (9 Soll-Fälle inkl. Gegenproben), Regel `stt-risiko-schreibraum` im Register (Soll-Fall RH76-SEITE-ARTHROSE-ULNA).

## Offen
- Vidier-Ansicht gibt es im Repo nicht als eigene Oberfläche (Vidierliste lebt in der Ordi): die Daten (`ansicht()["risiko"]`) sind da; Anbindung dort mit Peter klären.
- Browser-/tsc-Lauf der Schreibplatz.tsx-Änderung nur in CI (Hetzner: kein Browser/node_modules). Sichtprüfung in der Übung.
- X:-Fall-Logs zählen (siehe oben).
