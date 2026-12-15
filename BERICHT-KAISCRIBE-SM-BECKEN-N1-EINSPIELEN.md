# Bericht kaiscribe-sm-becken-n1-einspielen – Einspielen + Abnahme (15.12.2026, ~23:00)

## Was live ist (Beleg nur gelesen, keine Patientendaten)
- **KaiScribe 3.35.30** auf X: seit 22:35 (sha 7dcea36b6584; enthält 3.35.28/29). Von diesem Job NICHT erneut getauscht, nie zurück.
  Freigabe-Beleg `docs/freigabe/3.35.30.md` grün (Soll 82/82, Browser 76/76, VM-Gate 618/618). Rückweg: `vm_tausch.py zurueck` = 3.35.29.
- **Abholer 1.3.28** (enthält 1.3.27 Hersteller-Ausschluss), live seit 22:53 (`abholer_vm.py stand`: VERSION=1.3.28, Aufgabe Ready,
  letzter Lauf 22:55 rc=0, 0 Fehler). Kam mit dem Job ibl-koala-doppelknie-senf-n1 mit.
- **opus_senf Senf 1.25.0 / Abgleich 1.15.0** (enthält 1.22.0/1.13.0, Regel R15), live 22:52, Selbsttest ok (Bericht dieses Jobs im ris-mods-Repo).
- Dieser Job hat deshalb nichts getauscht (ein Zurücksetzen auf 1.3.27/1.22.0 wäre ein Rückschritt). Weiche-Regeln und MAD-Norm unberührt.

## Offen: Wächter-Beleg und Abnahme am Testpatienten
- Wächter-Lebenszeichen: CASWS08/10 laufen noch mit **3.35.19** (Prozess seit der Abmeldung ~17:00 beendet), RAKCLIENT04 3.35.15.
  „Wächter-Prozess 3.35.30 gestartet“ kann erst nach dem nächsten CAS-Start morgen früh im Log stehen. Keine Kanban-Karte nötig,
  solange er morgen erscheint (Prüfung: `x_lauf_mac.py ~/cj/work/sm-becken-einspielen/bilanz.py`, Zeilen „Wächter-Prozess“).
- Abnahme 451898 (SM-Diktat mit Senf + IB Lab, Nachtrag v2): **nicht gelaufen** – Ordi war um 22:58 zu, und der Wächter auf den
  Arzt-PCs läuft noch mit altem Stand; ein Test jetzt würde die alte Version prüfen. Test 451898 bleibt offen (nie vidieren, stornieren).
  Live-Beleg = erster echter kp-Fall morgen: Log `IB Lab (`-Block im selben Einfügen wie der Rahmen, `Nachtrag passt nicht … – kommt
  als eigener Block`, keine Serie „NICHT eingefügt (Text weicht ab)“.

## Lücken aus Teil 1 (nur gelesen)
- **RH 107:** Senf-Ablage v1 „Ganzbein unauffällig“ 13:09:56; LAMA-Baustein enthält „Regelrechte Beinachse **rechts** (MAD 12,2 mm)“ plus
  Hersteller-Altersgrenzen-Hinweis. Wächter 15:04:54 fügte die Zeile ein (3-s-Kontrolle ok), 15:05:04 „Senf weg, Diktat sonst verändert“.
  Endtext des Diktats aus CAS wurde nicht ausgelesen → „SpeechMagic überschreibt beim Erkennen“ bleibt wahrscheinlich, nicht bewiesen.
- **Tagesbilanz (alter Stand 3.35.19, Vorher-Wert):** „Senf weg, Diktat sonst verändert“ 14.12.: 23×, 15.12.: 22×; „NICHT eingefügt (Text weicht ab)“
  14.12.: 8×, 15.12.: 25×. Die neue Zeile „SpeechMagic hat beim Erkennen überschrieben“ kann erst ab dem neuen Wächter vorkommen (bisher 0).
  16.12.-Vergleich folgt morgen aus demselben Skript; UEBERSCHRIEBEN_MAX bleibt 2, bis ein Arzt „Senf kommt wieder, obwohl gelöscht“ meldet.
- Becken-Schiefstand vs. Beinlänge (RH 65) nicht angefasst (Georg bis 17.12.).

## Abschluss
Alles aus dem Fix ist schon live: KaiScribe 3.35.30 (enthält 3.35.28), Abholer 1.3.28, Senf 1.25.0 – neuer als verlangt, deshalb nichts nochmal getauscht.
Im SpeechMagic-Fenster soll es so aussehen: nichts vor „————Senf————“; IB Lab als „IB Lab (HIPPO):“ im Rahmen mit Punkt; „⚠ Prüfen: …“ statt „(Senf zu …)“.
Der Test am Testpatienten ist heute nicht gelaufen (Ordi zu, Arzt-PCs holen den neuen Wächter erst beim nächsten Start).
Beleg kommt mit dem ersten echten kp-Fall morgen; Test 451898 bleibt offen. Vorher-Werte: „Senf weg“ 22× am 15.12.
