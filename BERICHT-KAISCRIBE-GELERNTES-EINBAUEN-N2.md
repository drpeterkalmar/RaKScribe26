# Georgs Gelerntes in KaiScribe, Teil 2 (kaiscribe-gelerntes-einbauen-n2, 26.12.2026)

Auftrag Georg Riegler 26.12.2026 15:02: „Unabhängig von den Klassifikationen muss auch alles andere was ich dir beigebracht habe mitkommen!“
Version **3.35.95** (`39fc672` auf main). Gilt für rg; **kp ist aus und unverändert** (Schalter `klassifikation_wortlaut`, `hausform`, `aufnahmen_vorlagen` in `nur_befund_regeln.json`, nur Peter schaltet ein). Mammo/DEXA nie.

## Was gebaut ist
- 61 Registerregeln `lb2-*`, 188 Soll-Fälle `LB2-*` (je Regel mindestens ein Fall und eine Gegenprobe).
- Von 97 offenen Regeln der Lückenliste sind **90 erledigt**, 7 bewusst nicht: laterale Knieaufnahme (kein Text), 5× Schluckakt/Ösophagus (Karte 767), Knochentumore (kein Ja).
- Georgs fünf Antworten vom 26.12. sind drin: Plantarer/Dorsaler Fersensporn als Standard (diktiertes „Calcaneussporn“ bleibt), Pharyngozele, mäßige Osteophyten bei K&L 3, „ohne Nachweis einer Seitendifferenz“ weg, „Crista-Klassifikation Typ 2 nach Keros.“
- 39 ältere rg-Soll-Fälle an den neuen Wortlaut angepasst, je mit Vermerk; ein Teil davon nur Regel-Zuordnung.
- Teil D (52 „fest“-Regeln, Beleg nur Wortsuche): 14 haben jetzt einen Bezug in den neuen Fällen, **38 sind noch zu prüfen** → Folgejob n3.

## Fund: Diagnose verschwindet (schon länger, rg und kp)
Besteht ein diktierter Satz nur aus einem zusammengesetzten Wort mit Region, hält KaiScribe ihn für eine Abschnittswahl. Der Satz fällt weg, das Ergebnis lautet „Unauffälliger Befund.“
Nachgestellt u. a. bei Magengeschwür, Magenlymphom, Ösophagusvarizen, Lungenatelektase, Lungensarkom, Rippenprellung, Kniegelenksdistorsion, Nierenagenesie, Nierenraumforderung, Leberraumforderung.
Für rg sind mit 3.35.95 schon weg: Pneumothorax/Spannungspneumothorax, Magenulkus, Markschwammniere und ähnliche. Bei kp verschwinden Spannungspneumothorax, Magenulkus und Markschwammniere weiter.
Allgemeine Lösung = erster Punkt von n3 (rg). Für kp fragt Karte 955 Peter.

## Tabelle Lehrbuch → Regeln
| Lehrbuch-id | Regel-IDs | Ziel |
|---|---|---|
| normalbefund-lws-schraegaufnahmen-allein-und-mit-2-ebenen | lb2-lws-schraeg | aktiv |
| normalbefund-bws-funktionsaufnahmen-allein-und-mit-2-ebenen | lb2-bws-funktion | aktiv |
| normalbefund-tunnelaufnahme-rosenbergaufnahme-des-kniegelenk | lb2-knie-tunnel | aktiv |
| schreibweisen-vom-juli-fraktur-handgelenk-schaedel | lb2-schreibweisen, lb-knie | aktiv |
| sakroiliitis-und-sakrum-bild-wie-bei-und-linea-transversa | lb2-sakroiliitis, lb2-sakrum-linien | aktiv |
| mallet-finger-und-jersey-finger-reihenfolge-und-beschreibung | lb2-mallet-finger, lb2-jersey-finger | aktiv |
| southwick-winkel-nie-im-ergebnis | lb2-southwick | aktiv |
| keros-typ-im-ergebnis-der-nasennebenhoehlen | lb2-crista-keros | aktiv |
| sonographie-schulter-schema-fuer-risse-der-supraspinatussehn | lb2-ssp-riss, lb2-wie-diktiert | aktiv |
| sonographie-hals-auffaellige-lymphknoten-und-level | lb2-hals-lymphknoten | aktiv |
| nervensonographie-drucklaesion-und-ansonsten-am-oberarm | lb2-drucklaesion, lb2-ansonsten-oberarm | aktiv |
| nervensonographie-kennmuskulatur | lb2-kennmuskulatur, lb2-blockade-plexus | aktiv |
| nervensonographie-hoerfehler-und-begriffe-vom-august | lb2-schreibweisen, lb2-nerv-ergebnis | aktiv |
| achillessehne-ansonst-sind-die-sehnenfasern-parallel | lb2-achillessehne | aktiv |
| weichteil-lipom-in-der-sonographie | lb2-weichteil-lipom | aktiv |
| sprunggelenk-und-fuss-frakturen-beschreibung-je-diagnose | lb2-sprunggelenk-fuss-fraktur, lb2-ossikel | aktiv |
| fuss-sprunggelenk-gicht-lipom-nof-brodie-ocd | lb2-gicht-lipom, lb2-nof-brodie-ocd | aktiv |
| arthritis-rheumatoid-seronegativ-septisch | lb2-arthritis, lb2-wie-diktiert | aktiv |
| skaphoidfraktur-zusatzzeichen-fettpolster-und-terry-thomas | lb2-terry-thomas, lb2-wie-diktiert | aktiv |
| thorax-beschreibung-je-diagnose | lb2-thorax, lb2-herzkammer, lb2-uebriges-mediastinum | aktiv |
| abdomen-beschreibung-je-diagnose | lb2-abdomen | aktiv (Volvulus, Colitis, toxisches Megakolon bleiben wörtlich) |
| magen-ulkus-karzinom-lymphom | lb2-magen | erst nach n3 (Magenlymphom verschwindet noch) |
| intravenoese-urographie-beschreibung-je-diagnose | lb2-urographie | aktiv |
| gegencheck-fersensporn-oder-calcaneussporn | lb2-fersensporn | aktiv |
| gegencheck-pharyngocele-oder-pharyngozele | lb2-pharyngozele | aktiv |
| gegencheck-osteophyten-bei-maessiger-arthrose | lb2-maessige-osteophyten | aktiv |
| gegencheck-ohne-nachweis-einer-seitendifferenz | lb2-ohne-seitendifferenz | aktiv |
| skoliose-oder-skoliotische-fehlhaltung-grenze-10-grad | 3s, georg-abstufung-etage | aktiv (galt schon) |
| kiefergelenksarthrose-beschreibung-je-grad | lb2-kiefergelenk (nur Normalsatz) | gegencheck |
| osteochondrose-und-diskopathie-beschreibung-und-grade | rh8-ws-wortlaut (neuer, 19.12.) | gegencheck |
| spondylose-beschreibung-und-grade | – | gegencheck |
| facettengelenksarthrose-beschreibung | rh8-ws-wortlaut (neuer, 19.12.) | gegencheck |
| schluckakt-und-oesophagus-…, knochentumore-…, laterale-knieaufnahme-… | – | unverändert |

## Bitte gegenchecken (nicht gebaut)
1. **Kiefergelenksarthrose, gering.** Heute: „Geringe Osteophytenbildung mit geringer Gelenksspaltverschmälerung und geringer Randzuschärfung.“ Lehrbuch: „Gelenksinkongruenz und Abflachung des Kieferköpfchens.“
2. **Osteochondrose, Diskopathie, Spondylose, Facettengelenksarthrose.** Heute im Befund, für die ersten zwei und die Facetten laut Georgs Regel vom 19.12.: „Mäßige Osteochondrose L4/L5.“ Lehrbuch (Juli): „Mäßige Verschmälerung des Intervertebralraums L4/L5 mit Sklerosierung der Deck- und Grundplatten.“
3. **Rheumatoide, seronegative, septische Arthritis.** Heute: „Zeichen einer rheumatoiden Arthritis.“, daneben bleiben „Mineralgehalt … regelrecht“ und „gelenkbildende Flächen regelrecht“. Vorschlag: diese Normalsätze weglassen. Osteoporose und Erosionen weiter nur, wenn diktiert.
4. **Maisonneuve.** Eingebaut ist Georgs Wortlaut: „… sowie Fraktur des medialen Malleolus oder medialer Bandruptur.“ Das „oder“ steht damit im Befund. Alternative: nur „Fraktur der proximalen Fibula mit Verletzung der distalen Syndesmose.“, medial nur wenn diktiert.
5. **Laterale Knieaufnahme**, Textvorschlag: „Patella in regelrechter Position. Normale Form und Stellung der dargestellten Skelettabschnitte in der seitlichen Projektion. Mineralgehalt und Knochenstruktur sind regelrecht. Glatte und scharfe Kontur der Kortikalis ohne pathologische Konturunterbrechung. Kein Hinweis auf einen Gelenkserguss im Recessus suprapatellaris. Keine intra- oder periartikulären Verkalkungen. Unauffällige Weichteile.“

## Prüfung
- Gates grün, auch beim Zusammenführen. Alle 765 Soll-Fälle grün. kp alt/neu über 245 Fälle verglichen: gleich; ein abweichender Fall ist ein Artefakt des Testwerkzeugs.
- Übrige Offline-Tests grün bis auf `test_ibl_altfall` und `test_untersuchungen_ruecklauf`. Beide waren schon im Stand davor (`54e17b8`) rot, hier nicht behoben.
- EXE-Bau 3.35.95 grün. GitHub-Tests und Windows-UI-Test liefen bei Berichtsschluss noch.

## Stand Übung und Ordi
- Freigabe-Prüfung läuft am Mac seit 26.12. 18:59 (`/tmp/freigabe-3.35.95.log`). Nur bei Grün und nach 15 Minuten Ruhe spielt dasselbe Skript in die Übung ein. **Bei Berichtsschluss noch nicht in der Übung.**
- Folgejob `kaiscribe-gelerntes-einbauen-n2-abschluss` (ab 20:45): Kontrolle, Live-Probe, Lehrbuch-Status, Meldung an Georg. Bis dahin steht kein Lehrbuch-Eintrag auf „aktiv“.
- Folgejob `kaiscribe-gelerntes-einbauen-n3`: verschwindende Diagnosen, 38 Prüffälle, Kleinigkeiten.
- Ordi: kein eigener Tausch. Die drei Tausch-Jobs haben den Nachtrag: neueste Version nur, wenn bis 03.01.2027 20:00 freigegeben und in der Übung fehlerfrei, sonst die ältere.
- Rückweg: Kürzel-Listen der drei Schalter leeren, oder in der Übung die Vorversion wählen.

## Abschluss
1. 90 der 97 offenen Regeln sind eingebaut. Offen: seitliche Knieaufnahme, Schluckakt (5, Aufgabe 767), Knochentumore. 38 ältere Regeln bekommen noch einen eigenen Prüffall.
2. „Tunnelaufnahme rechts unauffällig“ → eigener Titel und dein Normalbefund. „Pneumothorax rechts apikal“ → „Abhebung der Pleura visceralis apikal rechts“. „Lisfranc-Verletzung“ → „Erweiterung der Basis des Os metatarsale I–II, verdächtig auf Lisfranc-Verletzung“.
3. Übung: noch nicht drin. Die Prüfung läuft, bei Grün kommt es heute Abend, du bekommst eine Meldung. Ordi ab 4.1. abends, wenn in der Übung kein Fehler auftaucht, sonst nach dem 7.1.
4. Achtung, alter Fehler: Diktierst du nur ein Wort wie „Magengeschwür.“, „Rippenprellung rechts.“ oder „Lungenatelektase links.“, fällt es weg und es steht „Unauffälliger Befund“. Bis zur Korrektur (nächster Auftrag) bitte dort hinschauen.
5. Bitte gegenchecken, heute → Lehrbuch. Geringe Kiefergelenksarthrose: „Osteophyten, Spaltverschmälerung, Randzuschärfung“ → „Gelenksinkongruenz und Abflachung des Kieferköpfchens“. „Mäßige Osteochondrose L4/L5“ → „Mäßige Verschmälerung des Intervertebralraums mit Sklerosierung“, ebenso bei Diskopathie, Spondylose und Facetten?
6. Rheumatoide Arthritis: „Gelenkflächen regelrecht“ bleibt daneben stehen → weglassen? Maisonneuve: „Malleolusfraktur oder mediale Bandruptur“ → nur, wenn diktiert? Für die seitliche Knieaufnahme liegt ein Textvorschlag im Bericht, soll ich ihn schicken?
