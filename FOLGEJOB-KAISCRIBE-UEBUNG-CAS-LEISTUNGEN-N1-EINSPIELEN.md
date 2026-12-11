# kaiscribe-uebung-cas-leistungen-n1-einspielen – Release 3.35.8 für die Ordi-EXE + Übung „Heute live“ = 3.35.8

Folge von `kaiscribe-uebung-cas-leistungen-n1` (Bericht `BERICHT-KAISCRIBE-UEBUNG-CAS-LEISTUNGEN-N1.md`, Georg 11.12.2026).
3.35.8 ist auf main (Commit 5fef22a). Der **Übungsdienst** ist schon eingespielt (11.12. 09:20, Mac-Werkbank, ohne
`--konten`): „Morgen“ = 3.35.8 rechnet mit der EXE-Kette, rg hat „Morgen“ gewählt. Offen ist nur die **Ordi-EXE**.
Zeitfenster laut Georg/Praxisregel: Fr ab 13:30 (Update-Fenster), sonst Mo–Do ab 17:30, WE.

## Was 3.35.8 an der EXE ändert (gemeinsamer Code)
- `detect.py`: „Schulter … Humeruskopf …“ (ohne „Oberarm“, Humerus nur als Kopf/Hals) → `schultergelenk_in_2_ebenen` statt
  `oberarm_in_2_ebenen` (vorher gewann „humerus“ in „Humeruskopf“, auch bei „Schultergelenk rechts …“).
- `cas_vorlagen.py`: gleiche Region, andere Untersuchungsart (Schulter Röntgen diktiert, Schulter-Sono bestellt, nicht
  diktiert) → Prüfzeile „Schulter (Sono) bestellt, aber nicht diktiert – bitte prüfen“ (vorher still als erledigt gezählt);
  kein „nicht eindeutig zuzuordnen“ mehr, wenn sich zwei Leistungen nur in der Art unterscheiden.
- Sonst nur Übung/Web (Übungsdienst, Web-App), nichts an Einfügen/Wächter/Brücke.

## Ablauf (wie die letzten Releases, siehe Memory „Release vom Hetzner“, Helfer in ~/cj/work/kaiscribe-hws-titel-langform-n1/)
1. CI auf main grün (test.yml, nach dem Bau „Windows UI-Test (EXE)“). `build-exe.yml` mit `version=3.35.8` selbst starten.
2. Gast-Kopie am Testpatienten **451898** (abend_abnahme.py, Regression W0–W2 wie 3.35.7 unverändert grün) und zusätzlich:
   - Text-Diktat „Rechte Schulter: Humeruskopf zentriert, AC-Gelenk unauffällig.“ ohne passende Leistung → Titel
     „## Schultergelenk rechts in 2 Ebenen“ mit Schulter-Normaltext (nicht „Kortikalis: glatte und scharfe Kontur“).
   - 451898 NIE vidieren, Testeinträge sofort stornieren; Büro-PC belegt / Peter am PC → nicht stören, später erneut.
3. Tausch per `kaiscribe_x_tauschen.ps1 -Schritt exe` (Rückweg `.alt`), live-SHA = getestete SHA, Release „Latest“.
4. Übung nachziehen: Mac-Werkbank `lauf kaiscribe_uebung_auffrischen.sh` (oder peer-run mit
   `vm_uebung.py auffrischen --ohne-spiegel` aus einer frischen Arbeitskopie von origin/main) → „Heute live“ = 3.35.8.
   Beleg: `curl --resolve dexa.taild969f0.ts.net:8555:100.76.169.124 https://dexa.taild969f0.ts.net:8555/api/status` → live 3.35.8.
   Danach rechnet `auffrischen` die Gerüste/kette.json der übrigen Tage selbst nach (Fingerabdruck geändert).
5. Lücke aus Teil 1: kein Browser-Lauf mit echter Anmeldung (Kennwort nur in Vaultwarden, kein Browser am Hetzner).
   Wenn möglich am Mac `tools/uebung/e2e_uebung_web.py --probe` (stumm, synthetisch) gegen 3.35.8 → Abgabe mit
   EXE-Kette (Kopf zeigt in der Konsole „[ÜBUNG] Befund mit der KaiScribe-Kette“); sonst Georgs eigener Test genügt.

## Meldung
Abschluss (≤ 5 Zeilen) an Georg: Ordi-EXE 3.35.8 live seit …, Testpatient grün, Übung „Heute live“ = 3.35.8.
Rote Tests nicht melden, sondern beheben oder Folgejob.
