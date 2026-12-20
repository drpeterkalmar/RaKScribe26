# kaiscribe-uebung-korrekturen-20261220-rh9-analyse – mm/cm, Seite bei seitenlosen Leistungen, BI-RADS-Stand (So 20.12.2026, Hetzner)

Ich habe nur gelesen und einen Bericht geschrieben. Code, Regeln, CAS, Plaza und X: sind unverändert. Für die CAS-Daten gab es nur SELECTs (READ ONLY, ROLLBACK) als
rakauto auf der Automaten-VM. Bei der Plaza gab es nur C-FIND auf Serienebene, kein C-MOVE/C-GET/C-STORE und keinen Bildabruf. Vom
Hetzner kamen nur Zähler, Seitenklassen und Hash-IDs zurück, kein Befundtext und keine Patientendaten. Die Skripte und Rohzähler
liegen in `~/cj/work/kaiscribe-uebung-korrekturen-20261220-rh9-analyse/`. Die VM-Ordner und VM-Aufgaben sind wieder gelöscht.

## 1. mm oder cm (Nachtrag 6.2)

**Quelle:** maskierte Wortlaut-Jahresauswertung (CAS, fertige Befunde), nur 2026 (1.1.–11.12.2026): **33.964 Befunde**
(kp 12.804, rg 10.743, Vertreter 10.417). Gezählt wurde jede Maßangabe „Zahl (x Zahl) mm|cm“. Die Kategorie kommt aus dem Satz,
der die Angabe enthält (`bin/mmcm.py`, Ergebnis `mmcm.txt`).

| Bereich | mm | cm | mm-Anteil | kp | rg | Vertreter |
|---|---:|---:|---:|---:|---:|---:|
| Gelenkspalt/Abstand/Länge/Stufe | 4226 | 291 | 94 % | 99 % | 99 % | 71 % |
| Läsion/Herd/Zyste (ohne Mamma) | 2336 | 964 | 71 % | 79 % | 91 % | 50 % |
| Mamma-Herde (Mammo/Mamma-Sono) | 2140 | 409 | 84 % | 90 % | 95 % | 65 % |
| Lymphknoten | 852 | 125 | 87 % | 99 % | 98 % | 69 % |
| Gefäße (Durchmesser, IMT, Stenose) | 1604 | 112 | 94 % | 97 % | 92 % | 91 % |
| Sehne/Bursa/Erguss/Weichteil | 1527 | 116 | 93 % | 91 % | 98 % | 76 % |
| Knochen/Osteophyt/Sporn | 804 | 79 | 91 % | 98 % | 93 % | 82 % |
| **Organgröße Leber/Milz/Niere** | 46 | 400 | **10 %** | 17 % | 17 % | 6 % |
| Organ sonst. (SD, Prostata, Uterus, Ovar, Gallenblase) | 709 | 530 | 57 % | 84 % | 80 % | 40 % |
| **Lage-/Abstandsangabe zu Landmarke** (Perforans „16 cm distal …“, Mamille, Körpergröße) | 1133 | 1226 | **48 %** | 45 % | 51 % | 51 % |

- Je Arzt über alles: kp 85 % mm, rg 89 % mm, Vertreter 63 % mm. Je Art: Röntgen 92 %, Mamma-Sono 86 %, Mammo 81 %,
  Gefäß-Duplex/Phlebo 69 %, sonstige Sono 63 %.
- Befunde mit mm **und** cm im selben Text: 811 von 12.196 Befunden mit Maßangabe (6,6 %; kp 259, rg 164, Vertreter 388). Das ist
  die Menge, die das geplante Einheiten-Gate (rh9-n2 Punkt 3) anfassen würde. Viele davon sind Lageangaben in cm neben einer
  Größe in mm. Diese gehören nicht umgerechnet, siehe Empfehlung.
- Grenzen: Die Kategorien kommen aus Stichwörtern (Stichprobe geprüft, nicht jede Zeile). „sonstige“ (3608 mm / 568 cm) ist
  nicht zugeordnet.

**Literatur.** Die Websuche war in diesem Lauf nicht freigegeben. Die Angaben unten stammen deshalb aus Fachwissen. Die
Quellen sind genannt, aber online nicht nachgeprüft. Vor einer Regel bitte die mit ⚠ markierten nachlesen.
- Fleischner Society 2017 (MacMahon et al., Radiology 2017;284:228–243; Bankier et al., Radiology 2017;285:584–600):
  Lungenrundherde in **mm**, Mittel aus langem und kurzem Durchmesser, auf ganze mm gerundet.
- LI-RADS v2018 (ACR): Größe einer Beobachtung in **mm**, Schwellen 10/20 mm.
- ACR TI-RADS (Tessler et al., JACR 2017;14:587–595): Schwellen in **cm** (z. B. 1,5/2,5 cm). EU-TIRADS (Russ et al., Eur
  Thyroid J 2017): **mm** (10/15/20 mm).
- RECIST 1.1 (Eisenhauer et al., Eur J Cancer 2009;45:228–247): Messungen in **mm**, Lymphknoten Kurzachse ≥ 15 mm Ziel, < 10 mm normal.
- ACR BI-RADS Atlas, 5. Aufl. 2013: Herd in 2–3 Durchmessern mit Lage (Seite, Uhrzeit, Abstand zur Mamille). ⚠ Ob eine
  Einheit vorgeschrieben ist, ist nicht gesichert. Die Abstandsangabe zur Mamille ist üblich in cm.
- ESR-Papiere zur strukturierten Befundung (Insights Imaging 2018/2023) und RSNA RadReport-Vorlagen: einheitliche Einheiten
  innerhalb eines Befunds, Vorlagen meist mm. ⚠ Eine feste Vorgabe „nur mm“ ist dort nicht belegt.
- SI/ISO 80000: mm und cm sind beide zulässig. In der Medizin sind mm (Größe) und cm (Organlänge, Lage) üblich.
- Lehrbücher Sonographie (z. B. Schmidt/Görg, Kursbuch Ultraschall; Seitz/Kubale): Organgrößen in **cm** (Leber MCL,
  Milz „4-7-11 cm“, Niere 10–12 cm). Aorta: Leitlinien (ESVS 2024) in **mm** (Aneurysma ≥ 30 mm, OP-Schwelle 55 mm).

**Empfehlung zur Entscheidung durch Georg:**
1. Herde, Zysten, Knoten, Mamma-Herde und Lymphknoten **in mm**. So arbeiten kp und rg schon (≥ 90 %). Fleischner, LI-RADS,
   EU-TIRADS und RECIST rechnen ebenfalls in mm.
2. Gelenkspalt, Abstände, Stufen, Osteophyten, Sehnen- und Bursadicke **in mm**. Das ist heute schon 99 % bei kp/rg.
3. Gefäße (Durchmesser, IMT, Aneurysma) **in mm**, wie in der ESVS-Leitlinie.
4. Organlängen Leber, Milz, Niere, Uterus **in cm**, mit einer Nachkommastelle. Das ist Lehrbuch-Standard, und heute stehen
   90 % in cm. Hier nicht umrechnen.
5. Lageangaben zu einer Landmarke („16 cm distal des Kniegelenkspalts“, „3 cm von der Mamille“), Körpergröße und
   Beinlänge **in cm** lassen. Das ist eine andere Größe als die Läsionsgröße.
6. Das Einheiten-Gate (rh9-n2 Punkt 3) sollte nur Größen der Gruppen 1–3 von cm auf mm umrechnen, nie Organlängen (4) oder
   Lageangaben (5). Sonst würde es in rund 40 % der Mischbefunde falsch umrechnen (Schätzung aus den Kategorien).
7. TI-RADS: Wenn wir ACR-TI-RADS schreiben, die Schwellen auch dort in mm angeben (15/25 mm). Eine Einheit im ganzen Befund ist
   wichtiger als die Lehrbuch-Einheit.

## 2. Seite bei seitenlosen Leistungen (Nachtrag 14)

**(1) Häufigkeit 2026 (1.1.–20.12., Besuche je Kürzel, CAS):**

| Kürzel | Text CAS | Jan | Feb | Mär | Apr | Mai | Jun | Jul | Aug | Sep | Okt | Nov | Dez | Summe |
|---|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| usbewapp | Sono Bewegungsapparat | 95 | 74 | 107 | 83 | 80 | 100 | 125 | 68 | 104 | 103 | 104 | 50 | 1093 |
| fdexv | Farbduplex Extremitäten Venen | 40 | 47 | 50 | 48 | 47 | 47 | 51 | 46 | 61 | 54 | 46 | 27 | 564 |
| usschult | Sono Schulter | 52 | 42 | 47 | 52 | 25 | 52 | 42 | 35 | 50 | 56 | 40 | 28 | 521 |
| **hüop** | Hüftgelenk bei Endoprothese | 46 | 32 | 44 | 41 | 36 | 41 | 33 | 23 | 41 | 36 | 39 | 25 | **437** |
| uex1 | Untere Extremität Ganzaufnahme 1 | 28 | 23 | 20 | 16 | 17 | 32 | 21 | 20 | 28 | 17 | 38 | 17 | 277 |
| usknie | Sono Knie | 7 | 11 | 11 | 10 | 8 | 8 | 17 | 14 | 21 | 11 | 14 | 8 | 140 |
| patdef1 | Defilee Patella einseitig | 12 | 9 | 9 | 11 | 8 | 12 | 8 | 13 | 12 | 8 | 16 | 4 | 122 |
| kahn | Navicularserie | 5 | 5 | 6 | 8 | 5 | 4 | 8 | 6 | 10 | 5 | 7 | 5 | 74 |
| usachill | Sono Achillessehne | 6 | 2 | 8 | 2 | 3 | 8 | 7 | 9 | 8 | 13 | 4 | 3 | 73 |
| usellb | Sono Ellbogen | 3 | 5 | 8 | 9 | 4 | 4 | 10 | 8 | 2 | 3 | 4 | 2 | 62 |
| fdexa | Farbduplex Extremitäten Arterien | 4 | 3 | 1 | 3 | 3 | 7 | 5 | 3 | 4 | 1 | 9 | 6 | 49 |
| usferse | Sono Ferse | 2 | 1 | 0 | 7 | 0 | 1 | 0 | 1 | 2 | 1 | 2 | 0 | 17 |
| fing+ / patdef | Finger mehrere / Defilee Knie | | | | | | | | | | | | | 6 / 5 |

`hü` („Hüften“) gibt es im Katalog, sie ist aber ausgeblendet und wurde 2026 nie verwendet. Zusammen sind es 3.326 Besuche mit
3.441 seitenlosen Leistungen. hüop allein sind etwa 36 im Monat.

**(2) Trefferquote der automatischen Quellen.** Als Wahrheit gilt die Seite im fertigen Befund: Überschrift bzw. erste
Befundzeile, sonst Ergebnis, sonst Befundsätze, die die Region nennen. 3.299 Fälle haben eine eindeutige Seite (r/l/beidseits).
Bei hüop ist die Wahrheit unschärfer: 96× beidseits und 26× gemischt, weil Becken bzw. Gegenseite mitbefundet werden.

| Quelle | liefert Seite | richtig | Quote |
|---|---:|---:|---:|
| **Andere Leistung derselben Region im selben Besuch** (z. B. usschult + schultr) | 915 / 3299 | 873 | **95,4 %** |
| – davon usschult | 395 / 515 | 392 | **99,2 %** |
| – usknie / usellb / usachill | 80/138 · 32/59 · 15/71 | 78 · 32 · 15 | 97,5 · 100 · 100 % |
| – uex1 / kahn / patdef1 | 213/269 · 37/71 · 99/117 | 203 · 35 · 90 | 95,3 · 94,6 · 90,9 % |
| – hüop | 19 / 407 | 4 | 21 % (meist hü2/bühü dabei = „beidseits“) |
| Frühere Leistung derselben Region mit Seite (alle Jahre) | 520 / 3299 | 288 | 55 % |
| Vorbefund Hüfte: Seite in TEP-Sätzen (nur hüop) | 68 / 355 | 33 | 49 % |
| Kette hüop: andere Leistung → Vor-TEP → frühere Leistung | 214 / 407 | 110 | 51 % |
| CAS-Infobox (Zuweisung/Info) | 73 / 3299 | 26 | 36 % (fdexv 21 %) |
| CAS-Felder LEISTUNG.REGION/ANMERKUNG/NAME/ANAMNESE | 0 | – | 2026 leer |
| eKOS-Zuweisung (EKOSLEISTUNG.SEITE) | 0 | – | Tabellen leer, eKOS nicht im Einsatz |
| Plaza SeriesDescription „… R/L“ (nur messen, ab 1.9.) | 154 / 1102 | 136 | 88 % (uex1 87 %, hüop 86 %, patdef1 96 %) |
| Plaza DICOM Laterality (0020,0060) | 0 / 1102 | – | nie gesetzt |
| IB-Lab-HIPPO | – | – | 95 von 140 hüop-Studien haben HIPPO-Serien, ohne Seite; HIPPO misst beide Hüften. Den Berichtsinhalt lesen hieße Bilder abrufen (verboten), deshalb nicht gemessen |
| Senf-Vorschlag | – | – | nicht gemessen. Senf nimmt die Seite aus Diktat/CAS, als eigene Quelle wäre das zirkulär (nur Hinweis) |

Keine Quelle erreicht über alle Leistungen ≥ 99 %. Nur „andere Leistung derselben Region im Besuch“ kommt bei Sono Schulter
(99,2 %) heran, bei Ellbogen- und Achilles-Sono zeigen kleine Zahlen 100 %. Für **hüop gibt es keine brauchbare automatische
Quelle** (≤ 51 %). Vorbefunde und frühere Leistungen sind gefährlich, weil viele Patientinnen und Patienten beidseits operiert
sind oder die Gegenseite kontrolliert wird.

**(3) MTD-Weg (CAS lesend geprüft):**
- Im Katalog gibt es **hüpl / hüpr / hüpb** („Hüfte li./re./bds. Endoprothese“), in denselben Kassenkatalogen wie hüop
  (KAT 50/70/150/440/590/620/800). Sie sind aber **ausgeblendet** (HIDEVERGUTUNG = J) und fehlen in den Katalogen 600/810/820,
  die hüop ab 2011/2016 hat. 2026 wurden sie nie verwendet.
- Für ELGA trägt die APPC-Zuordnung die Seite: hüop = Lateralität **0 „unbestimmt“**, hüpl = 2 links, hüpr = 1 rechts, hül/hür
  ebenso. Auch usschult, usknie, uex1, kahn und patdef1 gehen heute als „unbestimmt“ an ELGA.
- Ein eigenes Seitenfeld je Leistung gibt es im CAS-Ablauf nicht. LEISTUNG.REGION/ANMERKUNG sind 2026 überall leer, eKOS
  (mit Feld SEITE) ist nicht im Einsatz.
- Weg für die RT: hüpl/hüpr wieder einblenden (Vergütungs-Stammdaten, HIDEVERGUTUNG = N). Dann wählt die RT beim Anlegen
  statt hüop gleich hüpl oder hüpr. Das kostet keinen Klick mehr, nur ein anderes Kürzel, weil das Kürzel ohnehin eingetippt
  bzw. gewählt wird. Ein nachträglicher Tausch kostet etwa 3–4 Klicks (Leistung löschen, neue anlegen). Der Klick-Wert ist
  geschätzt und nicht am CAS gemessen.
- **Tarif offen:** Die Preisspalten in VERGUTUNG (HONORAREUR/GESAMTEUR/BEWPKT) sind für alle Hüft-Kürzel leer. Der Preis
  kommt aus einer anderen Tabelle oder vom Katalog. Ob hüpl/hüpr gleich vergütet werden wie hüop und ob sie für die Kataloge
  600/810/820 gültig sind, muss die Abrechnung bzw. Peter prüfen, bevor man sie einblendet.

**(4) Empfehlung (Entscheidung Georg/Peter):**
1. Harte Regel nur dort, wo eine Quelle ≥ 99 % hat: **„Seite aus einer anderen Leistung derselben Region im Besuch“ für
   usschult.** Bei usknie, usellb und usachill geht es auch, wenn man knapp unter 99 % bzw. kleine Zahlen hinnimmt. Sonst
   bleibt es eine Prüfzeile.
2. Wenn diese Quelle fehlt, gilt: Seite aus dem Diktat, sonst Titel ohne Seite + rote Prüfzeile „Seite fehlt“ (rh9-n2 Punkt 8).
   Nie aus Vorbefund, früherer Leistung, HIPPO oder DICOM.
3. **hüop: MTD-Pflicht statt Automatik.** hüpl/hüpr einblenden (nach Tarif-Prüfung) und die RT wählt die Seite beim Anlegen.
   Das bringt die Seite auch korrekt nach ELGA (APPC). Bis dahin: Prüfzeile.
4. uex1, kahn und patdef1 (95/95/91 %) nur als Vorschlag in der Prüfzeile („laut Leistung … rechts?“), nicht automatisch.
5. fdexv und usbewapp (zusammen 1.657 im Jahr) haben gar keine verwertbare Quelle. Hier nur Diktat, sonst Prüfzeile.
6. Plaza-Serienbeschreibung („Ganzbein einzel R“) wäre mit 88 % die zweitbeste Quelle. Laut Auftrag n2 kommt die Seite aber
   nie aus Bildern/DICOM. Sie bleibt hier deshalb nur ein Messwert.

## 3. BI-RADS-Fenster vorbelegen (Nachtrag 9B) – nur Stand

- **Schalter `X:\KaiScribe\Bruecke\birads_vorbelegen.txt` = `kp` + `rg`, geändert am 20.12.2026 um 09:49.** Es gibt eine
  Sicherung `.bak-202612200949` mit nur `kp`. Gesetzt hat das das Arbeitsskript `brg_ein.py` des Vorlaufs
  birads-vorbelegen-rg-frei-n1 (`~/cj/work/birads-vorbelegen-rg-frei-n1/vm/brg_ein.*`, 09:49), **vier Minuten nach** dessen
  Bericht (09:45: „Gate rot, rg NICHT eingeschaltet“). Bericht und Schalter widersprechen sich. Ich habe laut Auftrag nichts
  geändert. Die Entscheidung liegt auf Karte #875, eine Notiz steht auf #718.
- `birads_auto_ok.txt` fehlt (aus), kein Notschalter. Auf X: liegen weiter Brücke 2.5.46 und birads_vorbelegen 1.0.1 ohne
  SpeechMagic-Weg (#850).
- **Auslösungen seit 18.12.:** 27× „Text für BI-RADS abgelegt, Vorbelegung gestartet“ am 18.12. in `rakscribe.log`, danach
  keine (19./20.12. kein Ordi-Tag). **Wirksam: 0.** `birads_CASWS14.jsonl` hat seit 12.12. keinen Eintrag, kein
  `bruecke_<PC>.log` hat eine `[birads]`-Zeile seit 18.12.
- **Live-Fehlbelegungen (vorbelegt ↔ gesetzt):** keine messbar, weil nichts vorbelegt wurde. Praktisch wirkt der rg-Eintrag
  heute also nicht für SM-Diktate. Nach dem Brücken-Tausch #850 würde er wirken.
- **219-Fälle-Nachlauf** (aus dem Vorlauf, nicht neu gerechnet): alle seit 05.12. 262 Fenster, 1 Fehlbelegung (rg). kp seit 05.12.:
  121 Fenster, 0 Fehlbelegungen. rg seit 01.11.: 386 Fenster, **3 Fehlbelegungen** (Wert im Fenster ≠ eigener Diktatwert).
  Das Gate für rg ist rot.
- Zweitbefunder-Fenster: nicht angefasst.

## Kanban
- **#875** (neu, Spalte peter, Grund arzt, für Peter + Georg, Frist 23.12.): drei Entscheidungen, nämlich mm/cm je Bereich,
  Seiten-Regel/MTD-Pflicht hüop und den rg-Schalter so lassen oder zurücknehmen.
- #718: Notiz zum Schalter-Widerspruch und zu 0 wirksamen Vorbelegungen.

## Arbeitsdateien (Hetzner)
`~/cj/work/kaiscribe-uebung-korrekturen-20261220-rh9-analyse/`: `bin/mmcm.py` + `mmcm.txt/json` (mm/cm),
`bin/seite_ausw.py` + `seite.txt` (Seite), `vm/sa_kuerzel.py` (Kürzel/Monat/Vergütung), `vm/sa_seite.py` + `vm/sa_vor.py`
(Seite je Quelle, Plaza C-FIND), `vm/sa_mtd.py`, `vm/sa_feld.py`, `vm/sa_appc.py` (Seitenfelder/Kataloge/APPC),
`vm/sa_birads.py` (Schalter/Protokolle), `vm_lauf.sh`. Die `.aus`-Dateien enthalten nur Hash-IDs, Kürzel und Seitenklassen.

## Offen
- Die Literatur ist nicht online nachgeprüft, weil die Websuche nicht freigegeben war. Die ⚠-Punkte (BI-RADS-Einheit,
  ESR „nur mm“) vor einer Regel nachlesen.
- Tarif hüpl/hüpr vs. hüop (Preis-Tabelle, Kataloge 600/810/820) ist nicht geklärt.
- Die Wahrheit „Seite im Befund“ ist automatisch gelesen. Die Fehlerfälle der 95-%-Quellen sind nicht einzeln angesehen, ein
  Teil davon dürfte an der Wahrheit liegen (Gegenseite mitbeschrieben).

## Abschluss
- mm/cm 2026 (34.000 Befunde): Herde, Lymphknoten, Gelenkspalt und Gefäße schreiben kp und rg schon zu 90–99 % in mm. Organlängen (Leber, Milz, Niere) stehen zu 90 % in cm, Lageangaben („16 cm oberhalb …“) halb/halb.
- Vorschlag: mm für alle Größen, cm nur für Organlängen und Lageangaben. Das Umrechnen soll diese beiden nie anfassen.
- Seite: 3.326 Besuche 2026 mit Leistung ohne Seite, davon 437 hüop (Hüfte mit Prothese, etwa 36 im Monat).
- Nur „Seite aus einer zweiten Leistung derselben Region im Besuch“ ist verlässlich (Schulter-Sono 99 %, gesamt 95 %). Für hüop ist keine Quelle besser als 51 %.
- Vorschlag hüop: Die RT wählt die Seite beim Anlegen. Die Kürzel hüpl/hüpr gibt es im CAS, sie sind nur ausgeblendet. Vorher den Tarif prüfen.
- BI-RADS: Der Schalter enthält seit heute 09:49 auch rg, obwohl laut Bericht nicht eingeschaltet. Bisher wirkt er nicht (0 Vorbelegungen seit 18.12.).
- 👉 Peter + Georg: mm/cm-Regel, Seiten-Regel für hüop und BI-RADS-Schalter für rg entscheiden (Karte #875), bis 23.12.
