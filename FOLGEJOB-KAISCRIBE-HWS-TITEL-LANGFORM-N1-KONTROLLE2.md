# kaiscribe-hws-titel-langform-n1-kontrolle2 – Live-Beleg KaiScribe 3.35.7 (Wirbelsäulen-Titel Langform), 2. Versuch, nur lesen

Folge von `kaiscribe-hws-titel-langform-n1-kontrolle` (Nachtrag in `BERICHT-KAISCRIBE-HWS-TITEL-LANGFORM-N1.md`). Am Fr 11.12.
gab es bis 12:04 keinen Beleg: 0 `.rakscribe.txt` am Tag, 15 Wirbelsäulen-Fälle (4 mit HWS-Leistung), davon 13 noch nicht
diktiert und 2 per SpeechMagic von einem anderen Arzt. Alle 4 PCs laufen mit 3.35.7 (SHA babd5562c882).
Frühestens Mo 14.12.2026 ab 12:00. Das ist der EINE Wiederholungsversuch laut Brief (Punkt 4).
Rahmen: NUR LESEN über den Ordi-Hermes (`~/.local/bin/hermes peer run ordi < auftrag.txt`, Status alle 30 s mit
`~/.local/bin/hermes peer status ordi <run>`; die Ausgabe beginnt mit `run_…: running|completed`). Nichts ändern/beenden/starten.
Keine Befundtexte, keine Namen, Nummern `2026MMTT(\d{3})` → RH$1. Ins Protokoll nur Titelzeilen und Zahlen. Meldungsruhe.
Vorlage: `~/cj/work/kaiscribe-hws-titel-langform-n1-kontrolle/k1_auftrag.txt` (Datum anpassen), Antwort `k1_out.txt`.

Gut zu wissen (aus K1):
- `D\<Nr>.rakscribe.txt` enthält nur das Befund-Markdown (Titel, Befund, Ergebnis), kein Diktat und keine Metadaten. Ob „HWS“
  diktiert wurde, steht also nicht drin. Anhaltspunkte: das RL (Zeilen mit der Nr, `[BYPASS]`/`[KI]`), das `.srr`/Transkript
  des Diktats in D (nur das Wort zählen) oder der KaiScribe-Verlauf am diktierenden PC.
- Die Leistungskürzel stehen in der DB (`hws`, `fhws`, `hwsmf`, `lws`, `bws` …), der Leistungstext ist leer.
- `.rakscribe.txt` entstehen nur, wenn kp/rg mit KaiScribe diktieren (Vortage 1–4 je Tag). Zuerst prüfen, ob kp/rg da waren.
- An CASWS14 erscheint jeder KaiScribe-Prozess doppelt (EXE entpackt sich, Eltern- und Kindprozess). Das ist kein Doppelstart.

1. Lebenszeichen `X:\KaiScribe\Daten\waechter\*.json`: Version je PC (erwartet 3.35.7 oder neuer, dann Titel-Regel prüfen).
2. HWS-Fälle des Tages (DB nur SELECT) mit `D\<Nr>.rakscribe.txt`: RH, Kürzel, erste Titelzeile, „HWS“ diktiert ja/nein, KI oder `[BYPASS]`.
3. Erwartet: diktiertes „HWS“ → „## Halswirbelsäule in 2 Ebenen“. Ein Fall mit „## HWS in 2 Ebenen“ → Fix-Folgejob mit Beleg
   (kein Rückweg, die Kurzform ist klinisch nicht falsch).
4. Wieder kein Fall → kein weiterer Versuch. Notiz „kein Fall“ in den Bericht (die Abnahme am Testpatienten 451898 ist der Beleg).
5. Nachtrag „Live-Beleg 2“ in `BERICHT-KAISCRIBE-HWS-TITEL-LANGFORM-N1.md`, Abschluss ≤ 4 Zeilen.
