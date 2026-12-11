# Bericht kaiscribe-uebung-cas-leistungen-n1-einspielen (Fr 11.12.2026, 14:20–15:10)

## Abschluss
KaiScribe 3.35.8 ist gebaut, geprüft und als neueste Version veröffentlicht. Der Test am Testpatienten ist grün (Halswirbelsäule und die neue Schulter-Regel).
In der Ordination läuft noch 3.35.7: Das Tauschskript sperrt Mo–Fr 06:30–20:10, ohne Peters ausdrückliches Wort wird tagsüber nicht getauscht.
Der Tausch ist für heute ab 20:15 eingereiht (Folgejob n2); danach zeigt die Übung bei „Heute live“ ebenfalls 3.35.8.
Die Übung selbst rechnet unter „Morgen“ schon mit 3.35.8.

## Was gemacht wurde
- CI auf main (5fef22a) grün. `build-exe.yml version=3.35.8` → Release 3.35.8 „Latest“, Windows UI-Test (EXE) grün. KaiScribe.exe 57 051 755 B, SHA256 `fbd802909ed226c3b9bcfa7258d1f28f1612069e36c3dbb39a24ef59ffbd45d1`.
- `tools/buero/abend_abnahme.py`: neuer Fall **S1** („Rechte Schulter: Humeruskopf zentriert, AC-Gelenk unauffällig.“, Kürzel schultr; Prüfungen: ein Titel, „Schultergelenk rechts in 2 Ebenen“, kein „Oberarm“, kein „Kortikalis: glatte und scharfe Kontur“). Auf main (1f785ec).
- Gast-Abnahme 3.35.8 am Büro-PC, Testpatient 451898 (14:40–14:51, Ordi-Hermes): **W0 W1 W2 S1 ok** (je alle Prüfungen ja; W0 Bypass, W1/W2/S1 Sonnet 5.5; Titel „Halswirbelsäule in 2 Ebenen“ bzw. „Schultergelenk rechts in 2 Ebenen“ mit Schulter-Normaltext). 0 Traceback/Fehler im Log der Kopie, Einträge 20261211101–104 storniert, 0 vidiert, X: und Live-Prozesse unverändert. Fettdruck-Prüfung entfiel (keine Formatierer-Kopie, FETT=-), wie bei der Abnahme 3.35.7 nicht Teil der Änderung.
- Tauschversuch 14:55 (ohne `-Trotzdem`): `KS_TAUSCH=gesperrt SCHRITT=exe Mo-Fr 06:30-20:10`. Nichts verändert, X: = 3.35.7 (babd5562c882). Hinweis: „Fr ab 13:30“ aus dem Brief gilt nicht für das Tauschskript (nur für Tests/Bau).
- Belege/Aufträge: `docs/einspielen/uebung_cas_leistungen_n1/` (a1/a2 Auftrag + Antwort, run.py).

## Offen
- Folgejob `kaiscribe-uebung-cas-leistungen-n1-einspielen-n2` ab Fr 11.12. 20:15 (Brief `FOLGEJOB-KAISCRIBE-UEBUNG-CAS-LEISTUNGEN-N1-EINSPIELEN-N2.md`): Tausch auf X:, Wächter prüfen, Übung `auffrischen` → „Heute live“ = 3.35.8, Probe-Lauf `e2e_uebung_web.py --probe`, Meldung an Georg.
- `X:\RaKScribe\rakscribe26.exe` existiert laut Ordi-Hermes nicht mehr (Übergang beendet); `.alt`-Sicherung nur für KaiScribe.exe.
