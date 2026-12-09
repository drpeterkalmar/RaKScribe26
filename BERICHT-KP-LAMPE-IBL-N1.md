# Bericht kp-lampe-ibl-n1 – IB-Lab-Lämpchen blieb fälschlich gelb (RH057, Peter 09.12.2026)

**Stand: LIVE seit Mi 09.12.2026 22:20 als KaiScribe 3.35.5** (X:\KaiScribe\Programm\KaiScribe.exe, 57 038 472 B,
SHA256 `4e76028fbef4…ad24`, main 5ddeffb). „Latest“ = 3.35.5. 3.35.4 (erster Bau ohne den Ganzbein-Nachtrag) bleibt
Vorabversion und war nie live. Rückweg: `KaiScribe.exe.vor3.35.5-20261209-222023.alt` (= 3.35.3) über
`kaiscribe_x_tauschen.ps1 -Schritt zurueck`.

## Ursache
`_kp_lampe_zustaende` (RaKScribe.py) setzte IB Lab auf „wartet“, solange ein laut `kompakt.ibl_erwartet()` vermutetes
Modul fehlte – auch wenn alle gekommenen Bausteine schon im Befund standen. Bei RH057 (Knie re. 2 Ebenen + Patella axial
+ Ganzbein) wurde wegen „knie“ KOALA vermutet. Die Weiche hat KOALA nicht geschickt. Darum blieb das Lämpchen bis zur
10-min-Frist gelb, obwohl LAMA + RBfracture seit 12:26:40 drinstanden.

## Änderung
- `kompakt.ibl_zustand(erwartet, da, fertig, alt_s)`: eine reine Funktion, die das Lämpchen jetzt nutzt.
  - Bausteine da und alle eingebaut → **eingebaut** (grün). Fehlt ein vermutetes Modul, steht es nur als Info im
    Drüberfahr-Text: „IB Lab ✓ eingebaut 12:27 (KOALA nicht gekommen)“.
  - Ein gekommener Baustein ist noch nicht eingebaut → gelb („liegt vor – wird eingebaut“).
  - Noch gar kein Baustein, aber einer erwartet → gelb („wartet“), nach `IBL_FRIST_S` (10 min) rot. Kommt ein Modul
    später doch, wird es normal eingebaut (kurz gelb, dann wieder grün).
  - `lampe_text` zeigt bei „eingebaut“ den Grund in Klammern. Der Web-Zwilling `web_app/src/kompakt.ts` ist gleich
    gezogen (`kompakt_gemeinsam.json` neu erzeugt).
- `ibl_erwartet` mit der Weiche abgeglichen (ris-mods `weiche/regeln/module.toml`, `knie.py struktur`,
  `senden.knie_gruppenregel`, `PROTHESE_WORT`, `regionen.toml [Ganzbein]`). **KOALA wird nicht mehr erwartet:**
  - bei reiner Patella/Defilee (`pa*`, `ptl/ptr`, `patdef*`),
  - beim Knie nur seitlich/axial,
  - beim Knie mit Prothese (TEP/UKA/Schlitten …, ganzer Auftrag),
  - wenn im selben Auftrag ein Ganzbein liegt.
  Knie-Kürzel `kniel/knier/knie2/kniepat*` gelten als Knie mit a.p.
- Ganzbein (LAMA) wird jetzt auch über die CAS-Kürzel `uex/uex1/uex2/bld/bld1/bld2` und über „beinachse/beinlänge“
  erkannt, nicht nur über das Wort „Ganzbein“.

## Tests
- Offline `test_kompakt.py`: 65 Prüfungen grün, davon 14 neu. Abgedeckt sind RH057 (LAMA + RBfracture da, KOALA nicht
  → grün mit Info), die Gegenprobe (nichts da → gelb, nach 10 min rot), ein später nachkommendes Modul, die
  KOALA-Regeln (Patella allein, seitlich, TEP, Ganzbein, uex) und der Drüberfahr-Text.
- `test_kompakt_ui.py` (EXE-Ablauf mit Attrappen): 5 neue Prüfungen, darunter der echte Weg über die Brücken-Dateien
  (Fuß li + Knie li, FROG kommt, KOALA nicht → „IB Lab ✓ eingebaut (KOALA nicht gekommen)“).
- Alle 90 Python-Gates aus test.yml grün (Venv mit tkinter).
- Windows-UI-Test der echten EXE, Fall K um RH057 ergänzt: gegen 3.35.5 grün (Lauf 48404857687).
  - Der erste Lauf war an dieser einen neuen Prüfung rot. Grund war die Reihenfolge im Test: Der Fall lief direkt nach
    dem von Hand geänderten und dann abgebrochenen Mammo-Fall. Dann gehört das Feld Peter, und KaiScribe baut
    absichtlich keinen neuen Vorschlag.
  - Der Fall läuft jetzt nach dem EOL von kk1. Die EXE wurde dafür nicht geändert.

## Einspielen + Abnahme
- **Tausch** 22:19–22:21 über den Ordi-Hermes (`kaiscribe_x_tauschen.ps1` 2.1, ohne `-Trotzdem`; Ruhe 64 min).
  An CASWS14 läuft je 1 Paar Wächter und Wachhund 3.35.5 (Wächter pid 66200, 22:22:27), RL 0 Fehler.
- **Abnahme am Testpatienten 451898 (RH211, kp, Leistungen fussl + kniepatr):**
  - Kopie der Live-EXE als Gast. Der FROG-Baustein wurde wie von der Brücke als `cas_ibl_<aid>.json` eingespielt.
  - Lämpchen vor dem Baustein: „IB Lab … wartet“. Während des Diktats: „liegt vor – wird eingebaut“. Danach
    **„IB Lab ✓ eingebaut 22:30 (KOALA nicht gekommen)“**, danach nie mehr „wartet“.
  - Der FROG-Satz stand im an CAS übergebenen Brieftext. `KKABN=ok`.
  - RH211 storniert, 0 vidiert. Das Lämpchen blieb insgesamt gelb nur wegen „Senf … wartet“: Für Testeinträge kommt
    kein Senf.
- **CASWS08:** Der 3.35.3-Wächter hat sich um 22:22:01 regulär für den Nachfolger beendet. Seither ist der PC nicht
  mehr erreichbar (kein Ping, kein Port 445, quser ohne Antwort), vermutlich aus oder im Ruhezustand. Darum gibt es
  dort noch kein 3.35.5-Lebenszeichen. Beim nächsten Einschalten zieht der Autostart 3.35.5. Der Morgen-Check
  (Mo–Fr 07:45/08:15) meldet, falls dort dann kein Wächter läuft. CASWS10 ist aus (letztes Lebenszeichen 17:39).

## Beobachtungen (kein Handlungsbedarf)
- Hat Peter den Kompakt-Text geändert und den Fall abgebrochen, bleibt sein Text auch beim nächsten Auftrag stehen.
  Dann kommt kein neuer Vorschlag, und ein IB-Lab-Baustein bleibt auf „liegt vor – wird eingebaut“. Das ist das
  bisherige, gewollte Verhalten („Feld gehört Peter“) und nicht Teil dieses Auftrags.
- Bei der Abnahme gab es wie am 07.12. die Meldung „Kniegelenk rechts in zwei Ebenen … nicht sicher im neuen Befund“
  und den FROG-Hinweis „Pes planus … nicht ins Ergebnis übernommen – Ergebnis unauffällig“. Beides ist bekannt und
  nicht neu.

Arbeitsdateien: `~/cj/work/kp-lampe-ibl-n1/` (tests.sh, version.sh, gh.py/rel.py/logs.py, Aufträge und Antworten
t1/ab/w8–w10, UI-Test-Artefakt art_3354).

## Abschluss
Das Lämpchen bleibt nicht mehr fälschlich gelb. Ab jetzt wird der IB-Lab-Teil grün, sobald alle gekommenen IB-Lab-Ergebnisse im Befund stehen.
Fehlt ein nur vermutetes Modul wie bei RH057 KOALA, steht beim Drüberfahren nur „(KOALA nicht gekommen)“.
Gelb heißt jetzt: Es ist noch gar nichts gekommen (nach 10 min rot) oder ein Ergebnis wird gerade eingebaut.
KOALA wird nur noch erwartet, wo die Weiche ihn auch schickt: nicht bei Patella allein, Knie nur seitlich, Knieprothese oder mit Ganzbein im selben Auftrag.
Seit heute 22:20 als KaiScribe 3.35.5 live. Alle Tests sind grün, auch der Windows-Test.
Am Testpatienten geprüft: „IB Lab ✓ eingebaut (KOALA nicht gekommen)“, danach nie mehr „wartet“. Testeintrag storniert, nichts vidiert.
CASWS08 war beim Tausch schon aus und holt die neue Version beim nächsten Einschalten. Der Morgen-Check prüft das.
Dein Handgriff: keiner.
