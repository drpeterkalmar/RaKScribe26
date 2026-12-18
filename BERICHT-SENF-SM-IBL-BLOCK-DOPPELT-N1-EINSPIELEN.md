# Bericht senf-sm-ibl-block-doppelt-n1-einspielen (18.12.2026, 01:27–01:35)

**Ergebnis: NICHT eingespielt, nichts auf X:/VM verändert.** Nur lesend geprüft (`vm_tausch.py lage`).

## Lage live (18.12. 01:28)
- EXE auf X:: sha 0e75321e7a71 (16.12. 21:16) = **3.35.34** (Wächter CASWS08/10 und RAKCLIENT04: 3.35.34, CASWS14: 3.35.15, alle „beendet“).
- Brücke auf der VM: **2.5.46** (XQ). main von ris-mods ist schon bei 2.5.48.
- RaKScribe26 main = **3.35.54**, Freigabe `docs/freigabe/3.35.54.json` grün (Soll 168/168, Browser 144/144, VM-Gate).
  Enthält 3.35.37–3.35.41 (SM-Senf-Block, Strich-Rahmen ohne Wort „Senf“).

## Warum nicht getauscht
1. **Reihenfolge Pflicht (Nachtrag senf-rahmen-ohne-wort-n1): erst Brücke, dann KaiScribe ≥ 3.35.41.** Die feste Kopie
   `ordi-hermes/senf_rahmen_ohne_wort_n1/casdb.py` ist 2.5.41 + Rahmensuche (SHA e7da321b0b86). Live läuft aber 2.5.46,
   die Vorbedingung „Live-SHA = bcced57cd09b“ kann nicht stimmen; Tausch hätte die Brücke auf 2.5.41 zurückgesetzt (und
   2.5.44–2.5.46 entfernt). Nicht getauscht. Ohne Brücken-Rahmensuche würde die Kontrolle #470 die neuen Strich-Rahmen nicht
   finden → KaiScribe 3.35.41+ bleibt liegen (Auftrag: höchstens 3.35.40).
2. **Birads-Nachtrag:** verlangt RaK-Befund 2.5.47 live; live ist 2.5.46. Auch ris-mods `birads-vorbelegen-sm-n1-einspielen-f2`
   meldet „nicht eingespielt (Büro-PC aus, Windows-Prüfung nicht möglich)“.
3. **Abnahme am Testpatienten 451898** braucht eine echte SpeechMagic-Aufnahme durch kp – headless nicht machbar.
4. Zeit: Brücke Mo–Do ab 17:30 / Fr ab 13:30; EXE-Tausch wäre jetzt (Nacht) erlaubt gewesen, aber siehe 1.

## Nötig als Nächstes (Folgejob, ein Tausch, eine Abnahme)
- Neue feste Brücken-Kopie bauen: **aktuelle main-casdb (2.5.48)** mit der Rahmensuche (nicht die 2.5.41-Kopie), Live-SHA
  der VM-`casdb.py` lesend prüfen, dann tauschen (`*.vor-srw1`), `senf_marke_tage` lesend, Treffer zählen.
- Danach KaiScribe **main-Version (≥ 3.35.54)** per `vm_tausch.py exe` ab 20:10, Wächter-Startzeile je Arzt belegen.
- Birads-Teil nur mit RaK-Befund ≥ 2.5.47 live.
- Abnahme 451898 (SM-Block, Strich-Rahmen, BI-RADS-Vorbelegung) mit kp vor Ort; danach Testeintrag stornieren.

## Abschluss
Noch nicht live: auf X: läuft weiter KaiScribe 3.35.34, Brücke 2.5.46. Der Tausch wartet auf eine aktuelle Brücken-Kopie
(die vorbereitete ist veraltet und würde die Brücke zurücksetzen). Nichts verändert, kein Risiko offen.
