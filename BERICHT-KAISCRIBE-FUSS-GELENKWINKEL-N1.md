# Fuß: Gelenkwinkel fallen nur beim Hallux valgus weg (kaiscribe-fuss-gelenkwinkel-n1)
Stand 27.12.2026, 18:25. Version **3.35.106** (Commit 1e9dc02) auf main und **seit 27.12. rund 18:10 in der Übung** (Teil 2 unten).

## Abschluss
Bei Arthrodese, Platte, Schraube oder Draht steht jetzt wieder: „Das Fußgewölbe ist regulär ausgebildet bei ordnungsgemäßen Gelenkwinkeln. Zustand nach Arthrodese …“
Seit heute rund 18:10 in der Übung (Version 3.35.106), bitte die Seite neu laden. Hallux valgus, Fehlstellung und Luxation bleiben ohne Gelenkwinkel.
Zweifelsfall: „Zustand nach Hallux-valgus-Operation mit Schrauben“ bleibt wie bisher ohne Gelenkwinkel.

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
- Trockenlauf der Probe am Hetzner: 42 Fälle, 0 rot.

## Zweifelsfälle (unverändert gelassen)
- „Zustand nach Hallux-valgus-Operation mit Schrauben“: Gelenkwinkel bleiben weg, weil Hallux valgus genannt ist.
- Arthrodese und zugleich eine Fehlstellung an anderer Stelle desselben Fußes: Gelenkwinkel fallen weg.

## Ordi
Kein eigener Tausch. Geht mit dem geplanten Tausch am 04.01.2027 mit, wenn bis 03.01. 20:00 fehlerfrei in der Übung.

Arbeitsordner: ~/cj/work/kaiscribe-fuss-gelenkwinkel-n1 (breit.py Vergleich, echt.py echte KI, live_server.py Beleg, teil2.md Folgeauftrag).

## Einspielen (Teil 2, 27.12.2026)
- GitHub-Tests zu 1e9dc02 grün, Tag 3.35.106, Windows-Bau grün, Release „Latest“ = 3.35.106.
- Freigabeprüfung am Mac 16:22 bis 17:53 grün, Zweig `freigabe-3.35.106` (3dd2f7e) auf origin.
- `EINSPIELEN FERTIG rc=0` um 18:11 (Einspielen, Gerüst, Beleg, Lage je 0).
- Probe an der laufenden Übung 18:18: live 3.35.106, 42 Fälle, 0 rot. Übungsseite HTTP 200.
- Lehrbuch `fuss-gelenkwinkel-fallen-nur-beim-hallux-valgus-weg` auf „aktiv“ (Regeln `fuss-gelenkwinkel-material`, `fuss-stellung-kopplung`).
- `/tmp/fuss106` am Mac entfernt.
