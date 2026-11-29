# Bericht kai-sonntag-kaiscribe-n2-kombi-titel: KaiScribe 3.33.5 abgenommen und veröffentlicht, Tausch auf X: nicht gemacht

So 29.11.2026, 18:15–21:00. Arbeitsdateien Hetzner: `~/cj/work/kai-sonntag-kaiscribe-n2/` (a1_/a2_auftrag.txt, a1_/a2_status.json mit den
vollständigen Antworten des Büro-PCs, version.sh, ghbefoerdern.py, fix.diff). Büro-PC: `%LOCALAPPDATA%\hermes\work\ks_333\ergebnis_a1.md`, `ergebnis_a2.md`.

## Gebaut
- **3.33.4** (main `16df553`): `pipeline._kombi_ein_titel` greift jetzt auch, wenn die KI nur EINEN Titel liefert. Ist es die Kombi-Vorlage und
  fehlt „Becken“ im Titel, wird er auf den Kombi-Titel gesetzt (Seite laut CAS, sonst aus dem KI-Titel, nie geraten). Ein Titel mit „Becken“ bleibt unverändert.
  **Ursache belegt** (Offline-Nachbau des Falls P5): `_kombi_ein_titel` läuft in `_befund_fuer_segment` vor `br.abschnitte_bereinigen`.
  Bisher kam es bei einem Titel gleich zurück (`len(idx) < 2`). Danach ermittelte `abschnitte_bereinigen` (`befund_regeln.py` 1195 ff., Streichung Zeile 1247)
  die Strukturgruppen aus dem Titel „Hüftgelenk rechts in 2 Ebenen“. Dort ist kein Becken drin, und der ISG-/Symphysensatz war auch sonst nirgends belegt.
  Deshalb galt er als „fremder Vorlagensatz“ und wurde gestrichen. Mit dem Kombi-Titel bleibt er stehen.
  Test `tests/offline/test_kombi_ein_titel.py`: Zwei neue KI-Antwortarten (nur Hüfte mit Seite, nur Hüfte ohne Seite) laufen mit in den 20 Läufen.
  Dazu kommen eine Gegenprobe (ein Titel mit Becken bleibt) und ein Fall „Prothesen-Kombi mit einem Titel“. Ohne den Fix sind 14 Prüfungen rot, mit dem Fix alle grün.
  Die Web-App kennt diesen Kombi-Nachlauf nicht (kein TS-Gegenstück), deshalb gibt es dort nichts zu ziehen.
- **3.33.5** (main `67c4f5e`): Die Abnahme A1 mit 3.33.4 fand einen neuen #567-Fall. Die KI schrieb „Geringe Osteophytenbildung, fragliche
  Gelenksspaltverschmälerung **medial**.“, also mit der Lage HINTER dem Standardsatz. `befundfeld._kl_tabellensatz` erkannte das nicht als Tabellensatz,
  deshalb blieb beim Überdiktieren „mäßige“/„hochgradige“ der Grad-1-Satz stehen (M1/M3: Klammer 3/4 stimmte, aber 0 Standardsätze des neuen Grads).
  Jetzt sind bis zu drei Lage-Wörter hinter dem Satz erlaubt, und sie bleiben beim Umstellen erhalten. Ein Satz mit anderem Inhalt dahinter
  („… und Erguss“) gilt weiter nicht als Tabellensatz. Test `tests/offline/test_kl_nach_ersetzen.py`: Befund wörtlich aus A1 M1, Grad 2/3/4 plus zwei Gegenproben. Ohne den Fix 3 rot, mit dem Fix grün.
  Die Web-App hat kein Gegenstück (`kl_nach_ersetzen` gibt es nur in der EXE).
- Volle Offline-Reihe (test.yml-Gates + `pipeline_test.mjs`) am Hetzner grün. GitHub: Tests, Build (test-46300661617) und Windows-UI-Test (46300812215) grün.
  Pages-Deploy scheiterte einmal an GitHub selbst („Fetching artifact metadata failed“). Mein erneuter Anstoß fand dann zwei Artefakte. Ein frischer Lauf (46302987756) war grün.

## Abnahme am Testpatienten 451898 (Kopien in neuen Ordnern A\exe6 = 3.33.4, A\exe7 = 3.33.5; nichts vidiert, 20/20 storniert)
| Punkt | A1 (3.33.4, 18:42–19:12) | A2 (3.33.5, 20:34–20:46) |
|---|---|---|
| F1 Kombi Becken+Hüfte | 8/8 ok, je EIN Titel mit Becken, ISG-Satz 8/8; Nachlauf „2 Titel → 1“ 3×, „Titel ohne Becken“ 0× (die KI lieferte immer Becken) | 2/2 ok, ISG-Satz da, „2 Titel → 1“ 1× |
| #567 mäßige/geringe/hochgradige | Klammer 3/2/4 richtig, aber Standardsatz 0/1/0 (**rot**, Lage dahinter) | Klammer 3/2/4, **genau 1** Satz des neuen Grads, 0 andere; M3 war der neue Fall „… medial.“ |
| H52 HIPPO | ok, „Seite am Bild prüfen“ 0×, BLD ohne „kürzer“, rot (Prüfzeile) 1× | – (unverändert seit 3.33.4) |
| FROG-Prüfzeile | rot 1× (gewollt) | – |
| W1/W2 HWS-Titel | „HWS in 2 Ebenen“ / „Halswirbelsäule in 2 Ebenen“ ok | – |
„MARKABN=rot … Text gleich=False“ trat in allen M156-Läufen auf. Das ist die bekannte Eigenheit des Werkzeugs und zählt nicht.
Der neue Titel-Nachlauf aus 3.33.4 kam im echten Lauf nicht vor (in 10 Läufen lieferte die KI immer „Becken“). Er ist nur offline belegt.

## Release
**3.33.5** statt 3.33.4: Den Test-Build test-46300661617 habe ich per API zum Release befördert (tag_name 3.33.5 auf `67c4f5e`, prerelease=false, latest).
Die SHA ist dieselbe wie im Test-Build: `KaiScribe.exe` 56.896.167 B, sha256 `891ea2d2809fc30e9808ac76a94b6347321acbab429045a158a4e5d7e9e1d434`.
3.33.4 habe ich nicht veröffentlicht, weil der #567-Fall darin rot war. 3.33.5 enthält 3.33.4.

## Tausch auf X: – nicht gemacht (Peters Bedingung 2)
Die Lage aus A2 Schritt 4 habe ich nur gelesen. Die einzige Sitzung ist 2 (cas, rdp-tcp#74, aktiv, Leerlauf 46 min). Darin laufen der Wächter 3.31.0 (28828/37636),
die Live-KaiScribe 3.31.0, CasMed, CASSpeechMagic, der **Hermes-Gateway des Ordi-Hermes (11504)** und der Formatierer. AutoAdminLogon ist nicht gesetzt.
Nach Peters Go von 18:45, Bedingung 2, gilt: Läuft der Ordi-Hermes in dieser Sitzung, wird **nicht abgemeldet**. Eine Abmeldung würde außerdem den Fernzugang kappen.
Ohne RDP vom Mac gibt es keinen Gateway, also wäre auch kein Rückweg per Ordi möglich.
Den Ausweg über die Konfiguration habe ich geprüft und verworfen: Der Wächter liest `config.ini` nur beim Start (`sm_waechter_main`), SM_SENF/SM_IBL aus würde ihn also nicht beenden.
Live bleibt **3.31.0**, `lektor.json` ist nicht angelegt (fehlt = aus). Der Plan für den Tausch mit Ablauf-Skript und Mac-RDP-Rückweg steht im Nachtrag 2 von
`FOLGEJOB-KAISCRIBE-LEKTOR-TAUSCH-N3.md` und braucht Peters Go (Karte #531, Grund go).

## Kanban
- #566, #567, #437, #527: weiter wartet, auf „Tausch 3.33.5 auf X: (#531)“. #541: wartet auf den Tausch, danach die Morgenkontrolle.
- #531: bei Peter (go), mit Notiz zur Lage.

## Abschluss
KaiScribe 3.33.5 ist fertig, am Testpatienten geprüft und als neue Version veröffentlicht. Eingespielt ist sie noch nicht.
- Becken+Hüfte: 10 von 10 Läufen mit einem Titel mit „Becken“, und der Satz zu Iliosakralgelenk/Symphyse war immer da. Den Fehler mit dem fehlenden Becken habe ich behoben.
- Überdiktieren mit gering/mäßig/hochgradig: Grad 2/3/4 und genau ein passender Satz. Dabei habe ich einen zweiten Fehler gefunden und behoben (deshalb 3.33.5 statt 3.33.4).
- HIPPO ohne „Seite am Bild prüfen“, HWS-Titel und FROG-Prüfzeile sind ok.
- Nicht abgemeldet: Der Fern-Hermes läuft in derselben Büro-Sitzung wie der Wächter. Deine Bedingung sagt dann „nicht abmelden“. Am Büro-PC läuft weiter 3.31.0.

👉 Peter: Go auf Karte #531 für den Tausch-Ablauf (Abmelden trotz Fern-Hermes, danach baut der Mac die Verbindung neu auf), mit frühestem Abend (Mo ab 17:30), bis 02.12.
