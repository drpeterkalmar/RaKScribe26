# Bericht kaiscribe-uebung-mamma-geruest-oeffnen-n1 (29.12.2026)

Brustfälle der Übung öffnen für rg mit Gerüst, Vorbefund und Knopf „BI-RADS ein/aus“. **Gebaut und auf main, noch nicht in der Übung** (Teil 2, gebündelt mit `kaiscribe-senf-ansage-prueffaelle-n1-einspielen`).

## Ursache
- Nicht `/api/live`, wie vermutet, sondern `/api/nurbefund`: Der Dienst nahm den Mammo-Schalter des Arztes, der den Fall damals befundet hat, nicht den des angemeldeten. Bei Fällen von kp oder anderen Ärzten kam „kein Gerüst“ (409). Bei Georgs eigenen Fällen war es schon richtig.
- Was der Browser beim Öffnen zeigte: den richtigen vorgerechneten Text, aber ohne Grau und ohne Knopf.
- **Schlimmer als gemeldet:** Nach dem ersten diktierten Satz rechnete der Dienst ohne Gerüst. Titel und übernommener Vorbefund verschwanden, es blieb nur der diktierte Satz.
- `/api/live` antwortet bei Brustfällen weiter mit 409. Das gehört zur klassischen Ansicht und bleibt unverändert; „Nur Befund“ braucht es nicht.

## Geändert
- `Fassung.mammo_sicht` und `Dienst.nur_befund`: Bei Brustfällen gelten die Schalter des Angemeldeten, wie beim vorgerechneten Gerüst und in der EXE.
- Web: Der Knopf erscheint beim Öffnen auch dann, wenn schon weitergeschrieben wurde, bevor die Antwort da ist. Der Text bleibt.
- Regeln für Vorbefund, Sperre und Mamma-Sono allein sowie EXE und Ordi: nicht angefasst.

## Geprüft
- Neuer Test `test_uebung_mamma_oeffnen.py` (in GitHub Actions): vorher rot, jetzt grün. Sechs Fallarten × rg, kp, anderer Arzt: Öffnen = vorgerechnet = EXE, Knopf, erster Satz, kein BI-RADS-Wert dazu. Gegenproben: kp angemeldet, Röntgen und DEXA bit-gleich.
- Vier neue Soll-Fälle `MO-…` und Regel `mamma-oeffnen`: laufen in jeder Freigabe mit, EXE-Kette und Browser.
- Browser-Probe `e2e_birads.py` PC und Handy 38/38 grün, mit Fällen eines anderen Arztes: Öffnen, Knopf, erster Satz, Herd mit Auswahl, Rücknahme, Aufnahme.
- Alle Soll-Fälle (EXE-Kette), Festschreibung, Regel-Register und die Übungs-Tests grün, `tsc` und `eslint` sauber. Kosten 0 $.

## Offen für Teil 2
- Volle Freigabe mit Browser-Soll-Lauf und VM-Gate, Release, Einspielen, Beleg an der laufenden Übung.
- Zählung aller Brustfälle auf der VM (`mamma_zaehlung.py`, nur lesend, nur Zahlen).

## Beleg in der Übung (30.12.2026, 3.35.124)
- Zählung: 1327 Brustfälle, alle mit Gerüst und Knopf; 1301 gleich vorgerechnet. Die 26 Abweichungen: Text der Prüfzeile, „solide“ im Sono-Satz (bestehende Regel, Karte angelegt), Einheit. Angezeigt wird immer der live gerechnete Text.
- Stichproben anderer Arzt (mit/ohne Vorbefund, Sono allein): Gerüst sofort, Titel und Vorbefund bleiben, Auswahlzeile da. Klick und Rücknahme im E2E grün. Karte #977 fertig.

## Abschluss
Beim Öffnen eines Brustfalls stehen jetzt Gerüst, Vorbefund (wenn vorhanden) und der Knopf „BI-RADS ein/aus“ sofort da, auch bei Fällen anderer Ärzte.
Das klappt in allen 1327 Übungs-Brustfällen.
