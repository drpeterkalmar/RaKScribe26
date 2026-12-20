# kaiscribe-normalsatz-endgueltig-n1 – Normalsatz-Prüfung greift immer (Georg 20.12.2026 09:54)

## Was gebaut ist
1. **Ein zentraler Schlussschritt** `normalgeruest.normalsatz_abgleich(text, kuerzel, geschuetzt)` auf den fertigen Befundtext
   jeder Herkunft. Alle Ausgänge stehen in `normalgeruest.AUSGAENGE` (Nur-Befund-Rendern, Kompakt-Kette, Pipeline/klassischer
   Weg, Nachbefund-Sitzung …). `tests/offline/test_normalsatz_endgueltig.py` (Teil A) prüft per AST, dass jeder Ausgang den
   Abgleich ruft und jeder Befund-Aufruf aus EXE/Übung eingeordnet ist – ein neuer Pfad ohne Abgleich macht den Test rot.
2. **Abgleich je Struktur und Seite**: Befund-Sätze UND Ergebnis-Punkte zählen; Normalsatz derselben Struktur raus oder
   gekürzt (z. B. „Iliosakralgelenke und Symphysenspalt:“ → „Symphysenspalt:“, nur links → Hüfte rechts bleibt, Aufzählung
   „Lunge, Herz und Mediastinum“ → ohne Lunge). Kombi: Befund im Hüft-Abschnitt wirkt auf den Becken-Abschnitt (rg mit
   Marken, kp-Fließtext: Sätze, die die betroffene Struktur nennen, z. B. „… Deckung der Hüftköpfe“ – Nachbesserung dieses
   Laufs); Ganzbein-Übersicht ebenso (Knie/Hüfte/OSG). Mammographie unberührt.
3. **Rest-Widerspruch** (diktierter Satz bleibt immer stehen) → genau eine Prüfzeile in der Hinweisleiste, nie im Text.
4. **Hartes Gate** `normalgeruest.normalsatz_widersprueche` (deterministisch, eigener voller Struktur-Katalog):
   in `tools/uebung/soll_faelle.py` (rot bei > 0) und als feste Prüfung `normalsatz_widerspruch` in `selbst_ueben.py`.
   Regel `normalsatz-endgueltig` im Regel-Register (Pflicht-ID), Tests in test.yml eingehängt (auch der bisher fehlende
   `test_normalsatz_raus.py`).
5. **Soll-Fälle** NSE-RH22 (bds./links), NSE-RH12 Pneumothorax, Kombi Becken+Hüfte, Schulter+Knie, Sono Abdomen+LK – je rg
   und kp (12 neue). Nachgezogen: KL-KNIE-GETIPPT-INS, NB-UNVERAENDERT-TEIL (Ganzbein „Gelenkspalten: Allseits regelrechte
   Weiten“ neben Gonarthrose raus), NSE-KOMBI-BECKEN-HUEFTE-LI-KP.

## Zahlen
- Soll-Fälle: 365/365 grün, Gate „Normalsatz widerspricht Diagnose“ = 0 (darin auch die schon vorhandenen Soll-Fälle zu
  RH25, RH2, RH36, RH8, RH76, RH85 je rg + kp).
- Georgs Übungsfälle (20 RH-Fälle vom 18.12., 23 Fassungen, je rg + kp = 46 Texte): Gate vorher (main) 2 Fälle / 4 Sätze
  (RH22 u. a.) → nachher 0. Auf der VM liegen sonst nur RH57/RH123 vom 09.12. (Probetag, nicht mitgerechnet).
- Gutachter (KI-Zweitmeinung) in diesem Lauf nicht gerechnet (Kostenbremse) – läuft in der Freigabe des Einspiel-Jobs mit.

## Tests (Hetzner, fake-tk)
test.yml-Offline-Liste: alle grün bis auf zwei Sonderfälle – `test_uebung_paritaet` lief bei Serverlast 11–14 in den
internen 300-s-Timeout (keine Abweichung gemeldet; läuft in der CI/Freigabe am Mac), `test_stt_risiko` fehlte nur die
Datei aus dem neueren main (kommt beim Zusammenführen). `test_kompakt_ui` Punkt 7 angepasst: „Die Weichteile sind
unauffällig.“ geht neben Peters „Weichteilschwellung am Vorfuß“ jetzt raus (gewollt nach Georgs Regel).
Abgleich-Laufzeit ~17–21 ms je Befundtext.

## Arbeitsdateien
Nach Rebase auf main (inkl. Senf-Prüfzeile, Wortlaut-Training) neu gerechnet: Soll 365/365, Gate 0.
`~/cj/work/kaiscribe-normalsatz-endgueltig-n1/` (Hetzner): `bin/` (soll_dump, vergleich, block.sh), `georg_faelle.json`,
`soll_ist.json`, `uebung_ist.json`, `vm/` (Übungsdaten 18.12.).

## Offen
- Einspielen (Freigabe mit Browser-Gate, X:-Tausch, VM-Probe) geht nur am Mac → Folgejob
  `kaiscribe-normalsatz-endgueltig-n1-einspielen` (gemeinsam mit rh9/Senf-Prüfzeile, falls dann schon auf main).
- tsc/eslint nur in der CI (Hetzner ohne node_modules).

## Abschluss
Die Normalsatz-Prüfung läuft jetzt in einem einzigen Schlussschritt für jeden Befund, egal auf welchem Weg er entsteht.
Sie prüft je Struktur und Seite, auch über Kombi-Untersuchungen hinweg (z. B. Becken + Hüfte).
Ein Test schlägt Alarm, falls ein neuer Weg den Schritt umgeht.
Ergebnis: Normalsatz-Widersprüche in Georgs Übungsfällen vorher 2 Fälle → jetzt 0, in allen 365 Soll-Fällen 0.
Neu als Soll-Fälle: RH22, RH12 und drei Kombi-Arten, je für beide Ansichten.
Das Einspielen in die Ordi folgt als eigener Schritt am Mac.
