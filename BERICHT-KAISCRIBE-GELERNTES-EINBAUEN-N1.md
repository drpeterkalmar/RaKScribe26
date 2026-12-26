# Georgs Lehrbuch in KaiScribe: Klassifikationen und Krankheitsbilder (kaiscribe-gelerntes-einbauen-n1, 26.12.2026)

Auftrag Georg Riegler 26.12.2026 14:43: „Du sollst es schon in Kaiscribe einbauen. Das ist ja der Sinn dahinter.“
Version 3.35.94. Gilt für rg; **kp ist aus** (Schalter `nur_befund_regeln.json: klassifikation_wortlaut.kuerzel`, nur Peter schaltet ein). Mammo/DEXA nie.

## Was gebaut ist
- 43 Einträge in `satz_bibliothek.json: klassifikationen`, dazu ein Baustein für Listhese mit Aggravation in Funktionsaufnahmen. Gleiche Mechanik wie bisher (Satz-Bibliothek, Normalsatzprüfung), wirkt am Ordi-Weg und im ganzen Diktat der Übung.
- 15 mit Typ oder Grad: Pipkin, Garden, Steißbein (Postacchini), Lichtman, SLAC, SNAC, Le Fort, Meyerding (mit und ohne Namen), Weber, Salter-Harris, Berndt/Harty, Köhler-Freiberg, BAMIC, Judet (5 Grundtypen), Höhe der Schenkelhalsfraktur.
- Krankheitsbilder und Eigennamen ohne Grad: per-/intertrochantäre Fraktur, Cam/Pincer/gemischt, Epiphysiolysis capitis femoris, Sakrumfraktur, Colles, Smith, Chauffeur, Die-Punch, Torus, Segond, Eminentia-Ausriss, Lipohämarthros, Pellegrini-Stieda, Patella bipartita/tripartita/alta/baja, Morbus Baastrup.
- 24 Hörregeln für Eigennamen (Meierding, Pippkin, Jüdet, Skafoid, Lichtmann, Garten 3 …), nur in eindeutigem Zusammenhang.
- 24 Registerregeln `lb-*`, 57 Soll-Fälle `LB-*` (je Regel mindestens ein Fall und eine Gegenprobe), Test `tests/offline/test_klassifikation_wortlaut.py`.
- Grundsatz: ohne Typ, bei Verneinung, Verdacht, falscher Region oder eigener Beschreibung bleibt der Satz wie diktiert.

## Tabelle Lehrbuch → Regeln
| Lehrbuch-id | Regel-IDs | Stand |
|---|---|---|
| judet-letournel-klassifikation-acetabulumfraktur | lb-judet | gebaut (5 Grundtypen; komplexe Typen bleiben wie diktiert) |
| sakrumfraktur | lb-sakrum | gebaut |
| steissbein-anatomie-klassifikation-skalski-postacchini-natha | lb-steissbein | gebaut |
| handgelenksfrakturen-referenz | lb-handgelenk | gebaut, Barton → Gegencheck |
| kienboeck-erkrankung-lunatomalazie-lichtman-stadien | lb-lichtman | gebaut II–IV, 0/I und Winkel → Gegencheck |
| mayo-klassifikation-scaphoidfraktur | lb-grundsatz | Satz beschreibt sich selbst (Drittel), bleibt wie diktiert, Soll-Fall |
| slac-wrist-scapholunate-advanced-collapse-staging-nach-watso | lb-slac-snac | gebaut |
| snac-wrist-scaphoid-non-union-advanced-collapse | lb-slac-snac | gebaut I–II, III → Gegencheck |
| ulnares-impaktionssyndrom | – | Gegencheck |
| ulnares-impingement-syndrom | – | Gegencheck |
| epiphysiolysis-capitis-femoris-sufe | lb-sufe | gebaut ohne Richtung und Grad |
| femoroazetabulaeres-impingement-fai-radiologische-zeichen | lb-fai | gebaut, Winkel nur diktiert |
| femurhalsfraktur-lokalisation | lb-schenkelhals-hoehe | gebaut |
| garden-klassifikation-femurhalsfraktur | lb-garden | gebaut, Valgus bei Garden I → Gegencheck |
| morbus-perthes-osteonekrose-des-femurkopfes-bei-kindern | – | Gegencheck |
| pertrochantaere-intertrochantaere-femurfraktur | lb-trochantaer | gebaut |
| pipkin-klassifikation-femurkopffraktur | lb-pipkin | gebaut |
| kniegelenk-radiologische-pathologien-und-review-strategie | lb-knie | gebaut (8 Befunde mit eindeutigem Merkmal) |
| le-fort-frakturen-gesichtsschaedelverletzungen | lb-le-fort | gebaut |
| normalbefund-nasenskelett-seitlich | – | Vorlage gibt es schon (Nasenbein); Wortlaut → Gegencheck |
| anterolisthese-retrolisthese-wirbelsaeule | lb-meyerding | gebaut, „Grad immer angeben“ → Gegencheck |
| anterolisthese-retrolisthese-bei-funktionsaufnahmen-wirbelsa | lb-aggravation | gebaut |
| morbus-baastrup-baastrup-syndrom-kissing-spine | lb-baastrup | gebaut |
| morbus-scheuermann-sorensen-kriterien | – | Gegencheck („Bild eines Morbus Scheuermann an …“ geht wörtlich) |
| gelerntes-gilt-dauerhaft | – | Regel für Hermes, nicht für KaiScribe |

Zusatzliste: Weber (lb-weber), Salter-Harris (lb-salter-harris), Berndt/Harty (lb-berndt-harty), Köhler-Freiberg (lb-freiberg), BAMIC (lb-bamic) gebaut. Hawkins, Pedret → Gegencheck. Hach: „Hach-Stadium nur diktiert“ gilt schon. CEAP hat kein Bildmerkmal, bleibt wörtlich.

## Bitte gegenchecken (nicht gebaut)
„heute“ = so schreibt KaiScribe jetzt, „Lehrbuch“ = so stünde es mit der Notiz.
1. **Meyerding immer angeben.** Diktat „Anterolisthese L4/L5 mit 6 mm“. Heute: bleibt so. Lehrbuch: „… mit 6 mm, Meyerding Grad I“. KaiScribe müsste den Grad selbst ausrechnen.
2. **Weber C.** Heute: „Fraktur der Fibula oberhalb des Sprunggelenkspalts.“ Lehrbuch: „… mit Aufweitung der Syndesmose.“ Aufweitung ist nicht diktiert.
3. **Barton.** Heute: „Barton-Fraktur.“ Lehrbuch: „Intraartikuläre distale Radiusfraktur mit dorsaler Dislokation der Gelenkfläche.“ Es gibt auch die volare Form.
4. **Garden I.** Heute: „Inkomplette, nicht dislozierte Fraktur des Femurhalses.“ Lehrbuch: „… mit Impaktion in Valgusstellung.“ Das ist in der Notiz eine Möglichkeit, kein Muss.
5. **SNAC III.** Heute: „SNAC-Wrist Stadium 3.“ Lehrbuch: „Pseudarthrose des Os scaphoideum mit Arthrose am Processus styloideus radii sowie skaphokapital und lunokapital.“ Die Notiz nennt dazu auch eine DISI-Stellung und keinen Kontakt zwischen Capitatum und Radius; das passt nicht eindeutig zusammen.
6. **Lichtman I.** Heute: „Lichtman 1.“ Lehrbuch: „Os lunatum radiologisch unauffällig.“
7. **Lichtman IIIa/IIIb.** Heute: „Kollaps des Os lunatum (mit karpaler Instabilität).“ Lehrbuch: „… radioskaphoidaler Winkel unter 60°“ bzw. „über 60°“, obwohl kein Winkel diktiert ist.
8. **Epiphysiolysis capitis femoris.** Heute: „Dislokation der Femurkopfepiphyse gegenüber dem Femurhals.“ Lehrbuch: „… nach posteromedial.“
9. **Morbus Perthes.** Heute: „Morbus Perthes.“ Lehrbuch: „Verkleinerte, sklerosierte Epiphyse des Femurkopfes mit Fragmentierung.“ Hängt vom Stadium ab, im Frühstadium ist nichts zu sehen.
10. **Ulnares Impaktionssyndrom.** Heute: „Ulnares Impaktionssyndrom.“ Lehrbuch: „Subchondrale Sklerosierung und Zysten an der distalen Ulna, am Os lunatum und am Os triquetrum.“ Nicht alles kommt immer vor.
11. **Ulnares Impingement-Syndrom.** Heute: „Ulnares Impingement-Syndrom.“ Lehrbuch: „Verkürzte distale Ulna mit subchondraler Sklerosierung und Erosion am distalen Radius.“ Die Erosion kommt erst spät.
12. **Morbus Scheuermann.** Heute: „Morbus Scheuermann.“ Lehrbuch: „Kyphose über 40° mit Keilform von mindestens drei benachbarten Wirbelkörpern über 5°.“ Zahlen sind nicht diktiert.
13. **Hawkins.** Heute: „Talushalsfraktur Hawkins 2.“ Lehrbuch: unter Talusdom notiert, die Einteilung gilt aber für den Talushals.
14. **Pedret (Wade).** Heute: wie diktiert. Lehrbuch: mit Hämatom, auch wenn keines diktiert ist.
15. **Nasenskelett seitlich.** Heute: vorhandene Nasenbein-Vorlage. Lehrbuch: eigener Wortlaut; das würde einen freigegebenen Normalbefund ändern.
16. **Intertrochantäre Fraktur.** Heute: „Zwischen den Trochanteren verlaufende Fraktur des proximalen Femurs.“ Lehrbuch: „… ohne Beteiligung der Trochanteren.“

Bei 5, 6 und 9–12 bleibt bis dahin der diktierte Satz stehen, daneben auch die Normalsätze wie bisher. Dort bitte selbst beschreiben oder die Normalsätze streichen.

## Prüfung
- Offline-Gates grün (u. a. Register, alle Soll-Fälle, Festschreibung, Parität, EXE-Kette, ganzes Diktat). 13 echte KI-Läufe im Testprojekt, 1,41 $ von 5 $.
- Der Pfeil „5 → 8 mm“ steht als „(von 5 mm auf 8 mm)“, weil das CAS den Pfeil nicht darstellt.
- Freigabe 3.35.94 grün (26.12. 16:37, Beleg-Zweig `freigabe-3.35.94`), GitHub-Tests, EXE-Bau und Windows-UI-Test grün.
- **In der Übung live seit 26.12. 16:55.** Parität 1227/1227, Öffnen 2476/2476. Auf der Live-Fassung der Übungs-VM nachgerechnet: 55 von 55 Fällen wie im Soll. Die 2 Fälle über den KI-Weg wurden dort nicht wiederholt; sie sind in den Offline-Gates grün.
- Lehrbuch: 19 Einträge `aktiv` mit Regel-IDs, 5 `gegencheck`. Bei teilweise gebauten Einträgen (Barton, Garden I, SNAC III, Lichtman 0/I, Meyerding-Pflicht) steht der offene Punkt nur in der Liste oben.
- Ordi: kein eigener Tausch. Die drei eingereihten Jobs, die tauschen können (`kaiscribe-ws-regionswort-ergebnis-n1-tausch`, `kaiscribe-3-35-90-freigabe-tausch`, `kaiscribe-ganzes-diktat-ordi-n1`), haben einen Nachtrag: 3.35.94 nur, wenn bis 03.01.2027 20:00 in der Übung fehlerfrei, sonst 3.35.93.
- Rückweg: Schalterliste leeren, oder in der Übung die Vorversion wählen.
- Arbeitsdateien: `~/cj/work/kaiscribe-gelerntes-einbauen-n1/` am Hetzner (Generator, Probe, Soll-Fälle).
- Alles andere aus dem Chat (Normalbefunde, Sonographie, Fuß, Thorax, Abdomen …) baut der eingereihte Folgejob `kaiscribe-gelerntes-einbauen-n2`.

## Abschluss
1. KaiScribe kennt jetzt 15 Einteilungen mit Typ oder Grad und 21 Krankheitsbilder ohne Grad. Zum Beispiel Garden, Weber, SLAC, Le Fort, Colles und Baastrup.
2. „Pipkin 2 rechts“ → Fraktur des Femurkopfes kranial der Fovea capitis mit Beteiligung der tragenden Gelenkfläche. Ergebnis: Femurkopffraktur Pipkin II rechts.
3. „Weber B links“ → Fraktur der Fibula auf Höhe des Sprunggelenkspalts. „Anterolisthese L4/L5 Meyerding Grad 1“ → um bis zu ein Viertel der Wirbelkörpertiefe.
4. In der Übung seit 26.12., 16:55 Uhr, nur für dich. Bitte die Seite einmal neu laden. Am Ordi ab 4.1. abends, wenn in der Übung kein Fehler auftaucht, sonst nach dem 7.1.
5. Bitte gegenchecken, jeweils heute → Lehrbuch. Garden I: ohne → mit Valgus-Impaktion. Weber C: ohne → mit Syndesmosen-Aufweitung. Intertrochantär: ohne → mit „ohne Beteiligung der Trochanteren“. Epiphysiolysis: ohne Richtung → nach posteromedial.
6. Nur der Name → mit Beschreibung: Barton (nur dorsal?), SNAC III, Lichtman I, Perthes, ulnare Impaktion, ulnares Impingement, Scheuermann. Bis dahin dort bitte selbst beschreiben, sonst bleiben Normalsätze stehen.
7. Listhese in mm: ohne Grad → Meyerding selbst ausrechnen? Lichtman IIIa/b: ohne → mit 60°-Winkel. Pedret: wie diktiert → mit Hämatom.
8. Hawkins: nur der Name → im Lehrbuch beim Talusdom, gilt aber für den Talushals. Nasenbein seitlich: heutiger Normalbefund → dein neuer Wortlaut?
9. Alles andere aus dem Chat kommt in Teil 2, der ist schon eingereiht.
