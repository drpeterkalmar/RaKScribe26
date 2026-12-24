# IB Lab auch bei unauffälligem Ergebnis zeigen – KaiScribe-Teil (senf-ibl-bestaetigung-n1, #889)

Stand 24.12.2026: gebaut + offline getestet, noch NICHT eingespielt (kommt mit `befund-gliederung-mehrere-regionen-n1-einspielen`, gleiche EXE).
Die VM (opus_senf, senf_abgleich 1.18.0) legt im Eintrag `a_…` ein Element `{"art":"hinweis","modul":"ibl","text":…}` ab.

- `senf_anzeige.ibl_hinweis(d, nur_endgueltig)`; `abgleich_extras` liefert ihn bewusst nicht (= nie Baustein für den Befund).
- Senf-Feld: letzte Zeile „IB Lab unauffällig: KOALA KL 1, …“ bzw. „IB Lab: noch kein Ergebnis“.
- Kompakt: nur Hinweisleiste (`senf_hinweise`/`senf_texte`), Befundtext gleich.
- SpeechMagic: `[nur Hinweis: IB Lab unauffällig: …]` als letzte Zeile vor dem Strich, nur bei endgültigem Ergebnis, höchstens einmal.
  „Übernehmen“ löscht die Klammer samt Zeile (Text dahinter bleibt). Nach „Übernehmen“ oder ohne Vorschlag wird er nicht mehr
  nachgelegt; er ist nie Titel, Vergleich oder Einfügestelle und hängt nicht am früheren oberen Strich.
- Löscht jemand nur den Strich von Hand und lässt die Klammer stehen, warnt KaiScribe beim Schließen (`hat_senf`); die zweite Kontrolle
  im DB-Dienst (`casdb.SENF_SUCHE`) kennt die Klammer ab ris-mods main vom 24.12. → beim Einspielen mitnehmen.

Tests: `tests/offline/test_senf_ibl_hinweis.py` (24 Prüfungen); übrige senf/sm/kompakt-Tests grün, außer drei, die am Server mangels
tkinter nicht laufen (`test_senf_anzeige`, `test_sm_waechter_bleibt`, `test_kompakt_ui`) → im Folgejob.
