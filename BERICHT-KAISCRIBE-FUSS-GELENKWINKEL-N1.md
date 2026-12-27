# Fuß: Gelenkwinkel fallen nur beim Hallux valgus weg (kaiscribe-fuss-gelenkwinkel-n1)
Stand 27.12.2026, ca. 16:30. Version **3.35.106** (Commit 1e9dc02) auf main. **Noch nicht in der Übung**: Prüfung am Mac, Einspielen und Beleg macht der eingereihte Auftrag `kaiscribe-fuss-gelenkwinkel-n1-einspielen` (nach `standardbefunde-ruecklauf-n3-einspielen-n2`).

## Abschluss
Beim Fuß steht mit Arthrodese, Platte, Schraube oder Draht künftig wieder: „Das Fußgewölbe ist regulär ausgebildet bei ordnungsgemäßen Gelenkwinkeln. Zustand nach Arthrodese …“ Beim Hallux valgus und bei Fehlstellung oder Luxation fallen die Gelenkwinkel weiter weg.
In der Übung ist es noch nicht: Version 3.35.106 ist fertig, das Einspielen ist eingereiht, danach kommt eine eigene Meldung.
Zweifelsfall: Bei „Zustand nach Hallux-valgus-Operation mit Schrauben“ bleiben die Gelenkwinkel wie bisher weg.

## Was geändert ist (nur rg, Schalter `fuss_gelenkwinkel` in nur_befund_regeln.json)
- Arthrodese, Versteifung, Osteosynthese, Platte, Schraube, Draht: Gewölbesatz bleibt vollständig, „Stellung“ fällt weiter weg, Reihenfolge der Materialsätze unverändert.
- Hallux valgus (auch mit Arthrodese/Material), Fehlstellung/Achsabweichung/Luxation und georg-fuss-winkel-1512 wie bisher. Verneinte Fehlstellung („Keine Fehlstellung“) nimmt nichts weg.
- Gilt für Fuß in 2 Ebenen und Sprunggelenk mit Fuß, klassisch, Nur Befund und Web. Im Web ohne Anmeldung ist kein Arzt bekannt: dort wie bisher.
- KI-Weg: Der Auftrag an die KI sagt bei rg jetzt dasselbe. Kürzt sie den Satz trotzdem, stellt eine feste Regel ihn wieder her.

## Mit echter KI gefunden und mitgezogen
- „Ansonsten ist das Fußskelett nach Form, Größe, Anzahl und Stellung …“: Stellte die KI den Satz um, blieb „Stellung“ bei Arthrodese/Material stehen. Fällt jetzt auch dort weg.
- Luxation: Umschrieb die KI sie im Befund („Aufgehobene Artikulation …“), blieben die Gelenkwinkel stehen. Fallen jetzt weg.

## Prüfung
- 50 Diktate × 2 Untersuchungen × 5 Wege, alt gegen neu (ohne echte KI): 48 Unterschiede, alle nur der wiederhergestellte Satzteil; kp 0 Unterschiede.
- Echte KI: 12 Diktate am Fuß und am Sprunggelenk mit Fuß im Übungsweg, dazu 14 im Ordi-Weg, ganze Texte gelesen (0,56 $ von 2 $).
- IB-Lab-FROG-Texte und kp alt gegen neu: gleich.
- 16 neue Soll-Fälle (FGW-…), 10 neue Regel-Fälle. Nachgezogen mit Vermerk „Georg 27.12.2026 15:35“: RH59-FUSS-ARTHRODESE-KOPPLUNG und RFS-FUSS-FERSENSPORN-PRUEFZEILE (Arthrodese + Fersensporn, gleicher Satzteil). Neue Regel `fuss-gelenkwinkel-material`.
- Alle Soll-Fälle und Offline-Prüfungen beim Zusammenführen grün. GitHub-Tests: grün.
- Noch offen: Oberflächenprüfung am Mac und Probe an der laufenden Übung (Folgeauftrag). Trockenlauf der Probe am Hetzner: 42 Fälle, 0 rot.

## Zweifelsfälle (unverändert gelassen)
- „Zustand nach Hallux-valgus-Operation mit Schrauben“: Gelenkwinkel bleiben weg, weil Hallux valgus genannt ist.
- Arthrodese und zugleich eine Fehlstellung an anderer Stelle desselben Fußes: Gelenkwinkel fallen weg.

## Ordi
Kein eigener Tausch. Geht mit dem geplanten Tausch am 04.01.2027 mit, wenn bis 03.01. 20:00 fehlerfrei in der Übung.

Arbeitsordner: ~/cj/work/kaiscribe-fuss-gelenkwinkel-n1 (breit.py Vergleich, echt.py echte KI, live_server.py Beleg, teil2.md Folgeauftrag).
