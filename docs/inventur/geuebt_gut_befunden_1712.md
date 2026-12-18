# Inventur „Geübt & gut befunden“ + Regelprüfung Nur-Befund-Weg (kaiscribe-diagnose-beschreibung-n2, 17.12.2026)

Georg 16.12.2026: „Das darf auch nie wieder raus!!! … Wir wollen dich besser machen. Nicht schlechter.“ – „Nur der ordnung halber alles was peter und ich geübt haben und für gut empfunden haben muss rein.“

Quellen: Zustimmungen aus den Chats (~/.hermes/cache/scratch/kaiscribe_zustimmungen.md, 31 KaiScribe-Einträge seit 01.10.2026), Regel-Register (tests/regel_register/regeln.json, jetzt 227 Regeln, Prüfwörter = Dauer-Gate test_regel_register), Soll-Fälle (soll_faelle.json, 122 Fälle), Fähigkeiten-Parität (faehigkeiten_paritaet.json, 41 Fähigkeiten), git-Historie seit 01.10. (jede Entfernung/Abschwächung war eine ausdrückliche Entscheidung Georgs/Peters: W47-Kurzform 10.12., KOALA aus 23.11., „nicht diktiert → Normaltext“ ersetzt durch „streichen“ 26.11., Schreibraum-Umschalter Standard aus 15.12. – keine ungewollte Rücknahme gefunden).

Nicht verfügbar am Hetzner: Übungsdienst-Ablagen Okt/Nov (RHxx_rg/kp.docx, Korrekturen) liegen auf der Übungs-VM – die Referenzfälle des Qualitäts-Gates stammen daher aus den im Repo gesicherten Übungsfällen (RH-Soll-Fälle, aufgezeichnete Diagnose→Beschreibung-Fälle, Fähigkeiten-Diktate). Nachziehen der VM-Ablagen = Folgeauftrag.

## A. Zustimmungen (Fähigkeit | Quelle/Datum | wer | Soll-Fall/Gate | Ist)

| Fähigkeit | Datum | wer | sicher „gut befunden“ | Register | Soll-Fall / Gate | Ist |
|---|---|---|---|---|---|---|
| Kommt im Diktat „Mammographie“/„Mammografie“/„Mammo“ vor, nimmt KaiScribe die Mammographie-Vorlage (Inspektion, Palpation, Mammo-Teil), auch mit Sonographie-Tei | 07.10.2026 | Peter | ja | – | detect_fixtures.json (Mammografie/Mammo → mammographie_beidseits) | grün |
| „Nur Text“: INS zeigt rechts nur das korrigierte Diktat als Fließtext ohne Vorlage/Überschriften/Ergebnis, EOL schickt genau diesen Text, F2 schaltet um (wirkt  | 11.10.2026 | Peter | unklar | georg-nur-text-aus | Prüfwort (Altbestand ohne Soll-Fall) | grün (Prüfwort) |
| Ergebnis ab zwei Punkten nummeriert „1. 2. 3.“ mit Großbuchstaben und Punkt am Ende, ein einzelner Punkt ohne Nummer, nie Aufzählungszeichen „•“. | 19.11.2026 | Georg | ja | ergebnis-format | AB-TH-NUMMER + Parität ergebnis-nummeriert | grün |
| CAS-Leistung Phlebographie (phlebo/phlebo2, ein-/beidseitig) bekommt die Standardvorlage „Aszendierende Pressphlebographie“ (beidseits mit Abschnitten Rechts/Li | 11.12.2026 | unklar | unklar | phlebo-vorlage-cas | RH46-PHLEBO-BDS | grün |
| Phlebographie-Satzbibliothek: jede diktierte Pathologie ersetzt ihren Normalsatz N1–N4 (bzw. kommt danach), {…}-Teile nur wenn diktiert, fester Befund-Satz → Er | 15.12.2026 | unklar | ja | phlebo-satzbibliothek | PHLEBO-BIB-POPLITEA | grün |
| Standardbefund-Liste je CAS-Leistung (Titel, Normaltext, Normal-Ergebnis, Regeln, Status vorhanden/fehlt/doppelt/widersprüchlich) als Grundlage der Vorlagen. | 12.12.2026 | Georg | unklar | georg-standardbefunde-roentgen-1512 | STB-RO-ORTHOPANTOMOGRAMM_DES_KIEFER-_UND_GESICH, STB-RO-NASENNEBENHOEHLEN | grün |
| Kurzbefehl-Leiste mit 7 Zeichen direkt am Befundfenster (Tooltip mit Name, Wirkung, Sprachbefehl, SpeechMike-Taste; Unpassendes grau). | 12.12.2026 | Georg | unklar | nur-befund-leiste | NB-LEISTE | grün |
| „Alles unauffällig“ setzt Normaltext in allen Abschnitten; nach bereits Diktiertem wirkt es wie „Rest unauffällig“ (nur nicht diktierte Abschnitte bekommen Norm | 12.12.2026 | Georg | unklar | georg-befehl-alles-unauffaellig | GA-ALLES-UNAUFFAELLIG | grün |
| „Unverändert zur Voruntersuchung“ übernimmt den Vorbefund mit Datum in unsere Struktur (ohne Vorbefund Zeichen grau). | 12.12.2026 | Georg | unklar | nur-befund-unveraendert | NB-UNVERAENDERT, NB-BIB-UNVERAENDERT | grün |
| „<Region> nicht durchgeführt“ lässt den Abschnitt entfallen (per Klick: Abschnitt mit Cursor). | 12.12.2026 | Georg | unklar | georg-befehl-nicht-durchgefuehrt | GN-NICHT-DURCHGEFUEHRT | grün |
| Senf per Sprache übernehmen („Senf übernehmen“ / Leisten-Zeichen S). | 12.12.2026 | Georg | unklar | nur-befund-senf-alle | NB-SENF-ALLE, NB-BIB-SENF | grün |
| Umschalter „→ Vidierliste / → Schreibraum“ merkt sich die zuletzt gewählte Einstellung, kein Umschalten bei jedem Befund. | 12.12.2026 | Georg | ja | nur-befund-ziel | NB-NOTIZ-ZIEL | grün |
| Nach EOL zweiter Spracherkennungs-Durchgang (anderes Chirp-Modell, Fachwörter des Falls als Hinweis), Vergleich beider Mitschriften, harmlose Hörfehler korrigie | 12.12.2026 | Georg | nein (18.12.: nur Idee) | verworfen: stt-zweiter-durchgang | – | verworfen (Georg 18.12.2026) |
| Ansicht „Nur Befund“ ohne Diktatfenster, Änderungen erscheinen live im passenden Untersuchungsabschnitt. | 12.12.2026 | Georg | unklar | nur-befund-ansicht | NB-LIVE | grün |
| EOL während der Einarbeitung wird vorgemerkt und danach automatisch ausgeführt. | 12.12.2026 | Georg | unklar | nur-befund-eol-vorgemerkt | NB-EOL-VORGEMERKT | grün |
| Korrektur per Sprache („korrigiere X statt Y“), nie als Befundtext. | 12.12.2026 | Georg | unklar | nur-befund-sprachkorrektur | NB-KORRIGIERE, NB-STREICHE + Parität sprachkorrektur-durch | grün |
| Markierung bleibt beim Record fest und wird durch das neue Diktat ersetzt. | 12.12.2026 | Georg | unklar | nur-befund-markierung | NB-MARKIERUNG | grün |
| Beschreibung und Ergebnis sind gekoppelt (Änderung im einen zieht das andere nach). | 12.12.2026 | Georg | unklar | nur-befund-kopplung | NB-KOPPLUNG-ERGEBNIS, NB-KOPPLUNG-BESCHREIBUNG | grün |
| Sprachbefehl „Notiz: …“ geht als Hinweis ans Sekretariat, nie in den Befund. | 12.12.2026 | Georg | unklar | nur-befund-notiz | NB-NOTIZ-ZIEL | grün |
| Bei Ganzbein setzt das Senf-Programm den LAMA-Satz (Beinachse, HKA, MAD, Beinlängendifferenz) ins Diktat ein, sobald das LAMA-Ergebnis da ist – jetzt auch an Ge | 14.12.2026 | Georg | ja | ibl-lama | Prüfwort (Altbestand ohne Soll-Fall) | grün (Prüfwort) |
| Reine Sono-Fälle bekommen beim Öffnen das Gerüst (Titel + Normaltext) wie Röntgen (Abdomen, Hals, Weichteile, Nerven, Lymphknoten, Achillessehne, Bewegungsappar | 14.12.2026 | unklar | unklar | georg-geruest-vor-diktat | RH57-OEFFNEN, RH9-SCHULTER-OEFFNEN | grün |
| Ist ein Befund gesperrt, aber unauffällig, reicht das diktierte Ergebnis bzw. „Unverändert“ als eigener Satz. | 14.12.2026 | Georg | ja (18.12.) | georg-gesperrt-unveraendert-1812 | NB-GEORG1812-GESPERRT-UNVERAENDERT | grün |
| Diktierte Diagnose wird im Befundtext beschrieben (KI-Schritt aus Okt/Nov wieder drin) – Pflicht, ohne sie keine Freigabe. | 16.12.2026 | unklar | ja | diagnose-beschreibt | NB-KORRIGIERE, NB-STREICHE + Parität kl-befund-standardsatz, kl-eigene-beschreibung-gewinnt | grün |
| Vor jeder Freigabe Fähigkeiten-Vergleich (alter Weg ↔ neuer Weg) und Qualitätsvergleich an den Übungsfällen Okt/Nov. | 16.12.2026 | unklar | unklar | faehigkeiten-paritaet | RH123-DIAGNOSE-BESCHREIBT, DIAGNOSE-BESCHREIBT-KNIE-GERING-LINKS | grün |
| Der IB-Lab-Baustein für KaiScribe entsteht auch, wenn der Bericht im dcm4chee fehlt (Ergebnisse zusätzlich direkt aus der Plaza). | 13.11.2026 | unklar | unklar | ibl-text-immer | Prüfwort (Altbestand ohne Soll-Fall) | grün (Prüfwort) |
| Senf beschreibt DVT-Befunde morphologisch mit Lage, Schnittangabe und „(ohne Voraufnahme)“. | 20.11.2026 | unklar | ja | – | – | außerhalb KaiScribe-Befundtext (Senf/Spracherkennung) bzw. Rückfrage |
| Senf: relevanter Befund bleibt auffällig, auch wenn unverändert, mit Hinweis „unverändert seit X“. | 22.11.2026 | unklar | unklar | – | – | außerhalb KaiScribe-Befundtext (Senf/Spracherkennung) bzw. Rückfrage |
| Senf: serpiginöse Sklerosen als „am ehesten Knocheninfarkt“, ohne MRT-Empfehlung (außer Wachstum/Destruktion). | 22.11.2026 | unklar | unklar | – | – | außerhalb KaiScribe-Befundtext (Senf/Spracherkennung) bzw. Rückfrage |
| Senf berücksichtigt die Ergebnisse von IB Lab und Transpara (Wunsch, keine Zustimmung zu Fertigem). | 23.11.2026 | unklar | unklar | – | – | außerhalb KaiScribe-Befundtext (Senf/Spracherkennung) bzw. Rückfrage |
| Rho ≥ 7: „Knochendichtemessung (DEXA) empfohlen“ nur, wenn seit > 12 Monaten keine Haus-DEXA; sonst Datum und LWS-T-Score der letzten DEXA. | 30.11.2026 | Peter | unklar | rho-eine-regel | AB-RHO-8, AB-RHO-6 | grün |
| Senf übernimmt bei unauffälliger Mammographie den Vorbefund richtig. | 02.12.2026 | unklar | unklar | vorbefund-mammo-uebernahme | RH1-MAMMO-VORBEFUND | grün |

## B. Regelprüfung Nur-Befund-Weg (Stufe 3) – Dauer-Gate faehigkeiten_paritaet.json

Regeln aus dem Register + feste KaiScribe-Regeln, je ein Diktat durch denselben Weg wie EXE und Übung (ohne KI = was immer gilt). Vorher = 3.35.39/main vor diesem Auftrag, Ist = jetzt.

| Fähigkeit | Regel | Diktat | Ist |
|---|---|---|---|
| kl-befund-standardsatz | diagnose-beschreibt, kl-3 | Mäßiggradige Gonarthrose. | grün |
| kl-ergebnis-klammer | kl-ergebnis, georg-kl-adjektiv-zeile | Mäßiggradige Gonarthrose. | grün |
| kl-seite-ergebnis | kl-ergebnis (Format [Diagnose] [Seite] [Kompartiment]) | Geringe Gonarthrose medial. | grün |
| kl-femoropatellar | kl-knie-fp | Mäßige medial betonte Femoropatellararthrose. | grün |
| kl-eigene-beschreibung-gewinnt | diagnose-beschreibt (Brief Punkt 5) | Medial Gelenkspaltverschmälerung mit Osteophyten. / Mäßige Gonarthrose. | grün |
| ws-ohne-kl | georg-ws-ohne-kl (Grundregel 42) | Mäßige Osteochondrose L4/L5. | grün |
| fuss-winkel-streichen | georg-fuss-winkel-1512 | Hallux valgus. | grün |
| kurze-diagnose-ergebnis | diagnose-beschreibt (kurze Diagnosen) | Plantarer Fersensporn. | grün |
| schulter-reihenfolge | georg-schulter-reihenfolge | Enthesiopathie am Tuberculum majus. / Mäßiggradige Omarthrose. | grün |
| nie-im-uebrigen-am-anfang | 7/14b/21a Grundregel | Kleiner Gelenkerguss. | grün |
| ergebnis-nummeriert | ergebnis-format | Kleiner Gelenkerguss. / Geringe Gonarthrose. | grün |
| th-wirbel | ursula-th-wirbel | Osteochondrose TH 11/12. | grün |
| prozent | ursula-prozent | 50-prozentige Gelenkspaltverschmälerung medial. | grün |
| si-gelenksarthrose | georg-si-gelenksarthrose | SI-Gelenksarthrose beidseits. | grün |
| pleuraerguss-sinus | Grundregel 10 (Georg OK) | Kleiner Pleuraerguss rechts. | grün |
| humeruskopfhochstand | Grundregel 14a/18 | Humeruskopfhochstand. | grün |
| skoliose-achse | Grundregel 40a (SQUIRREL/Skoliose) | Flache rechtskonvexe Skoliose. | grün |
| erguss-normalsatz-weg | wid-erguss | Mäßiger Gelenkerguss. | grün |
| rest-unauffaellig | nur-befund (Normalbefund bleibt) | Unauffälliger Befund. | grün |
| beckenschiefstand | Grundregel 37b | Beckenschiefstand rechts um 6 mm. | grün |
| ergebnis-nie-unauffaellig-sono | 11 + Widerspruch (Stufe 3) | Konkrement in der rechten Niere, 5 mm. | grün – neu 17.12. |
| ergebnis-nie-unauffaellig-plaque | 11, 3y (Stufe 3) | Plaque in der ACI rechts mit einer Tiefe von 2,5 mm. | grün – neu 17.12. |
| ergebnis-nie-unauffaellig-nof | 11, 3l (Stufe 3) | Nicht ossifizierendes Fibrom im distalen Femur. | grün – neu 17.12. |
| ergebnis-nie-unauffaellig-aerobilie | 11, 3m (Stufe 3) | Aerobilie. | grün – neu 17.12. |
| beschreibung-nicht-im-ergebnis | Georg RH59 (Ergebnis = Diagnosen) | Knöchern durchbauter Gelenkspalt. / Zustand nach Arthrodese des Großzehengrundgelenks. | grün – neu 17.12. |
| ordinal-kein-satzende | georg-bezeichnung-seite (Fingernummer, Text nie verlieren) | Arthrose im DIP-Gelenk des 3. Fingers. | grün – neu 17.12. |
| neue-zeile-steuerwort | 3x Steuerbefehle | Osteochondrose L4/L5 neue Zeile Diskopathie L5/S1 | grün – neu 17.12. |
| unauffaellig-kein-befundsatz | 1/3ad Normalbefund als Gerüst | Unauffällig. | grün – neu 17.12. |
| weichteil-am-ende | 6 Weichteil-Satz ans Textende | Os trigonum. | grün – neu 17.12. |
| erguss-ansonsten-weichteile | wid-erguss | Kleiner Gelenkerguss. | grün – neu 17.12. |
| verlauf-oben-und-erster-punkt | 9, georg-verlauf-zuerst | Geringe Omarthrose. / Unverändert zur Voruntersuchung vom 12.03.2025. | grün – neu 17.12. |
| ergebnis-zweitens | georg-ergebnis-einfuegen | Geringe Gonarthrose. / Kleiner Gelenkerguss. / Zweitens Chondrokalzinose. | grün – neu 17.12. |
| sprachkorrektur-durch | nur-befund-sprachkorrektur | Kleiner Gelenkerguss. / Korrigiere klein durch mäßig. | grün – neu 17.12. |
| mtp-am-fuss | 3h MCP (Finger) vs. MTP (Zehe) | Arthrose im MCP-1-Gelenk. | grün – neu 17.12. |
| tvt-nie-dvt | 3af Venen TVT, nie DVT | DVT der Vena poplitea rechts. | grün – neu 17.12. |
| enthesiopathie-befund | georg-enthesiopathie | Geringe Enthesiopathie am Tibiakopf. | grün – neu 17.12. |
| nerv-unauffaellig | georg-nerv-unauffaellig | Unauffälliger Befund. | grün – neu 17.12. |
| trochantaer | ursula-schreibweisen | Fibroostose trochantere rechts. | grün – neu 17.12. |
| fraktur-dislokation-ein-punkt | georg-zusammengehoerig (Georg 18.12. bestätigt) | Fraktur der distalen Fibula. / Geringe Dislokation des distalen Fragments. | grün – 18.12. |
| tvt-normalsatz-weg | georg-tvt-ansonsten-1812 (Normalsatz mit „Ansonsten“) | TVT der Vena poplitea rechts. | grün – 18.12. |
| csa-patho-ergebnis | 3ac + 11 (Nerv verdickt mit CSA) | Der N. medianus im Karpaltunnel verdickt mit einer CSA von 14 mm². | grün – neu 17.12. |

Vorher rot und in diesem Auftrag behoben: Ergebnis „Unauffälliger Befund/Regelrechte Darstellung“ trotz diktierter Pathologie ohne Stichwort (Konkrement, Plaque, NOF, Aerobilie, TVT, Weichteilschwellung, Verlauf), „des 3. Fingers“ schnitt den Satz ab (Text verloren), „neue Zeile“ stand im Befund, Weichteil-Satz nicht am Ende (Regel 6), Erguss ohne „Ansonsten unauffällige Weichteile.“, Verlaufsvergleich nicht oben/1. Punkt, „Zweitens …“ stand wörtlich im Befund, „Korrigiere klein durch mäßig“ stand im Befund, MCP am Fuß, DVT statt TVT, „Unauffällig.“ als Befundsatz, CSA-Wert im Ergebnis.

Seit 18.12.2026 erledigt (Georgs Antworten C1/C2), offen-Liste leer – vorher offen: Fraktur + Dislokation als EIN Ergebnispunkt (georg-zusammengehoerig – Regel „ohne Log abgeleitet, Georg bestätigen“), Thrombose-Normalsatz der Beinvenen bei diktierter TVT (Wortlaut „Ansonsten …“ fehlt im Register).

Nur über den KI-Schritt bzw. Prompt geregelt (Prüfwort-Gate, kein fester Nur-Befund-Fall): 3c, 3k, 3l, 3m, 3n, 3p, 3q, 3r, 3s (< 10° keine Skoliose), 3u, 3v, 3w, 3y, 3z, 3aa, 3ab, 3ae – Diktat bleibt im Nur-Befund-Weg wörtlich (georg-diktat-woertlich).

## C. Rückfragen an Georg/Peter – BEANTWORTET (Georg 18.12.2026: „So wie du vorgeschlagen hast“, Karte #841)

Umgesetzt in kaiscribe-diagnose-beschreibung-n4, Quelle im Regel-Register „Georg 18.12.2026“, je Punkt ein Soll-Fall.

1. georg-zusammengehoerig: **JA** – Fraktur + Dislokation = EIN Ergebnispunkt („Distale Radiusfraktur mit geringer Dislokation
   des distalen Fragments nach dorsal.“), im Befund steht die Dislokation direkt hinter der Fraktur. Vermerk „ohne Log abgeleitet –
   Georg bestätigen“ entfernt. Soll-Fall NB-GEORG1812-FRAKTUR-DISLOKATION, Parität fraktur-dislokation-ein-punkt jetzt „da“.
2. Beinvenen-Duplex mit TVT: **JA** – der Normalsatz für die übrigen Venen bleibt im bestehenden Wortlaut mit „Ansonsten“ davor
   („TVT der Vena poplitea rechts. Ansonsten die V. femoralis, … ohne Hinweis auf Thrombose.“), Ergebnis = TVT. Phlebo-/Duplex-
   Satzbibliothek unverändert. Regel georg-tvt-ansonsten-1812, Soll-Fall NB-GEORG1812-TVT-ANSONSTEN, Parität tvt-normalsatz-weg „da“.
3. 3q „Bild wie bei …“ vs. „vereinbar mit“: **WIE DIKTIERT** – kein Austausch in beide Richtungen. Regel georg-wie-diktiert-1812
   (Nur-Befund-Weg rg), Soll-Fälle NB-GEORG1812-VEREINBAR-WIE-DIKTIERT und NB-GEORG1812-BILD-WIE-BEI-WIE-DIKTIERT. Der KI-Prompt
   des klassischen Wegs (auch kp) tauscht weiter „vereinbar mit“ → „Bild wie bei“ – kp nur mit Peters Wort.
4. Gesperrter, unauffälliger Befund: **JA** – das diktierte „Unverändert“ reicht als eigener Satz (Mammo-Vorbefund gesperrt,
   vorher wurde „Unverändert.“ verschluckt). Regel georg-gesperrt-unveraendert-1812, Soll-Fall NB-GEORG1812-GESPERRT-UNVERAENDERT.
5. Zweiter Spracherkennungs-Durchgang nach EOL: **NEIN** – nur Idee, nicht bauen. Im Register unter „verworfen“
   (stt-zweiter-durchgang) vermerkt.

<details><summary>Ursprüngliche Fragen (17.12.2026)</summary>

1. georg-zusammengehoerig: Fraktur + Dislokation („Distale Radiusfraktur.“ + „Geringe Dislokation des distalen Fragments nach dorsal.“) → EIN Ergebnispunkt „… mit geringer Dislokation …“? (Register: „ohne Log abgeleitet – Georg bestätigen“)
2. Beinvenen-Duplex mit TVT: soll der Normalsatz „… gut komprimierbar ohne Hinweis auf Thrombose“ für die übrigen Venen als „Ansonsten …“ bleiben – welcher Wortlaut?
3. 3q: „Bild wie bei …“ immer, oder im Befundtext „vereinbar mit“? (Register: unklar)
4. 14.12.: „Gesperrter, unauffälliger Befund – reicht das diktierte Ergebnis/„Unverändert“ als eigener Satz“ – war das eine Zustimmung zu einer gebauten Fähigkeit?
5. 12.12.: zweiter Spracherkennungs-Durchgang nach EOL – gewünscht oder nur Idee?

</details>
