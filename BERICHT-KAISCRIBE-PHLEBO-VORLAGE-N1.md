# Bericht kaiscribe-phlebo-vorlage-n1 (Fr 11.12.2026) – Phlebographie: Standardbefund aus der CAS-Leistung, KM-Standard, Satz-Bibliothek

Georg (Übung Tag 09.12. RH46): „Gibt es für die Phlebographie schon einen Standardbefund? … es wurde nur der diktierte Text
übernommen“. Nachträge 17:45 (Satz-Bibliothek wie beim Schluckakt) und 17:47 (KM-Standard 50 + 50 ml je Bein).

## Abschluss
Die Phlebographie hat jetzt einen Standardbefund. Die CAS-Leistung bestimmt die Vorlage.
„Phlebographie bds.“ ergibt „Aszendierende Pressphlebographie beider Beine“ mit Abschnitten Rechts und Links und dem Ergebnis je Seite.
„re.“ bzw. „li.“ ergibt den Befund des rechten bzw. linken Beins.
Kontrastmittel nach Ihrem Standard: 50 ml und nach Öffnen 50 ml (je Bein). Ein diktierter Wert oder ein diktiertes Präparat ersetzt das immer. Ohne Diktat steht nur „Kontrastmittel“.
Diktierte Pathologien ersetzen den betroffenen Normalsatz, alles andere bleibt Normaltext.
Die Satz-Bibliothek mit 15 Pathologien stammt aus 4.542 eigenen Phlebo-Befunden. Sie liegt als Vorschlag bereit und ist noch AUS.
Passt das so? Dann schalte ich sie frei.
In Ordi und Übung kommt die neue Version 3.35.10 nach dem Tausch von 3.35.9 (Folgejob, ab 20:15 bzw. am Wochenende).
👉 Georg: Satz-Bibliothek ansehen (docs/phlebo_satzbibliothek_vorschlag.md) und „passt“ oder Änderungen sagen, bis 18.12.

## Ursache RH46
Die Brücken-Zuordnung (ris-mods `katalog/kuerzel_vorlage.tsv`) führt phlebo2, phlebol und phlebor mit „?“, weil der
Leistungskatalog sie mit APPC „Sono“ kennt (Hinweis dort: „Venen-Duplex oder Röntgen-Phlebographie?“). Daraus folgte
`leistung_vorlage` → None, es gab keine Normalvorlage und nur das Diktat. Ein Kürzel `phlebo` gibt es im CAS nicht; das
ist der Ordi-Baustein.

## Was gebaut ist (main 21ee323 = **3.35.10**, enthält 3.35.9)
- **templates.json**
  - `aszendierende_pressphlebographie` (rechtes Bein, Key unverändert): Georgs KM-Standardsatz statt „50 ml Iomeron“.
  - Neu `aszendierende_pressphlebographie_links`.
  - Neu `aszendierende_pressphlebographie_beider_beine`: „je Bein“, „Rechts: …“ / „Links: …“, Ergebnis „Unauffälliger Befund
    rechts./links.“, nummeriert über `nachbearbeiten`.
  - `taught_blocks.json`: Phlebo-Satz auf den neuen Standard nachgezogen.
- **cas_vorlagen.phlebo_vorlage**: Leistungstext „Phlebogra…/Venogra…“ der Beine wird auf die Pressphlebographie der Seite
  abgebildet. Die Seite kommt von der Brücke, sonst aus „bds./re./li.“ im Text. Das gilt auch für Leistungen, die die
  Brücke auf `beinphlebographie` legt (phub/phul/phur). Obere Extremität (PHOL/PHOR, 810) und R806 „pro Extremität“
  (ohne Seite) bleiben unverändert, es wird nichts geraten. `abgleich`: Diktat-Vorlage aus der Phlebo-Familie gegen
  CAS-Phlebo ergibt die CAS-Vorlage (Seite laut CAS). Die Modalität ist jetzt Röntgen statt Sono laut APPC.
- **pipeline**: `<phlebographie>`-Hinweis an die KI nur bei diesen drei Vorlagen (Struktur, Seite, KM; sonst bleibt der
  Prompt bit-gleich). Danach `befund_regeln.phlebo_km`: Die 1. diktierte Menge geht an die erste Applikation, die 2. an
  „nach Öffnen“, „zweimal 60 ml“ an beide. Ein diktiertes Präparat ersetzt „Kontrastmittel“, ein nicht diktiertes wird
  zu „Kontrastmittel“. Logzeile `[PHLEBO]`. Eine Prüfzeile „KM-Menge bitte prüfen“ gibt es nicht (Georg 17:47).
- **detect.py ≡ detect.ts**: „Pressphlebographie links / beider Beine / bds.“ ergibt die passende Vorlage, sonst rechts
  wie bisher. **normalbypass (PY ≡ TS)**: „Phlebographie unauffällig.“ ist ein reiner Normalbefund (Bypass ohne KI).
- **phlebo.py** (neu, `--hidden-import=phlebo`): Satz-Bibliothek, **AKTIV = False**. Erst nach Georgs „passt“ wird sie
  eingeschaltet, dazu kommen ein Regel-Register-Eintrag und der Feinschliff N2 (siehe unten).
- **Regel-Register**: `phlebo-vorlage-cas`, `phlebo-km-standard` (Quelle Georg 11.12.2026, Pflicht-IDs).
- **Gate** `tests/offline/test_phlebo_vorlage.py` (in test.yml) mit 53 Prüfungen:
  - Vorlagen, CAS-Abbildung und Erkennung.
  - Fixture phlebo2 bds. normal: ganze EXE-Kette, Bypass, beide Seiten, Ergebnis 1./2. je Seite.
  - Fixture phlebo re. mit Befund: KI-Attrappe, KM 80 ml Iomeron + 20 ml, Saphena-Satz ersetzt.
  - Bibliothek aus bzw. testweise an.
  - Dazu neue Fälle in detect_fixtures und normal_bypass_tests sowie Abnahme-Fälle **P1/P2** in `tools/buero/abend_abnahme.py`.

## Belege
- Alle 93 test.yml-Python-Gates grün (Hetzner, venv mit tkinter) vor und nach dem Rebase auf 3.35.9. Ebenso grün:
  pipeline_test.mjs 101/101, uebung_test.mjs 79/79, tsc und eslint für die geänderten TS-Dateien.
- Echte KI (Sonnet 5.5 über tools/testkosten.py, Testkonto) mit 4 Aufrufen für 0,13 $:
  - bds. mit 3 Pathologien links: Rechts normal; links Thrombose, Magna und Cockett ersetzen bzw. ergänzen; Ergebnis
    1.–4. je Seite.
  - re. mit „80 ml Iomeron … 20 ml“: KM übernommen, Magna-Satz ersetzt, Ergebnis mit Stadium III.
  - Ausgaben: `~/cj/work/kaiscribe-phlebo-vorlage-n1/live.json`, `live_c.json`.
- EXE 3.35.10: build-exe.yml Run 48837181565 grün, Release 3.35.10, KaiScribe.exe/rakscribe26.exe 57.084.491 Bytes,
  SHA256 `506410fe1122e1ed3e59a056e363c7e237237747b9092b8074f239207bc89338`. „Latest“ auf 3.35.8 zurückgesetzt (wie bei
  3.35.9). Windows-UI-Test Run 48837668432 lief beim Abschluss noch; der Folgejob prüft ihn vor dem Tausch.

## CAS-Auswertung (nur SELECT als rakauto auf der Automaten-VM, maskiert, nur Zahlen nach außen)
- Phlebo-Kürzel: phlebo2 1.347×, phlebol 1.163×, phlebor 1.095× (2010–2026); phub/phul/phur 946× (2002–2010);
  phob/phol/phor 63× (2002–2005); R806/811/810 sind Abrechnungsposten (`l`).
- Die Satz-Bibliothek ist mit Wortlaut, Häufigkeit und Quelle beschrieben in `docs/phlebo_satzbibliothek_vorschlag.md`.
  Dort stehen auch die KM-Widersprüche (50/60/100 ml, 50+40, Iomeron/Optiray) und der Beispielbefund mit 3 Pathologien.
- Skripte und Rohzählungen: `~/cj/work/kaiscribe-phlebo-vorlage-n1/` (sammeln_phlebo.py, voll.json, kat*.txt, p1.json),
  VM `C:\RaK\tmp\phlebo_pv\`.

## Punkt 4: weitere CAS-Leistungen ohne Vorlage (letzte 12 Monate, 201 Kürzel, nur lesend)
Mit der Brücken-Zuordnung (ris-mods main) laufen 164 Kürzel auf eine Vorlage, 6 sind Abrechnungsposten, **31 ergeben
None**. Davon sind die Phlebo-Kürzel jetzt behoben (phlebo2 106×, phlebor 41×, phlebol 37×). Nicht abgebildet, weil keine
1:1-Vorlage da ist oder die Frage offen ist (Kürzel, Text, Anzahl):

| Kürzel | Text | n |
|---|---|---|
| usob | Sonographie des Oberbauchs (min. 4 Organe) | 520 |
| dxaneu | Fettmessung | 170 (DEXA, KaiScribe absichtlich nie) |
| abd | Abdomen-Leeraufnahme | 95 (Stand oder Liegen?) |
| volokneu / volukneu | Digit. Volumentomographie Ober-/Unterkiefer | 94 / 58 |
| FDVPriv | Farbduplex. Varizen | 82 |
| kahn | Navicularserie nach Trauma | 73 |
| dxfneu | Knochendichtemessung inkl. Fettmessung | 60 (DEXA) |
| usobn | Sono Oberbauch + Nieren Retrop. | 55 |
| fdexa / fdexa2 | Farbduplex Extremitäten-Arterien (bds.) | 50 / 16 |
| usaort | Sono Aorta | 30 |
| vol2 / vol2neu | DVT Ober-Unterkiefer | 23 / 13 |
| usbot50 / usbot100 | US-gezielte Botulinumtoxin-Injektion | 22 / 6 |
| usubf / usubm / usub / usubfn / usubmn | Sono Unterbauch (w./m./+Nieren) | 19 / 10 / 8 / 4 / 1 |
| präp | Präparatradiographie | 15 |
| wsabschn | Einzelne Wirbelsäulenabschnitte | 10 |
| pa2 / pa | Patella axial bds./einseitig | 5 / 2 |
| usinter | ultraschallgezielte Intervention | 4 |
| fernneu | Fernröntgen | 2 |
| ws | Wirbelsäule geteilte Aufnahmen | 1 |

Offensichtliche 1:1-Fälle sind **volokneu→dvt_oberkiefer, volukneu→dvt_unterkiefer, fernneu→schädelfernröntgen,
FDVPriv→varizensonografie und kahn→naviculareserie**. Sie gehören in die Brücken-Zuordnung (ris-mods
`kuerzel_vorlage.tsv`, „neu“-Kürzel fehlen dort ganz) und nicht in KaiScribe (öffentliches Repo ohne Praxis-Kürzel). Ich
habe sie nicht ungefragt abgebildet, weil das einen Brücken-Tausch bräuchte und ich nicht weiß, ob DVT überhaupt mit
KaiScribe befundet wird. Das steht als Vorschlag auf der Kanban-Karte.

## Offen / Grenzen
- **Internet**: In diesem Lauf war die Websuche gesperrt. Die Internet-Teile der Bibliothek stammen deshalb aus Fachwissen
  (Hach-Stadien, Thrombose-Zeichen, May-Thurner, Kistner) und sind mit AWMF- und Radiopaedia-Links zur Kontrolle versehen,
  die nicht live geprüft wurden. Der eigene Wortlaut trägt die Bibliothek.
- **Bibliothek beim Einschalten**: In der Probe fiel bei „Thrombose V. poplitea“ links der Femoralis-Normalteil weg.
  Beim Einschalten wird N2 in einen Poplitea- und einen Femoralis-Satz getrennt, dazu kommt ein Wächter.
- **Ordi-Bausteine** phlebo/phlebou/phlebo2uk/„Phlebo Standardsatz“ sind unverändert (alter KM-Wortlaut, wenn per Name
  aufgerufen). Ob sie umgestellt werden, entscheidet Georg.
- `phlebo_km` gilt nur in der EXE-Kette (Ordi und Übung ≥ 3.35.8). Die alte Web-Kette (≤ 3.35.7) kennt sie nicht.
- Eine einzelne diktierte Menge („100 ml“) ersetzt nur die erste Applikation. „Nach Öffnen 50 ml“ bleibt als Standard
  stehen, weil Georg „50 + 50, Abweichendes ändern“ gesagt hat.
- Einspielen, Abnahme 451898 (P1/P2 + Regression) und die Übung RH46 erledigt der Folgejob
  `kaiscribe-phlebo-vorlage-n1-einspielen` (Brief `FOLGEJOB-KAISCRIBE-PHLEBO-VORLAGE-N1-EINSPIELEN.md`), der nach dem
  3.35.9-Einspielen läuft.
