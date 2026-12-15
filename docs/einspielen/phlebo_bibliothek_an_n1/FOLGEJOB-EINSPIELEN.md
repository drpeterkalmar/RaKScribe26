# Folgeauftrag kaiscribe-phlebo-bibliothek-an-n1-einspielen – Phlebo-Satzbibliothek (3.35.22) abnehmen, tauschen, Übung

Georg 14.12.2026 zu `docs/phlebo_satzbibliothek_vorschlag.md` (15 Pathologien): „Passt“ – Wortlaut unverändert.
Brief Teil 1: /home/hermes/cj/briefs/kaiscribe-phlebo-bibliothek-an-n1--kaiscribe-phlebo-bibliothek-an-n1.md
Bericht Teil 1: docs/einspielen/phlebo_bibliothek_an_n1/BERICHT.md

## Stand nach Teil 1 (15.12.2026 vormittags, Hetzner)
- **3.35.22** auf main: Code f56a2d8, Versions-Commit f1238a0. Enthält **3.35.21** (SM-Wächter Stille-Schwelle, Job
  sm-pause-pegel-rg-n1) und **3.35.20** (Nur-Befund-Ansicht rg, Job kaiscribe-nur-befund-exe-n1).
- Release 3.35.22: `KaiScribe.exe` = `rakscribe26.exe`, **57.333.405 Bytes, SHA256
  0e318df3f7eb1fa5e3dfead724876cfd766bd2c316f858d7130a8938f19fcafe**. Build Windows EXE Lauf 49502821563 grün.
  Windows UI-Test (EXE) Lauf 49503271820 **grün**. CI „Tests“ f1238a0 rot nur in test_sm_waechter_bleibt (aus 3.35.21,
  Fix e15acd5 liegt im Job sm-pause-pegel-rg-n1) – vor dem Tausch prüfen, ob gemergt; sonst selbst nachziehen.
  „Latest“ bewusst auf **3.35.20** zurückgesetzt (wird heute Abend eingespielt).
- Neu in 3.35.22 (nur Phlebographie-Vorlagen, KI-Weg; Bypass „Phlebographie unauffällig“ unverändert):
  `phlebo.AKTIV = True`; N2 getrennt („Die V. poplitea regelrecht verlaufend, zeigt …“ / „Die V. femoralis superficialis
  regelrecht verlaufend, zeigt …“); `phlebo.waechter` nach der KI (Logzeile `[PHLEBO] Wächter n Korrektur(en): …`):
  nicht betroffene Normalsätze je Seite zurück, Pathologie der anderen Seite heraus, `{…}`-Reste weg, Stadium/Grad/cm/mm
  nur wenn diktiert, „Rechts:“/„Links:“-Zwischenzeilen im Ergebnis weg, Ergebnis neu nummeriert.
  Regel-Register `phlebo-satzbibliothek`, Soll-Fall `PHLEBO-BIB-POPLITEA`, Abnahme-Fall **P3** in `tools/buero/abend_abnahme.py`.
- Ordi-Bausteine phlebo/phlebou/phlebo2uk/„Phlebo Standardsatz“ **unverändert** (Georg hat dazu nichts entschieden).

## Reihenfolge (Ressource ordi; Tausch Mo–Fr ab 20:15 oder Wochenende, nie Mo 06:30–09:30, kein `-Trotzdem`)
0. **Vorgänger**: `kaiscribe-nur-befund-exe-n1-einspielen` muss fertig sein. Ist 3.35.20 dort NICHT eingespielt worden
   (Generalprobe rot, Ordi blieb 3.35.19), dann 3.35.22 auch NICHT tauschen (enthält die Nur-Befund-Ansicht) – Grund in
   den Bericht, Kanban-Karte (Spalte tun), Ende. Hat sm-pause-pegel-rg-n1 inzwischen eine neuere Version mit Fix gebaut
   (z. B. 3.35.23, Fix e15acd5 „Startzeile robust“ für test_sm_waechter_bleibt), dann **die neueste grün gebaute Version
   ≥ 3.35.22** nehmen (enthält die Bibliothek) – Abnahme und Tausch immer mit derselben SHA.
1. **Freigabe-Beleg** der Version (Georg-Regel 12.12., Memory kaiscribe-freigabe-beleg-version / kaiscribe-transcribe1-live):
   `tools/uebung/freigabe.py pruefen` am Mac per peer-run aus dem Release-Commit (Beleg-Zweig), VM-Gate bei „rot ohne
   Zeilen“ einmal wiederholen. Rot → selbst beheben, Ordi bleibt beim Vorgänger.
2. **Gast-Abnahme Testpatient 451898** (nie vidieren, Einträge sofort stornieren, X: unverändert), Weg wie
   `docs/einspielen/phlebo_vorlage_n1/a1_auftrag.txt` (Büro-PC, abend_abnahme.py aus main ≥ f56a2d8) bzw. ohne Büro-PC
   wie Memory kaiscribe-transcribe1-live (Gast-Kopie auf der VM). Fälle **W0 W1 W2 S1 V1** (Regression) + **P1 P2**
   (Phlebo-Vorlage/KM) + **P3** (CAS phlebo2, Diktat „Rechts unauffällig. Links Thrombose der V. poplitea. Links komplette
   Insuffizienz der V. saphena magna im Stadium III. Zusätzlich links Cockett-Perforansinsuffizienz 12 cm proximal der
   Innenknöchelspitze.“ → Titel beider Beine, rechts alle Normalsätze, links Femoralis-Satz bleibt, Magna + Cockett links,
   Ergebnis ≥ 3 nummerierte Punkte mit „Unauffälliger Befund rechts“, keine `{…}`). 0 Traceback, 0 vidiert.
3. **Tausch** `kaiscribe_x_tauschen.ps1 -Schritt exe -Tag <Version> -Sha <SHA>` (Memory kaiscribe-tausch-abmelde-ablauf,
   release-vom-hetzner). Live-SHA = getestete SHA. Danach `make_latest` für diese Version (gh.py in
   ~/cj/work/kaiscribe-phlebo-bibliothek-an-n1/). Transcribe-1-Schalter, nur_befund.json, config.ini NICHT anfassen.
4. **Übung nachziehen**: `vm_uebung.py auffrischen --ohne-spiegel` per Mac-peer-run aus dem Beleg-Zweig (nie `--konten`),
   „Heute live“ = getauschte Version (Beleg `/api/status`). VM-Probe P3 per Text (Muster
   `docs/einspielen/phlebo_vorlage_n1/vm_rh46.py`, Modell-Attrappe reicht für Struktur): Vorlage beider Beine, Titel.
5. **Kanban #769** mit Beleg (Version, SHA, Abnahme P1–P3, Übung) auf fertig: `kanban.py fertig 769 --notiz …`.

## Abschluss an die Gruppe (≤ 4 Zeilen, Klartext)
Version live seit …, Abnahme-Ergebnis (Fälle grün), Beispiel P3 in 1–2 Zeilen (rechts unauffällig; links Thrombose
V. poplitea, Magna-Insuffizienz Stadium III, Cockett 12 cm – Femoralis-Satz bleibt; Ergebnis 1.–4.).
