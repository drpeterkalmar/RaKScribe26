# Bericht kaiscribe-sm-becken-n1 – Senf im SpeechMagic-Fenster „durcheinander“ (15.12.2026, kp)

Teil 1 (Bau, tagsüber): Ursache aus dem VM-Log belegt, Code + Tests, alles auf main. Nichts an Büro-PC/Befund-PCs.
Einspielen + Abnahme = Folgeauftrag `kaiscribe-sm-becken-n1-einspielen` (eingereiht, Ressource ordi + automaten-vm).

## Ursachen (Log `rakscribe.log` 15.12., Senf-Ablagen, IB-Lab-Bausteine – nur gelesen, maskiert)
1. **IB Lab überschriftslos vor dem Senf (RH 65 Becken, RH 115 Fuß):** Der SM-Wächter fügte SM_IBL-Sätze und Senf in EINEM
   Einfügen ein – die IB-Lab-Sätze absichtlich ohne Rahmen davor (`_rahmen_einfuegen`), die FROG-Begriffe ohne Punkt.
2. **„IB Lab: (Senf zu HIPPO: unauffällig)“ (RH 65):** Der Senf-Abgleich der VM strich „bü · unauffällig“, weil HIPPO
   pathologischer war, und ließ für SpeechMagic nur diese Klammer stehen (der HIPPO-Satz kommt ja über SM_IBL). Dabei ging
   auch die Vergleichsangabe „(Vergleich: Voraufnahme vor 12 M)“ verloren.
3. **Leerzeilen / Vergleich (RH 115):** Leerzeilen zwischen den Blöcken stammten aus senf-struktur-aufraeumen-n1; der Satz
   „Vorfuß-AP nicht mit Voraufnahme vergleichbar (dort nur seitlich bzw. LWS)“ kam so vom Opus-Senf.
4. **RH 107 Ganzbein:** Senf („Ganzbeinaufnahme im Stand: unauffällig“) wurde 13:12:23 eingefügt, die 3-s-Kontrolle fand
   ihn, 10 s später war er samt Rahmen weg und der Text länger → Wächter deutete „vom Arzt gelöscht“ und legte nicht nach;
   beim Wiederöffnen 15:04 kam nur die LAMA-Zeile, **mit „rechts“** eingefügt – auch sie war 10 s später wieder weg. Das
   Muster „Senf weg, Diktat sonst verändert“ gab es am 15.12. 22× (kp und rg, je 11× nach 10 s bzw. 30 s): SpeechMagic
   schreibt beim Erkennen das ganze Feld neu. Der sichtbare Satz ohne „rechts“ stammt also nicht vom Wächter (Beleg im
   Folgeauftrag). Der LAMA-Baustein hatte den Herstellerhinweis „Patientenalter außerhalb der Altersgrenze“ und trotzdem
   einen Ergebnissatz.
5. **RH 164 Mammo:** v1 (Senf unauffällig) 16:35:27 eingefügt; v2 (Vara suspekt 84/100) 16:35:42 erkannt; 9 Versuche
   „Text weicht ab“ – das Einfügen IN den Rahmen über Zeichenpositionen passt nicht mehr, sobald im Feld diktiert wurde.
   Kein Ausweichweg, keine Warnung → still verloren.
6. Becken-Schiefstand „rechts tiefer“ + Beinlänge „rechts länger“: Code zeigt nur die HIPPO-Sätze wörtlich – nicht geändert
   (Georg prüft bis 17.12.).

## Fix
**KaiScribe 3.35.28 (RaKScribe26, main fc4a3ef):**
- IB-Lab-Sätze mit Überschrift „IB Lab (HIPPO):“ IM Senf-Rahmen nach den Untersuchungs-Blöcken, jeder Satz mit Punkt;
  ohne Senf eigener Block mit Überschrift. Alle Module (HIPPO, FROG, LAMA, KOALA, SQUIRREL, PANDA).
- „(Senf zu HIPPO: unauffällig)“ → „⚠ Prüfen: Senf unauffällig – HIPPO grenzwertige Überdachung des rechten Hüftkopfes“.
- IB Lab meldet eine Fehlstellung, die der Senf zur selben Region nicht nennt → „⚠ Prüfen: FROG meldet Metatarsus primus
  varus links, Digitus quintus varus links – im Senf nicht genannt“ (nur Hinweis, kein Abgleich).
- Vergleichs-Meta raus aus dem Befund, genau EINE Vergleichszeile „Vergleich: Voraufnahme vor ca. 6,5 J (nur seitlich,
  nicht direkt vergleichbar)“, fremde Regionen fallen mit; keine Leerzeile im SpeechMagic-Rahmen (Senf-Feld: nur keine
  Leerzeile mehr vor dem Vergleich).
- Nachtrag v2 nie still: passt er nicht in den Rahmen → im selben Versuch eigener Block „————Senf (Nachtrag)————“ am Ende
  (nur in der Diktatpause, ans Textende, nie ins Diktat). Vara ≥ 76 bzw. Senf jetzt auffällig → erste Zeile
  „⚠ Vara suspekt 84/100 re. – Senf-Nachtrag“. Geht gar nichts (aufgegeben/Diktat zu) → Warnfenster am PC (bestehender Weg
  der Rahmen-Warnung) + Logzeile „auffälliger Senf-Nachtrag NICHT eingefügt“. Gilt für IB Lab, Vara, Rho.
- Senf ganz weg, Text des Arztes vollständig da und nur länger → „SpeechMagic hat beim Erkennen überschrieben“, erneut
  einfügen (höchstens 2× je Öffnen). Ändert der Arzt seinen Text, bleibt es bei „nichts nachgelegt“.
- IB Lab Hersteller-Ausschluss („außerhalb der Altersgrenze“) → kein Ergebnissatz, nur „IB Lab LAMA: Patientenalter
  außerhalb der Herstellergrenze – Messwerte nur orientierend.“ (Gerüst + SpeechMagic; Regel `ibl-hersteller-ausschluss`,
  Soll-Fall `RH107-LAMA-ALTERSGRENZE`). Seite bleibt immer wörtlich.

**ris-mods (main ed484e2e):** Abholer 1.3.27 (gleiche Ausschluss-Regel an der Quelle, alle Module, MAD-Norm unverändert),
senf_abgleich 1.13.0 (Vergleich bleibt als eigene Zeile, wenn IB Lab den „unauffällig“-Satz ersetzt), server_senf 1.22.0
(Senf-Regel R15: Vergleichbarkeit/fremde Regionen nie im Befund-Text). Senf nie schärfer formuliert.

## Tests
- Neu `tests/offline/test_sm_becken.py`: 4 maskierte Soll-Fälle (RH 65, 115, 107, 164) inkl. „Text geändert → Nachtrag am
  Ende“, „Text weicht ab → eigener Block“, „nichts geht → Warnung“ – grün. Angepasst: test_sm_einfuegen, test_senf_struktur,
  test_senf_titel, test_senf_je_untersuchung, test_sm_waechter_absturz (neues Soll statt Leerzeilen/„(Senf zu …)“).
- Alle 112 Offline-Tests der CI-Liste: grün bis auf 4, die auch ohne diese Änderung am Mac rot sind (deploy_guard: yaml
  fehlt; maske_ablauf; live_anzeige_aus; sm_waechter_absturz „Hängender Empfänger“ Thread-Timing). Soll-Fälle 58/58.
- ris-mods: opus_senf 476 grün, ibl 757 grün (+ 5 neue Tests).

## Offen → Folgeauftrag `kaiscribe-sm-becken-n1-einspielen`
Freigabe-Beleg + Release 3.35.28, Tausch (Peters „gleich fixen“), ris-mods auf die VM, Abnahme 451898, erster echter
kp-Fall als Beleg, RH-107-Endtext gegen die eingefügte LAMA-Zeile, Tagesbilanz „überschrieben → erneut“.

## Abschluss
Ich habe die Ursachen im Log gefunden und alles umgebaut; es ist noch NICHT eingespielt (das macht der Folgeauftrag heute
Abend, mit Sicherung und Rückweg).
- IB-Lab-Sätze stehen künftig mit Überschrift „IB Lab (HIPPO):“ im Senf-Rahmen, mit Punkt, nie mehr davor.
- Statt „(Senf zu HIPPO: unauffällig)“ kommt eine klare Zeile „⚠ Prüfen: Senf unauffällig – HIPPO …“; nennt IB Lab eine
  Fehlstellung, die der Senf nicht hat, ebenfalls „⚠ Prüfen“.
- Vergleich nur noch in einer Zeile („nur seitlich, nicht direkt vergleichbar“), keine fremde Region, keine Leerzeilen.
- Ein später Nachtrag (z. B. Vara 84/100) geht nie mehr still verloren: notfalls als eigener Block am Ende mit
  „⚠ Vara suspekt 84/100 re.“, sonst Warnfenster. Bei RH 164 war es 9× am Einfügen gescheitert.
- Ganzbein: Der Senf war da, SpeechMagic hat ihn beim Erkennen überschrieben (am 15.12. 22×); jetzt kommt er dann noch einmal.
  Bei IB-Lab-Altersgrenze kommt nur noch der Hinweis statt eines Ergebnissatzes.
