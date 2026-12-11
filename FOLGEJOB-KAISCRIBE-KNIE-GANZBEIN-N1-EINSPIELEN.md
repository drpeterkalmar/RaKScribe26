# kaiscribe-knie-ganzbein-n1-einspielen – KaiScribe 3.35.11 abnehmen, auf X: tauschen, Übung nachziehen

Folge von `kaiscribe-knie-ganzbein-n1` (Fr 11.12.2026, Georg Übung 09.12. RH57 Knie re. + Ganzbein mit LAMA: „ich diktier
das kniegelenk. Keine Überschrift anstattdessen ganzbeinaufnahme oben als überschrift und diese nicht fett“ + Nachtrag
„ES MUSS SO EINE UMGEBUNG WIE IN DER ORDINATION SEIN!!“). Bericht: `BERICHT-KAISCRIBE-KNIE-GANZBEIN-N1.md`.
Startet erst NACH den Einspiel-Jobs von 3.35.8 (n2), 3.35.9 (vorbefund-datum-mammo) und 3.35.10 (phlebo) – deren Ergebnis
nicht überschreiben, nur darauf aufbauen. 3.35.11 enthält 3.35.8–3.35.10. Ist einer davon nicht getauscht (rot/gesperrt),
trotzdem direkt auf 3.35.11 tauschen und dann AUCH deren Abnahme-Fälle mitprüfen (W0 W1 W2 S1 V1 P1 P2).

Neu in 3.35.11 (EXE-Kette, gemeinsamer Code mit der Übung):
- `befundfeld.geruest_erhalten`: Im Gerüst-Modus (unberührtes IB-Lab-Gerüst + Diktat) kommt ein neu diktierter Teil ohne
  Gerüst-Gegenstück an seine Stelle der Kette (CAS-Reihenfolge) – Knie VOR Ganzbein; vorher hinter das Gerüst.
- `pipeline._seite_hinweise`: misst IB Lab (LAMA) derselben Region genau EINE Seite, entfällt die Zeile „… Seite weder in
  der CAS-Leistung noch im Diktat – bitte prüfen“ (Beleg aus dem Bild); zwei Seiten → Zeile bleibt.
- Übung: Gerüst-Modus wie EXE, Titel fett, Paritäts-Gate (`tools/uebung/paritaet.py`).

## 1. Lage
- `claude_job.py status`: Einspiel-Jobs 3.35.8/3.35.9/3.35.10 fertig? Welche Version steht auf X: (SHA)?
- Release 3.35.11 vorhanden (Bericht nennt SHA/Run)? Sonst `build-exe.yml version=3.35.11` starten und Windows-UI-Test
  abwarten. „Latest“ erst NACH erfolgreichem Tausch auf 3.35.11 setzen (Übung „Heute live“ folgt „Latest“).
- Tausch nur Mo–Fr ab 20:15 bzw. am Wochenende (`kaiscribe_x_tauschen.ps1`, kein `-Trotzdem`).

## 2. Paritäts-Gate (Pflicht VOR dem Tausch, Regel `uebung-paritaet-gate`)
`python3 tools/uebung/vm_uebung.py paritaet --version 3.35.11` (VM, nur lesen) → `UEBUNG_VM PARITAET GRUEN`.
Fehlt die Version auf der VM: erst `vm_uebung.py auffrischen --ohne-spiegel`. Rot → nicht tauschen, Ursache beheben.
Vorher (Georg-Nachtrag A, im Bau-Job NICHT gelaufen): `vm_uebung.py neu-spiegeln` – alle Übungstage 20261123…20261209 mit
dem Brücken-Code neu erzeugen (casdb nur SELECT, anonym); ohne `db_leistungen` in roh.json ist das Gate rot („Tag ohne
CAS-Rohdaten“). Gefundene Fehlerfälle (Leistung ohne Vorlage/Abschnitt/Prüfzeile) eindeutig beheben (eigener Commit,
dann Version 3.35.12 über `zusammenfuehren --vorher`), Rest mit Zählern in den Bericht.

## 3. Abnahme am Büro-PC, Testpatient 451898 (nie vidieren), wie 3.35.10
Vorlage: `docs/einspielen/` des 3.35.10-Jobs → Kopie nach `docs/einspielen/knie_ganzbein_n1/`, Version/SHA/URL 3.35.11,
Idempotenzschlüssel `ks3511-a1`/`ks3511-a2`.
- Fälle `tools/buero/abend_abnahme.py`: W0 W1 W2 S1 V1 P1 P2 (Regression) + NEU **KG1**: CAS-Leistungen `kniepatr+uex1`,
  IB-Lab-LAMA-Baustein rechts (wie `ibl_abnahme_bausteine` für HIPPO – Ganzbein/LAMA analog anlegen; ohne Baustein-Weg:
  KG1 ohne IB Lab, dann nur Titel/Reihenfolge prüfen), Diktat „Kniegelenk: Geringgradige laterale und mäßige mediale
  Gonarthrose. Zentrierte Lage der Patella, Sulcusneigungswinkel im Normbereich.“ Prüfungen: erster Titel „Kniegelenk rechts
  in 2 Ebenen mit Patella axial“, danach „Ganzbeinaufnahme im Stand“; „Gonarthrose“ im Ergebnis; mit LAMA: Beinachsen-Satz
  im Ganzbein-Teil und KEINE Zeile „Seite weder“. KG1 in `abend_abnahme.py` ergänzen (FAELLE + Prüfung), committen.
- 0 Traceback, Einträge stornieren, 0 vidiert, X: und Live-Prozesse unverändert.

## 4. Tausch (ab 20:15) + Wächter wie bei 3.35.10; danach `gh release edit 3.35.11 --latest`.

## 5. Übung
- `vm_uebung.py auffrischen` → „Heute live“ = 3.35.11; Gate läuft am Ende mit (muss GRÜN sein).
- Georgs RH57 (Tag 09.12., rg) per Text-Diktat nachstellen (Attrappe/Testkonto, wie RH9/RH1): Knie-Abschnitt vor Ganzbein,
  Titel fett (Ansicht „Formatiert“), Gerüst-Teil Ganzbein mit LAMA bleibt. Nur Zähler/Titel in den Bericht, keine Texte.
- `/usr/bin/python3 tools/uebung/e2e_uebung_web.py --probe` am Mac (ein Browser, stumm).

## 6. Bericht + Abschluss an Georg (RaK Sonstiges), ohne Patientendaten
`BERICHT-KAISCRIBE-KNIE-GANZBEIN-N1-EINSPIELEN.md`; `## Abschluss` ≤ 10 Zeilen: Ordi + Übung auf 3.35.11, was gleich ist.
VERBOTEN: C-MOVE/C-GET/C-STORE, Bilder, dcm4chee, CAS ändern, Klicks an Befund-PCs außer Abnahme 451898.
