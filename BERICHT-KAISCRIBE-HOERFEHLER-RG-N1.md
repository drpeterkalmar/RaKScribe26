# Georgs Aussprache lernen (kaiscribe-hoerfehler-rg-n1, 26.12.2026)

1. **Gelernt:** 49 Hörfehler von Dr. Riegler. 39 werden automatisch ersetzt, 10 nur nachgefragt. Jede Nacht um 04:00 kommen neue dazu.
2. **Vorher/nachher:** In 93 Ordi-Diktaten sind 44 Stellen (27 Diktate) richtiggestellt, unbekannte Wörter 300 → 269. In 32 Übungsdiktaten 1 Stelle (79 → 78). Gegenprobe: 517 fertige Befunde, 0 falsche Änderungen.
3. **Beispiele:** „Keringer dorsaler Fersensporn“ → „Geringer …“, „Status post HTB“ → „Status post Hüft-TEP“, „semim suspects“ → „semi-suspekt“.
4. **Unsicher:** „keiner/kleiner“ (Erguss, Osteophyt), „mäßig gerade gehen“, widersprüchliche Seiten. Da bleibt der Wortlaut, die Frage steht nur im Schreibraum.
5. **Übung:** seit 26.12. 13:18 mit Version 3.35.93 (Seite neu laden). **Ordi:** Tausch geplant 04.01.2027 abends, Abnahme bis 05.01., Kontrolle 07.01. (#950).
6. **Nicht gemacht:** Fachwörter als Erkennungshilfe (Soll 5), weil das ohne neuen Ton nach außen nicht prüfbar ist. Für kp aus. Testkosten 1,39 $.

## Technik
- Liste: `misheard_words.json` → `person.rg`; Schalter `nur_befund_regeln.json: hoerfehler_person.kuerzel`. Lernen: `tools/fehlhoer/person_lernen.py`, Verteilung `vm_verteilen.py` in alle Übungs-Fassungen.
- Freigabe 3.35.93 grün (Mac, 26.12. 12:26), Paritäts-Tor grün, vier Soll-Fälle auf der Live-Fassung richtig. RH11 vom 23.12. („aufgehämmerte Bewegungsausmaß“) war schon richtig.
- KI-Probe mit 30 Diktaten: nichts verloren, Median 4,2 s, längste 18 s.
- RH11 und RH23 (23.12.) haben um 12:34 einen neuen Sperr-Zeitstempel, also vor dem Einspielen; Texte gleich.
- Rückweg: Kürzel `rg` aus dem Schalter nehmen. Sicherung: VM `C:\RaK\einrichtung\sicherung_hoerf_20261226`.

## Abschluss
- KaiScribe kennt jetzt 49 typische Hörfehler von dir. 39 bessert es selbst aus, bei 10 fragt es nur im Schreibraum nach.
- Probe an 93 alten Ordi-Diktaten: 44 Stellen richtiggestellt. In 517 fertigen Befunden wurde nichts falsch geändert.
- In den 32 Übungsdiktaten war es nur 1 Stelle.
- Beispiele: „Keringer Fersensporn“ → „Geringer Fersensporn“, „HTB“ → „Hüft-TEP“, „semim suspects“ → „semi-suspekt“.
- Unsicher bleibt „keiner“ oder „kleiner“ (z. B. Erguss). Da bleibt dein Wortlaut stehen und du wirst gefragt.
- In der Übung läuft es seit heute 13:18, bitte die Seite neu laden. Es lernt jede Nacht dazu.
- In der Ordi ist der Tausch für 4.1. abends geplant, damit es am 7.1. läuft.
- Noch nicht: Die Spracherkennung selbst bekommt keine zusätzlichen Fachwörter, das konnte ich nicht gefahrlos prüfen.
