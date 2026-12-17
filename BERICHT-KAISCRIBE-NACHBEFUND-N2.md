# kaiscribe-nachbefund-n2-bruecke (17.12.2026)

Folge von n1 (KaiScribe-Seite 3.35.42). Code dieses Auftrags: Repo **ris-mods** (`bruecke/`, `formatierer/befund_format.py`).
Arbeitsdateien/Abfragen: `~/cj/work/kaiscribe-nachbefund-n2-bruecke/` (q0–q5.py, vm_lauf.sh, Ausgaben unter `vm/`).

## 1. CAS-Weg (casdb, nur SELECT über VM, 17.12. ab 20:18)
44 Besuche aus 2026 mit Untersuchungen, die erst später befundet wurden (RH53 09./15.12., RH75 17.12. + 41 weitere):

| Befund | Besuche |
|---|---|
| genau **ein** Brief je Besuch (alle Leistungen darin) | **44 / 44** |
| eigener Brief je Leistung / je Nachbefund | **0 / 44** |
| Brief hat mehrere Fassungen (n > 1) | 9 |
| Nachtrag mit Überschrift „Befundnachtrag vom …“ (Mammo/MR) | 4 |
| übrige Nachträge: als weitere Untersuchungsüberschrift im selben Brief (z. B. RH53 „BWS:“) | – |

→ **Eindeutig:** Die Ordi hängt Nachbefunde an den vorhandenen Brief an. Keine Frage an Georg nötig; Variante
„eigener Befund je offener Leistung“ wird nicht gebaut.

## 2. Brücke (ris-mods)
- casdb: neuer Teil `befunde` (nur Überschriften, Datum, Kürzel, Diktat-Art, ob Text da/lesbar – nie Befundtext).
- `bruecke/befundstand.py`: schreibt `befundstand` in `cas_leistungen_<id>.json` im Format von KaiScribe `nachbefund.py`;
  CAS nicht erreichbar → `{"pruefbar": false, "grund": …}`.
- Ablage beim `fertig` mit `nachbefund`: **anhängen** an den vorigen RaKScribe-Text (alte Fassung gesichert), gleiche
  Überschrift mit anderem Text → nichts überschrieben; gleicher Nachtrag nochmals → „liegt schon da“ (kein Duplikat);
  vidiert/gedruckt/gesperrt oder CAS-Stand unlesbar → nichts abgelegt, Hinweis „der Schreibkraft geben“.
- Formatierer hängt den Nachtrag auch ohne gemeinsamen Titel unten an.
- Tests: `test_nachbefund_n2` 63 OK (RH53-/RH75-Formen, Mammo-Befundnachtrag, leerer Brief, nicht prüfbar),
  Brücke gesamt 1571 Tests: 2 rot, beide nicht von hier (`test_dexa_248` nur am Mac; `test_bruecke_db`-Zeittest nur unter
  Last, einzeln grün). Formatierer `test_nachtrag` PASS.

## 3. Übung „Morgen“ / Vorher–Nachher (für Georg, ohne Patientendaten)
- Vorher (wie RH53): Röntgen HWS befundet, BWS später → KaiScribe bot wieder das ganze Gerüst, der neue Text hätte den
  alten Befund ersetzt. Nachher: Gerüst nur „BWS“, Hinweis „HWS schon befundet (Datum, Kürzel)“, Text wird unten angehängt.
- Vorher (wie RH75): Sono + Röntgen Ellbogen, Sono schon vom anderen Arzt befundet. Nachher: nur Röntgen offen,
  „Alle bereits befundet“, sobald beides drin ist; nichts doppelt.
- Live-Nachstellen am Ordi-PC: erst nach dem Tausch auf RaK-Befund 2.5.48 (ris-mods 1ac87bf, auf main).

## Abschluss
- Die Ordi hat Nachbefunde 2026 immer an den vorhandenen Befund angehängt (44 von 44 Besuchen, nie ein eigener Befund).
- Die Brücke liest jetzt beim Öffnen, was im Besuch schon befundet ist (nur Überschrift, Datum, Kürzel), und gibt es an KaiScribe.
- KaiScribe zeigt dann nur noch die offenen Untersuchungen; der Nachtrag wird unten angehängt, nie überschrieben, nie doppelt.
- Bei abgeschlossenem (vidiertem) Befund wird nichts abgelegt, es kommt ein Hinweis für die Schreibkraft.
- Ist CAS nicht erreichbar, sagt KaiScribe „nicht prüfbar“ statt zu raten.
- 63 neue Prüfungen grün. Liegt als RaK-Befund 2.5.48 bereit; wirkt nach dem nächsten Tausch an den PCs (Tausch-Job 18.12. 04:00).
