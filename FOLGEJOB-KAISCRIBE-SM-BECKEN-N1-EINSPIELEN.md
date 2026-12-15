# kaiscribe-sm-becken-n1-einspielen – KaiScribe 3.35.28 + ris-mods (Abholer 1.3.27, opus_senf) einspielen und abnehmen

**Stand 15.12. 22:36 (kaiscribe-kompakt-lws-becken-n1):** Auf X: läuft jetzt **3.35.30** (sha 7dcea36b6584, enthält 3.35.29 und 3.35.28; Freigabe-Beleg `docs/freigabe/3.35.30.md` grün, Windows-UI-Test 159/159). Die EXE also NICHT noch einmal tauschen (nie zurück auf 3.35.28/29) – nur ris-mods auf die VM, Wächter-Belege und Abnahme. Rückweg EXE: `vm_tausch.py zurueck` = 3.35.29.

**Stand 15.12. 20:47:** main ist inzwischen **3.35.29** (14c3798, enthält 3.35.28 + Standardbefunde/Schreibraum). Zuerst prüfen,
ob 3.35.29 schon eingespielt ist (anderer Folgeauftrag); sonst die aktuelle main-Version einspielen, nicht 3.35.28 allein.

Folge von `kaiscribe-sm-becken-n1` (Bericht `BERICHT-KAISCRIBE-SM-BECKEN-N1.md`, Teil 1 = Bau, alles auf main).
- RaKScribe26 main = **3.35.28** (fc4a3ef), enthält 3.35.27 – nichts davon zurückdrehen.
- ris-mods main **ed484e2e**: `ibl/abholer.py` 1.3.27 + `ibl/vorbefund.py` (Hersteller-Ausschluss), `opus_senf/senf_abgleich.py`
  1.13.0 (Vergleich bleibt bei IB-Lab-Vorrang), `opus_senf/server_senf.py` 1.22.0 (Senf-Regel R15 im Prompt).

**ZEIT: Peter 15.12.2026 „gleich fixen, ich arbeite heute bis abends“** = sein Wort für den Tausch in der Ordi-Zeit
(`vm_tausch.py exe --trotzdem`). Nie während eines Diktats (laufende Aufnahme/Wächter-Diktat im Log prüfen), mit Sicherung +
Rollback. Arzt-PCs holen beim nächsten CAS-Start. Der Wächter läuft als eigener Prozess: Neustart nur zwischen zwei Studien.
Weiche-Regeln NICHT anfassen, MAD-Norm (lama.toml 3–17 mm) NICHT ändern.

## Ablauf
1. **Freigabe-Beleg** (Pflicht, Georg 12.12.): `tools/uebung/freigabe.py pruefen` für 3.35.28 → `docs/freigabe/3.35.28.json`
   grün (Soll-Fälle jetzt 58 inkl. `RH107-LAMA-ALTERSGRENZE`, Browser-Weg). Release 3.35.28 per `build-exe.yml` bauen,
   Windows-UI-Test grün. Offline-Gates: `tests/offline/test_sm_becken.py` (neu, 4 Soll-Fälle RH 65/115/107/164),
   `test_sm_einfuegen.py`, `test_senf_struktur.py`. Bekannte Mac-Ausfälle auch OHNE diese Änderung: test_deploy_guard
   (yaml), test_maske_ablauf, test_live_anzeige_aus, test_sm_waechter_absturz „Hängender Empfänger“ (Thread-Timing).
2. **EXE tauschen** wie 3.35.27 (`vm_tausch.py exe --trotzdem`, Rückweg `vm_tausch.py zurueck`). Danach im Log je Arzt
   (kp CASWS10/08, rg) eine Zeile „Wächter-Prozess 3.35.28 gestartet“ belegen; fehlt sie an Peters PC: Kanban-Karte
   `--grund vorort` „KaiScribe.exe an <PC> einmal starten und offen lassen“ (Brücken-Falle, Skill sm-senf-waechter).
3. **ris-mods auf der Automaten-VM einspielen** (Sicherung `*.vor_smb` daneben, Rückweg dokumentieren):
   - Abholer: `ibl/abholer.py` + `ibl/vorbefund.py` (Weg wie frühere Abholer-Updates, z. B. `automaten_vm/mac/frog_n1_einspielen.py`
     bzw. `abholer_vm.py`); danach Lauf-Log „ibl-abholer 1.3.27“ belegen.
   - opus_senf: `senf_abgleich.py` + `server_senf.py` (Weg wie `senf-mammo-auf-vara-warten-n1`, Kit `einspielen.sh stand|einspielen|zurueck`);
     Takt lädt je Lauf neu – Version im senf-Log belegen.
4. **Abnahme am Testpatienten 451898** (nie vidieren, sofort stornieren), Ordi-Hermes, ein Lauf:
   - SM-Diktat (kp) mit Senf + IB-Lab-Baustein (Becken/HIPPO bzw. Fuß/FROG, synthetisch über `sm_testfall.txt`/Testablage
     wie bei früheren SM-Abnahmen): im SpeechMagic-Fenster steht NICHTS überschriftslos vor „————Senf————“, IB Lab als
     „IB Lab (HIPPO):“ im Rahmen, Sätze mit Punkt, keine Leerzeile, „⚠ Prüfen: …“ statt „(Senf zu …)“.
   - Nachtrag v2 (Senf-Ablage v1 → v2 mit Vara ≥ 76 auf der Test-Nr.) nach Diktieren: steht als „————Senf (Nachtrag)————“
     mit „⚠ Vara … – Senf-Nachtrag“ am Ende bzw. im Rahmen; Log ohne „NICHT eingefügt (Text weicht ab)“-Serie.
   - Erster echter kp-Fall nach dem Tausch als Live-Beleg (Log: `IB Lab (`-Block im selben Einfügen wie der Rahmen,
     `Nachtrag passt nicht … – kommt als eigener Block` bzw. `erneut ein`), ausdrücklich „Test 451898 offen“, falls W1/W2
     erst nach Ordi-Schluss gehen.
5. **Lücken aus Teil 1 schließen (nur lesen, Log + Ablagen):**
   - RH 107 (15.12.): Hat Peter „Regelrechte Beinachse (MAD 12,2 mm)“ selbst diktiert? Der Wächter fügte 15:04:54 die
     LAMA-Zeile MIT „rechts“ ein, 10 s später war sie samt Senf weg („Diktat sonst verändert“). Wenn auffindbar: Endtext
     des Diktats (CAS, maskiert) gegen die eingefügte Zeile – bestätigt „SpeechMagic überschreibt beim Erkennen“.
   - Tagesbilanz „Senf weg, Diktat sonst verändert“ am 16.12. vs. 15.12. (22× am 15.12.) und neue Zeile
     „SpeechMagic hat beim Erkennen überschrieben – füge … erneut ein“: Rate je Arzt; meldet ein Arzt „Senf kommt
     wieder, obwohl gelöscht“, Grenze UEBERSCHRIEBEN_MAX (sm_einfuegen.py) auf 1 senken.
   - Becken-Schiefstand vs. Beinlänge („rechts tiefer“ + „rechts länger“, RH 65) NICHT ändern – prüft Georg bis 17.12.
6. Bericht `BERICHT-KAISCRIBE-SM-BECKEN-N1-EINSPIELEN.md`; `## Abschluss` an Peter: was live ist (3.35.28, Abholer 1.3.27,
   Senf 1.22.0), wie es jetzt im SpeechMagic-Fenster aussieht (3 Zeilen), Beleg-Uhrzeit.
