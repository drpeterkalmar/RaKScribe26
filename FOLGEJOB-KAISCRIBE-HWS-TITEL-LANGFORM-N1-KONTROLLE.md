# kaiscribe-hws-titel-langform-n1-kontrolle – Live-Beleg KaiScribe 3.35.7 (Wirbelsäulen-Titel Langform), nur lesen

Folge von `kaiscribe-hws-titel-langform-n1` (Bericht `BERICHT-KAISCRIBE-HWS-TITEL-LANGFORM-N1.md`). 3.35.7 ist seit
Do 10.12.2026 22:34 auf X: (SHA babd5562c882). Frühestens am nächsten Ordi-Tag (Fr 11.12.) ab 12:00.
Rahmen: NUR LESEN über den Ordi-Hermes (`~/.local/bin/hermes peer run ordi < auftrag.txt`, Status mit
`~/.local/bin/hermes peer status ordi <run>` alle 30 s). Nichts ändern/beenden/starten. Keine Befundtexte, keine Namen,
Nummern `2026MMTT(\d{3})` → RH$1. Ins Protokoll nur Titelzeilen und Zahlen. Meldungsruhe wie üblich.
Vorlage der Aufträge: `~/cj/work/kaiscribe-hws-titel-langform-n1/a1_auftrag.txt`, `t2_auftrag.txt`.

1. Je PC Version laut Lebenszeichen `X:\KaiScribe\Daten\waechter\*.json`: welche PCs liefen am Tag mit 3.35.7?
2. Echte HWS-Befunde des Tages finden: CAS-Leistung HWS (DB nur SELECT) mit KaiScribe-Ablage `\\casmed\speech$\diktate\<Nr>.rakscribe.txt`.
   Je Fall nur: RH, Kürzel, erste Titelzeile, wurde „HWS“ diktiert (ja/nein, aus dem KaiScribe-Verlauf des PCs oder dem Diktat-
   Transkript – nur das Wort zählen, keinen Text ausgeben), KI-Weg oder Bypass (RL-Zeile `[BYPASS]`).
3. Erwartet: jeder Fall mit diktiertem „HWS“ hat den Titel „Halswirbelsäule in 2 Ebenen“ (auch LWS/BWS ausgeschrieben).
   Ein Fall mit „## HWS in 2 Ebenen“ aus 3.35.7 → Fix-Folgejob mit dem Beleg (Rückweg `.vor3.35.7-…alt` nur, wenn der Titel
   klinisch falsch wäre – Kurzform ist es nicht).
4. Kein HWS-Fall am Tag → am nächsten Ordi-Tag erneut (einmal); dann Notiz im Bericht „kein Fall“.
5. Nachtrag „Live-Beleg“ in `BERICHT-KAISCRIBE-HWS-TITEL-LANGFORM-N1.md`, Abschluss ≤ 4 Zeilen.
