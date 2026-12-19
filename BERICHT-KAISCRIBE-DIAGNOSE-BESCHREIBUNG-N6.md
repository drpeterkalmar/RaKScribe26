# Bericht kaiscribe-diagnose-beschreibung-n6 — Stufe 5 „selbst üben bis stimmig“ (Gutachter-Runde + Fixes)

Arbeitsdateien: `~/cj/work/kaiscribe-diagnose-beschreibung-n6/` (Hetzner): Gutachter-Runden `g1.json`/`g2.json`, feste Runden
`r21`–`r24_fest.json`, Hilfen `runde.sh`, `eins.sh` (einzelne Fälle), `diff.py` (Textänderungen je Runde), `zeig.py`,
`soll_n6.py` + `soll_neu_n6.json`, Gates `gates.sh` (EXTRA=test_nervensono). Fälle: `daten/faelle.json` (Link auf n5).

## Runden (Kurzstand)
| Runde | Art | Ergebnis |
|---|---|---|
| g1 | Gutachter (alle 326, `--alt r10.json`, r14 liegt nur am Mac) | **225/326 stimmig** (rg 145/210, kp 80/116), fest rot 0 |
| r21 | fest | rot 0 (Lymphknoten, AC-Aufzählung, Gallenblasenkonkrement, gesprochene Titel, Arthrose-Grammatik) |
| r22–r24 | fest | rot 0 (Marken-Zeilen, K&L-Satz an Ort und Stelle, Nervensono nummerierte Punkte, Plexus-Satz) |
| g2 | Gutachter nur geänderte Texte (28 Aufrufe, Rest aus g1) | **241/326 stimmig = 74 %** (rg 160/210 = 76 %, kp 81/116), fest rot 0 |

g1 → g2: 18 Fälle von „nicht stimmig“ auf „stimmig“, keiner umgekehrt. Kosten Gutachter ≈ 3,5 $ (g1 206 Aufrufe, g2 28).

Von den 85 übrigen „nicht stimmig“ sind 16 gewollt: Mammo ohne Vorbefund nur Titel + Diktatzeilen (Konzept §14, 14 Fälle,
Gutachter vermisst Sono-Abschnitt/Gerüst) und Beinvenen „Ansonsten …“-Normalsatz nach Thrombose (Georg 18.12., 2 Fälle).
Ohne diese: 241/310 = 78 %. Regelverstöße (feste Prüfungen): **0**; 2 einzeln begründet (§15 Nerv nicht erkannt, RH10/RH98).

## Fixes in n6 (alle auf main, Soll-Fälle 215/215 grün inkl. kp)
- Lymphknoten: „Vergrößerte/semisuspekte/… als suspekt zu werten“ ersetzt „Kein Anhalt für pathologische Lymphknoten…“ (RH157/RH31/RH132).
- Aufzählung mit ACG-Arthrose („Omarthrose, …, und ACG-Arthrose“) löscht „Das AC-Gelenk ist altersentsprechend“ (RH40);
  Einzelsatz „Geringe AC-Gelenksarthrose.“ bleibt wie im Soll RH43.
- „Gallenblasenkonkrement.“ ist ein Befund (keine Abschnittswahl), „Hepatitis C.“ beendet den Satz (RH7).
- Gesprochener Untersuchungstitel ohne eigenen Abschnitt („Röntgen des Daumens beidseits in zwei Ebenen.“, „Osteodensitometrie,.“)
  steht nicht mehr als Satz in Befund/Ergebnis (RH16/RH27/RH60/RH120).
- Arthrose je Seite: „… rechts und mittelgradig links“ → „Mittelgradige …“ (RH73); Grad-Kopplung nie über Wirbelhöhen (RH59).
- Vorlagen mit Marken-Zeilen (Becken/Hüfte „Hüftgelenke:“, Gesamte WS „HWS:/BWS:/LWS:“): Befund in die passende Zeile,
  Marke bleibt beim Ersetzen und beim K&L-Satz; „Keine Coxarthrosezeichen.“ fällt bei Coxarthrose (RH47/RH88/RH130).
- Nervensono: hat der Arzt nummeriert („Zweitens …“), ist ein Ergebnispunkt = alle Sätze bis zum nächsten Ordinalwort; ein
  „Zweitens“-Punkt zählt auch ohne Stichwort (RH6/RH38/RH69/RH83/RH100/RH103); „Unauffälliger Befund am Plexus brachialis
  sowie am N. …“ bleibt heil (RH18).
- Prüfwerkzeug: „Nervus axillaris“ ist kein axillärer Befund (Stichwort-Fehlalarm der festen Prüfung).
- Neue Soll-Fälle: NB-N6-LK-SUSPEKT-NORMALSATZ, NB-N6-TITEL-OHNE-ABSCHNITT, NB-N6-GALLENBLASENKONKREMENT, NS-N6-ZWEITENS-PUNKT-GANZ.

## Offen → n7 (Hauptfehler g2: widerspruch 63, abschnitt 44, format 32, fehlt 18)
- Diktat ohne gesprochenen Titel über mehrere Untersuchungen (RH127 HWS/BWS/LWS/ISG, RH114 Oberbauch+Knie, RH90, RH66,
  RH132 Abdomen+Lymphknoten): Blockwechsel = nächste Untersuchung wäre nötig, Blockgrenzen kommen im Nur-Befund-Weg aber
  nicht an (eigener Bau, vorsichtig).
- Röntgen-Widersprüche Rest (RH92 HWS Spatien/Unkovertebral, RH120 Ganzbein „Hüftgelenk unauffällig“ neben Coxarthrose
  anderer Untersuchung), K&L-Beschreibung ohne Seite/Lokalisation (RH44/RH68/RH88/RH94/RH140).
- Schluckakt/NNH-Zuordnung (RH18 vom 24.11.), DEXA im Hüftröntgen (RH60).
- Fraktur + Dislokation: in g2 kein Fall mehr mit „Stellung ordnungsgemäß“ neben Dislokation. Offen: eine Fraktur ersetzt
  den Kortikalis-/Gelenkflächen-Normalsatz nicht („Kompakta und Kortikalis … ordnungsgemäß“ neben Radiusköpfchenfraktur, kp RH22 14.12.).
- Mammo ohne VB nur Titel (§14) – unverändert, nur auf Georgs Wunsch.
- Gutachter erst wieder nach 2–3 Fix-Runden (Kostenbremse).

## Einspielen
Grünes ist auf main (40a747e und Bericht). Folgejob `kaiscribe-diagnose-beschreibung-n6-einspielen` eingereiht (Stehende Regel
Georg 18.12.: nächstes Einspielfenster).

## Abschluss
Die Übung ist weiter: Der Prüfarzt (KI-Gutachter) findet jetzt 241 von 326 Befunden stimmig (74 %, vorher 225).
Bei Georgs Befunden (rg) sind es 160 von 210 (76 %). Feste Regelfehler: 0.
Verbessert: Lymphknoten, gesprochene Untersuchungstitel, Gallenstein, Hüft-/Wirbelsäulen-Zeilen, Arthrose-Grade und
nummerierte Punkte in der Nervensonographie. Alle 215 Soll-Fälle sind grün, auch die von kp.
Die Änderungen liegen auf main; das Einspielen in die Ordi ist als eigener Auftrag eingereiht.
Das Ziel 98 % ist noch weit; der Rest (vor allem Diktate über mehrere Untersuchungen ohne Titel) folgt in n7.
