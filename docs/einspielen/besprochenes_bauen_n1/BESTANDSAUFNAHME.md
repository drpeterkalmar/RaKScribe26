# kaiscribe-besprochenes-bauen-n1 – Schritt 1: Bestandsaufnahme (17.12.2026, 17:15)

Quellen: Konzept `kaiscribe-nur-befund-KONZEPT.md` §1–13 (+ §14–16 aus Chat/Briefen), Chat-Auszug ab 09.12. (244 Nachrichten),
Bau-Briefe grundgeruest-bau-a/b/c, Berichte `docs/einspielen/*`, git-Log main bis e7aa802 (3.35.45).
Ordi = KaiScribe-EXE auf X: (seit 15.12. 22:25 mit Nur-Befund-Ansicht für rg; spätere Tausche laut Berichten bis 3.35.4x).

| Thema | Quelle/Datum | Georgs Entscheidung (wörtlich) | gebaut? | in Ordi? | laufender Job | Aktion |
|---|---|---|---|---|---|---|
| §1–5 Nur-Befund-Ansicht, Live-Einarbeitung, EOL vorgemerkt, Sprachkorrektur, Markierung | Konzept, 12.12. | „Perfekt. Unbedingt verknüpfen. Punkt 5 passt auch gut.“ | ja, 3.35.15 (Übung), EXE 3.35.20 | ja (rg, seit 15.12.) | – | nichts |
| §6 Beschreibung ↔ Ergebnis (beide Richtungen) | Konzept, 12.12. | „ändert man ein Ergebnis … muss sich der Beschreibungstext auch ändern“ | ja: Ergebnis→Beschreibung (NB-KOPPLUNG-ERGEBNIS), Beschreibung→Ergebnis (NB-KOPPLUNG-BESCHREIBUNG, `_ergebnis_nachziehen`), Widerspruch rot | ja | Diagnose→Beschreibung n2 (3.35.43 auf main), n3 eingereiht | nichts doppelt; Rückrichtung ist belegt |
| §7 Schreibkraft/Ton-Sprung | 12.12. | „Schreibkraft ist heute mal egal“ (zurückgestellt) | – | – | – | bleibt AUSSEN |
| §8 Senf/Vorschlag per Sprache | 12.12. | „Übernahme per Sprache.“ | ja, Teil B 3.35.15; seit 3.35.41 „Vorschlag n übernehmen“ (Senf … weiter verstanden) | ja (Leiste S) | senf-sm-ibl-block-doppelt-n1-einspielen (wartet) | nichts |
| §9 Unverändert zur Voruntersuchung | 12.12. | „Die Sätze sollen in unseren Wortlaut alles soll standardisiert werden.“ | ja, Teil B 3.35.15 (Leiste ≡, „Knie unverändert“) | ja | – | nichts |
| §9 Tagesliste Wortlaute an Georg | 12.12. | „am Ende des Tages schickst du uns eine Liste …“ | Werkzeug ja (`tools/uebung/tagesliste_vorbefund.py`), sammelt nur in der Übung | nein (Ordi-EXE sammelt nicht, kein Versand-Cron) | – | offen → in die gesammelte Rückfrage + Folgeauftrag (Sammeln in der EXE + Abendliste) |
| §10 Jahres-Auswertung Wortlaute | 12.12. | „Du machst eine Liste und ich checke diese …“ | Satz-Bibliothek 168 Sätze (3.35.16); 110 Wortlaute ohne Kurzliste (3.35.43) | ja | – | „Kurzliste Georg“ bleibt AUSSEN (Georg prüft) |
| §11 Kurzbefehl-Leiste links | 12.12. | „Ja passt.“ (links) | ja, 7 Zeichen + ⋯, Tooltips, diktierbar (3.35.15 / EXE 3.35.20) | ja | – | ⋯ bekommt „Vorschau“ (Druckansicht, unten) |
| §12 Schreibarbeitsplatz | 12.12. | Herkunft 2 Klassen, Notiz → Hinweisleiste, gelb + Rückfrage, Umschalter merkt letzte Wahl je Arzt | ja, Teil C 3.35.16 (Übung, Schalter je Arbeitsplatz Standard aus); Umschalter → Vidierliste/→ Schreibraum in der EXE; Roboter lässt „Schreibraum“ liegen (ris-mods 2.5.46) | Umschalter ja; Schreibraum-Ansicht der Damen nein (Einschulung erst nach Georgs Freigabe) | – | nichts bauen; Einschulung wartet auf Georg |
| §13 KI-Mithören | 12.12. | „Passt“ (Mitlauf zuerst) | stiller Mitlauf seit 12.12. | – | kaiscribe-mithoeren-mitlauf-bericht (ab 27.12.) | bleibt AUSSEN bis Bericht |
| §14 Sono allein | 14.12. | (Frage) „Die sonstigen Sonographien … laufen nach unserem neuen Schema oder?“ | ja (Gerüst für Sono allein; usob über Georgs Standardbefunde 15.12.) | ja | – | nichts |
| §14 Mammo / Mamma-Sono im Nur-Befund-Gerüst | 14.12. Chat | (Hermes-Erklärung, Georg ohne Gegenrede) | nein: Mammo-Aufträge → alte Ansicht (Vorbefund-Übernahme + Kompakt-Mammo 3.35.27 für kp) | – | – | Reihenfolge laut Nachtrag Platz 8; nur wenn bis 03:45 grün, sonst nächste Nacht |
| §15 Nervensono | 17.12. | „Du sollst die Möglichkeit eines Nervendiktates für das gesamte System bauen“ | ja, 3.35.45 | Tausch 18.12. 04:00 | kaiscribe-nervensono-n1-vm (ab 20:15) | nichts doppelt |
| §16 Nachbefund | 16./17.12. | „Ja aufnehmen.“ / Bau-Go 17.12. | ja, 3.35.42 (wirkt mit Brücken-Befundstand) | Tausch 18.12. 04:00 | kaiscribe-nachbefund-n2-bruecke | nichts doppelt |
| Diagnose → Beschreibung Regeln/Wortlaute | 16.12. | „Wir sagen diagnose und du beschreibst. Bei jeder Untersuchung“ | n1 + n2 (3.35.43) auf main | Tausch 18.12. | n2-uebung eingereiht, n3 | nichts doppelt |
| **Druckansicht / Befund-Vorschau** | 16.12. Frage, 17.12. Nachtrag 1 | „Ja“ zur Druckansicht | **nein** | nein | – | **jetzt bauen** (Priorität 4 der Nacht) |
| Parität RH102, RH59 Punkt/Senf-Kopplung Herkunft | 16./17.12. | – | in Arbeit | – | kaiscribe-paritaet-rh102-n1, kaiscribe-rh59-…-herkunft | nicht anfassen |
| DEXA, Plaza-Schreiben, US-/Mammo-/DEXA-Standardbefunde aus dem Sheet | – | DEXA bleibt draußen; Sheet: „Georg schaut noch“ | – | – | – | bleibt AUSSEN |

## Ergebnis Schritt 1
Fast alles Besprochene ist schon gebaut und in der Ordi (Teile A–C, Nervensono, Nachbefund, Diagnose→Beschreibung n2).
Wirklich offen: (1) **Druckansicht/Befund-Vorschau** (neu, Georgs „Ja“ 17.12.) – wird jetzt gebaut, hinter Schalter
(rg an, kp aus). (2) **Mammo/Mamma-Sono im Nur-Befund-Gerüst** – Platz 8 der Nacht, nur wenn grün. (3) **Tagesliste
Wortlaute** sammelt bisher nur in der Übung, nicht in der Ordi – Rückfrage/Folgeauftrag.

## Kurzstand an Georg (5 Zeilen)
1. Fast alles Besprochene läuft schon: Leiste links, Vorschlag per Sprache, „Unverändert zur Voruntersuchung“, Schreibraum-Umschalter, Nervensono, Nachbefund.
2. Neu gebaut wird heute Nacht die Befund-Vorschau mit Briefkopf („Vorschau“ sagen oder ⋯ → Vorschau), nur zum Ansehen.
3. Mammo/Mamma-Sono im neuen Gerüst kommt nur, wenn bis 03:45 alle Prüfungen grün sind, sonst in der nächsten Nacht.
4. Die abendliche Wortlaut-Liste sammelt bisher nur die Übung, nicht die Ordi – dazu kommt eine kurze Rückfrage.
5. Ordi bekommt nur, was ganz grün ist; der Tausch-Auftrag startet 04:00.
