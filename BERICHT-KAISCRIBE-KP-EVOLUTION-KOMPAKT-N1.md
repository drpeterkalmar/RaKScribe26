# Bericht kaiscribe-kp-evolution-kompakt-n1 – Kompakt (kp) übernimmt die rg-Verbesserungen

Stand Do 18.12.2026 abends (Hetzner, zwei Läufe; der erste brach wegen der Kostenbremse ab, der Code war da schon fertig).

## Was gebaut ist
- **Eine Kette:** Die Kompakt-Ansicht rechnet jedes Diktat über dieselbe Sitzung wie „Nur Befund“ (`nur_befund.fall_rendern` über
  `nb_sitzung.Sitzung`). Grundlage ist der Kompakt-Vorschlag beim Öffnen (unverändert, ohne Modell). Jede Pause und jeder Stopp
  arbeitet den Abschnitt ein: Zuordnung nach Regionswort, Normalsatz ersetzen, Kopplung Beschreibung↔Ergebnis, Diagnose→Beschreibung,
  Sprachbefehle, „Vorschlag N übernehmen/falsch“, „Unverändert zur Voruntersuchung“, Notiz, Fertig. Markierung = überdiktieren,
  Cursor ohne Markierung = wörtlich an der Stelle wie bisher.
  Code: `source_code/kompakt.py` (`kette_an`, `kette_fall`, `kette_sitzung`, `kette_rechnen`, `kette_anzeige`),
  `source_code/RaKScribe.py` (`_kp_kette_start`, `_kp_kette_aktiv`, `_kp_kette_cursor`), `normalgeruest.py`, `nur_befund.py`.
- **Ergebnis je Untersuchung (RH43)** jetzt auch für kp, auch im Vorschlag beim Öffnen (Schalter `ergebnis_je_untersuchung` = kp, rg).
- **Tagesliste „alter Wortlaut → Standard“** sammelt auch für kp (`tagesliste_ordi` = rg, kp).
- **Schalter:** neu `kompakt_kette.kuerzel = ["kp"]` in `nur_befund_regeln.json`. Stehende Regel `_gemeinsam` dort und
  Regel-Register `kp-gemeinsame-kette` (dazu `nb-stehender-befund-bleibt`, `nb-kopplung-je-seite`), Abschnitt in `readme.md`:
  neue Funktionen bekommen Standard `["kp", "rg"]`, nur persönlicher Wortlaut eines Arztes steht einzeln.
- **Soll-Fälle:** `RH43-KP-AUS` umgedreht zu `RH43-KP-AN` (Kompakt), neu `KP-KETTE-BEFEHLE`, `-VORSCHLAG-KORRIGIERT`,
  `-VORSCHLAG-BEFUND-BLEIBT`, `-UNVERAENDERT`, `-DIAGNOSE`, `-MAMMO-UNAUFFAELLIG`, `-KOALA-BDS-JE-SEITE` (Fallart `kompakt`
  in `tools/uebung/soll_faelle.py`, rechnet wie die EXE).

## Einordnung (Bestandsaufnahme)
| Schalter / Weiche | Einordnung | kp |
|---|---|---|
| Befehle, Kopplung, Vorschlag/Vorbefund per Sprache, Notiz, Fertig | (a) Verbesserung | an (über `kompakt_kette`) |
| `ergebnis_je_untersuchung` | (a) | an |
| `tagesliste_ordi` | (a) | an |
| `kuerzel_standard` (Nur-Befund-ANSICHT) | Oberfläche | bleibt rg – kp behält Kompakt |
| `mammo_geruest`, `mammo_maske_aus` | (c) Peters Kompakt-Mammo (16./17.12.) | bleibt aus – Kompakt-Mammo ohne Maske, Diktat danach über die Kette |
| `vorschau` (Druckansicht) | (c) Kompakt = ein Fenster ohne Zusatzfenster | bleibt aus |
| Kurzbefehl-Leiste, Ziel-Knopf, „alte Ansicht“ | Oberfläche | nicht in Kompakt; ⋯ → Vollansicht bleibt |
| „Nach Diktat neu strukturieren“ (KI-Umbau) | ersetzt durch die Kette | Menüpunkt weg, solange die Kette an ist |
Peters Kompakt-Entscheidungen bleiben vorrangig und sind in Soll-Fällen festgenagelt: auffälliger Vorschlag markiert im Abschnitt,
keine ⚠-/IB-Lab-/Vara-Abgleichzeilen im Befund, Mammo ohne Maske (unauffällig = Vorbefund wörtlich + rote Prüfzeile), Wort „Senf“
nie sichtbar, Vorschlag ohne Modellaufruf.

## Gates (Hetzner, 18.12.)
- Soll-Fälle `tools/uebung/soll_faelle.py`: 199/199 grün (rg-Fälle unverändert grün).
- `test_soll_faelle.py` ALLE GRÜN (Fix im 2. Lauf: Kompakt-Fälle haben wie „nurbefund“ ihren eigenen Weg und laufen nicht durch
  die Öffnen-Prüfung 3), `test_regel_register.py` 0 Fehler, `test_qualitaet_gate.py` 0 rot (22 besser),
  `test_faehigkeiten_paritaet.py` 0 Fehler, `test_kompakt.py`, `test_kompakt_ui.py`, `test_nur_befund.py`,
  `test_nur_befund_exe.py`, `test_nur_befund_exe_ui.py`, `test_uebung_paritaet_ausgabe.py` grün.
- `test_uebung_paritaet.py` braucht am Hetzner > 2 min → läuft in der CI beim Zusammenführen bzw. im Folgejob.
- **Offen (Folgejob):** EXE-Bau, Windows-UI-Test, VM-Probe am Testpatienten (RH43 in Kompakt, Mammo unauffällig, auffälliger
  Vorschlag, Sprachbefehle), Tausch X: + Übung. Am Hetzner sind Builds und VM-Langläufe nicht erlaubt.

## Messung (Aufgabe 5)
Gerüste vorher (3.35.60) und nachher (neu) für die gespiegelten Übungstage 14.–18.12. liegen auf der VM
(`C:\RaK\tmp\kpevo`, Skript `~/cj/work/kaiscribe-kp-evolution-kompakt-n1/vm/kp_mess.py`, nur lesen, maskiert).
Die Auswertung lief beim Abschluss dieses Laufs noch auf der VM; die Zahl liefert der Folgejob (Brief Punkt 3).

## Rückweg
Ohne neue Version: in `nur_befund_regeln.json` `kompakt_kette.kuerzel = []` (Diktat wieder als Ergänzung + „Nach Diktat neu
strukturieren“ wie bis 3.35.60); `ergebnis_je_untersuchung` und `tagesliste_ordi`: kp herausnehmen.

## Folgejob
`kaiscribe-kp-evolution-kompakt-n1-einspielen` (Brief `FOLGEJOB-KAISCRIBE-KP-EVOLUTION-KOMPAKT-N1-EINSPIELEN.md`): Version,
EXE, Windows-UI-Test, VM-Probe, Tausch im nächsten Einspielfenster.

## Abschluss
Kompakt (kp) rechnet Diktate jetzt mit derselben Befund-Kette wie Georgs Nur-Befund: Ergebnis je Untersuchung, Kopplung Befund↔Ergebnis, Sprachbefehle („korrigiere … statt …“, „Vorschlag 2 übernehmen“, „Unverändert zur Voruntersuchung“, Fertig).
Die Messzahl vorher/nachher an Peters Fällen vom 14.–18.12. kommt mit dem Einspiel-Bericht.
Alle Offline-Prüfungen sind grün (199/199 Soll-Fälle, rg unverändert). Noch nicht eingespielt: EXE-Bau, Probe am Testpatienten und Tausch macht der Folgejob im nächsten Fenster.
Nur bei rg bleiben die Nur-Befund-Ansicht, die Druckansicht und die Mammo-Maske; bei kp bleiben Kompakt-Fenster und Kompakt-Mammo.
