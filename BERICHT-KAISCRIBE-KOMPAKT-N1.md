# Bericht kaiscribe-kompakt-n1 – KaiScribe Kompakt (3.34.0), Stand 05.12.2026

## Was gebaut ist (auf main)
- **Kompaktansicht derselben EXE** (`source_code/kompakt.py` + Umschaltung in `RaKScribe.py`): ein kleines helles
  Fenster (≈ 560×720, Größe/Position gemerkt, optional „immer im Vordergrund“), Segoe UI 10/9 pt, Kopfzeile
  „RH 44 · Fuß li.“ + Versionsnummer, EIN Befundfeld, Fußleiste mit genau 4 Knöpfen: Übernehmen · Neu strukturieren ·
  Zurück · ⋯ (Menü im Fenster: Vollansicht, Vordergrund, Kopieren, Clear all, Mikrofon, Einstellungen, Schlüssel …).
- **Vorbefüllt beim Öffnen, ohne Modellaufruf:** Senf ist die Basis (Titel, Befund, Nebenbefund, Ergebnis wörtlich,
  Nachtrag 1), Normalgerüst der CAS-Vorlage nur für Untersuchungen ohne Senf, IB Lab wortgleich über die bestehende
  Kette, Rho-Regel wie gehabt, unauffällige Mammo mit Vorbefund-Übernahme + Vara-Zeile. Widerspruch IB Lab ↔ Senf →
  rote Zeile „⚠ Prüfen: …“. Senf kommt später: Feld unberührt → still neu aufgebaut (Strg+Z), Feld geändert → nur
  „⚠ Prüfen: Senf …“-Zeilen, nie doppelt.
- **Lämpchen oben rechts** (Nachtrag 2): grau/gelb/grün/rot, Text beim Drüberfahren
  („Senf ✓ eingebaut 11:21 · IB Lab ✓ eingebaut 11:21 · Vara – nicht zuständig“). Erwartete Quellen aus CAS-Auftrag
  (Vara nur Mammo, IB Lab nach Weichen-Regeln, Senf nur freigeschaltete Kürzel).
- **Keine Popups in Kompakt:** Meldungen in der Fußleiste, Ja/Nein-Fragen als Leiste im Fenster, BI-RADS/ACR-Leiste
  nur bei Mammo. „Übernehmen“ hält bei stehender „⚠ Prüfen“-Zeile einmal an.
- **Schalter:** config.ini `KOMPAKT = kp` (eingebauter Standard, nur kp); Rückweg `KOMPAKT = aus` oder ⋯ → Vollansicht
  (je Kürzel gemerkt). Vollansicht, SM-Wächter, Brücke, Weiche, Vara, IB Lab, Web-App unverändert (Kompakt nur EXE).

## Heute (Wiederaufnahme nach Kostenbremse)
- Windows-UI-Test zu 2b27dfa war rot (3 Punkte):
  1. Fall K: Kam der Senf mit der Prüfzeile „Senf Pes planus links – FROG Calcaneusneigungswinkel 12,4°“, fehlte danach
     der IB-Lab-Satz – die IB-Lab-Kette hielt den Messwert wegen der Prüfzeile für „schon im Befund“. Fix 7f03b16:
     „⚠“-Zeilen werden während der IB-Lab-Kette herausgenommen und danach an derselben Stelle wieder eingesetzt;
     neuer Offline-Check in `tests/offline/test_kompakt.py`.
  2./3. Fall G (Bereitschaft): Test lief ohne `KAISCRIBE_KOMPAKT=aus` und bekam das Kompaktfenster (kein Band) –
     Testfehler, behoben.
- Windows-UI-Test neu (Vorabversion `test-47512735868`, Lauf 47512927858): **142/142 grün, Fall K 17/17**.
- Offline: `test_kompakt.py` 51/51 grün. `test_kompakt_ui.py` braucht Tk (am Mac keine passende Python) → läuft in
  GitHub `test.yml`.
- Skill `rakscribe26-pipeline/references/befundfeld-ui.md` hat den Abschnitt „KaiScribe Kompakt“ (+ Fix ergänzt).

## Screenshots (Finder)
`~/Documents/KaiScribe-Kompakt/Screenshots/`: K_leer, K_vorbefuellt_gelb (Senf wartet), K_lampe_gruen (Senf + IB Lab
eingebaut), K_vorbefuellt_mammo, K_menue, K_pruefzeile_warnung. Vollständiger Testlauf daneben in `ui-test-47512927858/`.

## Offen
- Peters Freigabe auf die Screenshots (Kanban-Karte, Grund freigabe).
- Einspielen 3.34.0 für kp + Abnahme an 451898 = Folgeauftrag `kaiscribe-kompakt-n2-einspielen`
  (frühestens Mo 07.12. 17:30, nur nach Freigabe; Auftragstext `~/Documents/KaiScribe-Kompakt/FOLGEJOB-…-EINSPIELEN.md`).

## Abschluss
KaiScribe Kompakt (Version 3.34.0) ist fertig gebaut und im Windows-Test komplett grün (142 von 142 Prüfungen).
Was du siehst: ein kleines helles Fenster mit nur dem Befund, beim Öffnen schon vorbefüllt aus Senf, IB Lab und
Normaltext, rote „⚠ Prüfen“-Zeilen bei Widersprüchen, 4 Knöpfe unten und ein kleines Lämpchen oben rechts
(gelb = Senf/IB Lab/Vara fehlt noch, grün = alles eingebaut). Keine Popups.
Umschalten: im Fenster ⋯ → „Vollansicht“ (wird gemerkt). Gilt nur für kp, alle anderen bleiben bei der gewohnten Ansicht.
Live ist es noch NICHT. Screenshots liegen in Dokumente › KaiScribe-Kompakt › Screenshots.
👉 Screenshots ansehen und mit „passt“ freigeben, bis Mo 07.12. – dann spiele ich es am Abend für kp ein.
