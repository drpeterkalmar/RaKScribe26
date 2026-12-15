# Bericht kaiscribe-nb-aufnahme-fehlt-n1 – Nur Befund: Aufnahme-Knopf fehlte (Georg 14.12.2026) + Ordi 3.35.18

Georg 14.12.: „Es lässt sich nichts diktieren. Der Button fehlt auch mit Aufnahme starten. … Bei rh 56 konnte ich aber was
diktieren.“ Nachtrag 20:25: „Wichtig ist das für morgen in der Ordi 3.35.16 funktioniert.“

## Ursache
Im Nur-Befund-Modus (rg, Fälle mit Normal-Gerüst wie RH57) blendet die Übung das Diktatfenster aus – und darin lag der
einzige Knopf „Aufnahme starten F10“. Die Handy-Leiste mit „Diktat“ ist am PC ausgeblendet. RH56 (Mammo) hat kein
Normal-Gerüst → alte Ansicht mit Knopf, darum ging es dort. Dazu ein zweiter Fehler, den der neue Test fand:
SpeechMike **Stop** (= Pause) und danach **EOL** hing für immer („EOL vorgemerkt“, keine Abgabe), weil die Prüfung den
Aufnahme-Zustand vor dem Neuzeichnen las.

## Änderung (3.35.18, main 42f2dc0)
- `web_app/src/App.tsx`: Statuszeile über dem Befund (Nur Befund) hat links den Knopf **„Aufnahme starten F10“**
  (läuft: rot pulsierend „Aufnahme läuft – stoppen“, Pause: „Pause – stoppen“) und den SpeechMike-Status
  („SpeechMike verbunden“ bzw. Knopf „SpeechMike verbinden“). `nbFertigPruefen(zu)`: EOL nach Stop/Pause gibt ab.
- `tools/uebung/e2e_uebung_web.py --nb-aufnahme`: Knopf sichtbar, Aufnahme per Knopf, F10 und SpeechMike (HID-Attrappe
  0911:0C1D, echte Tastenberichte) record → stop → EOL, Diktat steht im Befund (Gerüst ergänzt), Regression alte Ansicht
  (Diktatfenster + F10). Lokal mit abgefangener Spracherkennung, gegen die Übung mit echter.
- `tools/uebung/freigabe.py`: neuer Pflichtschritt „Browser Nur-Befund-Aufnahme“.
- `tools/buero/vm_tausch.py`: Tausch/Rückweg über die VM (Büro-PC ist aus), gleiches Tauschskript 2.1.

## Prüfungen
- Freigabe-Beleg `docs/freigabe/3.35.18.json` **grün** (15.12. 00:00): Soll-Fälle EXE 56/56, Browser 53/53, Browser-Probe,
  Nur-Befund-Aufnahme, VM-Gate (Paritäts- + Gerüst-Gate) 618/618, Öffnen 1238/1238.
  Erster Lauf war rot (2 von 618 abweichend: 04.12. RH3, 24.11. RH167) – auch die damals eingespielte 3.35.15 zeigte das:
  das Übungs-Gerüst dieser zwei alten Tage war älter als die IB-Lab-Ablage. `vm_uebung.py geruest 20261204/20261124` →
  zweiter Lauf grün. Kein Code-Grund.
- Build Windows EXE + **Windows UI-Test (EXE) grün** (Lauf 49405066469). KaiScribe.exe = rakscribe26.exe, 57 264 051 B,
  sha256 `6ba7216684ae97837a2eeca49e1ead729238d1adbcb0fa7656b04aaf68811593`.
- **Echt-Test gegen die Übung** (dexa:8555, rg, Version Morgen 3.35.18, Tag 09.12., `&probe` = Testeintrag, echte
  Spracherkennung, synthetisches Testdiktat „Mäßige medial betonte Femoropatellararthrose rechts. Rest unauffällig.“,
  macOS-Stimme): 20/20 grün – R1/R2 RH56 alte Ansicht F10 ✓, N1 RH57 Knopf sichtbar ✓, Diktatfenster aus ✓,
  SpeechMike-Status ✓, Knopf → rot ✓, Knopf-Diktat im Befund ✓, F10 ✓, SpeechMike Record ✓, Stop → eingearbeitet ohne INS ✓,
  EOL → abgegeben ✓, keine fremden Ziele ✓. Befundfeld RH57 nach der Aufnahme per Knopf (Knie-Abschnitt + Ergebnis, wörtlich):

```
## Kniegelenk rechts in 2 Ebenen mit Patella axial

## Befund
Patella in regelrechter Position, in der axialen Aufnahme zentriert im femoralen Gleitlager. Mineralgehalt und Knochenstruktur sind regelrecht. Glatte und scharfe Kontur der Kortikalis ohne pathologische Konturunterbrechung. Normale Breite der Kompakta. Mäßige medial betonte femoropatellar Arthrose rechts. Kein Hinweis auf freie Gelenkkörper. Keine intra- oder periartikulären Verkalkungen. Unauffällige Weichteile.
…
## Ergebnis
1. Mäßige medial betonte femoropatellar Arthrose rechts.
2. Regelrechte Beinachse rechts (HKA 0,8°, MAD 0,3 mm).
```
  Per SpeechMike: „Mäßige medial betonte Femoropatellararthrose rechts.“ (Befund + Ergebnis 1). Die Schreibweise
  („femoropatellar Arthrose“ getrennt) kommt von der Spracherkennung der synthetischen Stimme – Kandidat für die Fehlhör-Liste,
  nicht Teil dieses Fixes.
- Lokal: test_nur_befund, test_uebung, test_uebung_versionen, test_uebung_befund_kette grün; Web-Tests der Prüfkette grün.

## Übung
Nach dem Beleg: Morgen = 3.35.18 (Menü „Morgen (3.35.18)“ = Banner 3.35.18 – vorher Menü 3.35.16, Bau 3.35.17).
Nach dem Ordi-Tausch: **Heute live = 3.35.18** (Release Latest), Morgen leer, älter 3.35.17/15/14/13/11. Gate dabei grün.

## Ordi (Nachtrag Georg 20:25)
- **Tausch 15.12. 00:18** über die VM (Büro-PC CASWS14 seit 12.12. aus), Tauschskript 2.1 `-Schritt exe` (Zeitsperre frei,
  Ruhe 415 min, keine KaiScribe offen, alle Wächter „beendet“):
  `KS_TAUSCH=ok neu=6ba7216684ae alt=71c31589b372 sicherung=KaiScribe.exe.vor3.35.18-20261215-001816.alt`. SHA auf X: geprüft.
- Eine Versionsnummer: EXE/Release/Übung-Menü/Banner = 3.35.18 (enthält 3.35.16 Satz-Bibliothek/Teil C und 3.35.17 #699).
- **Arzt-PCs** (CASWS08, CASWS10, RAKCLIENT04): CAS-Einträge (ViewProgramm) und Autostart-Starter zeigen direkt auf
  `X:\KaiScribe\Programm\KaiScribe.exe` → beim nächsten Start läuft 3.35.18, **kein einrichten.cmd nötig**. Die Brücke
  (2.5.42, RaK-Start) ist unverändert. Lebenszeichen 00:31: alle drei 3.35.15, „beendet“ (PCs aus).
- **EXE ohne Nur-Befund-Ansicht:** Die Nur-Befund-Ansicht gibt es nur in der Übung (Web). Die EXE hat sie nicht
  (RaKScribe.py nutzt nur_befund/schreibplatz/satz_bibliothek nicht; Ordi-EXE = Folgejob nach Georgs Ok #785). In der Ordi
  diktiert rg morgen also wie bisher (Diktatfenster, F10/SpeechMike wie gewohnt). Wirksam neu in der EXE gegenüber 3.35.15 ist
  nur der #699-Fix (`sm_einfuegen.py`, SpeechMagic-Fortsetzung). Kp unverändert, Mammo/DEXA/Sono unverändert.
- **Abnahme 451898** nicht möglich (Büro-PC aus, CAS-Test nur dort). Ersatz: Windows UI-Test der EXE grün + Morgen-Kontrolle.
- **Rückweg auf 3.35.15 (ein Befehl):** `python3 tools/buero/vm_tausch.py zurueck` (tagsüber Mo–Fr 06:30–20:10 mit
  `--trotzdem`, nur auf Peters/Georgs Wort). `lage` belegt: „zurueck naehme KaiScribe.exe.vor3.35.18-20261215-001816.alt
  sha=71c31589b372“ (= 3.35.15).
- Queue-Job `sm-diktatnummer-unklar-n3-einspielen` (wollte 3.35.17 tauschen) hat einen Nachtrag: nicht mehr tauschen
  (wäre ein Rückschritt), nur Kontrolle #699.
- Folgejob `kaiscribe-nb-aufnahme-fehlt-n1-kontrolle` (15.12. ab 09:30, nur lesen): Version je Arzt-PC, Fehlerzeilen.

Arbeitsordner: `~/cj/work/kaiscribe-nb-aufnahme-fehlt-n1/` (Echt-Test-Log/-Beleg, VM-Ausgaben t1/t2, Auffrisch-Logs).
Bildschirmfotos: `~/dev/RaKScribe26-work/shots_uebung/nb_aufnahme_RH57_*.png`.

## Abschluss
Ursache: In der Nur-Befund-Ansicht war das Diktatfenster aus – und dort lag der einzige Aufnahme-Knopf.
Jetzt steht „Aufnahme starten F10“ oben links über dem Befund, daneben „SpeechMike verbunden“ bzw. „SpeechMike verbinden“.
Knopf, F10 und SpeechMike (Record, Stop, EOL) gehen; nach jedem Stopp steht das Diktat gleich im Befund, ohne INS.
Echt-Test RH57 (Testdiktat): „Mäßige medial betonte Femoropatellararthrose rechts.“ steht in Befund und Ergebnis, RH56 geht wie vorher.
Alle Prüfungen grün (Soll 56/56, Browser 53/53, Ordi = Übung 618/618, Windows-Test der EXE).
Ordi: ja, seit 00:18 läuft 3.35.18 (enthält 3.35.16). Du musst morgen nichts tun, die PCs holen sie beim Start selbst.
Wichtig: In der Ordi diktierst du wie gewohnt – die Nur-Befund-Ansicht gibt es vorerst nur in der Übung.
Übung „Heute live“ ist jetzt auch 3.35.18; einmal „SpeechMike verbinden“ klicken, falls er nicht verbunden ist.
Rückweg auf 3.35.15 ist vorbereitet (ein Befehl), falls morgen etwas klemmt.

## Nachtrag Kontrolle (Di 15.12.2026 09:43, Folgejob `kaiscribe-nb-aufnahme-fehlt-n1-kontrolle`, nur lesen)
Gelesen über die VM (DEXA, rakauto, X:/M:) mit `vm.sh` und eigenen Leseskripten `k1.ps1`/`k2.ps1` (Arbeitsordner
`~/cj/work/kaiscribe-nb-aufnahme-fehlt-n1-kontrolle/`). `tools/buero/vm_tausch.py lage` geht vom Hetzner nicht
(`scp: Connection closed` beim Hochladen von kaiscribe_x_tauschen.ps1, bekannt seit transcribe1-umstellung-n2).

- **X: = 3.35.19** (sha `838d0ad02606`, 03:25 durch `kaiscribe-transcribe1-umstellung-n2`). Das ist 3.35.18 plus Transcribe 1
  für kp/rg. Damit ist der #699-Fix in der Ordi. Sicherungen: `…vor3.35.18-20261215-001816.alt` (= 3.35.15) und
  `…vor3.35.19-20261215-032530.alt` (= 3.35.18).
- **Lebenszeichen:** CASWS08-cas und CASWS10-cas: `version=3.35.19, zustand=laeuft`, Wächter gestartet um 08:02:45 bzw. 08:02:42,
  alter_min 0. RAKCLIENT04-plaza: letztes Lebenszeichen 14.12. 16:28 (3.35.15, beendet), heute noch nicht gestartet. Es lief
  also kein PC mit der alten Version weiter. CASWS14 (Büro-PC) ist aus.
- **rakscribe.log seit 06:30:** 410 Zeilen. `[SM] Wächter-Prozess 3.35.19 gestartet` 2×. **Traceback/EXCEPTION/WinError/Fehler: 0.**
  SM: erkannt kp 31 / rg 23, eingefügt 22, **Fortsetzung desselben Diktats 8×** (Mo 14.12.: 0×, 14× „Text anders“) → der
  #699-Fix wirkt, Diktatnummer unklar 0. Einmal „Text weicht ab“ (5 Versuche), danach trotzdem Fortsetzung erkannt. 7×
  „geschlossen, Senf fertig, beim nächsten Öffnen“ (wie bisher üblich). Wachhund an beiden PCs gestartet, kein Absturz.
- **KaiScribe-Hauptprogramm:** einmal gestartet (CASWS10, kp, 09:08). Ein Diktat mit 3 Abschnitten: `[STT] transcribe1 ok`
  3×, KI-Korrektur ok, EOL → „An CAS übergeben“ (568 Zeichen). Ein zweiter Auftrag wurde im CAS geschlossen (fenster_zu).
- **Bewertung: grün.** Ein Rückweg ist nicht nötig. Notiz auf #783 und #785.

### Abschluss
Die Ordi läuft heute mit 3.35.19. Das ist 3.35.18 plus Transcribe 1.
CASWS08 und CASWS10 laufen seit 08:02 mit der neuen Version. RAKCLIENT04 war heute noch nicht an.
Seit 06:30 gab es keinen Fehler. Erkannt wurden 31 Diktate von kp und 23 von rg.
Der #699-Fix wirkt: Die Fortsetzung desselben Diktats wurde 8 Mal erkannt, gestern kein einziges Mal.
Ein Rückweg auf 3.35.15 ist nicht nötig.
