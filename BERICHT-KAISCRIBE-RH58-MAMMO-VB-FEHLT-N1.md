# kaiscribe-rh58-mammo-vb-fehlt-n1 – RH58/RH74: „kein Vorbefund übernommen“ + alte Mammo-Maske links (18.12.2026)

## Ursache (belegt aus dem Log, nur gelesen)
`X:\KaiScribe\Programm\rakscribe.log.1` und `X:\KaiScribe\Daten\protokolle\bruecke_CASWS10.log`, gelesen über die Automaten-VM
(`tools/vm/x_lauf_hetzner.py`, nur Lesen, nach 13:30). casdb wurde nicht gebraucht, CAS nicht berührt.

| Fall | Brücke | KaiScribe |
|---|---|---|
| RH58 (mam4 + usmo, rg) | 11:03:15 Leistungen + Kontext (Vorbefund 20251126103, Mammo, ACR/BI-RADS) in derselben Sekunde | 11:03:20 Leistungen → Gerüst → `Nur Befund an … Vorbefund nein`; **11:03:21** Kontext mit Vorbefund – nie nachgetragen |
| RH58 neu geöffnet | 11:09:57 „ersetzt“ | 11:10:00 **`[MASKE] … gezeigt`**, `kein Gerüst – alte Ansicht` → das „Kastl links“ |
| RH74 (mam4 + usmo, rg = Mammo) | 11:30:09 Leistungen + Kontext (Vorbefund 20251204024) | 11:30:10 Sitzung `Vorbefund nein`, Kontext im selben Takt danach |

1. **Vorbefund fehlt (beide Fälle, alle Untersuchungsarten):** Im CAS-Takt liest KaiScribe zuerst die Leistungen und baut
   sofort Gerüst + Nur-Befund-Sitzung. Der Vorbefund (Kontext-Datei) wird erst danach gelesen. Die Sitzung hatte ihn als
   „keiner“ gespeichert und bekam ihn nie. Folge: Mammo-Gerüst zeigt „kein Vorbefund übernommen“ (ohne Grund), und
   „unverändert“ ergibt bei jeder Untersuchung „Keine Voruntersuchung vorhanden“. Der Vorschlag (Senf) und die Maske lesen den
   Vorbefund getrennt, darum hatten sie ihn.
2. **Maske links:** Beim zweiten Öffnen desselben Falls stand das unberührte Gerüst noch im Feld.
   `_normalgeruest_pruefen` brach mit „Gerüst steht schon“ ab, ohne die Nur-Befund-Sitzung des neuen Auftrags zu starten.
   Darum lief die alte Ansicht, und die Mammo-Maske (v3.15.0) ging auf. Das hätte jeden Fall treffen können, der neu geöffnet
   wird.
3. Die Brief-Vermutung (US-Teil als Vorbefund) war es nicht: Die Brücke liefert den Mammo-Befund („Mammo, Werte acr/birads“).

## Behoben (main 3.35.58, c74b26b; enthält 3.35.57)
- `nb_sitzung.Sitzung.vorbefund_nachtragen` + `RaKScribe._nb_vorbefund_nachgekommen`: Kommt der Kontext nach dem Öffnen,
  übernimmt die Sitzung den Vorbefund (alle Untersuchungsarten). Das Mammo-Gerüst wird mit Vorbefund neu gebaut und neu gezeigt,
  solange es nicht von Hand geändert ist. Läuft gerade eine Aufnahme, rechnet das nächste Ereignis mit dem Vorbefund.
- `_normalgeruest_pruefen`: Derselbe Fall, neu geöffnet, startet wieder die Nur-Befund-Sitzung (nie mehr stille alte Ansicht).
- `_maske_pruefen`: Keine Mammo-Maske, solange die Nur-Befund-Ansicht mit Mammo-Gerüst gilt. Neuer Schalter je Kürzel
  `nur_befund_regeln.json → mammo_maske_aus: ["rg"]` (auch in der alten Ansicht). kp unverändert.
- `voruntersuchung.mammo_geruest`: „kein Vorbefund übernommen“ nennt immer den Grund (kein Vorbefund vorhanden / Brief leer /
  keine Mammographie / BI-RADS …). `ist_mammo` erkennt auch einen Vorbefund über die Mamma-Sono-Leistung bzw. das Kürzel mam*
  mit eigenem Mammographie-Feld. Der Kopf „Vergleich mit einer Untersuchung Dezember 24“ (Georgs Brief) wird zum Datum des
  Vorbefunds, nur im Nur-Befund-Gerüst (maske.py/kp unberührt).
- Regel `nb-vorbefund-nachgekommen` + Soll-Fälle NB-MAMMO-RH58-VB-UEBER-SONO, NB-MAMMO-RH74-UNVERAENDERT, NB-MAMMO-OHNE-VB-GRUND
  (von Hand geprüft: Vorbefund wörtlich bis ACR/BI-RADS, ohne Empfehlung/Gruß/Befunder, Datum ersetzt, „unverändert“ doppelt nichts).

## Prüfungen (Hetzner, tkinter-Attrappe)
- EXE-Ablauf `test_nur_befund_exe_ui.py` mit neuen Abschnitten (RH58 spät kommender Vorbefund, RH58 neu geöffnet, RH74
  „unverändert“ vor dem Vorbefund, rg ohne Maske, anderes Kürzel mit Maske wie bisher): ALLES GRÜN.
- Soll-Fälle 172/172 (vor dem Rebase) bzw. nach dem Rebase mit 3.35.57 grün (`soll_faelle.py`), Regel-Register grün.
- Ganze test.yml-Offline-Liste (130) vor dem Rebase grün. Ausnahme: `test_vorbefund_datum.py` „Kombi“ war einmal unter Last
  rot (Reihenfolge paralleler Attrappen-Antworten, Code dort unverändert) und danach allein 8/8 grün.
- Nach dem Rebase unter der Push-Sperre: 8 Kern-Gates + Soll-Fälle grün.
- Offen (geht am Hetzner nicht): Browser-Freigabe, Release-Bau, Windows-UI-Test, VM-Gate, tsc/eslint → Folgejob.

## Einspielen
Folgejob **`kaiscribe-rh58-mammo-vb-fehlt-n1-einspielen`** (Mac, Ressource ordi, prio 1, startet nach diesem Job). Er macht
Freigabe 3.35.58 und den Tausch sofort (Georgs „alles gleich in die Ordi“, nie während eines Diktats), danach die Abnahme und
die Meldung in RaK Sonstiges. Auftrag: `FOLGEJOB-KAISCRIBE-RH58-MAMMO-VB-FEHLT-N1-EINSPIELEN.md`.

Arbeitsdateien: `~/cj/work/kaiscribe-rh58-mammo-vb-fehlt-n1/` (Log-Leser, Log-Auszug ohne Patientendaten, Soll-Fall-Bauer, Gates).

## Abschluss
RH58 und RH74: Der Vorbefund war da. Die Brücke liefert ihn aber 1 Sekunde nach den Leistungen, und KaiScribe hatte das Gerüst zu dem Zeitpunkt schon ohne ihn gebaut.
Das passierte bei jeder Untersuchungsart. Jetzt trägt KaiScribe einen später kommenden Vorbefund nach, und bei der Mammo steht er sofort im Befund.
Das Kastl links (alte Mammo-Maske) kam, weil der Fall ein zweites Mal geöffnet wurde. Dann sprang KaiScribe in die alte Ansicht.
Das ist behoben, und für rg geht die Maske jetzt nie mehr auf. Bei kp bleibt alles wie bisher.
„kein Vorbefund übernommen“ nennt jetzt immer den Grund.
Version 3.35.58 ist fertig, alle Prüfungen am Server sind grün, und drei neue Soll-Fälle sind dabei.
Die Freigabe und der Tausch in die Ordi laufen jetzt als Folgeauftrag, sofort im heutigen Fenster. Das Ergebnis kommt automatisch in diesen Chat.
