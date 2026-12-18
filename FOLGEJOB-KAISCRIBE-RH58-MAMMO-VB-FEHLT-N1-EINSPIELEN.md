# kaiscribe-rh58-mammo-vb-fehlt-n1-einspielen – KaiScribe 3.35.58 (RH58/RH74 Vorbefund) freigeben und SOFORT in die Ordi

Folge von `kaiscribe-rh58-mammo-vb-fehlt-n1` (Bau am Hetzner: dort kein Browser, keine EXE). RaKScribe26 main **3.35.58**
(c74b26b) enthält 3.35.57 (kaiscribe-titel-seite-becken-hueft-kombi-n1). Ordi X: = 3.35.56. Ist main inzwischen höher: die
aktuelle main-Version nehmen, nie zurück. Ist auf X: schon ≥ 3.35.58: nicht noch einmal tauschen, nur Abnahme.

**ZEIT:** Georg 18.12.2026: „alles gleich in die Ordi“. Einspielfenster Fr ab 13:30, also sofort, wenn alle Gates grün sind.
Tagsüber gilt `vm_tausch.py exe --trotzdem` auf Georgs Wort, aber nie während eines Diktats (laufende Aufnahme bzw. offenes
Wächter-Diktat im Log prüfen). Sicherung + Rückweg wie bei kaiscribe-tausch-1812-frueh (`docs/einspielen/tausch_1812_frueh/RUECKWEG.md`).
VERBOTEN: CAS ändern, C-MOVE/C-GET/C-STORE, Header, Klicks an Befund-PCs.

## Was 3.35.58 ändert (nur rg wirkt sichtbar, kp-Weg unverändert)
Log 18.12. (rakscribe.log.1 + bruecke_CASWS10.log): Die Brücke schreibt Leistungen und Kontext (Vorbefund) in derselben
Sekunde. KaiScribe las die Leistungen einen Takt früher, baute Gerüst und Nur-Befund-Sitzung „Vorbefund nein“, und der
Kontext kam 1 s später. Danach wurde nie nachgetragen (RH58 11:03:20/21, RH74 11:30:10).
1. Vorbefund kommt nach dem Öffnen: Die Nur-Befund-Sitzung übernimmt ihn für alle Untersuchungsarten („unverändert“, Datum).
   Das Mammo-Gerüst wird mit dem Vorbefund neu gebaut und neu gezeigt (wörtlich bis ACR/BI-RADS + rote Prüfzeile),
   solange nicht von Hand geändert. Log: `[NURBEFUND] <nr>: Vorbefund <nr> nachgekommen – Sitzung ergänzt, Gerüst neu, Feld neu`.
2. Derselbe Fall neu geöffnet („ersetzt“, RH58 11:09:57): Früher kam keine Sitzung, sondern die alte Ansicht mit der
   Mammo-Maske („Warum kommt das Kastl links …“). Jetzt startet wieder die Nur-Befund-Sitzung.
3. Die Mammo-Maske geht für rg nie auf (neuer Schalter `nur_befund_regeln.json → mammo_maske_aus: ["rg"]`), auch nicht in
   der alten Ansicht. kp unverändert.
4. „kein Vorbefund übernommen“ nennt immer den Grund (z. B. „(kein Vorbefund vorhanden)“). Ein Vorbefund über die
   Sono-Leistung mit eigenem Mammographie-Feld zählt als Mammo. „Vergleich mit einer Untersuchung Dezember 24“ wird zum Datum
   des Vorbefunds (nur im Nur-Befund-Gerüst; Peters Maske bleibt unberührt).
Gates: `tests/offline/test_nur_befund_exe_ui.py` (RH58/RH74-Abschnitte), `test_vorbefund_datum.py`, Soll-Fälle
NB-MAMMO-RH58-VB-UEBER-SONO / NB-MAMMO-RH74-UNVERAENDERT / NB-MAMMO-OHNE-VB-GRUND (Regel nb-vorbefund-nachgekommen).

## Ablauf
1. Freigabe-Beleg wie üblich: `tools/uebung/freigabe.py pruefen` (Soll 172+ inkl. der 3 neuen, Browser, VM-Gate), Release
   per `build-exe.yml`, Windows-UI-Test grün. Hinweis: `test_vorbefund_datum.py` „Kombi“ war am Hetzner einmal unter Last rot
   (Reihenfolge paralleler Attrappen-Antworten, nicht von dieser Änderung) und allein 8/8 grün. Ist es in der CI rot: wiederholen;
   ist es dauerhaft rot, beheben.
2. Tausch (`vm_tausch.py exe --trotzdem`), SHA zurücklesen, Rückweg-Sicherung belegen.
3. Abnahme ohne Befund-PC-Klicks, z. B. Probe am Testfall-Satz (VM, Gast, nie CAS/vidieren) mit einem rg-Mammo-Fall mit
   Vorbefund: das Gerüst zeigt den Vorbefund, im Log steht „Vorbefund … nachgekommen“ bzw. das Gerüst kam gleich mit
   Vorbefund, keine `[MASKE]`-Zeile für rg.
4. Kontrolle beim nächsten echten rg-Mammo (Log über die Automaten-VM, `tools/vm/x_lauf_hetzner.py`, NUR LESEN):
   `[NURBEFUND] … Vorbefund … nachgekommen` bzw. `Vorbefund ja`, `[MASKE] … keine Mammo-Maske`.

## Antwort (RaK Sonstiges)
Höchstens 3 Zeilen, keine Patientendaten: live ja/nein mit Version; Vorbefund kommt jetzt auch an, wenn er 1 s später
geliefert wird (alle Untersuchungsarten); keine Mammo-Maske mehr links für rg.
