# Bericht kaiscribe-phlebo-bibliothek-an-n1 – Teil 1 (Bau), 15.12.2026

Georg 14.12.2026 zur Phlebo-Satzbibliothek (15 Pathologien): „Passt“ – Wortlaut unverändert übernommen.

## Was gebaut ist (main f56a2d8 Code, f1238a0 = **3.35.22**, enthält 3.35.21 und 3.35.20)
- `source_code/phlebo.py`: **AKTIV = True**. Feinschliff N2: eigene Teil-Normalsätze „Die V. poplitea regelrecht verlaufend,
  zeigt unauffälligen Klappenapparat.“ / „Die V. femoralis superficialis regelrecht verlaufend, zeigt …“; Thrombose,
  Verschluss, PTS, Klappeninsuffizienz und Doppelung ersetzen nur den diktierten Teil (Etage aus dem Satz). Prompt-Block
  nennt „ersetzt nur den Poplitea-Teil … der andere Teil bleibt als eigener Satz …“ und „Stadium/Grad/Höhe/Größe nie erfinden“.
- `phlebo.waechter` nach der KI (pipeline, nur Pressphlebographie, nicht im Bypass), Logzeile `[PHLEBO] Wächter …`:
  nicht betroffene Normalsätze je Seite zurück (an der anatomischen Stelle; nie, wenn die KI die Vene selbst beschreibt),
  Pathologie der anderen Seite heraus, `{…}`-Reste weg, Stadium/Grad und cm/mm nur wenn diktiert (sonst Satzteil bzw.
  leerer Insuffizienzpunkt-Satz weg), Ergebnis: „Rechts:“/„Links:“-Zwischenzeilen weg, fehlendes „Unauffälliger Befund
  <Seite>.“ ergänzt, neu nummeriert.
- Regel-Register `phlebo-satzbibliothek` (Pflicht-ID, Quelle „Georg 14.12.2026 Passt“), Soll-Fall `PHLEBO-BIB-POPLITEA`,
  Abnahme-Fall **P3** in `tools/buero/abend_abnahme.py`.
- Ordi-Bausteine phlebo/phlebou/phlebo2uk/„Phlebo Standardsatz“ **nicht** geändert.

## Belege
- Gate `tests/offline/test_phlebo_vorlage.py` jetzt 95 Prüfungen grün: Wortlaut = freigegebener Vorschlag, je Pathologie
  (15) ein Erkennungs-Fixture, P3 (3 Pathologien links, Femoralis bleibt, Ergebnis 1.–4.), Gruppen tiefe Venen /
  Stammvenen (erfundenes Stadium/Weite/Insuffizienzpunkt weg) / Becken (Pathologie nur auf ihrer Seite), „tiefe Beinvenen“
  wird nicht überschrieben, **Übung ≡ EXE** (tools/uebung/befund_kette wörtlich = Ordi-Kette, 4 Fälle).
- Alle 109 Python-Gates aus test.yml grün (Hetzner, vor dem Rebase); nach dem Rebase phlebo/regel_register/soll_faelle/
  version_sync/pipeline_exe grün.
- Echte KI (Sonnet 5.5, Testkonto über tools/testkosten.py): 5 Aufrufe, **0,15 $**. P3: rechts alle Normalsätze, links
  Poplitea-Thrombose + Femoralis-Satz + Magna + Cockett 12 cm; erster Lauf hatte „Rechts:“/„Links:“ als Ergebnis-Punkte →
  Wächter ergänzt, zweiter Lauf 1.–4. sauber. G1 (Femoralis-Thrombose li.) Poplitea-Teil bleibt; G2 (Magna ohne Stadium)
  kein Stadium erfunden; G3 (Iliaca-Kompression + Ödem re.) links normal, Ergebnis 1.–3.
  Ausgaben: `~/cj/work/kaiscribe-phlebo-bibliothek-an-n1/live.json`, `liveP3.json`, Skript `live.py`.
- Release **3.35.22**: KaiScribe.exe = rakscribe26.exe 57.333.405 Bytes, SHA256
  `0e318df3f7eb1fa5e3dfead724876cfd766bd2c316f858d7130a8938f19fcafe`; Build 49502821563 grün, **Windows UI-Test
  49503271820 grün**. „Latest“ auf 3.35.20 zurückgesetzt (heute Abend eingespielt).
- CI „Tests“ f1238a0 rot nur in `test_sm_waechter_bleibt` – kommt aus 3.35.21 (sm-pause-pegel-rg-n1), Fix e15acd5 liegt
  dort bereit; nicht Teil dieser Änderung.

## Teil 2 (Folgeauftrag)
`kaiscribe-phlebo-bibliothek-an-n1-einspielen` (nach kaiscribe-nur-befund-exe-n1-einspielen, ab 20:15, Ordi):
Freigabe-Beleg, Abnahme 451898 W0 W1 W2 S1 V1 P1 P2 **P3**, Tausch, Übung nachziehen, Kanban #769 fertig.
Ablauf: `docs/einspielen/phlebo_bibliothek_an_n1/FOLGEJOB-EINSPIELEN.md`.

## Abschluss
Die Phlebo-Satzbibliothek ist eingeschaltet und als KaiScribe 3.35.22 fertig gebaut (Windows-Test grün).
Jede diktierte Pathologie ersetzt nur ihren Normalsatz; der Satz „V. poplitea sowie V. femoralis“ ist jetzt geteilt, ein
Wächter stellt nach der KI fehlende Normalsätze wieder her und streicht nicht diktierte Stadien oder Maße.
Probe mit echter KI (3 Pathologien links): rechts unauffällig, links Thrombose V. poplitea mit erhaltenem Femoralis-Satz,
Magna-Insuffizienz Stadium III, Cockett 12 cm; Ergebnis 1.–4.
In der Ordi kommt die Version heute Abend nach dem 3.35.20-Tausch (Abnahme am Testpatienten inkl. neuem Fall P3).
Die Ordi-Bausteine (phlebo, phlebou, phlebo2uk, Phlebo Standardsatz) sind unverändert.
