# kaiscribe-nachbefund-n2-bruecke – §16 Nachbefund: CAS-Weg aus casdb ermitteln + Brücke liefert „befundstand“

Folge von `kaiscribe-nachbefund-n1` (Bericht `BERICHT-KAISCRIBE-NACHBEFUND-N1.md` in RaKScribe26). Brief/Soll unverändert:
`/home/hermes/cj/briefs/kaiscribe-nachbefund-n1--kaiscribe-nachbefund-n1.md` (NUR §16, §15 Nervensono NICHT).

**ZEIT:** VM/casdb erst ab 20:15 (Fr ab 13:30). Kein Ordi-Tausch ohne Georgs Ok aus der Übung „Morgen“.
Frist Georg: fertige, grüne Teile bis 18.12. 03:45 auf main (Tausch-Job 04:00), halbfertiges nie auf main.

## Stand (KaiScribe-Seite fertig, auf main, wirkungslos bis die Brücke das Feld schickt)
`source_code/nachbefund.py` + `cas_auftrag.leistungen_aufbereiten`: liest das optionale Feld `befundstand` aus
`cas_leistungen_<id>.json` (Format im Kopf von nachbefund.py), Gerüst nur aus offenen Leistungen, Hinweise,
„nicht durchgeführt“-Sperre, „Alle bereits befundet“, „nicht prüfbar“. Schalter config.ini `NACHBEFUND` (Standard rg; kp aus).
`fertig` trägt `{"nachbefund": {"befundet": [...], "offen": [...]}}`. Übung/Parität/Soll-Fälle NBF-* grün.

## Offen (dieser Auftrag)
1. **CAS-Weg NICHT raten:** casdb (NUR SELECT, über VM) – wie wurden Nachbefunde bisher mit SpeechMagic abgelegt?
   Eigener Befund (Brief) je Leistung vs. an bestehenden Befund angehängt. RH53 (09./15.12.), RH75 (17.12.) + ≥ 20 weitere
   aus 2026 auswerten (nur Zähltabelle/maskiert in den Bericht). Uneindeutig → EINE kurze Frage an Georg (Kanban
   `--grund freigabe`), bis dahin Variante „eigener Befund nur für offene Leistungen“ nicht live.
2. **Brücke (ris-mods/bruecke):** beim Öffnen per SELECT die vorhandenen Befunde des Besuchs lesen (auch andere Kürzel,
   auch SpeechMagic, auch abgelegter KaiScribe-Text), `befundstand` schreiben (nur Überschriften + Datum + Kürzel, nie
   Befundtext); CAS nicht erreichbar → `{"pruefbar": false, "grund": …}`. Beim `fertig` mit `nachbefund` den Nachtrag nach
   dem in 1. ermittelten Weg ablegen – nie überschreiben, nie duplizieren.
3. Übung „Morgen“: RH53-/RH75-artige Fälle mit Brücken-Befundstand nachstellen; Bericht an Georg (RaK Sonstiges, kurz,
   ohne Patientendaten, 2 Vorher/Nachher). Status in ~/.hermes/cache/scratch/kaiscribe_stand_1812.md (Punkt 1) nachtragen.
VERBOTEN: CAS ändern/DB-Schreiben, C-MOVE/C-GET/C-STORE, Header, dcm4chee, Klicks an Befund-PCs.
