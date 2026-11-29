# Folgejob kai-sonntag-kaiscribe-n2: Kombi Becken+Hüfte, Titel ohne „Becken“ abfangen, dann Abnahme 3.33.4, Release, Tausch

Vorgeschichte: `BERICHT-KAI-SONNTAG-KAISCRIBE-N1-EINSPIELEN.md`. Code auf main `b805219` (v3.33.3). Test-Build **test-46282314859**
(`KaiScribe.exe` 56.895.894 B, sha256 `09701e429adbb49947ddc72a9abc43944e4a46da206a9850b479ce3e72add75f`). Es gibt noch KEIN Release 3.33.x.
Regeln wie im Folgejob `FOLGEJOB-KAI-SONNTAG-KAISCRIBE-N1-EINSPIELEN.md` (ordifreie Fenster, niemanden abmelden, ESET-/UAC-Dialoge nicht anfassen,
nur Testpatient 451898, nie vidieren; neue Test-Kopie immer in NEUEM Ordner, weil ESET bei geändertem Hash am selben Pfad einen Dialog öffnet und
die Kopie blockiert).

## Fehler (1 von 16 F1-Läufen, P5 20261129032 am 29.11. 17:48)
CAS bü+hür, Diktat „Beckenübersicht und Hüfte rechts in zwei Ebenen. Beginnende Coxarthrose rechts.“ Log: `[CAS] Becken + Hüfte: 2 Abschnitte → ein
Befund mit der Kombi-Vorlage beckenübersicht_und_hüfte`, dann lieferte die KI NUR EINEN Titel „Hüftgelenk rechts in 2 Ebenen“ (nicht „Becken …“).
`pipeline._kombi_ein_titel` greift nur bei ≥ 2 Titeln (`len(idx) < 2: return`). Danach `[ABSCHNITT] 1 Korrektur(en): fremder Vorlagensatz weg:
Iliosakralgelenke und Sy…` – der Satz zu Iliosakralgelenk/Symphyse fehlt im Befund (Ableitung, nicht belegt: der Titel ohne Becken lässt die Bereinigung
den Beckensatz als fremd streichen). Die anderen 15 Läufe hatten einen Titel mit Becken und den ISG-Satz.
## Aufgabe
1. Nachlauf: Kombi-Vorlage (beckenübersicht_und_hüfte bzw. KOMBI_PROTHESE) und der einzige Untersuchungs-Titel enthält kein „Becken“ → Titel auf den
   Kombi-Titel setzen (Seite laut CAS wie bisher, nie geraten), VOR der Vorlagensatz-Bereinigung bzw. so, dass der ISG-Satz stehen bleibt. Ursache im
   Code belegen (Reihenfolge `_kombi_ein_titel` ↔ `[ABSCHNITT]`-Bereinigung in `befund_regeln.py` um Zeile 1247), Offline-Test mit dem Fall (Titel nur Hüfte,
   Kombi-Vorlage) in `tests/offline/test_kombi_ein_titel.py`, TS-Gegenstück falls die Web-App die Funktion kennt.
2. Version 3.33.4 (enthält 3.33.3), Tests + Build + Windows-UI-Test auf GitHub grün.
3. Abnahme am Testpatienten 451898 mit der Kopie 3.33.4 (neuer Ordner): F1 ≥ 8 Läufe (je EIN Titel mit „Becken“, ISG-Satz da), #567 M156 mäßige/geringe/hochgradige
   (Werkzeug `tools/buero/markierung_abnahme.py`, Hedda-WAVs liegen am Büro-PC in `%LOCALAPPDATA%\hermes\work\ks_333\audio2`; Grad 3/2/4, genau ein K&L-Standardsatz;
   „MARKABN=rot … Text gleich=False“ ist beim K&L-Nachziehen eine Werkzeug-Eigenheit, die Inhaltsprüfung zählt), H52 (HIPPO ohne „Seite am Bild prüfen“), W1/W2 (HWS-Titel),
   FROG-Prüfzeile weiter rot. (Alles in 3.33.2/3.33.3 schon grün, nur Stichprobe nötig.)
4. Grün → Test-Build zum Release 3.33.4 befördern (gleiche SHA, GitHub-Release per API: tag_name 3.33.4, prerelease=false, make_latest), Tausch auf X: nur wenn die Sitzung
   „cas“ mit dem Wächter 3.31.0 abgemeldet ist (Kanban #531, `kaiscribe_x_tauschen.ps1 2.1 -Schritt exe -Tag 3.33.4 -Sha <sha>`, danach `lektor.json` AUS), sonst nur Release.
5. Kanban: #566, #567, #437, #527, #541 wie im Folgejob N1 (fertig erst nach Tausch; #541 nach Morgenkontrolle).
