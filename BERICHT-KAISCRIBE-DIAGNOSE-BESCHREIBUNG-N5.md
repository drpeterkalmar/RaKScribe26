# Bericht kaiscribe-diagnose-beschreibung-n5 — Stufe 5 „selbst üben bis stimmig“ (Fortsetzung)

Arbeitsdateien: `~/cj/work/kaiscribe-diagnose-beschreibung-n5/` (Runden r17–r20, `runde.sh`, `zeig.py`, `soll_n5.py`).
Hetzner, Regel-Gates mit Fake-Tk (`/tmp/n4/gates.sh`, EXTRA=test_nervensono).

## Runden (Kurzstand)
| Runde | Art | Ergebnis |
|---|---|---|
| r16 (n4) | fest | rot 38 (Mammo 13, Sono 12, Röntgen 9, Phlebo 4) |
| r17–r19 | fest | Mammo (gutartig ohne VB), Phlebo je Bein, Schilddrüse, Normalsatz-Schutz, Nervensono |
| r20 | fest | **326 Fälle mit Vorlage: rot 0**; 2 einzeln begründet (§15 Nerv nicht erkannt → Prüfzeile, RH10/RH98) |

## Fixes in n5
- Mammo: gutartige Befunde ohne Vorbefund ins Ergebnis, Zystchen als Befund, kein Rest „Sono-.“; gesprochener
  Abschnittstitel wählt Mammo oder die anderen Untersuchungen (RH49).
- Phlebographie beider Beine: Seiten-Zeile per „Rechts:/Links:“/Titel, Ergebnis mit Seite (RH38/RH25).
- Schilddrüse: Größe/Knoten ersetzen ihre Normalsätze; diktierte Sätze nie als Normalsatz ersetzt (Cholezystektomie ≠ Zyste).
- Abschnittswahl: ganzer gesprochener Titel ohne Kopfwort („Farbcodierte Duplexsonographie der Halsgefäße, Kontrolle.“).
- Nervensono RH105: „Unauffälliger Befund am N. X sowie N. Y“ bleibt wörtlich im Ergebnis (zweiter Nerv nicht verloren).
- test_nervensono an „Ergebnis je Untersuchung“ (RH43) angeglichen, wieder grün und in der CI-Liste.
- Soll-Fälle 211/211 grün (kp-Soll-Fälle mit eingeschlossen), alle Regel-Gates grün.

## Offen → n6
- Gutachter-Runde (rg-Stimmigkeit, Ziel ≥ 98 %) auf dem neuen Stand nicht gelaufen (Kostenbremse) → n6 mit `--alt r14.json`.
- Mammo ohne Vorbefund nur Titel (Konzept §14) – unverändert, nur auf Georgs Wunsch.
- Fraktur + Dislokation: „Stellung ordnungsgemäß“ neben Dislokation – in r20 nicht mehr fest rot, im Gutachter zu prüfen.
- Einspielen ins nächste Fenster (Folgejob …-einspielen wie n4).

## Abschluss
Die Übung ist ein großes Stück weiter: Von 326 prüfbaren Fällen hat keiner mehr einen festen Regelfehler (vorher 38).
Verbessert wurden Mammographie, Phlebographie beider Beine, Schilddrüse, Nervensono und die Zuordnung gesprochener Titel.
Alle 211 Soll-Fälle sind grün, auch die von kp.
Die Änderungen liegen auf main. Die nächste Gutachter-Runde (Ziel ≥ 98 % stimmig) und das Einspielen kommen im Folgeauftrag n6.
