# Folgeauftrag kaiscribe-uebung-korrekturen-20261220-rh9-n2 (Georg 20.12.2026, Nachträge 5–15, Code)

Vorlauf `kaiscribe-uebung-korrekturen-20261220-rh9` (Bericht `BERICHT-KAISCRIBE-UEBUNG-KORREKTUREN-20261220-RH9.md`) hat
eingebaut und nach main gebracht: Emphysem-Beschreibung (Brief RH9), Lungenbefund vor „Die übrigen Lungenfelder …“,
Klammer-Befehl, Ansage Teilregion/Untersuchung (Nachtrag 2/3c/4, Register `rh9-ansage-teilregion`), Pneumothorax im
Thorax-Ergebnis der Kombi (RH12), STT echoarme/Vaskularisationszeichen/Fibroostose/Emphysem-Satzgrenze (`stt_nb`).
Fallmaterial (VM-Abgaben RH9–RH23, maskiert) + Skripte: `~/cj/work/kaiscribe-uebung-korrekturen-20261220-rh9/`
(`bin/faelle_bauen.py RH16 RH17 … > f.json`, `bin/lauf.py f.json`, `bin/soll_dump.py`). Die genauen Nachtrag-Texte stehen
im Auftrag des Vorlaufs (Queue) – hier die offenen Soll-Punkte, kurz:

1. **Nummerierung an der Wurzel (Nachtrag 10B/11, RH20)**: Nummerierung als LETZTER Schritt jedes Ergebnis-Abschnitts aller
   Pfade (Nur-Befund, Vorbefund, Senf, Mammo-Kombi ohne ACR/BI-RADS-Zeilen; „Nur Text“ aus). Ursache RH20: Diktat ohne
   Satzzeichen = ein Satz. Der Vorlauf hat `_lauf_teilen` (nur_befund.py) gebaut, aber mit `_LAUF_AN = False` abgeschaltet,
   weil es RH78-Soll (Komma-lose Kette, eigene Logik normalgeruest ~Z. 1602) bricht – beides zusammenführen. GATE: über alle
   Soll- und Übungsfälle „Ergebnis mit ≥1 unnummeriertem Punkt (bei ≥2 Punkten)“ = 0, rot = kein Einspielen. Meldung an
   Georg: Ergebnis, nicht Ursache.
2. **Vergleichssatz/Befundkonstanz (Nachtrag 5/9A/10A, RH14)**: `nb.befehl()` erkennt „Befundkonstanz“, „Befund Konstanz“,
   „keine (wesentliche) Befundänderung“, „idem“, „im Wesentlichen unverändert“, „gleichbleibend“, „stationär“, „stabil“,
   „wie vorbefundet“, mit/ohne „im Vergleich zur Voruntersuchung (vom <Datum>)“ als `unveraendert`. Vergleichssatz =
   unnummerierter erster Ergebnis-Satz, danach 1., 2. … Nur Vergleichssatz diktiert → Vorbefund übernehmen und in unsere
   Struktur bringen (alle Arten, wie RH58 Mammo). Übung: Vorbefund beim Spiegeln für alle Arten (Zählung je Art, RH14).
3. **Einheiten-Gate (Nachtrag 6.1, ersetzt 5.3)**: nur wenn der fertige Befund mm UND cm enthält → alle cm → mm (1,1 cm → 11
   mm; 2 x 1,5 cm → 20 x 15 mm, keine Rundung) + Vermerk „Einheit umgerechnet“ in der Schreibraum-/Vidier-Zeile
   (stt-risiko-pruefung). Soll RH14, RH17.
4. **Senf + Nachdiktat verschmelzen (Nachtrag 7, RH16)** und **Zusatzaussage an Bezugssatz (Nachtrag 15, RH25)**: gleiche
   Diagnose/Struktur → ein Punkt mit Diktat-Angaben („5 mm Fibroostose am Quadrizepssehnenansatz“); „keine wesentliche
   Pseudarthrose/Dislokation/Konsolidierung …“ an den Fraktur-Satz anhängen (Befund + Ergebnis), kein eigener Punkt.
   Positiv: Wechsel zur Coxarthrose (RH16) so lassen.
5. **Mamma-Sono (Nachtrag 8, RH17)**: jede Läsion mit Diagnose (Fibroadenom, „im Sinne eines …“) eigener Ergebnis-Punkt
   (Seite, Uhrzeit, mm); Zysten eigener Punkt. BI-RADS-/Mammo-Regeln unverändert.
6. **Coxarthrose/ISG Beschreibung + KL-Grad (Nachtrag 12, RH22)**: Normalsatz-Teil hat `kaiscribe-normalsatz-endgueltig-n1`
   erledigt – prüfen, Rest: Beschreibung je Seite/Grad aus Wortlautliste im Hüft-/ISG-Absatz, „(Kellgren-Lawrence Grad n)“
   je Seite im Ergebnis (KL2 gering, KL3 mäßig, KL4 hochgradig; Form wie Georgs Befunde). Positiv: Kombi Becken+Hüfte.
7. **RH23 (Nachtrag 13)**: Pneumothorax im Ergebnis (Gate „keine Diagnose verloren“ – Regex-Liste in normalgeruest
   erweitert, prüfen); Fibroostosen am Trochanter major → Befundsatz im Weichteil-/Ansatz-Absatz + Ergebnis-Punkt;
   Aufhellungszone um Hüft-TEP → „… im Sinne von Lockerungszeichen“, Normalsatz „fest sitzend/keine Lockerung“ raus (nur rg).
   Achtung: Soll RH78 (rg) erwartet die Fibroostosen NICHT im Befund – nach Nachtrag 13.3 Soll nachziehen.
8. **Seite bei seitlosen Leistungen (Nachtrag 13.2/14)**: Kette (a) CAS-Leistung (b) Diktat rechts/links/beidseits zur
   Region → Titel (c) sonst Titel ohne Seite + Prüfzeile „Seite fehlt“. Nie aus Bildern/DICOM, nie raten.

Je Punkt Regel ins Register + Soll-Fall (RH-Nummer + Varianten), kp nur mit Peters Wort (`nur_rg` mit Grund).
Gates: `tools/uebung/soll_faelle.py` (in 2 Hälften per `soll_dump.py`, je < 10 min), `test_regel_register`,
`test_nur_befund`, `test_qualitaet_gate`, `test_normalsatz_endgueltig`, `test_faehigkeiten_paritaet`. Grün → zusammenführen,
Einspielen als eigener Folgejob ins nächste Fenster (Übung gleiche Version). Arbeitsweise knapp (Kostenbremse 20.12.).
VERBOTEN: CAS ändern, C-MOVE/C-GET/C-STORE, Header, Klicks an Befund-PCs; kp-Weg nur mit Peters Wort.
