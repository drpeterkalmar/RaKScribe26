# senf-rahmen-ohne-wort-n1 – Teil 2: Brücke + KaiScribe 3.35.41 einspielen und abnehmen

Folge von `senf-rahmen-ohne-wort-n1` (Bericht `BERICHT-SENF-RAHMEN-OHNE-WORT-N1.md`; ris-mods `BERICHT_senf_rahmen_ohne_wort_n1.md`).
Peter 17.12.2026: „Bitte zukünftig im Befund das Wort Senf nicht mehr verwenden, die Bindestriche reichen.“ + Korrektur
11:15: auch Hinweis-/Fußleiste und überall, wo Text in SpeechMagic/KaiScribe übernommen werden kann (nur interner Chat
darf „Senf“ sagen). Gebündelt in den Einspiel-Abend von `senf-sm-ibl-block-doppelt-n1-einspielen` (ein Tausch, eine Abnahme).

## Stand nach Teil 1
- RaKScribe26 main **3.35.41** (enthält 3.35.37–3.35.40). SM-Rahmen: Anfang `————————————` (12 Gedankenstriche), Ende
  `——— ——— ———`; Rückfall `SM_SENF_RAHMEN = minus`: `------------` / `--- --- ---`. Erkannt nur als exakte ganze Zeile.
  Alte Rahmen (`————Senf————` … `————Senf Ende————`, `[SENF]`) werden weiter erkannt, übernommen, gewarnt.
- Sichtbarer Text ohne „Senf“: SM-Block (auch VM-Texte „(Senf zu …)“ → „(Vorschlag zu …)“), Senf-Feld („Vorschlag läuft…“,
  „Vorschlag: unauffällig“), Kompakt (Lämpchen „Vorschlag ✓ …“, „Vorschlag übernommen – bitte prüfen“, Prüfzeilen
  „⚠ Prüfen: Vorschlag …“), Warnfenster „Vorschlags-Rahmen noch im Diktat“, Nur Befund (Leiste „Vorschlag übernehmen“,
  Sprachbefehl „Vorschlag 2 übernehmen“ – „Senf …“ wird weiter verstanden), Web-Kompakt/Übung.
- ris-mods main `c63ea392`: Brücken-Kontrolle #470 erkennt alt + neu. **Live auf der VM sucht sie bisher nur `[SENF`**
  (casdb 2.5.41 + Diktat-Fix, seit 17.12. 11:23) – auch der heutige Rahmen „————Senf————“ wurde nie gemeldet.
  Feste Kopie zum Einspielen: `ordi-hermes/senf_rahmen_ohne_wort_n1/casdb.py` (= Live-Stand + nur Rahmensuche,
  Live-SHA256 erwartet `bcced57cd09b…`, neu `e7da321b0b86…`, README dort). NICHT `senf_marke_n1` nehmen (Rückfall).

## Ablauf (Reihenfolge Pflicht: Brücke ZUERST, dann KaiScribe – nie umgekehrt)
1. **Brücke** (Automaten-VM, Mo–Do ab 17:30, Fr ab 13:30): Live-SHA von `casdb.py` prüfen (= `bcced57cd09b`, sonst
   nicht tauschen, Stand abgleichen und neue Kopie bauen). Tausch nur `casdb.py` wie `automaten_vm/sd1_dienst_vm.ps1`
   (probe → tauschen → beleg; Sicherung `*.vor-srw1`, `aenderungen.log`; Rückweg zurueck). Danach einmal
   `senf_marke_tage` lesend: Zahl der Treffer ins Log/Bericht. Erwartet: nur Briefe mit altem Rahmen „————Senf————“/
   „Senf Ende“ (die gab es seit 3.33.7 – zählen, nicht einzeln melden lassen, wenn es viele sind: dann Notschalter
   `senf_kontrolle_aus.txt` kurz setzen, Peter eine Sammelzeile). Treffer ohne jeden Rahmen = Fehlalarm → Muster zu weit,
   Rückweg, Bericht.
2. **KaiScribe 3.35.41** erst wenn 1. grün (sonst höchstens 3.35.40 tauschen, 3.35.41 bleibt liegen): Freigabe-Beleg
   (`tools/uebung/freigabe.py pruefen`), Release `build-exe.yml`, Windows-UI-Test, Tausch ab 20:10 (`vm_tausch.py exe`),
   Wächter-Startzeile je Arzt „Wächter-Prozess 3.35.41 gestartet“.
3. **Abnahme Testpatient 451898** (nie vidieren, sofort stornieren), SpeechMagic kp:
   a. Senf-Ablage auffällig (lws, „(Senf zu HIPPO: unauffällig)“ + Vergleich) → im Fenster genau einmal
      `————————————` / Block / `——— ——— ———`, nirgends „Senf“ (auch nicht „⚠ Prüfen: Vorschlag unauffällig – HIPPO …“).
   b. Striche kommen in SpeechMagic, CAS-Brief und Word unverstümmelt an (sonst `SM_SENF_RAHMEN = minus`, a. wiederholen).
   c. Abgleich später (`v`+1) → Zeile VOR `——— ——— ———`, kein zweiter Rahmen. Strg+Alt+S → genau die zwei Strichzeilen weg.
   d. Rahmen stehen lassen, Diktat zu → Warnung „Vorschlags-Rahmen noch im Diktat …“. **Fehlsperre:** Diktat mit normalem
      Text „Hüfte – regelrecht.“ und einer Zeile `———` → beim Schließen KEINE Warnung.
   e. Altes Diktat mit `————Senf————` … `————Senf Ende————` öffnen → nichts doppelt, Strg+Alt+S entfernt die alten Zeilen.
   f. Kompakt (kp, Feld): Lämpchen/Fußleiste/Prüfzeilen ohne „Senf“. DB-Kontrolle: 451898-Brief mit stehendem Strich-Rahmen
      (gespeichert) → `senf_marke` (lesend) findet ihn (Testpatient = nur Log).
4. Erster echter kp-Fall nach dem Tausch als Live-Beleg (Fenstertext ohne „Senf“), sonst „Live-Beleg offen“.

## Antwort an Peter (erst wenn belegt live)
Kurz, Deutsch: Rahmen jetzt `————————————` … `——— ——— ———` (eine Zeile Beispiel), live ja/nein mit Versionen
(KaiScribe 3.35.41, Brücke casdb 2.5.41 + Rahmensuche), dazu ein Satz: „Statt ‚Senf‘ steht jetzt überall ‚Vorschlag‘.“
