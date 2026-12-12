# KaiScribe Teil C – Freigabe-Beleg, stiller Mitlauf §13, Lektor rg (kaiscribe-grundgeruest-bau-c-mitlauf) – 12.12.2026

Folgeauftrag zu `kaiscribe-grundgeruest-bau-c` (Bau-Go Georg 12.12.). Gilt nur für **rg**, kp unverändert.
Nichts an Befund-PCs, kein CAS-/Plaza-Schreiben, kein Gemini, kein Ton an Anthropic.

## 1. Freigabe-Beleg (main inkl. §12)
Schon erledigt im Parallel-Job `wortlaut-auto-uebernahme-n1-freigabe`: **docs/freigabe/3.35.16.md** (Commit 34e1fd2 =
Satz-Bibliothek + Teil C §12/§13-Kern): Soll EXE 56/56 (darin die 5 NB-SCHREIB-*), Browser 53/53, Browser-Probe grün,
VM-Gate grün (Gerüst 3/3, Parität 618/618 gleich). Seit 34e1fd2 hat sich bis zu diesem Auftrag kein Code geändert
(nur Freigabe-Dateien und Bericht) → der Beleg gilt für main. Kein zweiter Lauf nötig.

## 2. Stiller Mitlauf §13
**Erkundung** (`tools/mithoeren/vm_erkunden.py`, nur Zähler; schneller gemacht: scandir statt 2 × stat je Datei über SMB):
lernen.db 543 Fälle; rg mit vidierter Endfassung + EOL + 1. Transkript: 74; rg-Lauf-Dateien heute 15;
KaiScribe-WAVs in M:\Diktate ~100–150/Werktag (kp+rg). Lern-Nacht läuft täglich 21:30.

**Läufer** (`tools/mithoeren/lauf.py` am Mac + `lauf_vm.py` auf der VM als rakauto):
- je rg-Diktat mit vidierter Endfassung (lernen.db `final`, ab 12.12.): 2. Hördurchgang **chirp_3 EU + chirp_sm** über die
  KaiScribe-WAV, Produktionsprojekt rakscribe mit dem STT-Dienstkonto der Praxis (Schlüssel aus Drive nur im Speicher,
  1-h-Token, Token-Datei auf der VM sofort gelöscht). Ergebnis bleibt im VM-Zwischenspeicher → jedes Diktat wird nur
  einmal bezahlt (auch leere Ergebnisse).
- `kern.unterschiede(T1, T2)`, `kern.korrekturen(EOL, final)`, `kern.zuordnen`.
- Lektor: nur der **maskierte Kontext** der Abweichungen (kern.maskieren mit Patientennamen aus CAS per SELECT,
  „Dr./Prof. X“, danach Restprüfung; unsicher → Stelle geht nicht hinaus) an **Claude Sonnet 5.5** über das Testkonto B
  (Kostenbuch testkosten). Deckel: 30 neue Audio-Minuten je Lauf, chirp gesamt 8 $, Mitlauf-Lektor 40 $/Monat.
- Buch `~/.hermes/work/kaiscribe-mithoeren/` nur mit anonymer Kennung, Tag, Zahlen, Arten, Urteilen (kein Text):
  `faelle.jsonl`, `laeufe.jsonl`, `tage.txt` (Tageszeilen + Summe `kern.kennzahl`), `cron.log`.
- Test: `tests/offline/test_mithoeren.py` 9/9 (neu: VM-Zeilen, Lektor-Stapel, Buch ohne Text, Bericht, Monatsdeckel),
  jetzt auch in `.github/workflows/test.yml`.

**Takt:** Server-Cron „KaiScribe Mitlauf Mithören (14 Tage)“ 22:30 (nach der Lern-Nacht), 14 Läufe 12.–25.12.,
Zustellung local, Werkbank-Stummel `mac__kaiscribe_mithoeren_mitlauf.sh` → `~/.hermes/scripts/kaiscribe_mithoeren_mitlauf.sh`
(Kette Server → Mac geprüft). **Bericht an Georg:** Queue-Job `kaiscribe-mithoeren-mitlauf-bericht` ab 27.12. 09:00
(holt Spät-Vidierte nach, rechnet die Kennzahl, Einordnung + Empfehlung).

**Vorlauf heute (60 ältere rg-Diktate 23.11.–03.12., 32 min Ton):** Damen-Korrekturen 167; die KI hätte **6 (4 %)**
gefunden, 2 (1 %) richtig vorgeschlagen; Abweichungen zwischen den zwei Hörungen 104, davon 42 vom Lektor sinnrelevant,
41 davon ohne Damen-Korrektur (Fehlalarm). Kosten 0,57 $ = **1,0 ct je Diktat**. Erste Lesart: die meisten Korrekturen
nach EOL sind keine Hörfehler, die ein zweites Hören findet; der Mitlauf misst das jetzt 14 Tage an frischen Diktaten.

## 3. Lektor für rg eingeschaltet
`tools/mithoeren/lektor_schalter_vm.py` (VM, rakauto), Sa 12.12. 20:38, Ordi zu:
- vorher `{"befunder": {"kp": false, "rg": false}, "monatsdeckel_usd": 40}` (Stand 01.12. 17:43)
- Sicherung `lektor.json.vor-20261212-203851` daneben
- nachher `{"befunder": {"kp": false, "rg": true}, "monatsdeckel_usd": 40}`

Lektor-Kosten stehen schon im Tagesbericht (`nutzung.tagesbericht` → Zeile „Lektor heute: Aufrufe …, x $; Monat …“) und
in `tools/vm/kaiscribe_nutzung_lesen.py` (Zeile LEKTOR); nichts zu bauen. Der Ordi-PC liest den Schalter alle 30 s.

## 4. Ordi-EXE / Schreibplatz
Unverändert: Ordi-EXE mit §12 erst nach Georgs Ok aus der Übung (Kanban #783), Schreibplatz-Schalter bleibt AUS bis
Georg die Einschulung freigibt (Kanban #790, Notiz 12.12.).

## Kosten dieses Auftrags
chirp (Vorlauf) 32,6 min ≈ 0,52 $ (Praxis-Projekt) + Lektor 0,05 $ (Konto B). Ein erster Versuch mit dem alten
Vertex-Schlüssel scheiterte mit HTTP 403 (nichts berechnet).

## Abschluss
Der Lektor ist jetzt für Dr. Riegler eingeschaltet (seit heute 20:38, Deckel 40 $ im Monat bleibt). Für Peter ändert sich nichts.
Die Freigabe für den heutigen Stand mit dem Schreibplatz ist grün (56 von 56 Soll-Fällen, Ordi-Vergleich 618 von 618 gleich).
Der stille Mitlauf läuft ab heute 14 Abende um 22:30. Er hört jedes Diktat von Dr. Riegler ein zweites Mal und prüft, ob die KI die Korrekturen der Damen gefunden hätte. Am Befund ändert er nichts.
Probelauf mit 60 älteren Diktaten: von 167 Korrekturen der Damen hätte die KI nur 6 gefunden (4 %). Kosten 1 Cent je Diktat.
Das Ergebnis aus den 14 Tagen bekommt Georg ab 27.12.
Schreibplatz und neue Ordi-Version bleiben aus, bis Georg sie in der Übung freigibt.
👉 Georg: Schreibplatz in der Übung ansehen und Einschulung freigeben, wenn passend (Kanban #790).
