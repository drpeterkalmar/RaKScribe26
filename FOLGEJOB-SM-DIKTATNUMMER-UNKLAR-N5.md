# sm-diktatnummer-unklar-n5 – letzte Fenster einer Kette erkennen (Kanban #699)

Von `sm-diktatnummer-unklar-n4-kontrolle` (Live-Kontrolle Do 17.12.2026, 07:25–11:32, Wächter **3.35.34** an CASWS08/CASWS10,
enthält den n4-Fix 3.35.25). Bau am Hetzner möglich (kein Büro-PC nötig). Einspielen abends wie gewohnt (Version beim
Zusammenführen), danach Live-Kontrolle `sm-diktatnummer-unklar-n5-kontrolle` (Mo–Do ab 11:30, nur lesen über die VM,
Lese-Skripte `~/cj/work/sm-diktatnummer-unklar-n4-kontrolle/k6.ps1` + `k7.ps1`, `$TAG`/`$TD` anpassen).

## Lage 17.12. (nur Zahlen, kein Befundtext)
- rg: 16 erkannt, **0× unklar**. kp: 45 erkannt, 15× Fortsetzung (davon **2× über den neuen n4-Weg** „eigene Zeilen 3 von 3“ bzw.
  „1 von 2 wieder da“), **8× unklar** (Ziel ≤ 2; 15.12.: 4, 16.12.: 7).
- 0 Fehl-Einfügungen (alle Einfügungen vor der .srd der Nummer, alle Fortsetzungen „kein Startprozess“).
- **Neu belegt:** In allen 8 Fällen entsteht die .srd der Vorgänger-Nummer **in derselben Sekunde, in der das „unklar“-Fenster
  zugeht** (Log „ohne Diktatnummer wieder zu … X bleibt Kandidat“ ↔ .srd-CreationTime, Abstand < 1 s). Alle 8 waren also das
  letzte Fenster desselben Diktats. Nur in 1 Fall (RH044) war der Senf noch offen (beide Fenster davor „Senf noch nicht fertig“);
  in den 7 anderen war der Senf schon eingefügt bzw. übernommen/bearbeitet.

| Zeit | Vorgänger | alt/neu | ohne KS alt/neu | Anfang | Wörter | Reihenfolge (ohne KS) | Rahmen alt/neu | eigene Zeilen alt / davon in neu | Fenster offen | .srd | Typ |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 09:46:48 | RH044 | 181/202 | 181/202 | 88 % | 84 % | 84 % (84 %) | nein/nein | 0/0 | 34 s | beim Zugehen | C (Senf offen!) |
| 09:57:50 | RH047 | 810/659 | 810/659 | 21 % | 70 % | 70 % (70 %) | nein/nein | 0/0 | 57 s | beim Zugehen | C |
| 10:00:16 | RH048 | 433/429 | 168/222 | 30 % | 95 % | 95 % (86 %) | ja/ja | **4/4** | 49 s | beim Zugehen | A |
| 10:08:59 | RH058 | 372/300 | 346/274 | 8 % | 83 % | 80 % (78 %) | nein/nein | 0/0 | 6 s | beim Zugehen | C |
| 10:40:19 | RH069 | 527/479 | 252/359 | 49 % | 92 % | 92 % (86 %) | ja/ja | **2/1** | 23 s | beim Zugehen | A |
| 11:11:31 | RH039 | 649/637 | **0**/637 | 0 % | 99 % | **99 %** (0 %) | ja/nein | 0/0 | 3 s | beim Zugehen | B |
| 11:23:27 | RH084 | 647/552 | 647/552 | 50 % | 81 % | 81 % (81 %) | nein/nein | 0/0 | 6 s | – (2. Fenster) | C |
| 11:23:35 | RH084 | 647/565 | 647/565 | 50 % | 78 % | 78 % (78 %) | nein/nein | 0/0 | 35 s | beim Zugehen | C |

(RH = Nummer 20261217NNN.)

## Ursache je Typ (aus den Zahlen + Code `_folge_beleg`, 3.35.25 ff.)
- **A (2×):** eigene Senf-Zeilen wörtlich da (4/4, 1/2) und ganzer Text 95/92 % in Reihenfolge, aber der n4-Weg greift nur bei
  `alt_eigen < FOLGE_MIN_ZEICHEN`; hier hat der Arzt dazu diktiert (168/252 Zeichen) und der Text ohne KS-Zeilen liegt bei 86 % < 90 %.
- **B (1×):** alt besteht nur aus dem Senf-Rahmen (Inhalt vom Arzt bearbeitet → keine eigene Zeile mehr wörtlich, eigene alt 0),
  neu = derselbe Text ohne Rahmen (übernommen), 99 % in Reihenfolge bei 649 Zeichen. Kein Weg passt.
- **C (5×):** reines Diktat ohne KS-Zeilen, die Erkennung schreibt beim Abschluss um (Anfang 8–88 %, Reihenfolge 70–84 %).
  Wie RH066 am 15.12.; per Text nicht sicher zu belegen.

## Auftrag
1. **Typ A:** n4-Wege a)/b) (`eigene Zeilen M von N`, bzw. `M ≥ 1` + ganzer Text ≥ 85 % in Reihenfolge) auch bei `alt_eigen ≥ 40`
   zulassen (Senf-Inhaltszeilen sind patientenbezogen, Floskeln zählen weiter nie). Prüfen, dass RH048/RH069 damit greifen.
2. **Typ B:** eigener Weg „Rahmen weg, Text sonst gleich“: z. B. Rahmen alt ja/neu nein und ganzer Text ≥ 95 % in Reihenfolge bei
   ≥ 200 Zeichen. Schwelle selbst begründen (fremder Patient mit gleicher Vorlage darf nie ≥ 95 % von ≥ 200 Zeichen erreichen →
   Test mit Vorlagen-Text + anderem Befund).
3. **Typ C (und Rest):** Nachweis über die **.srd beim Schließen**: geht ein „unklar“-Fenster zu und entsteht die .srd der
   Kandidat-Nummer in `M:\Diktate` binnen ≤ 2 s → Log `Fenster ohne Nummer war das letzte Fenster von <Nr> (.srd beim Schließen)`
   statt „Diktatnummer unklar“; ist dabei noch Senf offen (RH044), Merker so lassen, dass beim nächsten Öffnen eingefügt wird,
   und das in der Zeile sagen. Die Zeile „Diktatnummer unklar“ erst beim Zugehen schreiben (heute nach NACHTRAG_S, also vor dem
   Beweis) oder nachträglich mit `(.srd …)` ergänzen – Entscheidung im Bau. Vorher prüfen, dass `M:\Diktate` am CASWS08/10 aus der
   Wächter-Sitzung lesbar ist (sonst Weg über die VM verwerfen und nur 1.+2. bauen). **Nie einfügen auf Grund der .srd** – sie
   kommt erst, wenn das Fenster weg ist; es geht nur um die richtige Einordnung und den offenen Senf.
4. Tests (`tests/offline/test_sm_fortsetzung_n5.py`): die 8 Fälle oben als Zahlen-Nachbau; „nie raten“-Fälle aus n3/n4 weiter grün
   (fremder Patient gleiche Vorlage, anderer Prozess, Startprozess dazwischen, .srd einer ANDEREN Nummer beim Zugehen, .srd erst
   nach 5 s). SM-/Senf-Gates grün.
5. Release, Freigabe-Beleg, Einspielen abends; Live-Kontrolle wie oben. **Ziel:** ≤ 2× „Diktatnummer unklar“ je Kürzel und Tag,
   0 Fehl-Einfügungen → #699 schließen. Mit 1.+2. wären es am 17.12. kp 5 gewesen, mit 3. kp 0 (1 davon mit offenem Senf).

Belege: `~/cj/work/sm-diktatnummer-unklar-n4-kontrolle/k6_aus.u8`, `k7_aus.u8` (nur Zahlen/Zeiten, kein Befundtext).
Bericht: `BERICHT-SM-DIKTATNUMMER-UNKLAR-N5.md`.
