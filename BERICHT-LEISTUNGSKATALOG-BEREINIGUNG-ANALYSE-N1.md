# Bericht leistungskatalog-bereinigung-analyse-n1 (20.12.2026, nur Analyse)

Auftrag (Peter, RaK Sonstiges, 20.12. 19:00): mögliche Fehlerquellen im Leistungskatalog finden, möglichst dieselben Kürzel für alle Kassen,
veraltete Leistungen ausblenden, Ausnahmen beibehalten. Ergebnis ist ein **Vorschlag** für die Abstimmung mit dem Team, keine Umstellung.

Es wurde nur gelesen. CAS lief über den KaiRIS-Lesezugang auf der Automaten-VM, nur mit SELECT und ROLLBACK, am So 20.12. zwischen 19:00 und 20:00 Uhr,
also außerhalb der Ordi-Zeit. An CAS, KaiScribe, Weiche oder KaiRIS wurde nichts geändert, ans Team oder nach außen ging nichts. In die Auswertung flossen nur
Kürzel, Positionen, Beträge und Zählungen ein, keine Patientendaten.

**Grundlage:** alle Tarifzeilen (11.088, mit allen Gültigkeitsständen), alle Tarifbäume (12.841 Knoten), die Kassenregeln im CAS (10 Regeln),
die Zuordnung der Kassen zu den Katalogen und **147.322 Untersuchungen** in den sechs Abrechnungskatalogen (ÖGK, BVAEB, SVS, SVS-LW, KFA, Privat)
vom 01.01.2024 bis 18.12.2026. Jede Untersuchung wurde mit den Tarifpositionen ihres Besuchs verknüpft. Positionen und Kürzel hängen dabei über dieselbe Laufnummer
im Besuch zusammen, Unterkürzel (z. B. die Mamma-Sono beim Screening) zählen zum Hauptkürzel. Insgesamt sind es 571 Kürzel, davon sind 303 in mindestens
einem Katalog sichtbar und 214 wurden seit 2024 gebucht.

Der Parallel-Job zu hüop/usschult (Seitenkürzel, Retrotest) lief bei Abschluss noch. Seine Ergebnisse sind deshalb **nicht** übernommen. Paket 1 unten
verweist auf ihn und rechnet nichts doppelt.

## Ergebnis in 6 Punkten

1. **Die Abrechnung hat nur wenige echte Lücken.** 99,86 % aller Buchungen seit 2024 rechnen genau die Positionen eines aktuellen oder früheren Tarifbaums ab.
   Die übrigen 210 Fälle sind fast nur Teilleistungen, die nicht erbracht wurden, etwa die Sono beim Screening.
   - **Echte 0-€-Buchungen:** 25 Fälle in 22 Kürzeln, zusammen ≈ **1.130 €** (5 Fälle lassen sich mangels Vergleichswert nicht bewerten). Je Kasse:
     ÖGK 5 Fälle/187 €, BVAEB 5/356 €, SVS 7/210 €, SVS-LW 7/307 €, Privat 1/70 €. Ursache ist jedes Mal, dass die Positionen von Hand entfernt wurden. Fehlende Bäume
     sind nicht die Ursache. Dazu kommen 16 Fälle, in denen ein Kürzel „ohne Verrechnung“ allein gebucht wurde (uso/usmo/soms). Die Mamma-Sono blieb
     dabei unverrechnet.
   - **Privat zum alten Preis:** Nach den Preisänderungen wurden die alten Kürzel 27× weiter gebucht (Volumetrie seit 05/2026, Fettmessung,
     Densitometrie im Privat-Katalog). Entgangen sind **155 €**.
   - **Hüfte bei Endoprothese, Privat:** Laut Baum sind 18×24 + 2× 30×40 abzurechnen. Gebucht wurde 49 von 55 Mal nur 2× 30×40. Stimmt der Baum,
     fehlen ≈ 1.335 €, sonst ist der Baum falsch (siehe Frage A).
   - **Lücken ohne Fehlbuchung bisher:** 9 viel gebrauchte Kassen-Kürzel haben **keinen Privat-Eintrag**. Privat muss dann ein anderes Kürzel nehmen.
     Betroffen sind Sono Schulter, Knie + Patella (3 Kürzel), Defilee (2), Sono Achillessehne, Fernröntgen und Zahnstatus (za). Bei der KFA zeigt der
     Rescreening-Baum auf zwei Positionen, die es im KFA-Tarif nicht gibt (bisher 0 KFA-Buchungen). Für „Finger mehrere/beidseits“ gibt es je Kasse ein anderes Kürzel.
     Die Buchungen im preislosen Kürzelkatalog (601 seit 2024) gehören zu den Kassen „ZU“ und „Gratis“. Das ist gewollt und keine Lücke.
2. **18 Untersuchungen haben 21 überzählige Kürzel.** Typisch ist, dass eine Kasse oder Privat ein eigenes Kürzel hat. Beispiele: Sono Schulter Privat usschul,
   Knie + Patella Privat kniepat, Defilee patdef, Fernröntgen fernneu, Tomographie Skelett ÖGK tomoskelett und die übrigen Kassen tomosklett.
   Dazu kommen alte neben neuen Fassungen: Volumetrie volok/voluk/vol2, Fettmessung dxa, Densitometrie im Privat-Katalog dexa/DEXA,
   Nervenultraschall hnus/haus. Echte Doppel mit gleicher Position sind za = zahn (ÖGK, 101 Buchungen seit 2024), th35/35 = th und gesws2 = gws.
   Im **Retrotest** wurde jede Buchung eines wegfallenden Kürzels auf das Zielkürzel gelegt. Bei allen Kassen ergibt das **0 € Abweichung**, wenn das
   Zielkürzel den Baum des alten Kürzels übernimmt. Abweichungen gibt es nur bei Privat: die gewollten neuen Preise und je 1 Fall mit anderer
   Aufnahmezahl (Frage A). Seitenpaare: Hüfte bei Endoprothese und Sono Schulter haben ausgeblendete Seitenkürzel ohne Baum, das klärt der Parallel-Job.
3. **91 Kürzel sind sichtbar, aber seit mindestens 24 Monaten nicht gebucht.** 73 davon können ausgeblendet werden, insgesamt 268 Einträge über die Kataloge:
   14 Strahlentherapie-Kürzel, alte Mammo-Vorsorge (VU), sono1/sono2, alte Thorax-Varianten, alte Kontrastmittel-Untersuchungen, alte Kiefer-/Schädel-
   und Formatkürzel u. a. Im Code tauchen sie nur in Nachschlagelisten auf (Weiche-Regionen, Auditor, Senf, Termin-Erinnerung, KaiScribe-Vorlage).
   Ausblenden schadet dort nicht. 18 bleiben vorerst oder werden erst geklärt: eKOS-Ersatzkürzel, Platzhalter „?“ und „n“, Telemedizin, Koordinationszuschlag,
   Beinlänge, die Durchleuchtungs-Kürzel (im Terminkalender gibt es weiter DL-Termine), Kinder-NNH, einseitiges Early-Rescreening, Mammo-Zusatzaufnahmen BVAEB
   und Tomosynthese-Zuschlag. Terminarten und Online-Buchung hängen nicht an einzelnen Kürzeln, sondern an groben Typen (la1, lu, lm, nerv, zahn, dexa15, dl60).
4. **Diese Ausnahmen bleiben** (17, aus CAS belegt):
   - **Mammo-Screening/Rescreening:** jede Kasse mit eigenen Positionen (ÖGK/BVAEB MAMSON, SVS/SVS-LW/KFA BKFM + BKFS je Seite). Early-Rescreening rechnet ÖGK wie das
     Screening ab, BVAEB, SVS und KFA haben eigene Rescreening-Positionen. Privat hat kein Screening.
   - **Kurative Mammo:** ÖGK mit Sono inklusive, die übrigen Kassen und Privat mit Sono extra.
   - **DEXA:** ÖGK ohne Kassen-DEXA, also privat. BVAEB/SVS/KFA rechnen R809.
   - **Reine Privatleistungen:** Nervenultraschall, Volumetrie, Fettmessung, Botox/Intervention.
   - **Alters- und Geschlechtsregeln im CAS:** NNH unter 9 Jahren, Thorax Kind (ÖGK), Sono Unterbauch Mann.
   - **Kinder- und Kassen-eigene Kürzel:** z. B. ÖGK-Einzelabschnitt WS.
   - **Kürzel „ohne Verrechnung“** als Unterpunkte.
   - **SVS/SVS-LW:** Positionen ohne Betrag im CAS.
   - **Kein Deckel und keine Degression im CAS:** Die Deckelungstabellen sind leer, die Degression ist überall aus. Den ÖGK-Sono-Topf, Kombi-Regeln und
     SVS-Mammo ohne Überweisung bildet CAS also nicht ab (siehe Frage B).
5. **Empfohlene Reihenfolge**
   - **Paket 1: Seitenpaare Hüfte bei Endoprothese und Sono Schulter.** Das läuft im Parallel-Job.
     - Risiko: mittel. Worklist, APPC/ELGA, KaiScribe-Titel und Weiche hängen am Kürzel.
     - Aufwand: 6 Kürzel, für jeden Katalog ein Baum.
     - Rückweg: alte Kürzel wieder einblenden.
   - **Paket 2: ein Kürzel für alle Kassen.**
     - Inhalt: Privat-Bäume für 9 Kassen-Kürzel übernehmen. Bei Fernröntgen den alten Privat-Eintrag (29 €) durch 60 € ersetzen. tomoskelett
       bekommt die Kassenbäume von tomosklett. Danach werden 21 Doppel ausgeblendet, das sind 37 Einträge.
     - Risiko: klein. Der Retrotest ergibt 0 € bei allen Kassen.
     - Aufwand: ≈ 15 Bäume und 37 Häkchen.
     - Rückweg: Häkchen zurücknehmen.
     - Vorher: die Zielkürzel in den Nachschlagelisten nachtragen (Weiche-Regionen, Senf, Termin-Erinnerung, KaiScribe-Titel), dafür ist ein eigener Job nötig.
   - **Paket 3: 73 veraltete Kürzel ausblenden.**
     - Umfang: 268 Häkchen.
     - Risiko: sehr klein.
     - Rückweg: wieder einblenden.
   - **Paket 4: kleine Reparaturen ohne Umbau.**
     - KFA-Rescreening-Baum korrigieren.
     - Hüft-TEP-Privatbaum festlegen.
     - Im Team auf die häufigsten Verwechslungen hinweisen (siehe unten).
   - **Für alle Pakete gilt:** Bäume nur über die CAS-Oberfläche anlegen, die neuen Kürzel bis zum Umschalten ausgeblendet lassen, umschalten erst nach
     Ordi-Schluss an einem Tag, den Peter wählt. Vorher bekommt das Team eine Zeile. Gelöscht wird nichts.
6. **Offene Fragen**
   - **A: Privat rechnet nach Aufnahmen.** Wie viele Aufnahmen sollen die Seitenkürzel und das Beidseits-Kürzel privat abrechnen? Das betrifft Knie + Patella
     (kniepat heute 3× 18×24), Defilee (patdef heute 6× 13×18) und Hüfte bei Endoprothese (Baum 18×24 + 2× 30×40, gebucht fast immer nur 2× 30×40).
   - **B: ÖGK-Sono-Topf und Kassen-Deckel.** Wo werden sie geprüft, wenn nicht im CAS? Davon hängt ab, ob bei Sono-Umstellungen außerhalb von CAS etwas
     nachzuziehen ist.

## Zielkatalog-Vorschlag (geänderte Untersuchungen)

| Paket | Untersuchung | künftig | ausblenden | Retro ab 2024 (Kassen) | Hinweis |
|---|---|---|---|---|---|
| 1 | Hüfte bei Endoprothese | hüpl / hüpr / hüpb | hüop | Parallel-Job | ÖGK 763 statt 761; Privat siehe Frage A |
| 1 | Sono Schulter | sosul / sosur / sosub | usschult, usschul | 1.663 Buchungen, 0 € | Privat-Baum aus usschul |
| 2 | Zahnstatus | zahn | za | 101 Buchungen, 0 € | |
| 2 | Tomographie Skelett (PX) | tomoskelett | tomosklett | 15 Buchungen, 0 € | ÖGK 815×2, sonst R324 |
| 2 | Fernröntgen | fern | fernneu, F | 0 € | Privat-Eintrag auf 60 € |
| 2 | Knie mit Patella axial | kniepatr / kniepatl / kniepat2 | kniepat | 0 € | Privat-Aufnahmezahl (A) |
| 2 | Defilee Patella | patdef1 / patdef2 | patdef | 0 € (1 Privat-Fall anders) | Privat-Aufnahmezahl (A) |
| 2 | Sono Achillessehne | usachill | – | – | Privat-Baum wie Sono Bewegungsapparat |
| 2 | Oberschenkel, Kiefergelenk, LWS schräg, Calcaneus Trauma | Kassen-Kürzel | Privat-Doppel | 0 Buchungen | Privat-Baum übernehmen |
| 2 | WS-Ganzaufnahme | gws | gesws2 | 2 Buchungen, Kassen 0 € | |
| 2 | Thorax | th | th35/35 | 0 Buchungen | Kinder th5/th12 bleiben |
| 2 | Volumetrie OK/UK/beide | volokneu / volukneu / vol2neu | volok / voluk / vol2 | nur Privat | seit 05/2026 22× alter Preis (80 €) |
| 2 | Fettmessung | dxaneu | dxa | nur Privat | |
| 2 | Densitometrie Privat | dexaneu | dexa/DEXA im Privat-Katalog | nur Privat | vorher Dexa-Roboter prüfen |
| 2 | Nervenultraschall | usnerv | hnus, haus | 0 Buchungen | |

Alle anderen gebuchten Kürzel bleiben, wie sie sind. Für sie ist die Matrix Kürzel × Kasse die Referenz: Baum, Betrag, Buchungen und letzte Buchung je Kasse.

## Fehleranfälligkeit im Alltag

- **Nachträglich entfernte Leistungen:** 2.736 von 150.660 Untersuchungsknoten (1,8 %). Am häufigsten betroffen ist **sacr** (Kreuz-/Steißbein) mit 33 %.
  In 90 Fällen blieb danach die LWS, und die LWS-Position enthält das Kreuzbein. Weitere: usmilz 15 % (→ usob), madu 14 %, zahn 11 % (→ tomoskelett/
  tomosklett 28×), flws 10 %, phlebol 9 % (→ Farbduplex).
- **Häufige Tauschpaare:** WS-Abschnitte ↔ gws (bws→gws 144×, lws→gws 131×), sacr→lws (90×), hü2→bühü (32×), Sono Gelenk → usbewapp (usschult 21×,
  usknie 21×, usellb 9×). Die Gelenk-Sono-Kürzel und usbewapp rechnen dasselbe ab, ebenso usweich und uslk. Verwechseln kostet hier kein Geld,
  aber Befundtitel und Statistik hängen am Kürzel.
- **Seitenkorrektur durch Umbuchen:** 99 Fälle, davon Finger 42.
- **Seitenwidersprüche Leistung ↔ Befund** (aus seite-leistung-fehlerquote-n3): 0,71 %, am höchsten bei fersel (6,7 %), ripur, hür, sprul und fussr.
- **Ähnliche Namen:** dexa/DEXA/dexaneu, dxa/dxaneu, za/zahn, uso/usmo, tomoskelett/tomosklett, oschenk/oschenkr, kiefgel/kiefgelr, usschul/usschult.
  Paket 2 entfernt die meisten davon.

## Ablage

Die Matrix (Excel und CSV), Lücken, Doppel, Veraltete mit Verweisen, Ausnahmen, Zielkatalog, Retrotest, die Rohdaten und der Team-Entwurf (nicht gesendet,
ohne Beträge) liegen nur auf dem Hetzner unter `~/cj/work/leistungskatalog-bereinigung-analyse-n1/` (siehe LIESMICH dort).

## Abschluss

Der Leistungskatalog ist geprüft, nur lesend, geändert wurde nichts.
1. Die Kassenabrechnung ist fast fehlerfrei: 99,9 % der 147.000 Buchungen seit 2024 stimmen mit dem Tarif. Echte Lücken: 25 Buchungen mit 0 € (≈ 1.130 €) und 27 Privatbuchungen zum alten Preis (155 €).
2. 18 Untersuchungen haben 21 doppelte Kürzel, meist ein eigenes Privat- oder Kassen-Kürzel. Werden sie zusammengelegt, ergibt das bei allen Kassen 0 € Unterschied.
3. 73 Kürzel wurden seit über 2 Jahren nicht gebucht und können ausgeblendet werden. Bei 18 weiteren klären wir vorher den Zweck.
4. Ausnahmen bleiben: Mammo-Screening je Kasse, ÖGK-DEXA privat, Privatleistungen, Alters- und Geschlechtsregeln.
5. Vorschlag in 4 Paketen: Seitenpaare, ein Kürzel für alle Kassen, Veraltete ausblenden, kleine Reparaturen. Der Team-Entwurf liegt bereit und ist nicht gesendet.
👉 Peter: zwei Fragen beantworten (Aufnahmezahl bei Privat, wo der ÖGK-Sono-Topf geprüft wird) und die Pakete für die Team-Besprechung freigeben, bis 23.12.
