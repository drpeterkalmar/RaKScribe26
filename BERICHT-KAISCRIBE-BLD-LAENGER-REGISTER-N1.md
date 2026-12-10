# Bericht kaiscribe-bld-laenger-register-n1 (10.12.2026)

Anlass: ris-mods `ibl-lama-bld-plus-seite-n1` (Abholer 1.3.25) – Georg Riegler 10.12.2026 „+ heißt länger“, Salzer (IB Lab)
30.11.2026 „Das + bedeutet, dass die beschriebene Seite länger ist.“

## Erledigt (main f8b4988, nur offline, kein Einspielen nötig)
1. `tests/regel_register/regeln.json`: neue Pflicht-Regel `ibl-bld-laenger` (Quelle Georg 10.12. + Salzer 30.11.,
   Prüfwortlaut „Beinlängendifferenz von 15 mm, links länger.“ in `test_ibl_bausteine.py`, dazu Prüfwörter in
   `test_ibl_hippo_text.py` und `tools/buero/abend_abnahme.py`); in `test_regel_register.py` als Pflicht eingetragen.
   Neuer Test: LAMA-Baustein „…, links länger.“ geht unverändert ins Gerüst, kein „kürzer“, keine Gegenseite.
2. Abholer-Wortlaut „X kürzer.“ → „Gegenseite länger.“ (gleiche Aussage) in `test_ibl_bausteine.py`,
   `test_mehrfach_seitenlos.py`, `test_schulter_ergebnis.py` (RH-30-HIPPO-Satz), `befund_regeln_fixtures.json`
   (10 Stellen: LAMA/HIPPO-Sätze), `snapshots/lama10_*` und `abnahme_georg_2011/lama.json`. Diktierte Sätze unverändert.
3. `tests/offline/hippo_bausteine.json` mit ris-mods origin/main (cf423c6, `bld_seite = hippo`) neu erzeugt
   (Export unter `~/cj/work/kaiscribe-bld-laenger-register-n1/ris-mods`; nur die 13 BLD-Sätze ändern sich),
   `test_ibl_hippo_text.py`: jeder BLD-Satz „…, rechts/links länger.“, nie „kürzer“; Snapshot nachgezogen.
4. `tools/buero/abend_abnahme.py` H52: Prüfpunkt `bld_seite_laenger` (BLD 1 mm mit „rechts/links länger“, kein „kürzer“)
   statt `bld_ohne_seite`.
5. RULES_SYNC.md-Zeile unter den IB-Lab-Konventionen.

Tests grün (PY + TS): befund_regeln_test, test_regel_register (416 Prüfwörter), test_ibl_bausteine, test_ibl_hippo_text,
test_mehrfach_seitenlos, test_schulter_ergebnis, test_ibl_ohne_norm.

Bewusst unverändert: synthetische HIPPO-Bausteine in `test_ibl_hippo_text.py` ohne Seite („Beinlängendifferenz von 20 mm.“,
RH 101/RH 30) – sie prüfen nur das Durchreichen von `ergebnis_becken` und gelten für ältere Abholer weiter.

## Abschluss
Die Regel „+ heißt länger“ steht jetzt im KaiScribe-Regel-Register (Quelle Georg 10.12. und Salzer/IB Lab 30.11.).
Genannt wird immer das längere Bein, z. B. „Beinlängendifferenz von 15 mm, links länger.“ – bei LAMA und HIPPO.
Ein Wächter-Test wird rot, falls jemand das wieder auf „kürzer“ dreht oder KaiScribe die Seite umkehrt.
Alle Testtexte mit dem alten Wortlaut „… kürzer.“ sind auf „… länger.“ (Gegenseite) umgestellt, die 16 HIPPO-Testfälle neu erzeugt.
KaiScribe selbst ändert sich nicht – es reicht den Satz vom Abholer weiter. Kein Einspielen nötig.
