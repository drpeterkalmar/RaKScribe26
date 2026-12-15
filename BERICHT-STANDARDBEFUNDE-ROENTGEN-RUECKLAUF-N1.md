# Bericht standardbefunde-roentgen-ruecklauf-n1 (15.12.2026)

Georg 15.12. ~19:00 „Standardbefunde Röntgen korrigiert … gleich einarbeiten, für morgen in der Ordination“, Nachtrag 19:1x
(„nur bei den Auffälligen ändern … Korrekturen im Freitextfeld“), Nachtrag 2 20:29 („Alle Standardbefunde fertig“).

## Abschluss
Deine Korrekturen sind eingebaut: 17 Röntgen- und 5 Ultraschall-Standardbefunde haben jetzt deinen Text wörtlich.
Röntgen: u. a. OPG, NNH, Hand, Handgelenk, Ellbogen, Unterarm, Clavicula, Oberarm, Karpaltunnel, Kahnbein, Sternum, ISG, Oberschenkel, Becken mit HTEP bds., Femurkopf, Defilee.
Ultraschall: Halsweichteile, Mammasonographie, Abdomen weiblich/männlich/komplett. In den anderen Blättern gab es keine Änderungen.
Alle Prüfungen sind grün, auch der Browser-Test der Übung (76 von 76).
Morgen in der Ordi: ja. Die Texte kommen mit dem Tausch heute Abend in die Ordi und in die Übung („Heute live“).
Morgen Abend folgen 11 neue Vorlagen (8 Röntgen, z. B. Kiefergelenke und Unterkiefer, dazu 3 Ultraschall: Oberbauch, Nieren, Oberbauch mit Nieren). Ebenso deine neuen Titel und die Fuß-Regel bei auffälligen Winkeln.
8 Punkte sind noch unklar, die Liste unten. Bis zu deiner Antwort bleibt dort der bisherige Text.
👉 Georg: Rückfrageliste unten beantworten (direkt ins Kommentarfeld im Sheet reicht), bis 16.12. abends.

## Rückfrage Georg (nicht geraten, bisheriger Text bleibt)
1. Becken + Hüfte (Röntgen Z53, „Kombinationsbefund Beckenübersicht und Hüfte“): Es gibt schon „Beckenübersicht und Hüfte“.
   Soll sie aus deinem Becken-Normaltext (Kommentar Z55) + deinem Hüftgelenk-Text neu zusammengesetzt werden?
2. Normale Beckenübersicht (Kommentar Z55 „Gibt es keine normale Beckenübersicht?“): Ja, „Beckenübersicht stehend“ (Z45).
   Soll dein Normaltext („Becken a.-p. (im Stand) …“) dort den bisherigen Text ersetzen?
3. Becken mit einseitiger Hüftprothese (Z56): dein Text sagt „Die Prothesenkomponenten liegen beidseits …“ und „Beidseits
   ungehinderte Abduktion“. Wie soll es bei einer Seite heißen?
4. Ganzaufnahme der Wirbelsäule (Z75, Text ohne „ändern“): dein Text beschreibt eine ganz flache re-li-re-konvexe Skoliose
   als Standard. Soll das wirklich der Normalbefund sein?
5. ISG (Z48): Titel „Iliosakralgelenk a.-p.“ (Einzahl), das Ergebnis sagt „der Iliosakralgelenke“. Text übernommen, Titel
   bleibt „Iliosakralgelenke a.-p.“ – Einzahl gewünscht?
6. Skaphoidaufnahme (Z36): im Freitext nur „Kahnbeinserie“. Gleicher Befund wie Kahnbeinserie oder nur umbenennen?
7. Kombinationsbefunde ohne Text: HWS + Funktion, HWS + Neuroforamen, HWS + Funktion + Neuroforamen (Z18), LWS + Funktion +
   Schrägaufnahmen (Z47), Kahnbeinserie + Handgelenk (Z32). Aus den Einzeltexten zusammensetzen (Titel + beide Befunde)?
8. Schilddrüse (Ultraschall Z2): dein Text hat leere Volumen („von  ml links und  ml rechts“) und den Wunsch, das diktierte
   Volumen automatisch einzusetzen. Das ist eine neue Funktion; bis dahin bleibt der bisherige Text. Ohne Diktat: Satz ohne
   Volumen („von normaler Form und Größe“)?

## Zahlen je Modalität
| Blatt | übernommen (dein Text) | neu (morgen) | Rückfragen | sonst |
|---|---|---|---|---|
| Röntgen | 17 | 8 Vorschläge mit „ok“ | 7 (Nr. 1–7) | Hüftgelenk = schon dein Text; 2 Vorschläge ohne Eintrag = unbestätigt (Nierenleeraufnahme, Präparatradiographie) |
| Ultraschall | 5 | 3 (Oberbauch, Nieren, Oberbauch + Nieren, mit deinem Text) | 1 (Schilddrüse) | 7 Vorschläge ohne Eintrag = unbestätigt |
| Durchleuchtung/Funktion | 0 | 0 | 0 | 2× „ok“ Phlebographie re./li. = unverändert, Phlebo-Satzbibliothek unberührt |
| Mammographie, DEXA, DVT, Infiltration, MRT, CT | 0 | 0 | 0 | keine Einträge |

Erledigt ohne Textänderung: Calcaneus (Z65 „beide anlegen“) – beide gibt es schon (in 2 Ebenen, seitlich); Zehe (Z67 „passt“).
In den Folgejob (eindeutig, aber mit Erkennung/Regel): Mortise → Titel „Sprunggelenk in 2 Ebenen“ (Z63/Z72), Fuß-Regel
(Z62/Z66: bei auffälligen Winkelmessungen die zwei Fußskelett-/Fußgewölbe-Sätze streichen), Georgs neue Titel.

## Was geändert ist (main c58b103 + 1c08236 Röntgen, 1cbd2d4 Ultraschall; keine Versionsnummer vergeben)
- templates.json: 22 Vorlagen, Normaltext + Ergebnis wörtlich aus dem Freitext. Ergebnis aus „Ergebnis“/„Beurteilung“
  (eigene Zeile oder inline); ohne Ergebnis bleibt das bisherige. Schlüssel und Titel bleiben (Titelzeile = Anzeigename,
  daran hängen Erkennung EXE≡Web und Gerüst-Titel) → Georgs Titel im Folgejob.
- PDF-Zeilenumbrüche zusammengefügt, Silbentrennung am Zeilenende aufgelöst („Ge-“+„sichtsschädels“; „intra- oder“ bleibt).
- Offensichtliche Tippfehler korrigiert: NNH „mittelständi-gem“ → „mittelständigem“; Becken bds. „Abduktion.Keine“ →
  „Abduktion. Keine“ + Schlusspunkt nach „Fremdkörper“; Oberarm Schlusspunkt im Ergebnis; Halsweichteile Schlusspunkt im
  Ergebnis; Sono Abdomen 3× „o. B..“ → „o. B.“. Wörtlich gelassen: „Die Scapholunäre Distanz regelrecht.“, „Clavikula/Klavikula“.
- taught_blocks.json: „Nasennebenhöhlen in 2 Ebenen“ und „Sonographie Hals“ = Georgs neuer Text (Teilmengen-Prüfung).
- vorlagen_vorrang.json: Widerspruchs-Merkmal Mineral/Struktur kennt „ordnungsgemäß“ (Clavicula-Text: sonst blieb bei
  Osteopenie/Zyste der Normalsatz stehen). Matrix ✓ 730 (vorher 728), ✗ 0, Web = EXE.
- Regel-Register `georg-standardbefunde-roentgen-1512` (Quelle Georg 15.12.) + 21 Soll-Fälle STB-RO-*/STB-US-* (Gerüst beim
  Öffnen = Georgs Text wörtlich; Mammasonographie ohne Fall, weil Mammo ohne Normalgerüst – Regel-Register).
- Plan je Zeile Freitext + alt → neu: docs/standardbefunde/roentgen_ruecklauf_2026-12-15_plan.md, ultraschall_… .
- Sheet-Sicherung vor dem Lesen: „Untersuchungen-Standardbefunde-Regeln-Sicherung-20261215-1947“ (id 1d33z_UmGfjkCKhGzz3i5pQhVhgE-fb9aet6J95c_0js).
  Im Sheet nichts geändert. Reste von Georgs Einfügungen (Zeilen 4–13, 22, 27–28, 76–91 im Blatt Röntgen) als übergelaufene
  Zeilen erkannt und ignoriert.

## Belege (Mac, Python 3.14-venv, Node)
- Soll-Fälle 79/79 grün; Browser-Probe der Übung (e2e_uebung_web.py --soll) 76/76 grün.
- test_soll_faelle, test_uebung_paritaet, test_normalbefunde, vorlagen_erreichbar (EXE=Web), widerspruch_matrix,
  befund_regeln (PY+TS 543/543), test_regel_register, test_kompakt_mammo_n1, pipeline_test 101/101, uebung_test 96/96 grün.
- Ganze test.yml-Python-Reihe: 112 Tests, rot nur test_sm_waechter_absturz, test_sm_nummer_nachtrag, test_maske_ablauf,
  test_live_anzeige_aus – alle vier auch ohne meine Änderung rot (Mac-Umgebung), nicht vorlagenbezogen.
- VM-Paritäts-Gate, Windows-UI-Test und Tausch: Einspiel-Job kaiscribe-nur-befund-exe-n1-einspielen (Nachträge 20:27 und
  20:37: EXE ab main 1cbd2d4 bauen, Übung „Heute live“ = dieselbe Fassung; wird es nur wegen der Vorlagen rot →
  zurücknehmen, Nur-Befund nicht aufhalten). Ob eingespielt wurde, meldet der Einspiel-Job.
- Folgejob `standardbefunde-ruecklauf-n2` (ab 16.12. 12:00, Ergebnis an die Gruppe Homepage): neue Vorlagen + Zuordnung,
  Titel, Fuß-Regel, Antworten auf die Rückfragen.
- Meldungsruhe: diesen Bericht stellt die Queue zu; in die Gruppe Homepage geht das Ergebnis des Folgejobs automatisch.
