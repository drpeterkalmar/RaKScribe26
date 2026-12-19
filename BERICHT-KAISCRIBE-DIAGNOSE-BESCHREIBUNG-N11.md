# Bericht kaiscribe-diagnose-beschreibung-n11 — Stufe 5 „selbst üben bis stimmig“ (Fix-Runde „Offen → n11“ + Gutachter g8)

Arbeitsdateien: `~/cj/work/kaiscribe-diagnose-beschreibung-n11/` (Hetzner): feste Runde `r41_fest.json`, Gutachter `g8.json`
(`--alt g7.json`, Rho-Fälle nachgeprüft in `g8_rho.json`), Soll-Kandidaten `soll_neu_n11.json` (Bau `soll_bau.py`, Einspielen
`soll_upd.py`), Hilfen runde.sh/eins.sh/diff.py/wdiff.py/zeig.py/gates.sh/dbg.py/intern.py (Pfade auf n11, `daten` = Link auf n5).
Georg-Fragen (Kanban #864) noch ohne Antwort → Venen-Satz, „Zweitens“-Reihenfolge, RH94 unverändert.

## Runden

| Runde | Was | Ergebnis |
|---|---|---|
| r41 | feste Runde nach Fix-Runde | fest grün 325/326 – RH73 rot (Prüfung kannte die Rho-Regel nicht) → Prüfung ergänzt: **326/326, fest rot 0** |
| g8 | Gutachter, nur geänderte Texte (Rest aus g7), inkl. r40-Nachschliff | **296/326 stimmig = 90,8 %** (g7: 289), 7 besser, 0 schlechter |

g7 → g8 neu stimmig: RH68, RH120 (23.11.), kp RH32 (10.12.), kp RH98, kp RH34 (14.12.), kp RH45 (24.11.), RH10 (04.12.).
Gutachter-Prompt (`tools/uebung/selbst_ueben.py` GEWOLLT) kennt jetzt die zwei Georg-Rho-Regeln (rho-eine-regel, rho-osteopen):
ohne sie meldete er bei sechs LWS-Fällen „Osteopenischer Knochenaspekt“ als „erfunden“ – Georgs vidierte Befunde derselben Fälle
haben genau diesen Satz und den eigenen Rho-Teil. Gates (`gates.sh`) grün: **Soll 273/273** inkl. kp, Parität, befund_regeln
PY + TS, Qualitäts-Gate, Regel-Register; dazu test_nur_befund, test_rho_osteopen, test_rho_titel_nummer grün.

## Erledigt

- **Rho-Satz im Nur-Befund-Weg** (RH73): diktiertes „Opportunistisches Knochendichtescreening auffällig. Abklärung mittels DEXA
  empfohlen.“ folgt jetzt derselben Rho-Regel wie der normale Weg: LWS im Auftrag → eigener Schluss-Teil „Opportunistisches
  Knochendichtescreening (KI)“ + „Osteopenischer Knochenaspekt“ in jeder Untersuchung (wie Georgs vidierte RH24/RH40/RH50/RH60
  03./04.12., RH173 14.12.); Becken/Hüfte ohne LWS → kein Rho-Text, Hinweis „Rho: kein Rho-Text – Rho-Region nicht LWS“.
  Vorher stand der Satz mitten im Becken-/HWS-Befund und als Ergebnispunkt.
- **Lymphknoten cervical oder inguinal** (kp RH32): Halsweichteile + allgemeine Sonographie → Satz je Region geteilt, zweite
  Sonographie heißt „Sonographie der Inguinalregion“ und trägt „Keine pathologischen Lymphknoten inguinal.“
- **Prothese** (kp RH98): „Regelrechte Weichteilverhältnisse ohne röntgenschattengebende Fremdkörper oder Verkalkungen.“ →
  „… ohne Verkalkungen.“ neben diktierter (Endo-)Prothese.
- **Arthrose-Beschreibung** (K&L-Standardsatz, PY ≡ TS): „Gonarthrose medial und lateral“ → „Medial und lateral geringe …“
  (RH120, vorher nur „Medial“); „Coxarthrose beidseits mit Betonung der superolateralen Gelenksfacette“ → „… Sklerosierung
  beidseits mit Betonung der superolateralen Gelenksfacette.“ = Georgs Wortlaut (RH68, vorher „Superolateral …“ ohne beidseits).
- **Ganzbein neben Arthrose** (RH120): „Hüftgelenk: Unauffällige Darstellung, gute Überdachung …“ und „Gelenkspalten: Allseits
  regelrechte Weiten.“ fallen neben diktierter Cox-/Gonarthrose weg.
- **Dens** (kp RH34): Atlantodentalarthrose streicht „Regelrechte Darstellung des Dens axis (mit unauffälligen Atlantoaxialgelenken).“
- Soll-Fälle: 10 neue `NB-N11-*` (davon 5 kp: RHO-BECKEN-KP, RHO-LWS-KP, LK-ZWEI-REGIONEN-KP, COX-BETONT-KP, GON-MEDIAL-LATERAL-KP),
  3 bewusst nachgezogen (NB-N3-NICHT-ZUORDENBAR – Rho-Satz jetzt Rho-Schlussbefund; NB-N9-HWS-FUNKTION-KP – Dens-Satz weg;
  NB-N10-HANDGELENK-PROTHESE-KP – ohne Fremdkörper), je mit `soll_geaendert`.

## Rest „nicht stimmig“ (g8): 30, davon 21 Mammo (§14 nur auf Georgs Wunsch)

- Georg-Regeln/-Fragen (#864): RH49, RH24 04.12. (Venen-Satz „Ansonsten …“, georg-tvt-ansonsten-1812); RH101, RH46, kp RH11
  („Zweitens“ = Punkt 2, georg-ergebnis-einfuegen); RH94 (hochgradig vs. Grad 3); RH66, kp RH9 (K&L-Klammer, Regel 69).
- RH73: Diktat beginnt mit „Hüftgelenk beidseits in 2 Ebenen.“, CAS hat nur „Becken“ → Becken-Vorlage. Vorlage nach dem
  gesprochenen Titel wechseln ist ein eigener Umbau → n12.
- Ohne Georg-Fälle: 1 von 326 offen (RH73).

## Offen → n12

- RH73: gesprochener Titel („Hüftgelenk beidseits in 2 Ebenen“) wählt die Vorlage, wenn die CAS-Leistung eine andere Region der
  gleichen Gegend ist (Becken ↔ Hüfte).
- Alt (schon auf main rot, nicht im Gate): `test_nur_befund_exe.py` P1 – NB-N8-AC-LUXATION-KP: im Live-Sitzungsweg fehlt der
  K&L-Schritt („Mäßige AC-Gelenksarthrose.“ statt Standardsatz), EXE-Kette ≡ Soll.
- Nach Georgs Antwort auf #864: Venen-Satz, „Zweitens“-Reihenfolge, RH94.

Einspielen: Nachtrag an den wartenden `kaiscribe-diagnose-beschreibung-n10-einspielen` (eine Version für n10 + n11, kein
Doppel-Tausch; VM-Probe e–g dazu). Folgejob `kaiscribe-diagnose-beschreibung-n12` eingereiht.

## Abschluss

Der Prüfarzt (KI-Gutachter) findet jetzt 296 von 326 Übungsbefunden stimmig (91 %, vorher 289). Feste Regelverstöße: weiterhin 0.
7 Befunde sind neu stimmig, keiner ist schlechter.
Neu: Die Arthrose-Beschreibung behält „medial und lateral“ und „beidseits mit Betonung …“ wie in Georgs Text.
Neben einer Prothese steht kein „ohne Fremdkörper“ mehr, neben einer Atlantodentalarthrose kein „regelrechter Dens“.
Der diktierte Knochendichte-Satz (Rho) folgt jetzt auch hier der Rho-Regel: eigener Schlussteil nur bei der LWS, sonst kein Text.
Lymphknoten „cervical oder inguinal“ stehen jetzt bei der jeweils richtigen Untersuchung.
Ohne die offenen Georg-Fragen und Mammo bleibt 1 Befund offen (Hüfte diktiert, Becken im Auftrag) – kommt in der nächsten Runde.
Die Änderungen gehen mit den n10-Änderungen gemeinsam in die nächste Version (ein Tausch).
