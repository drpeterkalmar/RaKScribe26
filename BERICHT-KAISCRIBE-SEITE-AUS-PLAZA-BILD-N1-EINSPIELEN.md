# Bericht kaiscribe-seite-aus-plaza-bild-n1-einspielen (23./24.12.2026)

**Stand: eingespielt für rg und kp.** Teil 1 (Messung, Bau): BERICHT-KAISCRIBE-SEITE-AUS-PLAZA-BILD-N1.md.

## Erledigt
- Senf: auf dem Hetzner läuft server_senf 1.41.0 / vm_senf 1.40.0 (enthält 1.36.0). Beleg 24.12. 13:39: Ablage seit 23.12.
  128 Einträge, 26 mit `bildseite` + `bildgeraet` (Multix 20, Luminos 6), 28 Regionen sicher gelesen.
- KaiScribe 3.35.79: `seitenregel.modus` rg und kp = `bild`, Freigabe grün (4f6d8fb), auf X: getauscht (23.12. nachts).
  Seit 24.12. 13:14 liegt 3.35.80 auf X: (anderer Auftrag, enthält 3.35.79). Übung „Heute live“ = 3.35.80.
- VM-Abnahme mit der EXE von X: (sha c32df8ec701c = 3.35.79), Testnummern 9999…, rg und kp: 15/15 ohne Fehler
  (docs/einspielen/seitebild_einspielen/vm_ergebnis/x.json).
  Einig → still; Diktat gegen Bild + Leistung → rote Zeile, nichts umgeschrieben; nur Leistung falsch → Notiz Schreibraum;
  hüop ohne diktierte Seite → Seite aus dem Bild; kein Marker / keine Ablage → wie 3.35.76.
  Bei rg steht die rote Zeile im Feld und als CAS-Notiz, nicht im Befundtext (darum dort `gleich_soll` = false).

## Rückweg
- Ganz: `seitenregel.modus` rg/kp auf `aus` (nur_befund_regeln.json), neue Version, Freigabe, Tausch.
- Ein Gerät: aus `seitenregel.bild_geraete` nehmen, ebenso.
- `vm_tausch.py zurueck` reicht NICHT: die jüngste Sicherung ist 3.35.79 und hat die Stufe `bild` schon.

## Offen
- Nachzählung `kaiscribe-seite-aus-plaza-bild-n1-nachzaehlung`, ab 08.01.2027 20:15.
- Karte #875 geschlossen, #865 ergänzt. RH 29 vom 18.12.: Karte #900 (Georg).

## Abschluss
Seit 23.12. nimmt KaiScribe bei Peter und Georg die Seite im Titel auch aus dem R/L-Marker im Bild.
Multix: Marker sicher lesbar in 92 %, davon richtig 99,3 % (133 von 134). Luminos: lesbar in 97 %, richtig 100 %, aber nur 29 Fälle.
Sind sich zwei von Bild, Diktat und Leistung einig, steht diese Seite im Titel. Widerspricht dein Diktat beiden anderen, kommt eine rote Prüfzeile.
Ist kein Marker lesbar, bleibt alles wie bisher. Ab 8.1. wird nachgezählt.
