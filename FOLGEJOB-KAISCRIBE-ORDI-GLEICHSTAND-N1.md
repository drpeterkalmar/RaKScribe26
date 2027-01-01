# Ordi = Übung für rg: Tausch und Abnahme

Bericht: BERICHT-KAISCRIBE-ORDI-GLEICHSTAND-N1.md. Freigabe und Übung macht `kaiscribe-ordi-gleichstand-n1-einspielen`. Tausch Mo 04.01.2027 ab 17:35, Reserve Di 05.01. ab 17:35, letzte Reserve Mi 06.01. (Ordi zu). Georgs erster Ordi-Tag: 07.01.
Fest: je Abend ein Tausch, Testpatient 451898 nie vidieren, CAS nicht ändern, nichts hart beenden, kp unverändert, Repo öffentlich.

## Dateien für X:\KaiScribe\Daten (im Tausch, vorhandene vorher sichern)
1. `birads_merkmale.json` = Kopie der Live-Datei des Übungsdienstes (`<Übungs-Basis>\daten\birads_auswahl.json`), sha256 beider Dateien vergleichen. NIE ins Repo, nicht in Berichte oder Chat. Fehlt sie: Knopf aus, kein Fehler.
2. `befund_texte_rg.json` frisch (`befund_texte_export.py … --pruefen`, Exit 0). Ohne die Datei fehlen Georgs bestätigte Wortlaute.
3. `birads_auswahl_an.json` (Knopfstand) legt KaiScribe selbst an. `ordi_funktionen.json` nur anlegen, wenn etwas aus soll.

## Rückwege ohne neue EXE (gelten ab dem nächsten geöffneten Fall)
`X:\KaiScribe\Daten\ordi_funktionen.json`, z. B. `{"rg": {"cursor_nachsatz": "aus"}}`. Datei weg = alles an.

| Name | schaltet aus |
|---|---|
| saetze_einordnen | Einordnen der Sätze, „Nicht im Befund“ / „doch übernehmen“, neue Befehle |
| cursor_nachsatz | Nachdiktat an der Cursorstelle |
| nerven_antworten | Antworten zum Nervenblatt und neue Normwerte |
| mammo_herd | Brust-Normalsätze weichen dem diktierten Herd, Hinweis „BI-RADS bitte diktieren“ |
| mammo_befundkonstanz | Befundkonstanz Mammographie |
| birads_auswahl | Merkmal-Auswahl (oder Datei aus 1. entfernen) |
| klassifikation_erkennen | Grad aus der Beschreibung, Vorschlagszeile |
| handsatz_bleibt | von Hand eingefügter Normalsatz bleibt |
| ohne_vorlage | Untersuchung ohne Vorlage / DEXA wieder in der alten Ansicht |
| nerven_regeln | Nervenregeln vom 01.01.2027 abends (Hörfehler, Osborne, Luxation, Maße, Auswahl des Nervs) |
| ansage_nie_im_befund | Ansage der Untersuchung als eigener Satz, nie im Befund |
| empfehlung_ergebnis | Empfehlung nur ins Ergebnis |
| ergebnis_diktiert | diktiertes Ergebnis nie doppelt |

Alles zusammen: `ganzes_diktat.json` `{"rg": "aus"}` → rechnet wie vor dem ganzen Diktat, damit sind auch alle Funktionen oben aus. Rho: `rho_automatisch.json`. Letzter Weg: `vm_tausch.py zurueck`.

## Abnahme als rg am Testpatienten 451898
Sollwert ist immer der Text der Übung bei gleichem Diktat, Zeichen für Zeichen.
1. Knie: „Mäßige Gonarthrose.“, dann „Es betrifft links.“ → Zeile „Nicht im Befund“ mit „doch übernehmen“; antippen; „Rückgängig.“ nimmt es heraus.
2. Cursor vor einen Satz im Befund setzen, Aufnahme, kurzer Satz → steht genau dort. Danach ohne Klick diktieren → normal eingeordnet.
3. Befehle: Streiche, Neu ordnen, Vorschlag übernehmen/einarbeiten, „… noch einmal“, Rückgängig; einen davon über die Tippzeile.
4. Wirbelkörper mit Höhenminderung in mm/% → Vorschlagszeile; antippen, zurücknehmen.
5. Mamma-Sono: Herd diktieren → Merkmale antippen, Knopf aus/ein (auch am zweiten PC gleich). Es wird nie ein BI-RADS-Wert vorgeschlagen; ohne Wert kommt „BI-RADS bitte diktieren“.
6. Nervensono (Medianus, Ulnaris mit Normwert, Saphenus); „unauffällig“ bleibt Vorlagentext.
7. Widerspruch diktieren → Normalsatz weg bzw. gelber Hinweis neben dem Befund.
8. Untersuchung ohne Vorlage und DEXA → leeres Feld, das Diktat steht als Text da. Rho-Abschnitt von Hand löschen, weiter diktieren → kommt nicht wieder.
9. ☰: Handbuch öffnet, Spickzettel zeigt die neuen Sätze. EOL/Schreibraum: Text wie im Feld, Notizen im Schreibraum.
10. Eine Funktion über `ordi_funktionen.json` aus → nächster Fall ohne sie; Datei wieder entfernen.
11. kp: ein Fall wie bisher. Wartezeit nach „Fertig“ messen.
Rot und am selben Abend nicht behebbar: nur diese Funktion ausschalten, Rest bleibt, im Abschluss nennen.

## Nachdiktat aus der Vidierliste
Kommt erst dazu, wenn `kaiscribe-nachdiktat-vidierliste-n1-abnahme` am Testpatienten grün ist: dann `NACHDIKTAT = rg` in der config.ini auf X: (vorher sichern; Rückweg: Zeile entfernen). Vidierte Befunde werden nie angefasst. Danach die Ausnahme `nachdiktat` in `tools/uebung/gleichstand.py` streichen und `nachdiktat.ordi` auf `["rg"]` setzen.
