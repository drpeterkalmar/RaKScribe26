# Bericht kaiscribe-uebung-geruest-fehlt-n2 (Sa 12.12.2026)

Einspielen nach n1: KaiScribe **3.35.14** (Knie mit Patella axial + Ganzbein behalten nach Diktat beide den Normaltext,
ein Ergebnis 1./2.). Lauf in zwei Teilen (erster Lauf über Kostenbremse abgebrochen, zweiter Lauf: Übung, Beleg, Bericht).

## 1. Version + Freigabe – grün
- Version 3.35.14 (Commit 32d1d3a), Freigabe-Beleg `docs/freigabe/3.35.14.{json,md}` (Commit b2c5a0f):
  **FREIGEGEBEN** – Soll 16/16, Browser 15/15 + Probe grün, VM-Gate 618/618, Öffnen 1238/1238 (Mac 11:21).
- Prüfwerkzeug repariert (c7df25a): Browser-Probe wartet auf die Karte des geklickten Falls (Wettlauf, Knopf kurz frei).

## 2. EXE-Release + Tausch X: – ok
- `tools/buero/tausch_auftrag.py` verlangt `freigabe.py ok <V> --commit` (sonst kein Auftrag) – eingebaut.
- Tausch 11:49 (Versuch 5; 1–4 „belegt“ wegen eigener Abnahme-Läufe): X:-EXE 480e1f036e34 → **6631b18aa6ec**,
  Wächter 3.35.14 (CASWS14) läuft, Netzfehler 0, kein ESET-Dialog, keine Aufnahme gestört.
- Abnahme 451898 (alles storniert, nichts vidiert, LAMA-Dateien gelöscht):
  GA, GR, GN, W0, KG1 **ok**, GL **ok** (2. Lauf), **KL rot**: Knie-Gonarthrose + Ganzbein mit LAMA über den
  Weg „getippter Text + INS“ ergibt zwei Ergebnis-Abschnitte. Grund: die EXE rechnet getippten Text bei unberührtem
  Gerüst als neuen Befund (die Übung im Gerüst-Modus). Echtes Diktat (Aufnahme) ist richtig –
  `tests/offline/test_geruest_ibl_ui.py` Teil 2 (ein Ergebnis 1./2./3.), Teil 3 hält den Unterschied fest.
  Keine Verschlechterung gegenüber 3.35.13 (dort fehlte der Ganzbein-Teil ganz). → Folgejob n3.
- Erster Abnahmelauf KL/GL rot wegen Prüfwerkzeug (LAMA-Baustein ohne Abholer-Fassung) – Werkzeug repariert (c7df25a).

## 3. Übung – eingespielt, Gate grün
Mac 11:57–12:56, Stand b2c5a0f: `vm_uebung.py einspielen --nach-spiegeln` rc 0, `auffrischen` rc 0, `beleg` rc 0.
- live = 3.35.14 (kp und rg auf „live“), ältere 3.35.13/11/10/9/8 wählbar.
- Alle 7 Tage neu gespiegelt (Fehler 0), Gerüst 3.35.14 je Tag Fehler 0.
- `PARITAET GESAMT tage 7, faelle 618, gleich 618, abweichend 0, oeffnen 1238/1238 … GRUEN`, Soll 16/16, Gerüst 3/3.

**Beleg RH57, Tag 20261209** (VM, `daten/20261209/geruest/3.35.14.json`, vollständig in `rh57_20261209_vm.txt`):

anonym.json Leistungen mit `vorlage`:
`kniepatr → kniegelenk_in_2_ebenen (rechts)`, `uex1 → ganzbeinaufnahme_im_stand`.

rg (Voll) – wörtlich, **richtig**:
```
## Kniegelenk rechts in 2 Ebenen mit Patella axial
## Befund
Normale Form und Stellung der dargestellten Skelettabschnitte. Patella in regelrechter Position, in der axialen Aufnahme zentriert im femoralen Gleitlager. Femoropatellarer Gelenkspalt normal weit. Mineralgehalt und Knochenstruktur sind regelrecht. Glatte und scharfe Kontur der Kortikalis ohne pathologische Konturunterbrechung. Normale Breite der Kompakta. Die Gelenkflächen sind normal geformt und kongruent. Der Gelenkspalt ist allseits normal weit. Kein Hinweis auf freie Gelenkkörper. Keine intra- oder periartikulären Verkalkungen. Unauffällige Weichteile.
## Ganzbeinaufnahme im Stand
## Befund
Extremität: Regelrechte Form und Stellung des Beines, anatomische und mechanische Achse normal.
Gelenke: Regelrechte Artikulation in Articulatio coxae, Articulatio genus und Articulatio talocruralis.
Lange Röhrenknochen: Normal geformt. Mineralgehalt und Knochenstruktur regelrecht. Kortikalis: glatte und scharfe Kontur, ohne pathologische Unterbrechung oder Stufenbildung.
Hüftgelenk: Unauffällige Darstellung, gute Überdachung des normal gerundeten Hüftkopfes durch das Pfannendach.
Kniegelenk: Kongruenz der Gelenkflächen.
Oberes Sprunggelenk: Regelrecht geformt, normale Abbildung der Malleolengabel.
Gelenkspalten: Allseits regelrechte Weiten. Kein Hinweis auf intra- oder periartikuläre Verkalkungen.
Weichteile: Unauffälliger Weichteilmantel.
## Ergebnis
1. Regelrechte Darstellung des Kniegelenkes rechts.
2. Regelrechte Beinachse rechts (HKA 0,8°, MAD 0,3 mm).

Anmerkung: HKA = Hüft-Knie-Sprunggelenk-Winkel, MAD = mechanische Achsabweichung (Mikulicz-Linie/Traglinie des Ganzbeines). Weitere Winkelmessungen sind den KI-Auswertungsbildern im PACS zu entnehmen.
```
(Leerzeilen hier gekürzt; Hinweis: „LAMA: „Regelrechte Darstellung der Beinachsen.“ durch das IB-Lab-Ergebnis ersetzt“.)

kp (Kompakt) – wörtlich, **gleich wie 3.35.13, nicht gut** (→ Punkt 4):
```
## Röntgen des rechten Kniegelenks in 2 Ebenen mit Patella axial und Ganzbeinaufnahme im Stand
## Befund
unauffällig: Keine Fraktur, auch nicht am medialen Tibiaplateau. Knie-TEP rechts (neu gegenüber der Voraufnahme vor 4 Monaten) regelrecht einliegend, ohne Lockerungszeichen. Patella zentriert. Die Ganzbeinaufnahme … ist unter den gezeigten Bildern nicht enthalten. (Vergleich: Voraufnahme vor 4 M)
Nachaufnahme: unauffällig: Ganzbein rechts stehend, nur a.p.: KTEP rechts (neu gegenüber Voraufnahme) regelrecht einliegend, ohne erkennbare Lockerungszeichen. Am medialen Tibiaplateau bzw. Schraubeneintrittsort keine Fraktur erkennbar. Beinachse grob gerade, Hüfte und OSG ohne Besonderheiten. Einschränkung: nur 1 Ebene und Übersichtsmaßstab. (Vergleich: Voraufnahme vor 4 M)
## Ganzbeinaufnahme im Stand
## Befund
(Ganzbein-Normaltext, 8 Zeilen wie rg)
## Ergebnis
Regelrechte Beinachse rechts (HKA 0,8°, MAD 0,3 mm).

Anmerkung: HKA = … (wie rg)
```
Hinweise kp: LAMA ersetzt; „Kniegelenk rechts in 2 Ebenen mit Patella axial: Platzhalter [uex1] nicht befüllt (im Befund „…“) – bitte ergänzen, bitte prüfen“.

## 4. Senf-Sätze im kp-Gerüst – gewollt, aber Form fehlerhaft
- Senf als Basis im Befund ist **nur in Kompakt (kp) gewollt**: Peters Freigabe hebt dort „Senf nie in Befund“ auf
  (`source_code/kompakt.py:14`, vorschlag()). Übung ≡ EXE (Gate grün, 1238/1238 beim Öffnen). Eine eigene Regel
  „04.12. kein Senf im Befund“ steht nicht im Regel-Register; rg bekommt keinen Senf.
- Fehler in der Form (RH57, schon in 3.35.13): Status-Präfix „unauffällig:“/„Nachaufnahme: unauffällig:“ landet im
  Text, Senf-Meta-Sätze („… ist unter den gezeigten Bildern nicht enthalten“, „(Vergleich: Voraufnahme vor 4 M)“,
  „Einschränkung: nur 1 Ebene …“) stehen im Befund, Ganzbein steht doppelt (Kombi-Titel + eigener Abschnitt),
  Knie fehlt im Ergebnis, Platzhalter „…“. Kein Rückschritt; Behebung in EXE + Übung mit Soll-Fall = Folgejob n3
  (braucht Version, Freigabe, Tausch).

## 5. Kurzbericht an Georg
Text in `GEORG.md` (ohne Patientendaten). Wegen der Meldungsruhe nicht selbst geschickt – steht im Abschluss.

## 6. Soll-Fälle Altbestand
Nicht gemacht (Zeit/Kosten) → Folgejob n3, Punkt 3.

## Offen / Folgejob
`kaiscribe-uebung-geruest-fehlt-n3` (Brief `~/cj/briefs/kaiscribe-uebung-geruest-fehlt-n3.md`):
1. EXE „Befund aus Text“/INS bei unberührtem Gerüst im Gerüst-Modus wie Übung (Abnahme KL).
2. Kompakt-Gerüst aus Senf: Präfixe/Meta-Sätze weg, Ganzbein nicht doppelt, Knie ins Ergebnis (RH57 kp, Soll-Fall).
3. Soll-Fälle Altbestand.

Arbeitsdateien: `~/cj/work/kaiscribe-uebung-geruest-fehlt-n2/` (Aufträge/Antworten Mac/Ordi, VM-Proben).

## Abschluss
KaiScribe 3.35.14 ist geprüft und freigegeben (alle 16 Soll-Fälle, 618 von 618 Übungsfällen gleich).
Seit 11:49 läuft 3.35.14 in der Ordi. In der Übung ist 3.35.14 seit 12:56 „live“, alle Tage sind neu eingelesen.
RH57 vom 09.12. bei rg: Knie mit Patella axial zuerst, dann Ganzbein, beide mit Normaltext, ein Ergebnis 1./2.
Abnahme am Testpatienten: 6 von 7 grün. Rot ist nur „getippter Text + Einfügen“ bei Knie-Befund mit Ganzbein:
Dann gibt es zwei Ergebnis-Abschnitte. Beim normalen Diktat passt es.
Kompakt (kp) übernimmt Senf-Sätze absichtlich, aber bei RH57 stehen noch Senf-Vermerke und Ganzbein doppelt drin.
Beides und die Soll-Fälle für alte Regeln kommen in einen Folgeauftrag.
Für Georg: In der Übung bitte Version 3.35.14 wählen (Standard „live“).
