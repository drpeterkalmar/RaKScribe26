# birads-vorbelegen-rg-frei-n1 – BI-RADS-Vorbelegung für Georg (rg) freischalten? (So 20.12.2026, Hetzner)

Georg 20.12. 09:35: „Schalte es für mich frei!“ Gate laut Brief: 0 Fehlbelegungen in beiden Nachläufen (Abweichung nur bei „kein
Vorschlag“ erlaubt), sonst nicht einschalten.

**Ergebnis: Gate ROT → für rg NICHT eingeschaltet.** Nichts an X:, VM oder PCs geändert. Schalter unverändert:
`X:\KaiScribe\Bruecke\birads_vorbelegen.txt` = `kp`, `birads_auto_ok.txt` fehlt (= aus), kein Notschalter.

## 1. Stand (nur gelesen, X: über die VM, 20.12. ~09:20)
- Auf X: liegt weiter **Brücke 2.5.46 mit birads_vorbelegen 1.0.1** – ohne den SpeechMagic-Weg (`sm_lauf` fehlt). Der Tausch auf
  2.5.47/2.5.48 ist seit 17.12. offen (Kanban #850, Büro-PC aus, Windows-Prüfung nicht möglich).
- KaiScribe-SM-Wächter (≥ 3.35.44) startet die Vorbelegung trotzdem: am 18.12. 27× „Text für BI-RADS abgelegt, Vorbelegung
  gestartet“ in `rakscribe.log`. Mit 1.0.1 läuft dieser Aufruf ins Leere; `birads_CASWS14.jsonl` hat nach dem 12.12. keinen
  Eintrag, `bruecke_<PC>.log` keine `[birads]`-Zeile seit 18.12.
- **Folge: Für kp gab es noch keinen einzigen Live-Ordi-Tag mit Vorbelegung.** Peters Bedingung vom 17.12. („nach fehlerfreiem
  Ordi-Tag“) ist damit auch technisch noch nicht erfüllbar. Selbst ein Schalter `rg` würde für Georgs SM-Diktate heute nichts tun.

## 2. Nachlauf (nur lesen, VM, casdb SELECT MAMMODOUBLE + Diktattext aus M:\Diktate, Regel birads_vorbelegen 1.1.0 von main)
1119 Erstbefund-Fenster seit 01.11.; Text vorhanden bei 638 (636 .srd, 2 KaiScribe-Ablage), 481 ohne Text (ältere .srd fehlen).

| Nachlauf | Fenster | mit Vorschlag | Felder richtig | Fehlbelegt (Fälle) |
|---|---|---|---|---|
| alle seit 05.12. („219-Fälle“, jetzt 262) | 262 | 193 | 373 | **1** (rg) |
| davon kp seit 05.12. | 121 | 104 | 210 | 0 |
| rg seit 01.11. | 386 | 160 | 303 | **3** |
| zum Vergleich kp 01.11.–04.12. | 435 | 173 | 355 | 4 |

Fehlbelegungen rg (Vorschlag → im Fenster gesetzt; Diktattext darunter):
| Nr | Art | Abweichung | Im Diktat steht |
|---|---|---|---|
| 20261130117 | Mammo+Sono | MG 2 → 1 | „ACR 3, BIRADS 2“ |
| 20261204017 | nur Mammo | ACR B → A, MG 1 → 2 | „ACR: 2 / BIRADS: 1“ (im Fenster wie vertauscht) |
| 20261214079 | nur Mammo | MG 2 → 1 | „ACR: 1 / BIRADS: 2“ |

Bei allen 3 (und den 4 kp-Fällen vor dem 05.12.) liest die Regel den Text richtig; der Wert im Fenster passt nicht zum eigenen
Diktat. Mit Vorbelegung + Enter wäre in diesen Fällen der Textwert gespeichert worden. Nach der Gate-Regel zählt das als
Fehlbelegung → rot. Übersprungen wurde (Fenster bleibt leer) v. a. bei „kein Ergebnis-Abschnitt“ (63), BI-RADS 0/4/5 (29),
kein BI-RADS (18), Widerspruch/Verlauf/Verdacht (~25).

## 3.–5. Nicht ausgeführt (Gate rot)
- Kein Schalter, kein Einspielen, kein Testpatient-Test, keine Meldung „ab Montag an“.
- Einschalten, wenn es später doch soll: Zeile `rg` in `X:\KaiScribe\Bruecke\birads_vorbelegen.txt` ergänzen (wirkt ohne
  Update). Rückweg: Zeile löschen; Notschalter für alle: Datei `birads_vorbelegen_aus.txt` im selben Ordner anlegen.
  Für SM-Diktate wirkt das erst nach dem Brücken-Tausch #850.

## Kanban
- #850 (Brücke 2.5.47/48 einspielen): Notiz – ohne diesen Tausch wirkt die SM-Vorbelegung für niemanden.
- #718 (kp-Kontrolle nach Ordi-Tag): Notiz – noch kein Live-Tag, Kontrolle erst nach #850; Nachlauf-Zahlen.

## Arbeitsdateien
`~/cj/work/birads-vorbelegen-rg-frei-n1/` (Hetzner): `vm/brg_lage.py` + `.aus` (Stand X:), `vm/brg_nachlauf.py` + `.aus`
(Nachlauf je Fall, ohne Text/Namen), `vm/brg_faelle.py` + `.aus` (BI-RADS-Zeilen der Abweichungen), `vm_lauf.sh` (VM-Lauf als
rakauto mit /it). Auf der VM wieder gelöscht. Nichts in der CAS-DB geschrieben, kein DICOM, keine Klicks an Befund-PCs.

## Abschluss
- Die BI-RADS-Vorbelegung für Georg ist **nicht** eingeschaltet. Die Prüfung vorher war nicht fehlerfrei.
- Geprüft: 386 Mammo-Fenster von Georg seit 01.11. 160 hätten einen Vorschlag bekommen, 3 davon einen falschen Wert.
- Bei allen 3 steht im Diktat ein anderer Wert als später im Fenster (z. B. Diktat „BIRADS 2“, Fenster 1). Die Vorbelegung hätte den Diktatwert gesetzt.
- Zweiter Grund: Die Vorbelegung nach SpeechMagic ist noch gar nicht live, auch nicht für Peter. Dafür fehlt noch ein Update der Brücke (Karte #850). Es gab also noch keinen echten Ordi-Tag damit.
- Am Montag bleibt für Georg alles wie bisher: Fenster leer, selbst ausfüllen.
- Einschalten geht später ohne Update: Kürzel rg in X:\KaiScribe\Bruecke\birads_vorbelegen.txt eintragen. Ausschalten: die Zeile wieder löschen.
