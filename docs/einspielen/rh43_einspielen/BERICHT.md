# kaiscribe-rh43-ergebnis-je-untersuchung-n1-einspielen (Fr 18.12.2026, bis 21:05)

Stand: **3.35.60 ist gebaut, getestet und freigegeben, aber noch nicht auf X:** (X: = 3.35.56, sha e54c160ff885).
3.35.60 = main mit RH43 (80df412) + 3.35.57/58/59 (Senf-Befehl, Vorbefund nach dem Öffnen). Die in 3.35.59 freigegebene EXE
enthielt RH43 NICHT (80df412 kam nach cdbc298); deshalb eine neue Version.

## Was grün ist
- Soll-Fälle 191/191 (inkl. RH43-ERGEBNIS-JE-UNTERSUCHUNG, -DREI-EINE-PATHO, -BDS-EINSEITIG, -KP-AUS).
- Freigabe 3.35.60: FREIGEGEBEN (`docs/freigabe/3.35.60.md`, Beleg `.json` jetzt mit `git add -f` in main, damit `freigabe.py ok`
  in jeder Arbeitskopie grün ist). Browser 166/166, Browser-Probe, Nur-Befund-Aufnahme, VM-Gate alle Tage grün.
- Release 3.35.60 (GitHub Actions, public Repo), `KaiScribe.exe` 57 758 998 B, SHA256 `006ce572365b0b40d6b2b4c3d1ca27c8961a7764dac5546a169dcb5a26444bb4`.
- Windows-UI-Test der Release-EXE: 159/159 grün.

## Zwei Rotbefunde der ersten Freigabe, beide behoben (dd4b77e)
1. Browser-Soll RH43: Prüfaufbau, kein Programmfehler. Die KI-Beschreibung (Diagnose → Beschreibung) läuft im Browser nur mit
   Anthropic-Schlüssel; die Probe hatte keinen, und ihre Attrappe las den Prompt samt Modellname. Jetzt Dummy-Schlüssel + nur die
   `messages` als Prompt (`tools/uebung/e2e_uebung_web.py`). Erstes Soll mit `soll_mit_ki` im Browser.
2. Übung ≠ EXE am 15.12. (RH76/RH82, Hüft-TEP + HIPPO „rechts“): `befund_kette.kontext` filterte IB-Lab-Bausteine strenger
   (`hat_inhalt`) als die EXE (`IblKontext.__bool__`); der Seiten-Beleg ging verloren → falsche rote Zeile „Seite weder in der
   CAS-Leistung noch im Diktat“. Jetzt wie die EXE. Der Fehler steckte schon in 3.35.59 (nur an Tagen außerhalb der Stichprobe nicht
   aufgefallen). `paritaet.py` nennt bei Prüfzeilen-Unterschieden jetzt die Zeilen.

## Tausch: belegt
CASWS08 hat KaiScribe seit 16:40 offen (Wächter „laeuft“, alter_min 0–1); `vm_tausch.py exe 3.35.60 … ` 20:31–20:58 mehrfach
`KS_TAUSCH=belegt` („nicht umbenennbar“). Keine Gewalt. Ruhe: letzte Diktat-Ablage vor > 450 min.
Rückweg unverändert (`KaiScribe.exe.vor3.35.56-20261218-051046.alt`, sha 0e75321e7a71).
Parallel läuft die Kette `kaiscribe-3-35-59-tausch-wiederholen-N` (Tausch 3.35.59). **Ziel ist jetzt 3.35.60** (enthält 3.35.59).

## Offen (Folgejob `FOLGEJOB-KAISCRIBE-RH43-TAUSCH-3-35-60.md`)
Tausch, VM-Probe mit RH43 (Schulter bds + Knie bds), Übung „Heute live“, Browser-Check der Übung, Kontrolle.

## Abschluss
Die neue KaiScribe-Version 3.35.60 ist fertig und geprüft, läuft aber noch nicht in der Ordi.
Sie bringt das Ergebnis je Untersuchung (Schulter bds und Knie bds bekommen je ein eigenes Ergebnis, ohne „beidseits“ im Text) und enthält auch die Fixes von 3.35.57–59. Gilt nur für rg, kp bleibt wie bisher.
Alle Prüfungen sind grün: 191 Soll-Fälle, Freigabe mit allen Übungstagen, Windows-Test 159 von 159.
Der Tausch klappt noch nicht, weil KaiScribe am PC CASWS08 seit 16:40 offen ist. Ich beende es nicht mit Gewalt.
Ein Folgeauftrag tauscht ab 22:10 automatisch (mehrfach, bis morgen früh bzw. am Wochenende), macht dann die Probe mit RH43 und stellt die Übung um.
👉 Wenn möglich KaiScribe am PC CASWS08 schließen, bis heute Nacht – dann geht der Tausch sofort.
Rückweg bleibt: ⋯ → „Alte Ansicht“ oder Rücktausch auf die getestete Sicherung.
