# Bericht kai-sonntag-kaiscribe-n1-einspielen (Teil 2): Abnahme 3.33.x am Testpatienten 451898, KEIN Release, KEIN Tausch

So 29.11.2026. Auf Peters Nachträge hin (BLD-Prüfzeile streichen, 3.33.2 statt 3.33.1) wurde statt 3.33.0/3.33.1 gleich **3.33.2** gebaut und abgenommen; die
Abnahme fand einen Fehler im Überdiktieren-Pfad (#567) → **3.33.3**. Alle Läufe mit der KaiScribe-KOPIE als Gast am Büro-PC (Arbeitsordner
`%LOCALAPPDATA%\hermes\work\ks_333`), Testpatient 451898, nichts vidiert, alle 36 Testeinträge storniert, Live-KaiScribe 3.31.0 und Wächter unberührt.
Arbeitsdateien Hetzner: `~/cj/work/kai-sonntag-kaiscribe-n1-einspielen/` (r1…r6 Aufträge + Ausgaben).

## Gebaut
- **3.33.2** (main `4933638`): Prüfzeile „IB Lab HIPPO-Beinlängendifferenz: Seite am Bild prüfen“ ist weg (Abholer 1.3.21 aus ris-mods `c5a71f9`, Regel-Register dort mit Datum und
  Peters Wortlaut). `hippo_bausteine.json` + Snapshot mit `tools/hippo_bausteine_erzeugen.py` neu; Test prüft: keine „Seite am Bild prüfen“-Zeile in allen 16 Fällen, BLD steht ohne Seite im
  Satz, andere Prüfzeilen (Prothese, Ganzbein, Widerspruch) bleiben rot. Tests/Build/Windows-UI-Test grün.
- **3.33.3** (main `b805219`, Test-Build `test-46282314859`, 56.895.894 B, sha256 `09701e42…add75f`): `befundfeld.kl_nach_ersetzen` entfernt zusätzlich einen verwaisten K&L-Standardsatz (Grad, den keine
  Klammer im Ergebnis mehr nennt). Anlass: in der Abnahme stand neben dem neuen Grad-3-Satz noch ein Grad-2-Satz der KI. Neuer Test grün.
- Abnahme-Werkzeug `tools/buero/abend_abnahme.py`: Fälle W0/W1/W2 (HWS-Titel) und H52 (HIPPO Fall 52).

## Abnahme (Zahlen)
| Punkt | Ergebnis |
|---|---|
| #566 Kombi Becken+Hüfte, 3.33.2 | 5/5 ein Titel, ISG-Satz da; Nachlauf „2 Titel→1“ 0× (Zusammenlegen schon vor der KI, 5× im Log) |
| #566 3.33.3 R5 + R6 | 9 Läufe: 8 ok, **1 rot** (P5: KI lieferte nur „Hüftgelenk rechts in 2 Ebenen“, Becken fehlt im Titel, ISG-Satz fehlt). Gesamt 3.33.x: 15 von 16 ok |
| F2 getrennt | 2 Teile ok; Knie ohne KOALA (G) ok |
| #437 HWS | „HWS in 2 Ebenen. Osteochondrose C5/6.“ → Titel „HWS in 2 Ebenen“; „Halswirbelsäule …“ → ausgeschrieben; Normalbefund (Bypass) → „Halswirbelsäule in 2 Ebenen“ |
| #567 mäßig/gering/hochgradig | 3.33.2: Klammer Grad 3/2/4 richtig, aber 1 Mal ein zweiter (KI-)Standardsatz. 3.33.3: 4 von 4 Läufen (inkl. K1) Klammer richtig, **genau ein** Standardsatz. Das Werkzeug zeigt „Text gleich=False“ (Eigenheit, Text außerhalb der Markierung ändert sich absichtlich). Offen/Hinweis: freie KI-Sätze wie „Medial geringe Gelenkspaltverschmälerung.“ bleiben neben dem Grad-Satz stehen (kein Tabellensatz) |
| #527 HIPPO Fall 52 | „Beinlängendifferenz von 1 mm.“ ohne kürzer, „Seite am Bild prüfen“ 0×, die andere rote HIPPO-Zeile (Widerspruch Pfannendach) bleibt rot; FROG-Prüfzeile rot 1× |
| #541 Wächter | nur offline belegt (`bereitschaft.py` enthält die Zeile); nicht gestartet |
| K1 (Ergänzung ohne INS) | Ergänzung greift; ERGABN rot nur wegen derselben Werkzeug-Eigenheit (Text außerhalb ändert sich durch K&L-Nachziehen) |

## Nicht erledigt, warum
- **Kein Release 3.33.x**: ein roter F1-Lauf (P5) → laut Auftrag nicht freigeben. Folgejob `FOLGEJOB-KAI-SONNTAG-KAISCRIBE-N2-KOMBI-TITEL.md` (Fix 3.33.4, Abnahme, Release, Tausch).
- **Kein Tausch auf X:** Der Wächter 3.31.0 (PIDs 28828/37636) in der Sitzung „cas“ hält die EXE noch (Kanban #531, Peter vorort, Frist 02.12.). Nichts erzwungen.
- Hinweis: Ein ESET-Fenster „Anwendung geändert – KaiScribe.exe … Regeln deaktivieren?“ steht seit 17:20 in Sitzung 2 offen (ausgelöst durch das Austauschen der Test-Kopie am selben Pfad,
  nicht angefasst). Es betrifft die Test-Kopie A\exe; für die Live-KaiScribe ungeprüft. Neue Test-Kopien gehen deshalb in neue Ordner.

## Abschluss
KaiScribe 3.33.3 ist gebaut und am Testpatienten geprüft, aber noch nicht freigegeben und nicht eingespielt.
- Grün: Becken+Hüfte 15 von 16 Läufen, HWS-Titel, Überdiktieren mit Grad 2/3/4 (jetzt genau ein Satz), HIPPO ohne die Zeile „Seite am Bild prüfen“ (Peters Wunsch), andere rote Prüfzeilen bleiben.
- Rot: In einem Becken+Hüfte-Lauf fehlte „Becken“ im Titel. Ein Folgejob behebt das (3.33.4), prüft erneut und gibt dann frei.
- Eingespielt wird erst, wenn die Büro-Sitzung „cas“ abgemeldet ist (Karte #531, bis 02.12.).

👉 Peter: am Büro-PC die Sitzung „cas“ einmal abmelden (CasMed zuerst schließen, Karte #531), bis 02.12. Das ESET-Fenster „Anwendung geändert“ in Sitzung 2 kannst du mit „Regeln beibehalten“ wegklicken.
