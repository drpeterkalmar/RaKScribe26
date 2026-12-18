# BERICHT kaiscribe-kp-evolution-kompakt-n1-einspielen (Sa 19.12.2026, Hetzner)

**Stand: 3.35.61 gebaut und getestet, noch NICHT auf X:** (X: = 3.35.56, sha e54c160ff885).

## Erledigt
- Version 3.35.61 (c944d01) auf main; Release über GitHub Actions: `KaiScribe.exe` 57 774 021 B, SHA256 `cba54892…6846436`.
- CI „Tests“ grün inkl. `test_uebung_paritaet.py`. Ein Test (`test_tagesliste_ordi.py`) prüfte noch „kp aus“ → an die neue Regel (rg+kp) angepasst (a2bbf47).
- Windows-UI-Test der Release-EXE: **159/159**, Fall K_kompakt grün.
- VM-Probe mit genau dieser EXE (Gast auf rakauto, KAISCRIBE_KOMPAKT=kp, Benutzer kp, kein CAS, nichts auf X: geschrieben – X:-EXE und `spracherkennung.json` vorher = nachher; 0 Traceback). Soll-Fälle als Testpatient-Ersatz, kein Patient angefasst:
  | Fall | Ergebnis |
  |---|---|
  | RH43-KP-AN (Schulter bds + Knie bds) | 2 Untersuchungen, je eigenes `## Ergebnis`, genau eine Leerzeile dazwischen, kein „beidseits“ im Text. Ergebnis-Sätze = Soll; Befund-Sätze weichen wie bei rg ab, weil die echte KI sie formuliert (Soll mit Attrappe) |
  | KP-KETTE-MAMMO-UNAUFFAELLIG | Text wörtlich = Soll: Vorbefund + rote Prüfzeile, keine Maske |
  | KP-KETTE-VORSCHLAG-KORRIGIERT / -NIE-DOPPELT | Text wörtlich = Soll, markierter Vorschlag im Abschnitt, Wort „Senf“ nie sichtbar |
  | KP-KETTE-BEFEHLE | zwei Diktate mit Sprachbefehlen + „Fertig“: wörtlich = Soll, Ablage „fertig“ |
  | KP-KETTE-UNVERAENDERT | nicht aussagekräftig (Probe speist den Vorbefund nicht ein); offline als Soll grün |
  Die Probe-Meldung „Diktat nicht eingearbeitet“ ist ein Wartefehler der Probe (Kompakt zeigt den Status nicht im selben Feld), nicht der EXE: die Texte sind eingearbeitet (Soll gleich). rg-Soll-Fälle unverändert grün (CI).
  Skripte/Ergebnis: `docs/einspielen/kp_evolution_einspielen/` (probe/, vm_ergebnis/).

## Offen (Mac-Folgejob `kaiscribe-kp-evolution-freigabe-mac`, Brief `FOLGEJOB-KAISCRIBE-KP-EVOLUTION-FREIGABE-MAC.md`)
- Freigabe-Beleg 3.35.61 (Browser, am Hetzner verboten) – ohne ihn tauscht `vm_tausch.py` nicht.
- Tausch auf X.: Lage 19.12. 00:20 `belegt` – CASWS08 hat KaiScribe offen (Karte #859, schon offen). Rückweg bleibt `KaiScribe.exe.vor3.35.56-20261218-051046.alt`.
- Übung gleiche Version, Messzahl (kp_mess.py, am Hetzner nicht lesbar/zu lang), Kontrolle am echten kp-Fall.
- Tausch-Kette `…tausch-wiederholen-4` (Ziel 3.35.60) per Nachtrag auf 3.35.61 umgestellt.
- Typprüfung/Lint Web: lief in der CI nach dem Test-Fix grün (Gesamtlauf grün).

## Abschluss
Die neue KaiScribe-Version 3.35.61 ist fertig und geprüft: Kompakt (kp) arbeitet Diktate jetzt mit derselben Befund-Kette wie rg (Ergebnis je Untersuchung, Sprachbefehle, Vorschlag/Vorbefund).
Geprüft: CI-Tests grün, Windows-Test 159 von 159, Probe auf der Test-VM mit 5 von 5 aussagekräftigen Fällen gleich Soll (Mammo ohne Maske, „Senf“ nie sichtbar).
Noch nicht in der Ordi: Die Freigabe braucht einen Browser-Lauf am Mac, und KaiScribe ist am PC CASWS08 noch offen, der Tausch ist blockiert.
Ein Folgeauftrag am Mac macht Freigabe, Tausch (im erlaubten Fenster), Übung und Messzahl.
Rückweg: in der Regeldatei kp aus der Kette nehmen, ohne neue Version.
