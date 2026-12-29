# Schluckakt/Ösophagus: Satz-Bibliothek für krankhafte Befunde (von Georg freigegeben am 29.12.2026)

Stand 11.12.2026, Job kaiscribe-schluckakt-pathobausteine-n1. Freigabe Georg 29.12.2026 („passt, freischalten“), eingebaut im Job kaiscribe-schluckakt-frei-n1: **aktiv** (`schluckakt_saetze.json`: `"aktiv": true`).

## Wie es funktioniert (Georg 11.12.: „keinen Textbaustein pro Krankheitsbild … mehrere Pathologien in einen Befund … Grundstruktur bleibt“)
- Die Grundstruktur bleibt die Normalvorlage der Leistung: Videokinematographie, Video-Schluckakt (digitale Fluoroskopie), Schluckakt oder Ösophagus-Breischluck.
- Jede diktierte Pathologie **ersetzt genau ihren Normalsatz**. Beispiel: Die Achalasie ersetzt den Peristaltik-Satz, der Reflux den Reflux-Satz.
- Steht im Normaltext kein Satz dafür, wird die Pathologie **nach dem passenden Normalsatz eingefügt**. Beispiel: Zenker kommt nach den Sphincter-Satz, Hiatushernie nach den Oesophagus-Satz.
- Diktierte Pathologien kommen alle in den Befund. Das Ergebnis ist ab 2 Punkten nummeriert und nach Bedeutung geordnet.
- Grad, Größe, Seite, Höhe und Rosenbek-Score werden nur übernommen, wenn sie diktiert sind. KaiScribe verschärft nichts.
- Verneintes zählt nicht, z. B. „keine Aspiration, jedoch Penetration“.
- Unklares bekommt eine rote Prüfzeile, z. B. ein Divertikel ohne Lage.
- Quelle der Wortlaute: 9.905 eigene Befunde aus CAS (2002–2026, nur gelesen, maskiert gezählt). Davon kp 926, rg 254, Vorgänger po 3.274 und uk 3.552, ohne Kürzel 1.736, andere 163.
- Wo eigene Befunde fehlen, steht ein Internet-Vorschlag mit Quelle (gekennzeichnet).

## Bibliothek: je Pathologie der Wortlaut
Schreibweise: `⟨…⟩` = nur wenn diktiert. Quelle mit Häufigkeit n und Kürzel (kp = Peter, rg = Georg, po/uk = frühere Befunder).

| Pathologie | Befundsatz (ersetzt/nach) | Ergebnis | Quelle |
|---|---|---|---|
| Achalasie | ersetzt Peristaltik-Satz (Oesophagus-Normalsatz entfällt): „Bild einer ⟨Grad⟩ Achalasie ⟨mit Dilatation des Oesophagus auf bis zu [Größe]⟩⟨, gehemmter Relaxation des oesophagogastralen Sphincters⟩⟨, glatter, spitz zulaufender Engstellung des oesophagogastralen Übergangs („Vogelschnabel“)⟩⟨, Kontrastmittel-Pooling im Oesophagus⟩.“ | „⟨Grad⟩ Achalasie.“ | rg „Mäßiggradige Achalasie.“, rg „Bild einer … Achalasie mit Dilatation des Oesophagus …“; uk 9× „Befund spricht für Achalasie.“ · Vogelschnabel/Pooling: Internet (Radiopaedia) |
| Aspiration | nach Epiglottis-Satz: „⟨Grad⟩ ⟨prä-/intra-/postdeglutitive⟩ Aspiration von Kontrastmittel in die Trachea ⟨ohne adäquaten Hustenreiz⟩ ⟨(Rosenbek Score [n])⟩.“ | „⟨Geringe⟩ ⟨postdeglutitive⟩ Aspiration ⟨(Rosenbek Score [n])⟩.“ | kp 4× „Geringe postdeglutitive Aspiration (Rosenbek Score [Zahl]).“, kp 4× „Geringe intradeglutitive Aspiration (Rosenbek Score [Zahl]).“, kp 3× „Intradeglutitive Aspiration geringer Kontrastmittelmengen in die Trachea.“; rg „… ohne adäquaten Hustenreiz“ |
| Penetration | nach Epiglottis-Satz: „⟨Grad⟩ ⟨intradeglutitive⟩ Penetration von Kontrastmittel in den supraglottischen Larynx ⟨(Rosenbek Score [n])⟩.“ | „⟨Geringe⟩ ⟨intradeglutitive⟩ Penetration in den supraglottischen Larynx ⟨…⟩.“ | po 6×/5× „Geringe intradeglutitive Kontrastmittelpenetration in den supraglottischen Larynx.“; rg „Penetration … ohne adäquaten Hustenreiz“ |
| Zenker-Divertikel | nach Sphincter-Satz: „Es zeigt sich ein ⟨kleines⟩ Zenker'sches Divertikel ⟨mit [Größe]⟩ ⟨mit Kontrastmittelretention⟩ ⟨mit Spontanentleerung⟩.“ | „⟨Kleines⟩ Zenker'sches Divertikel ⟨mit [Größe]⟩.“ | kp 12× (gesamt 18×) „Kleines Zenker'sches Divertikel.“; kp „Es zeigt sich ein [Größe] mm großes Zenker'sches Divertikel.“; rg „Kleiner Zenker-Divertikel mit [Größe] mm.“ |
| Sphincter-Öffnungsstörung / Dyskinesie | ersetzt Sphincter-Satz: „Der pharyngooesophageale Sphincter öffnet ⟨Grad⟩ verzögert ⟨und inkomplett⟩.“ bzw. „⟨Grad⟩ Dyskinesie des pharyngooesophagealen Sphincters.“ | „⟨Grad⟩ Dyskinesie des pharyngooesophagealen Sphincters ⟨(verzögerte Öffnung)⟩.“ (nur wenn „Dyskinesie“ diktiert, sonst „Verzögerte ⟨und inkomplette⟩ Öffnung …“) | uk 35× „… öffnet verzögert und inkomplett.“; rg 2× „… öffnet deutlich zeitverzögert und nicht vollständig.“; rg „Geringgradige/Mäßiggradige Dyskinesie des pharyngooesophagealen Sphincters.“ |
| Krikopharyngeus-Impression | nach Sphincter-Satz: „⟨Grad⟩ Impression der Oesophagushinterwand durch den Musculus cricopharyngeus („cricopharyngeal bar“) ⟨auf Höhe [C5/C6]⟩.“ | „⟨Grad⟩ krikopharyngeale Impression („cricopharyngeal bar“).“ | po 5× „Relativ tiefe Impression durch den oberen Oesophagussphincter.“ (kp/rg 0) · Internet: Radiopaedia |
| Retention Valleculae / Recessus piriformes | nach Sphincter-Satz: „⟨Grad⟩ Kontrastmittelretention ⟨in den Valleculae⟩ ⟨und im Recessus piriformis [Seite]⟩.“ | gleich | rg „Geringe Kontrastmittelretention in den Valleculae.“, rg „Kontrastmittelretention in den Valleculae und im Recessus piriformis beidseits.“ |
| Orale Boluskontrolle | ersetzt Oral-Satz: „Die orale Boluskontrolle ⟨Grad⟩ vermindert.“ | „⟨Etwas⟩ verminderte orale Boluskontrolle.“ | rg „Die orale Boluskontrolle vermindert.“, rg „Etwas reduzierte orale Boluskontrolle.“ |
| Leaking | nach Oral-Satz: „⟨Geringgradiges⟩ Kontrastmittel-Leaking in den Pharynx vor Auslösung des Schluckaktes.“ | „⟨Geringgradiges⟩ orales Kontrastmittel-Leaking.“ | rg „Geringgradiges Kontrastmittel-Leaking vor Auslösung des willkürlichen Schluckaktes.“; andere 3× „Geringgradiges orales Leaking.“ |
| Verzögerte Schluckauslösung | nach Oral-Satz: „⟨Deutlich⟩ zeitverzögerte Auslösung des willkürlichen Schluckaktes.“ | gleich | rg Befund und Ergebnis wörtlich; uk 3× „Die Triggerung etwas verzögert.“ |
| Hebung Hyoid/Larynx | ersetzt Hyoid-Satz: „Die Hebung von Hyoid und Larynx ⟨etwas⟩ eingeschränkt.“ | „⟨Etwas⟩ eingeschränkte Hebung von Hyoid und Larynx.“ | uk 9× wörtlich, uk 3× „… etwas eingeschränkt.“ |
| Epiglottis-Kippung | ersetzt Epiglottis-Satz: „Asymmetrische / ⟨Gering⟩ zeitverzögerte / Verminderte Kippung der Epiglottis ⟨unter die Horizontale⟩.“ bzw. „Die Kippung der Epiglottis nur bis in die Horizontale.“ | gleich | uk 9× „… nur bis in die Horizontale.“; rg „Verminderte …“, rg „Gering zeitverzögerte …“, rg „Asymmetrische Kippung der Epiglottis.“ |
| Laterale Pharyngozele | nach Sphincter-Satz: „Laterale Pharyngozele(n) ⟨[Seite]/beidseits⟩ ⟨mit [Größe]⟩.“ | „⟨Kleine⟩ laterale Pharyngozele(n) ⟨[Seite]⟩.“ | uk 41× „Kleine Pharyngozele [Seite].“, kp 5× „Kleine Pharyngozelen beidseits.“, rg 4× „Laterale Pharyngozelen beidseits.“, rg 3× „Laterale Pharyngozele [Seite] mit [Größe] mm.“ |
| Tertiäre Kontraktionen / Presbyösophagus / Korkenzieher | ersetzt Peristaltik-Satz: „⟨Grad⟩ Tertiäre Kontraktionen ⟨im distalen Oesophagus⟩ ⟨(Presbyoesophagus)⟩ ⟨im Sinne eines Korkenzieher-Oesophagus⟩.“ | „Tertiäre Kontraktionen ⟨des distalen Oesophagus⟩ ⟨(Presbyoesophagus)⟩.“ | kp 2× „Tertiäre Kontraktionen im mittleren und unteren Oesophagusdrittel.“, kp „… (Presbyoesophagus)“, kp 2× „Tertiäre Kontraktionen.“; Presbyösophagus nur 7 Ergebnisse · Korkenzieher: Internet |
| Diffuser Ösophagusspasmus | nach Peristaltik-Satz: „Bild eines diffusen Oesophagusspasmus.“ | gleich | **0 eigene** (nur Verneinungen) · Internet: Radiopaedia |
| Motilitätsstörung | ersetzt Peristaltik-Satz: „Die Oesophagusperistaltik ⟨Grad⟩ herabgesetzt.“ | „⟨Geringe⟩ Oesophagusmotilitätsstörung.“ („unspezifisch“ nur, wenn diktiert) | uk 5× „Die Oesophagusperistaltik herabgesetzt.“, uk 17× „Unspezifische Oesophagusmotilitätsstörung.“ |
| Hiatushernie | nach Oesophagus-Satz: „Es zeigt sich eine ⟨kleine⟩ ⟨[Größe] weite⟩ ⟨axiale/paraoesophageale⟩ Hiatushernie.“ | „⟨Kleine⟩ ⟨axiale⟩ Hiatushernie.“ | kp 16× „Kleine Hiatushernie.“, kp 12× „Hiatushernie.“, rg 6× „Kleine axiale Hiatushernie.“; kp 3× „Es zeigt sich eine [Größe] mm weite Hiatushernie.“ |
| Reflux | ersetzt Reflux-Satz: Wasser-Siphon: „Bei Kopftieflagerung sowie unter Provokation kein gastrooesophagealer Reflux nachweisbar, jedoch im Rahmen des Wasser-Siphon-Tests ein ⟨geringer⟩ gastrooesophagealer Reflux ⟨bis ins proximale Oesophagusdrittel⟩ erkennbar.“; in Kopftieflage: „Bei Kopftieflagerung sowie unter Provokation ⟨deutlicher⟩ gastrooesophagealer Reflux … nachweisbar.“ | „⟨Geringer⟩ gastrooesophagealer Reflux im Rahmen des Wasser-Siphon-Tests.“ bzw. „⟨Deutlicher⟩ gastrooesophagealer Reflux.“ | kp 229× / rg 22× „Gastrooesophagealer Reflux im Rahmen des Wasser-Siphon-Tests.“, kp 34× „Geringer …“; Befund kp 21× wörtlich (= bisherige Reflux-Variante) |
| Web | nach Oesophagus-Satz („Der übrige Oesophagus …“): „⟨Zartes⟩ Web im ⟨proximalen⟩ Oesophagus.“ | gleich | rg „Web im proximalen Oesophagus.“, rg „Zartes Web …“ |
| Schatzki-Ring | nach Oesophagus-Satz: „Schatzki-Ring am oesophagogastralen Übergang ⟨mit einer lichten Weite von [Größe]⟩.“ | „Schatzki-Ring ⟨…⟩.“ | **0 eigene** · Internet: Radiopaedia |
| Stenose / Striktur | nach Oesophagus-Satz: „⟨Grad⟩ Stenose/Striktur des ⟨proximalen⟩ Oesophagus ⟨auf Höhe [C..]⟩ ⟨mit einer lichten Weite von [Größe]⟩.“ | „⟨Grad⟩ Stenose des ⟨…⟩ Oesophagus ⟨auf Höhe …⟩.“ | kp „… Stenose …“, kp „… stenose des oberen Oesophagus auf Höhe …“ (nur Einzelfälle, gekürzt) |
| Spondylophyten-Impression HWS | nach Oesophagus-Satz: „⟨Flache⟩ Impression der Oesophagushinterwand durch Spondylophyten ⟨auf Höhe [C5/C6]⟩.“ | gleich | po/ohne Kürzel 16× „Flache Impressionen der Oesophagushinterwand im cervicalen Bereich durch Spondylophyten.“, Ergebnis 12×; rg „… durch spondylophytäre Randzackenbildungen“ |
| Ösophagusdivertikel (epiphrenisch) | nach Oesophagus-Satz: „Nachweis eines ⟨[Größe] großen⟩ ⟨epiphrenischen⟩ Oesophagusdivertikels ⟨mit Spontanentleerung⟩.“ (Lage fehlt → Prüfzeile) | „⟨[Größe] großes⟩ ⟨epiphrenisches⟩ Oesophagusdivertikel.“ | kp „Nachweis eines … Divertikels“ (nur Einzelfälle, gekürzt) |
| Ösophagitis | ersetzt Oesophagus-Satz: „Der Oesophagus in allen Abschnitten gut entfaltbar ⟨mit vergröbertem Schleimhautrelief⟩ als Zeichen einer ⟨Reflux⟩oesophagitis.“ | „Zeichen einer ⟨Reflux⟩oesophagitis.“ | kp „… gut entfaltbar mit vergröbertem Schleimhautrelief als Zeichen der Oesophagitis.“, kp 2× „Zeichen der Refluxoesophagitis.“ |

0 eigene Treffer (nur Internet): diffuser Ösophagusspasmus, Schatzki-Ring. Sehr selten: Presbyösophagus (7 Ergebnisse, kp 1).

## Beispiel: ein Befund mit 3 Pathologien (Diktat: „Kleines Zenker-Divertikel mit 8 mm. Geringe postdeglutitive Aspiration ohne Hustenreflex, Rosenbek 8. Reflux im Wasser-Siphon-Test bis ins proximale Drittel.“)
> **Videokinematographie des Schluckaktes**
>
> Die orale Boluskontrolle intakt. Reguläre Elevation des weichen Gaumens. Die Hebung von Hyoid und Larynx regelrecht. Die Kippung der Epiglottis unter die Horizontale. Geringe postdeglutitive Aspiration von Kontrastmittel in die Trachea ohne adäquaten Hustenreiz (Rosenbek Score 8). Der pharyngooesophageale Sphincter öffnet zeitgerecht und vollständig. Es zeigt sich ein kleines Zenker'sches Divertikel mit 8 mm. Die Oesophagusperistaltik regelrecht. Der Oesophagus in allen Abschnitten gut entfaltbar, glatt begrenzt, zeigt unauffälliges Schleimhautbeschlagsbild. Bei Kopftieflagerung sowie unter Provokation kein gastrooesophagealer Reflux nachweisbar, jedoch im Rahmen des Wasser-Siphon-Tests ein gastrooesophagealer Reflux bis ins proximale Oesophagusdrittel erkennbar.
>
> **Ergebnis:**
> 1. Geringe postdeglutitive Aspiration ohne adäquaten Hustenreiz (Rosenbek Score 8).
> 2. Kleines Zenker'sches Divertikel mit 8 mm.
> 3. Gastrooesophagealer Reflux im Rahmen des Wasser-Siphon-Tests.

## Abweichende Normalsätze bzw. Schlusssätze (nur notiert, nichts geändert)
- Peter schreibt nach einer Pathologie oft noch „Sonst unauffälliger Befund.“ (kp 281×), Georg „Ansonsten unauffälliger Befund.“ (rg 60×). Die Bibliothek setzt diesen Satz **nicht** dazu.
- Reflux-Normalsatz: „Bei Kopftieflagerung sowie unter Husten und Pressen …“ (kp, ältere Fassung) statt „… unter Provokation …“. Beide Fassungen werden erkannt.
- Normalsatz „Der übrige Oesophagus in allen Abschnitten …“: Peter verwendet ihn bei einem örtlichen Befund. Die Bibliothek nimmt ihn bei Web, Stenose, Schatzki-Ring und Divertikel.
- „Kein Refluxnachweis.“ (kp 43×) als Ergebnis-Normalsatz neben „Unauffälliger Befund.“

## Internetquellen (nur Fachbegriffe/Einteilungen; eigener Wortlaut hat Vorrang)
- Penetrations-Aspirations-Skala nach Rosenbek (1–8; Penetration = oberhalb der Stimmlippen, Aspiration = unterhalb): https://radiopaedia.org/articles/penetration-aspiration-scale
- Achalasie (Vogelschnabel, Dilatation, inkomplette Relaxation, Pooling, tertiäre Kontraktionen): https://radiopaedia.org/articles/achalasia · https://de.wikipedia.org/wiki/Achalasie (Sektglasform)
- Zenker-Divertikel (Killian-Dreieck, Hinterwand, seitliche Projektion, Stadien nach Brombart 1–4): https://radiopaedia.org/articles/zenker-diverticulum · https://de.wikipedia.org/wiki/Zenker-Divertikel
- Cricopharyngeal bar (glatte dorsale Impression auf Höhe C5/C6): https://radiopaedia.org/articles/cricopharyngeal-bar
- Hiatushernie Typ I axial (Gleithernie, ~90–95 %) bis IV: https://radiopaedia.org/articles/hiatus-hernia · https://de.wikipedia.org/wiki/Hiatushernie
- Tertiäre Kontraktionen / Presbyösophagus / Korkenzieher / diffuser Spasmus: https://radiopaedia.org/articles/presbyoesophagus · https://radiopaedia.org/articles/corkscrew-oesophagus · https://radiopaedia.org/articles/diffuse-oesophageal-spasm
- Schatzki-Ring (dünner glatter Ring am ösophagogastralen Übergang, lichte Weite <13 mm fast immer symptomatisch): https://radiopaedia.org/articles/schatzki-ring
- Web (meist zervikal, Vorderwand, „Jet-Effekt“): https://radiopaedia.org/articles/oesophageal-web

## Stand seit der Freigabe (29.12.2026)
- Die Bibliothek ist in der Python-Kette aktiv (Regel `schluckakt-satzbibliothek` im Regel-Register, eigene Soll-Fälle).
- Im Zweifel bleibt der Satz so, wie er diktiert wurde: Verneintes, Verdacht, Früheres und Unklares löst die Bibliothek nicht aus.
- In der Übung schreibt Georgs Regel vom 28.12.2026 bei Achalasie und Refluxoesophagitis „Bild wie bei …“ ins Ergebnis.
