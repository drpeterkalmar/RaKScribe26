# Bericht kai-sonntag-kaiscribe-n1 (Teil 1: Bau), So 29.11.2026

Gebaut und getestet am Hetzner-Server. An Büro-PC, Befund-PCs, CAS und X: wurde nichts verändert (Queue-Regel Teil 1).
Gelesen wurde nur auf der Automaten-VM: die Lern-Vorschläge, einmal und ohne Last.
Version **3.33.0** auf main (`a0a0f6c`). Test-Build `test-46234555092` (Vorabversion): `KaiScribe.exe` 56.895.617 B, sha256
`268f5adec585ce138b17c48505f15d01abc3c81b3ba890339474e7785f2c0e3e`. GitHub: Tests grün, Build Windows EXE grün, Web-Deploy grün.
Der Windows-UI-Test lief bei Berichtsschluss noch (Lauf 46234689237); Teil 2 prüft ihn vor der Abnahme.
Einspielen, Abnahme an 451898, Release und Tausch macht Teil 2: `FOLGEJOB-KAI-SONNTAG-KAISCRIBE-N1-EINSPIELEN.md`.

## 1. #566 Kombibefund Becken + Hüfte: KI liefert manchmal zwei Titel
- **Ursache** (Abend-Abnahme 24.11., F1, `BERICHT-KAISCRIBE-SCHULTER-ERGEBNIS-N1.md` Zeile 57): KaiScribe baute richtig EINEN
  Kombi-Abschnitt (Log „Becken + Hüfte: 2 Abschnitte → ein Befund mit der Kombi-Vorlage“). Die KI schrieb trotzdem zwei Teile
  („Beckenübersicht stehend rechts“ + „Hüftgelenk rechts in 2 Ebenen“). Nach der KI gab es für die Kombi keinen Nachlauf.
- **Fix** `pipeline._kombi_ein_titel`. Er läuft direkt nach der KI und vor allen Wächtern, für Kombi-Vorlagen mit und ohne
  Prothese. Alle Untersuchungs-Titel bekommen den Kombi-Titel (Seite laut CAS, sonst die eine Seite aus den KI-Titeln, nie
  geraten). Ab dem zweiten Teil bleiben nur eigene Sätze. Normalsätze der Becken- und Hüft-Vorlagen fallen weg, auch mit
  „Im Übrigen“ oder umgestellt. Danach legt `teile_zusammenlegen` alles zu einem Teil zusammen. Rho bleibt ein eigener Teil.
  Protokoll: `[CAS] Kombi …: KI lieferte 2 Titel → 1 Befund (…)`.
- **Test** `tests/offline/test_kombi_ein_titel.py`: 20 Läufe durch die ganze EXE-Kette. Die Test-KI antwortet gemischt
  richtig, mit zwei vollen Teilen, mit zwei Titeln hintereinander oder mit doppeltem Ergebnis. **20/20 ergeben EINEN Befund**
  „Becken sowie Hüftgelenk in 2 Ebenen rechts“ mit K&L-Satz, Grad-1-Ergebnis, kein Satz doppelt, „Im Übrigen“ höchstens 1×.
  Dazu geprüft: getrennt diktiert bleibt getrennt, Rho bleibt eigener Teil, Prothesen-Kombi wird ein Teil.

## 2. #567 Markierung im Ergebnis überdiktiert: K&L-Grad und Standardsatz
- **Ursache**: Beide Ersetz-Wege (`_einfuegen_an_ziel` für INS/F10 und `_erg_einsetzen` für die Pause ohne INS) setzen den
  Text wörtlich ein (`einfuegen.einfuegen`). Danach lief kein K&L-Nachlauf. So blieb die Klammer „Grad 1“ neben „Mäßige“, und
  der alte Standardsatz blieb im Befund stehen.
- **Fix** `befundfeld.kl_nach_ersetzen`. Er läuft nur beim Ersetzen einer Markierung und nur im betroffenen Teil:
  - Ergebnis-Zeile mit Grad-Adjektiv: Die Klammer bekommt den Adjektiv-Grad (Regel: beginnend 1, gering 2, mäßig 3,
    hochgradig 4).
  - Hatte die Markierung die Klammer mitgenommen, kommt sie mit dem neuen Grad zurück.
  - Im Befund wird der Standardsatz des alten Grads durch den des neuen ersetzt („Medial …“ bleibt). Ein K&L-Standardsatz
    steht nie doppelt.
  - Ohne Adjektiv passiert nichts, der Grad wird nie geraten.
  - Der Cursor bleibt hinter dem eingesetzten Text. Log: `[EINFÜGEN] K&L nachgezogen: …`.
- **Test** `tests/offline/test_kl_nach_ersetzen.py`, 16 Prüfungen: Messtexte gering/mäßig/hochgradig → Grad 2/3/4; der
  E4b-Doppelsatz; Klammer mitmarkiert; Grenzen; der andere Teil bleibt unberührt; dazu der echte EXE-Weg mit Protokollzeile.

## 3. #541 Starter: nach X:-Tausch kein Fenster (Fix waechter-zaehlt-nicht-n2)
- **Ursache** (`FOLGEJOB-WAECHTER-ZAEHLT-NICHT-N2.md`, Morgenkontrollen 25./26.11.): Den korrigierten Starter (ab 3.25.1) schrieb
  nur das Fenster (`_autostart_nachziehen`). An PCs, an denen seit dem Fix nur der Wächter lief, blieb der alte Starter liegen
  (CASWS10: letzter Fenster-Start 23.11. 17:33). Der alte Starter zählt den Wächter als „KaiScribe läuft“.
- **Fix** im Wächter-Start (`sm_waechter_main`, nach `WaechterAutostart.sichern`):
  - `bereitschaft.waechter_starter_nachziehen` bringt den Fenster-Starter auf die aktuelle Vorlage, nur wenn der
    Fenster-Autostart an ist. Der Haken wird nie vom Wächter gesetzt.
  - Nach 120 s **einmal** `waechter_fenster_starten`: Ist der Autostart an und fehlt der Fenster-Mutex
    `Local\RaKScribe26-Einzelinstanz` (nur abgefragt, nie angelegt), wird die EXE mit `--minimiert` gestartet.
- **Entscheid „Wächter startet das Fenster selbst“: ja.** Grund: Nachziehen allein hilft erst ab der nächsten Anmeldung. Der
  Starter läuft nur einmal je Anmeldung, und am Tag nach einem Tausch fehlte sonst den ganzen Tag das Fenster. Die Regel ist
  dieselbe wie im Starter. Der Mutex verhindert ein zweites Fenster, ein Doppelstart endet still.
- **Tests**: `test_bereitschaft.py` 93/93. Neu ist der Fall „Wächter allein, alter Starter → danach steht der neue Starter
  da“, dazu Fenster läuft, unbekannt, X: weg, Start scheitert, Autostart aus. `test_sm_waechter_bleibt.py` 36/36.
  Den echten Mutex und Start prüft nur Windows (Teil 2 bzw. die Morgenkontrolle).

## 4. #437 KaiScribe lernt W47 (1 Vorschlag, Peter-Ok 20.11.)
- **Geprüft auf der VM** (nur lesen, `~/cj/work/kai-sonntag-kaiscribe-n1/auftrag_vorschlaege.txt`): Der eine W47-Vorschlag
  ist **01_b „Halswirbelsäule“ → „HWS“ im Titel**. Er kam 8× im endgültigen Brief vor (kp 2, rg 6). Regressionsfall: erwartet
  „HWS in 2 Ebenen“, vorher „Halswirbelsäule in 2 Ebenen“.
- Die Muster „Der AC-Gelenk“ und „Die Patella …“ auf der Karte sind keine Vorschläge. „Der AC-Gelenk“ ist falsch und wird
  nicht gebaut.
- **Taugt, eingebaut** in `befund_regeln.grundregeln` und `befundRegeln.ts` (EXE = Web):
  - Der Titel heißt „HWS in 2 Ebenen“, wenn „HWS“ diktiert ist und „Halswirbelsäule“ nicht.
  - Nur im KI-Weg. Der reine Normalbefund ohne KI bleibt wie die Vorlage, so bleiben EXE und Web gleich.
  - LWS/BWS sind als Schalter vorbereitet und **aus** (`WS_KURZ`), bis Peter W48 freigibt.
- Fixtures `lernen_w47` (PY + TS, je zweimal gleich). Die Erwartung „Halswirbelsäule …“ in `georg_2011` (RH 81) und in
  `test_cas_leistungen.py` ist auf „HWS …“ angepasst, weil dort „HWS“ diktiert ist. Einträge im Regel-Register:
  `lernen-w47-hws-titel`, `kombi-ein-titel`, `kl-markierung-ersetzen`.

## 5. #607 KaiScribe lernt W48 (8 Vorschläge): NICHT eingebaut, Empfehlung je Vorschlag für Peter
| Vorschlag | Inhalt (Häufigkeit) | Empfehlung |
|---|---|---|
| 02_b | Titel „Lendenwirbelsäule“ → „LWS“, wenn LWS diktiert (8×, rg) | **ja**: gleiche Regel wie HWS, nur Schalter `WS_KURZ["LWS"]` an |
| 03_b | Titel „Brustwirbelsäule“ → „BWS“, wenn BWS diktiert (6×, rg) | **ja**: wie 02_b, Schalter `WS_KURZ["BWS"]` |
| 05_b | Titel „Finger“ → „Daumen“ (2×, rg) | **nein** als allgemeine Regel: die Daumen-Regel (Georg 28b/29, `_daumen`) gibt es schon. Nur prüfen, warum sie in den 2 Fällen nicht griff |
| 07_b | Finger-Normalsatz ohne „… im Rahmen der Varianz auch des Endgliedes …“ (2×, rg) | **nein**: gehört zu denselben Daumen-Fällen, `_daumen` streicht das schon. Eine Vorlagenänderung für alle Finger nur mit rg-Ok |
| 06_b | KI-Verdacht Gelenkerguss (RBfracture) „bitte am Bild prüfen“ aus dem Ergebnis (2×, rg) | **nein** als neue Regel: „KI-Hinweise nie im Ergebnis“ (Georg 20.11.) gilt schon. Fälle mit neuer Version kontrollieren |
| 08_b | „Weitere Winkelmessungen … im PACS …“ aus dem Becken-Ergebnis (2×, kp 1, rg 1) | **nein**: IB-Lab-Text bleibt laut Regel `ibl-text-immer`. Ist nur die Stelle falsch, das an Georg geben |
| 04_f | „bis“ → „L 1 –“ (3×, gemischte Vorlagen) | **nein**: Einzelfall-Inhalt (fehlender Wirbel), kein Muster. Pauschal ersetzen wäre gefährlich |
| 09_f | „ACR: 2“ → „ACR 2, BIRADS 2“ (2×, rg, ohne Vorlage) | **nein** jetzt: nur Mamma, zu wenige Fälle. Erst mit einer Mamma-Regel von rg |

Auffällig: Zwei alte Doppel-Dateien vom 23.11. (04_b, 08_f) liegen noch im Vorschlagsordner. Die Datenbank hat 9 Vorschläge
(1 aus W47 + 8 aus W48), im Ordner liegen 11 Dateien.

## Tests (Hetzner, offline, keine KI-/Google-Kosten)
Alle **75 Python-Gates aus `test.yml` grün** (zwei neu: `test_kombi_ein_titel.py`, `test_kl_nach_ersetzen.py`). Dazu
`pipeline_test.mjs` 101/101 und `befund_regeln_test` PY + TS 467/467. Zusammenführen mit den Job-Gates
(`~/cj/work/kai-sonntag-kaiscribe-n1/tests_kurz.sh`) grün, Version per `version.sh` unter der Push-Sperre.

## Offen / Teil 2
- Abnahme 451898 (F1 ≥ 5 Läufe, E4b gering/mäßig/hochgradig, HWS-Titel, Wächter → Fenster), Release 3.33.0 aus dem Test-Build.
- **Tausch auf X: weiter blockiert** durch den Wächter 3.31.0 in der RDP-Sitzung „cas“ (#531, Peter vorort, Frist 02.12.). Der
  Tausch hängt am Lektor-Tausch-Weg. `FOLGEJOB-KAISCRIBE-LEKTOR-TAUSCH-N3.md` ist auf 3.33.0 umgestellt (enthält 3.32.0).
- Vorschlag für später: eine Wächter-Stopp-Datei, damit der Tausch-Skript den Wächter sauber beenden kann. Das hilft erst nach
  dem nächsten Tausch, weil der alte Wächter sie nicht kennt. Nicht in 3.33.0.
- Kanban: #566/#567/#437/#541 auf `warte` (Einspielen bzw. Tausch und Morgenkontrolle). #607 bei Peter (Freigabe je Vorschlag).

Arbeitsdateien: `~/cj/work/kai-sonntag-kaiscribe-n1/` (tests.sh, tests_kurz.sh, version.sh, ghruns.py, ghrel.py,
ghdispatch.py, auftrag_vorschlaege.txt).

## 👉 Peter: W48 je Vorschlag ja/nein (Empfehlung: 02_b und 03_b ja, die anderen nein), bis 05.12.

## Abschluss
KaiScribe 3.33.0 ist gebaut, getestet und liegt bereit. Es ist noch nicht live.
- Becken + Hüfte gibt jetzt immer EINEN Befund (20 von 20 Testläufen).
- Wird „beginnende“ im Ergebnis mit „mäßige“ überdiktiert, steht jetzt Grad 3 da, und der Befundsatz steht nur einmal.
- Der Hintergrund-Wächter startet das KaiScribe-Fenster selbst, wenn es fehlt.
- Diktiertes „HWS“ bleibt im Titel „HWS“ (Lern-Vorschlag W47).
Offen: die Abnahme am Testpatienten heute Abend. Der Tausch klappt erst, wenn die Büro-Sitzung „cas“ abgemeldet ist (#531).
👉 W48: bitte je Vorschlag ja/nein, Empfehlung LWS/BWS im Titel ja, die anderen nein, bis 05.12.
