# Bericht kaiscribe-uebung-ordi-setting-n1 (09.12.2026)

Georg 08.12.2026 (RaK Senf): Übung = gleiches Setting wie in der Ordi (Gerüst mit den eingeübten IB-Lab-Winkeln, Senf,
Vorbefund …), Fälle für beide, kein Befundvergleich. NACHTRAG 09.12. 16:25: „Lösung zeigen“ bleibt (auch Handy), nur
ohne Vergleich. Frist: live bis Do 10.12. früh.

## Ursache „jetzt ist alles leer“
- `spiegel.py` suchte die IB-Lab-Bausteine als `X:\IBL-Vorbefunde\<nr>*_*.txt`; die Abholer-Ablage ist
  `<AccNo>_<modul>.json` (AccNo = Diktatnummer + Ziffer der Leistung) → in jedem gespiegelten Tag `ibl` = 0.
- Die Web-App zeigte Senf/IB Lab/Vorbefund nur in der Fallkarte; ins Befundfeld kam nie ein Gerüst.

## Was gebaut ist (Übungsdienst 1.3.0)
- **`tools/uebung/geruest.py` (neu, VM):** je Fall und Kürzel der Befund-Vorschlag, den der Arzt am Diktier-PC sieht –
  mit DENSELBEN Funktionen wie die Live-EXE aus `source_code` der jeweiligen Fassung (kein Nachbau):
  Ansicht laut `config.ini` auf X: (`KOMPAKT`, `SENF_ANZEIGE`, Rückfall Repo-Standard kp); kp/Kompakt =
  `kompakt.vorschlag` (Senf-Basis, Normalgerüst + Titel je CAS-Leistung, IB-Lab-Kette nach Regel-Register, Rho,
  Vorbefund-Vergleich, Mammo-Vorbefund, ⚠-Prüfzeilen); rg/Voll = `ibl_bausteine.geruest` + `anmerkung_absetzen`
  (wie `RaKScribe._ibl_geruest_pruefen`), Senf-Feld nur für Kürzel in SENF_ANZEIGE (`senf_anzeige.anzeige`).
  IB Lab: Ablage-JSON über `sm_einfuegen.ibl_bausteine_lesen`, Vorbefund **mit den aktuellen Abholer-Regeln neu
  gerechnet** (`C:\RaK\ibl\prog\ibl\vorbefund.erstelle_vorbefund` aus den gespeicherten SR-Eingaben, nur im Speicher,
  Ablage unberührt; ohne Abholer gilt die Datei → Altfall bringt wie live nichts). Vara fällt immer weg; alles maskiert
  wie Vorbefund/Senf (Restprüfung, unsicher → ausgeblendet). Ausgabe `daten\<tag>\geruest\<version>.json`.
- **Versionen:** jede Fassung rechnet mit ihrem eigenen Code (`prog\ks` = eingespielt, `versionen\<tag>\_ks` je Version;
  `vm_uebung.py` packt sie mit, bestehende Bauten werden einmal neu gebaut). `/api/fall` nimmt die Fassung der Seite
  (Kopf `X-Uebung-Version`), sonst die eingespielte. `_ks` liefert der Dienst nie aus (404).
- **`spiegel.py`:** IB Lab als JSON (Module für die Fallkarte), CAS-Leistungen im Brücken-Format (Katalog + Zuordnung,
  `bruecke/leistungen.aus_datenbank`), neue Datei `roh.json` (nie ausgeliefert: Eingaben fürs Gerüst), Senf ohne Vara;
  rechnet danach selbst das Gerüst (eigener Prozess je Fassung). `tag_bewertung`: Tage mit vielen IB-Lab-Fällen
  (HIPPO/LAMA/FROG/SQUIRREL) und Senf.
- **`auffrischen.py`:** unter den vollen Tagen gewinnt der mit den meisten IB-Lab-/Senf-Fällen; danach Gerüst für jeden
  Tag × jede Version nachrechnen, wo es fehlt (Fingerabdruck Code + roh.json). `vm_uebung.py geruest [JJJJMMTT]` neu.
- **Dienst:** alle Fälle eines Tags für kp UND rg (Abgaben/Korrekturen bleiben je Kürzel getrennt), Fallkarte ohne
  `vara`/`kuerzel`; `/api/loesung` liefert den damals vidierten Befund ohne Vergleich (`vergleich: false`, ältere Bauten
  bekommen Abgabe/Korrektur unmarkiert, „–“ statt Prozent); Abgabe ohne Übereinstimmungs-Zahl, Ablage-HTML ohne
  Vergleich (Abgabe + Diktat). Einzige neue Datei-Zugriffe: `daten\<tag>\geruest\*.json` (lesen).
- **Web-App:** Gerüst steht beim Öffnen im Befundfeld (= erster Vorschlag, Reset holt es), Diktat ergänzt es; Fallkarte
  mit Ansicht + IB-Lab-Band/-Hinweisen; Lösungs-Dialog nur „Damals vidiert“ zum Nachlesen (keine Stufen, kein del/ins);
  „Übereinstimmung %“ weg.
- Unterschied zur EXE (rg, Vollansicht): dort baut ein Diktat auf dem unberührten Gerüst einen neuen Befund und setzt
  IB Lab danach wieder ein; die Web-App hat die IB-Lab-Kette nicht und ergänzt deshalb das Gerüst (die IB-Lab-Sätze
  bleiben stehen). kp (Kompakt) verhält sich wie die EXE (Ergänzung).

## Tests
- `tests/offline/test_uebung_geruest.py` neu, grün (synthetisch, HIPPO-Baustein aus hippo_bausteine.json): Ablage-JSON,
  Tagbewertung, Gerüst kp/rg = EXE-Funktionen (rg wortgleich mit `geruest` + `anmerkung_absetzen`), HIPPO-Winkelsatz im
  Gerüst, Senf nur laut SENF_ANZEIGE, Vara nie, Maske, Altfall neu gerechnet bzw. ohne Abholer nichts, Version je Datei
  + Rückfall, Dienst über HTTP (beide Kürzel alle Fälle, Gerüst je Kürzel/Version, Lösung ohne Vergleich, `_ks` 404).
  In die GitHub-Prüfung aufgenommen.
- `tests/offline/test_uebung.py` (angepasst: Fälle für beide, Lösung ohne Vergleich, IB Lab JSON, roh) und
  `test_uebung_versionen.py` grün; `web_app/uebung_test.mjs` 68/68 (Lösung bleibt, kein del/ins/Stufen, Gerüst beim
  Öffnen); `tsc --noEmit` + `eslint` sauber.
- `tools/uebung/e2e_uebung_web.py` angepasst (Probe-Fall RH12 mit HIPPO-Gerüst, alle 4 Fälle, Lösung ohne Vergleich),
  **nicht ausgeführt** (Leicht-Spur: kein Browser) → Folgejob.

## Offen (Folgejob `kaiscribe-uebung-ordi-setting-einspielen`, schwere Spur, heute ab 17:30)
Einspielen (Kern 1.3.0, alle Versionen einmal neu bauen), jungen vollen Tag + 04.12. neu spiegeln (`--max 200`),
Gerüst-Zähler prüfen (ibl > 0, neu gerechnet > 0), Live-Beleg über `dexa.taild969f0.ts.net:8555` (je 1 Becken-Fall kp
und rg mit HIPPO-Satz, Lösung ohne Vergleich), e2e-Probe am Mac, Abschluss für RaK Senf
(`FOLGEJOB-KAISCRIBE-UEBUNG-ORDI-SETTING-EINSPIELEN.md`). Keine KaiScribe-Versionsnummer vergeben (nur Übung/Web).
Skill-Referenz `references/uebungsdienst.md` nachgeführt.

## Abschluss
Die Übung ist umgebaut, aber noch nicht auf der VM – das macht heute ab 17:30 der Einspiel-Job (Frist Do früh).
- Beim Öffnen eines Falls steht künftig das Gerüst wie in der Ordi im Befund: IB-Lab-Winkelsätze (z. B. Becken), bei kp der Kompakt-Vorschlag mit Senf.
- Alle Fälle eines Tags gibt es für kp und rg; „Lösung zeigen“ bleibt, aber ohne Vergleich.
- Grund für „alles leer“: die IB-Lab-Daten wurden im falschen Dateiformat gesucht – behoben.
