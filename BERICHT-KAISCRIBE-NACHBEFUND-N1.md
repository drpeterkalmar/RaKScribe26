# Bericht kaiscribe-nachbefund-n1 – §16 Nachbefund (KaiScribe-Seite)

Stand 17.12.2026 nachmittags (Hetzner, Wiederaufnahme nach Kostenbremse).

## Gebaut (RaKScribe26 3.35.42, auf main)
- `source_code/nachbefund.py` (neu): Befundstand der Brücke → nur offene Leistungen; Zuordnung Überschrift → Leistung
  deterministisch (Region/Modalität/Seite, Sono ≠ Röntgen, Foramina ≠ HWS 2 Ebenen); Unklar → volles Gerüst + Hinweis.
- Hinweise: „<Leistung> bereits befundet am <Datum> (<Kürzel>)“, „Alle Leistungen bereits befundet“ (kein Gerüst,
  Befund kopieren bleibt), „Befundstand nicht prüfbar – bereits Befundetes bitte löschen“, „<Leistung>: bereits befundet –
  nicht storniert“ (Sperre für „nicht durchgeführt“).
- `fertig` an die Brücke trägt `nachbefund {befundet, offen}`; ältere Brücke ignoriert es.
- EXE und Übung über dieselbe Funktion (`cas_auftrag.leistungen_aufbereiten`), Paritäts-Gate + Soll-Fälle NBF-* (RH53-artig,
  RH75-artig, alles fertig, nichts fertig, anderer Arzt, „nicht durchgeführt“ auf Befundetes, CAS-Ausfall) im Regel-Register.
- Schalter `NACHBEFUND` je Kürzel: Standard rg an, kp aus; `aus` = wie bisher.

## Tests
Alle 123 CI-Schritte aus test.yml lokal grün (Hetzner, EXE-Tests mit tk-Attrappe), inkl. test_nachbefund,
test_faehigkeiten_paritaet, test_soll_faelle (270 ✅), Übungs-Gates. Zwei Gates angepasst: Übungs-Sperre erlaubt jetzt
`cas_auftrag` in befund_kette (plus neue Prüfung: cas_auftrag/nachbefund ohne Netz/Unterprozess); Soll-Fall „alles
befundet“ darf ohne Gerüst sein.

## Wirkung in der Ordi
Keine, bis die Brücke das Feld `befundstand` liefert – ohne Feld bit-gleich wie bisher. Der Tausch morgen 04:00 ist damit
gefahrlos.

## Offen → Folgeauftrag `kaiscribe-nachbefund-n2-bruecke` (ab 20:15)
CAS-Weg aus casdb (SELECT) ermitteln, wie Nachbefunde bisher abgelegt wurden (RH53/RH75 + 20 weitere), Brücke
(ris-mods) liefert `befundstand` und legt den Nachtrag ab, Übung „Morgen“ + Bericht an Georg.
Nicht heute, weil VM/casdb erst ab 20:15 erlaubt sind. Datei: `FOLGEJOB-KAISCRIBE-NACHBEFUND-N2-BRUECKE.md`.

## Abschluss
Nachbefund (§16), KaiScribe-Seite fertig und auf main (Version 3.35.42): Das Gerüst kommt nur noch aus offenen Leistungen.
Bereits befundete Leistungen zeigen nur einen Hinweis „bereits befundet am … (Kürzel)“. „Nicht durchgeführt“ ist dort gesperrt.
Schalter: rg an, kp aus. Alle 123 Prüfschritte grün.
In der Ordi ändert sich noch nichts, bis die CAS-Brücke den Befundstand mitschickt. Der Tausch morgen um 04:00 ist damit gefahrlos.
Die Brücke und die Prüfung, wie bisher Nachbefunde abgelegt wurden, laufen heute ab 20:15 als eigener Auftrag.

## Nachtrag Stand-Datei
~/.hermes ist am Hetzner nur ein Lese-Spiegel; Stand für ~/.hermes/cache/scratch/kaiscribe_stand_1812.md (Punkt 1) liegt in
~/cj/work/kaiscribe-nachbefund-n1/kaiscribe_stand_1812.md: „Nachbefund §16 – KaiScribe-Seite grün auf main 3.35.42 (wirkungslos
ohne Brücke); Brücke + CAS-Weg in Arbeit (kaiscribe-nachbefund-n2-bruecke ab 20:15)“.
