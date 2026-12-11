# Bericht kaiscribe-uebung-cas-leistungen-n1 (Fr 11.12.2026, 08:54–09:35) – Übung rechnet wie die Ordi

Georg (Übung Tag 04.12., RH9, rg, 3.35.7): „warum schreibst du bei der Überschrift nicht 2 Ebenen? Welchen Standardtext für
die Schulter verwendest du?“ – 11.12.: „das muss so funktionieren wie in echt … Du kannst also gleich umbauen“.

## Abschluss
Die Übung rechnet den Befund jetzt mit demselben Programm wie KaiScribe in der Ordi, mit den CAS-Leistungen des Falls.
Für RH9 (04.12.) kommt jetzt: „Halswirbelsäule in 2 Ebenen“, „Funktionsaufnahmen der Halswirbelsäule“ und „Schultergelenk rechts in 2 Ebenen“ mit dem Schulter-Standardtext.
Dazu kommt die rote Zeile „Schulter (Sono) bestellt, aber nicht diktiert – bitte prüfen“.
Vorher hat die Übung die Leistungen nur angezeigt und den Befund ohne sie gebaut. Daher kamen der erfundene Titel und der Oberarm-Text.
Zum Üben die Version „Morgen 3.35.8“ nehmen. rg ist schon darauf eingestellt, kp geht über ☰ → Version → Morgen.
Ab heute 13:30 kommt 3.35.8 auch in die Ordi, nach dem Test am Testpatienten. Danach ist sie in der Übung „Heute live“.
Zwei Fehler gab es auch in der Ordi, beide sind behoben. „Schulter … Humeruskopf“ ergab den Oberarm-Text. Eine bestellte, aber nicht diktierte Schulter-Sono wurde nicht angemahnt.
Jede neue Ordi-Version gilt in der Übung künftig automatisch genauso.

## 1. Ursache (am Code belegt)
- Die Übung ist die Web-App. Ein neuer Befund entstand mit der **Web-Kette** `web_app/src/pipeline.ts` `befundAusDiktat`
  (App.tsx `befundOderText`, „Befund aus Text“). Die bekommt **keine Leistungen**. Der Fall hat sie zwar
  (`uebung.ts` `UebungFall.leistungen`), App.tsx zeigt sie aber nur an: „Leistung laut CAS: …“ (App.tsx ~Z. 2029, Fallkarte).
  `web_app/src` hat nichts, was `source_code/cas_vorlagen.py` entspricht: keine Vorlage je Leistung, keine Funktions-Teilung
  HWS/LWS (`FUNKTION_VORLAGEN`), keine Seite laut CAS, kein „bestellt, aber nicht diktiert“.
  Die Web-Kette macht außerdem Call 0 und Call 2, die die EXE nicht macht. IB-Lab-Bausteine setzt sie nicht in den Befund.
- Ohne Leistung erkannte die Erkennung beim Diktat „Rechte Schulter: Humeruskopf …“ die Vorlage **oberarm_in_2_ebenen**:
  `detect.py`/`detect.ts` prüfen „humerus“ vor „schulter“, und „Humeruskopf“ enthält „humerus“. Das galt auch bei
  „Schultergelenk rechts in 2 Ebenen. Humeruskopf …“. Daher kam der Text „Kortikalis: glatte und scharfe Kontur …“. Den
  HWS-Titel „HWS mit Funktionsaufnahmen“ hat das Modell ohne CAS-Vorgabe frei gebildet.
- Zur Diagnose „In der Ordi gilt … Sono nicht diktiert → rote Prüfzeile“: Das stimmte für die Ordi-EXE **nicht**. Bei
  Leistungen Schulter-Röntgen + Schulter-Sono zählte `cas_vorlagen.hinweise` die Sono als erledigt, weil die Region gleich
  ist, die Art aber nicht geprüft wurde. Dazu kam ein überflüssiges „„Rechte Schulter“: nicht eindeutig zuzuordnen“.
  Beides ist in 3.35.8 für die EXE behoben (siehe 3).

## 2. Weg: eine Quelle der Wahrheit (Python-Kette der jeweiligen Version im Übungsdienst)
- **Gewählt:** Der Übungsdienst rechnet den Befund mit `pipeline.befund_aus_diktat` **der gewählten Version**.
  `tools/uebung/befund_kette.py`, `POST /api/befund`. Den Code jeder Version liefert `vm_uebung` schon mit (`versionen\<v>\_ks`,
  `prog\ks`). Kontext wie `RaKScribe._pipeline_kontext`: CAS-Leistungen im Brücken-Format aus `roh.json` (mit `vorlage`
  der Brücke), IB-Lab-Bausteine aus `kette.json`, Fehlhör-Liste, Prompt und Systemtext der Version.
  Damit gilt jede neue Ordi-Version ohne Nachbau 1:1 (Georg: „Übung bildet jede neue Ordi-Version 1:1 ab“).
- Das **Modell ruft weiter der Browser** (Praxis-Schlüssel nur dort). Die harte Sperre des Dienstes bleibt: keine ausgehende
  Verbindung, kein Unterprozess. Die Kette läuft bis zum Modell-Aufruf, der Dienst gibt die fehlenden Prompts zurück, der
  Browser schickt die Antworten (`web_app/src/uebungKette.ts`, Modell-Aufruf `genAufruf` aus `callGeminiLLM` gelöst). Dann
  läuft die Kette erneut, ohne Modell, deterministisch. Ein Diktat mit Regionen braucht 1 Modell-Runde. Mehrere Versionen
  laufen in einem Prozess: Die Module je Version werden einmal geladen und unter einer Sperre eingesetzt; der Test belegt
  es mit zwei Versionen nebeneinander.
- **Verworfen: TypeScript-Port mit Paritäts-Test.** Dafür müssten `cas_vorlagen.py` (~1000 Zeilen) und die CAS-/IB-Lab-Teile
  von `pipeline.py` (cas_wahlen, funktion_ergaenzen, nicht_diktiert_ergaenzen, ibl_anwenden, Kombi-Titel …) nachgebaut werden.
  Das wäre wieder eine zweite Logik, die auseinanderläuft. Die Web-Kette weicht schon heute ab (Call 0/2).
- In der Übung vor der EXE-Kette: kein Call 0 und keine doppelte Fehlhör-Korrektur, die Kette wendet die Liste selbst an.
  Prüfzeilen der EXE erscheinen als rote Prüfzeilen.
- Gilt ab Web-Bau 3.35.8 (ältere Bauten bis 3.35.7 rechnen weiter mit der Web-Kette).

## 3. Schulter-Erkennung (Punkt 3) und Sono-Prüfzeile (EXE, 3.35.8)
- `detect.py` `humeruskopf_schulter` ≡ `detect.ts` `humeruskopfSchulter`: Steht „Schulter“ im Diktat, kein „Oberarm“ und
  „Humerus“ nur als Humeruskopf/-hals, gilt das Schultergelenk. Humerus allein/Schaft oder „Oberarm“ bleibt Oberarm.
  6 neue Fixtures in `detect_fixtures.json` (EXE = Web). 2 alte Erwartungen hielten genau den Fehler fest
  („Schulter rechts, Röntgen, Omarthrose, …, Humeruskopfhochstand“ → oberarm). Sie sind korrigiert. Der Live-Harness
  `tools/test_all_regions.py` erwartete dort schon immer `schultergelenk_in_2_ebenen`.
- `cas_vorlagen.py` `_art_passt`: Gleiche Region mit anderer Untersuchungsart gilt nicht als diktiert → „… laut CAS, nicht
  diktiert“, daraus wird (georg-nicht-diktiert-streichen) „Schulter (Sono) bestellt, aber nicht diktiert – bitte prüfen“.
  `_nur_art_verschieden`: Ein Teilsatz „Rechte Schulter“ zwischen Rö- und Sono-Schulter ergibt keinen „nicht eindeutig“-Hinweis
  mehr, wenn der Abschnitt schon bei einer davon steht. Test-Erwartung „Sono Knie bestellt, Röntgen Knie diktiert“
  angepasst: Jetzt kommt zusätzlich „Knie (Sono) laut CAS, nicht diktiert“.
- Wortlaut der Prüfzeile: „**Schulter (Sono)** bestellt, aber nicht diktiert – bitte prüfen“, wie das CAS-Band der EXE
  die Leistung nennt (`cas_vorlagen.label`). Der Brief schrieb „Sonographie der Schulter …“. Ich habe den Ordi-Wortlaut
  behalten, weil die Übung die Ordi abbilden soll.
- Regel-Register: neu `schulter-humeruskopf`, `cas-andere-art-nicht-diktiert`.

## 4. Normale Web-App außerhalb der Übung (Punkt 2)
Ja, dasselbe Loch. Die Web-App (GitHub Pages/netcup) hat **gar keine CAS-Leistungen** (keine Brücke), also keine Vorlage
je Leistung, keine Funktions-Teilung, keine Prüfzeile „nicht diktiert“, keine IB-Lab-Bausteine im Befund. Dazu Call 0/Call 2
anders als die EXE. **Nicht umgebaut** (nicht gefragt). Die Schulter/Humeruskopf-Erkennung gilt dort mit (detect.ts).

## 5. Tests (alle grün)
- Neu `tests/offline/test_uebung_befund_kette.py` (26 Prüfungen), in test.yml:
  - RH9-ähnlicher Fall (eigener Text, anonym): Titel, Vorlagen, Schulter-Prompt mit Schulter-Normaltext, Funktions-Normaltext
    ohne KI, Prüfzeile Sono. Ergebnis bit-gleich zum direkten EXE-Aufruf.
  - Normalbefund: Schulter-Normaltext der Schulter-Vorlage. Ohne Leistungen: Humeruskopf → Schultergelenk. Ohne KI:
    Diktat unformatiert + Zeile.
  - Zwei Versionen in einem Prozess, nichts bleibt in sys.modules.
  - HTTP mit Runden, Version je Kopf (`_ks`) bzw. prog, Maske (Name aus roh.json raus), 400/401/404, Zähler.
  - **0 Verbindungen/Unterprozesse aus dem Dienst.**
- `test_uebung_geruest.py`: `kette.json` + IB-Lab-Winkelsatz kommt über die Kette in den Befund. `test_uebung.py`/
  `test_uebung_versionen.py`: Endpunkt-Liste + statische Sperre für `befund_kette.py`. `web_app/uebung_test.mjs` 79/79
  (Runden, Systemtext der Version, ohne KI, Fehler, Endlos-Schutz, Abbruch, Client, App-Verdrahtung).
- Volle Python-Suite aus test.yml 92/92 (venv mit Tk), darunter befund_regeln_test (PY+TS), test_normalbefunde (Parität
  EXE = Web 714/714), test_regel_register, test_cas_leistungen. Dazu pipeline/llm_anbieter/speechmike/audio-Node-Tests,
  `tsc --noEmit`, `eslint src` sauber.
- **Echter Modell-Lauf** (Sonnet über `tools/testkosten.py`, Testkonto, 2 Aufrufe, 0,10 $): Die RH9-ähnliche Kette liefert
  „Halswirbelsäule in 2 Ebenen“ (Streckhaltung, Osteochondrose C5/6), „Funktionsaufnahmen der Halswirbelsäule“ (Normaltext)
  und „Schultergelenk rechts in 2 Ebenen“ (Schulter-Normaltext, Akromionsporn) + Sono-Prüfzeile.
  Ausgabe: `~/cj/work/kaiscribe-uebung-cas-leistungen-n1/live_rh9.txt`.

## 6. Version, Einspielen, Abnahme
- **3.35.8** auf main (5fef22a, über `cj zusammenfuehren`).
- **Übungsdienst eingespielt** (Georgs Freigabe 11.12., in der Ordi-Zeit, nur Port 8555/`C:\RaK\kaiscribe_uebung`, ohne
  `--konten`). Der Web-Bau lief auf der Mac-Werkbank (peer-run), weil am Hetzner nicht gebaut wird.
  - `einspielen` rc 0: Paket-SHA gleich, Versionen live 3.35.7 / Morgen 3.35.8 / älter 3.35.2–3.35.6.
  - `geruest 20261204` rc 0 für alle 8 Versionen (81 Fälle, fehler 0, ibl_neu_fehler 0).
  - `beleg` rc 0: Dienst läuft, Tailnet erreichbar, Wahl rg = Morgen, kp = live.
- **Abnahme Übung 04.12. RH9 auf der VM** (echte Leistungen aus roh.json: hwsmf → Funktions-Vorlage, schultr rechts,
  usschult; Text-Diktat, Attrappe statt Modell, Fassungen `versionen\3.35.8\_ks` und `prog\ks`):
  - Titel „Halswirbelsäule in 2 Ebenen“ · „Funktionsaufnahmen der Halswirbelsäule“ · „Schultergelenk rechts in 2 Ebenen“
  - Prüfzeile „Schulter (Sono) bestellt, aber nicht diktiert – bitte prüfen“
- Von außen (Tailnet):
  - `/api/status` → live 3.35.7, Morgen 3.35.8
  - Bau `/v/3.35.8/` enthält `/api/befund`
  - `/v/3.35.8/_ks/*` → 404 (Code wird nie ausgeliefert)
  - `/api/befund` ohne Anmeldung → 401
- **Ordi-EXE:** noch nicht eingespielt. Gemeinsamer Code erst ab 13:30 per normalem Release mit Abnahme 451898 →
  Folgeauftrag `kaiscribe-uebung-cas-leistungen-n1-einspielen` (not-before 11.12. 13:35, Ressource ordi+automaten-vm),
  Brief `FOLGEJOB-KAISCRIBE-UEBUNG-CAS-LEISTUNGEN-N1-EINSPIELEN.md`. Danach ist die Übung „Heute live“ = 3.35.8.

## 7. Offen / Grenzen
- Kein Browser-Lauf mit echter Anmeldung (Kennwort nur in Vaultwarden, kein Browser am Hetzner) → im Folgeauftrag
  `e2e_uebung_web.py --probe` am Mac, sonst Georgs eigener Test.
- Restructure (Knopf) und die Ergänzung ins bestehende Gerüst (kp/Kompakt, Pause/INS) laufen in der Übung weiter über die
  Web-Logik. Nur ein **neuer Befund** (Diktat, „Befund aus Text“) nutzt die EXE-Kette.
  Nächster Schritt bei Bedarf: `befund_umbauen` genauso über den Dienst.
- Spracherkennung bleibt die der Web-App. Die Fehlhör-Liste ist die gebündelte der Version, nicht die nachts gelernte
  Liste auf X:.
- Arbeitsdateien: `~/cj/work/kaiscribe-uebung-cas-leistungen-n1/` (Gates-Logs, Live-Probe, Mac-Auftrag, VM-Probe).
