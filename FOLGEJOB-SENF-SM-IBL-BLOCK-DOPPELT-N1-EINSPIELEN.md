# senf-sm-ibl-block-doppelt-n1-einspielen – KaiScribe 3.35.39 (SM-Senf-Block) einspielen und abnehmen

Folge von `senf-sm-ibl-block-doppelt-n1` (Bericht `BERICHT_senf_sm_ibl_block_doppelt_n1.md` in ris-mods; Bau am Hetzner,
dort kein Browser/keine EXE). RaKScribe26 main **3.35.39** (97b3ad8) enthält 3.35.38 (kaiscribe-kompakt-ibl-auffaellig-n1)
und 3.35.37 (RH 59). Ist auf X: schon eine Version ≥ 3.35.39 (anderer Folgeauftrag): nicht noch einmal tauschen, nur Abnahme.
Ist main inzwischen höher: die aktuelle main-Version nehmen, nie zurück. ris-mods: KEINE Änderung (die VM-Seite
opus_senf erzeugt weder die „meldet … nicht genannt“-Zeile noch den IB-Lab-Block – beides ist KaiScribe).

**ZEIT:** Tausch Mo–Fr 6:30–20:10 nur auf Peters Wort → ab 20:10 (not-before 20:15), nie während eines Diktats
(laufende Aufnahme/Wächter-Diktat im Log prüfen), mit Sicherung + Rollback (`vm_tausch.py exe`, Rückweg `vm_tausch.py zurueck`).

## Was 3.35.39 im SpeechMagic-Senf-Block ändert (Peter 16.12.2026, RH 41 + RH 87)
1. „⚠ …“-Zeilen ganz oben im Rahmen (auch ein später ⚠ aus Abgleich/Nachtrag wird oben eingefügt), nie unter „IB Lab:“.
2. Sammel-Überschrift („IB Lab:“, „IB Lab / Rho:“) nur, wenn darunter noch etwas steht.
3. Keine „⚠ Prüfen: HIPPO/FROG meldet … – im Senf nicht genannt“-Zeile, wenn der Satz schon im Block steht (SM_IBL-Block
   oder „IB Lab: …“-Zeile). Bleibt sie (Satz nirgends im Block), dann mit Originalsätzen: „⚠ Prüfen: HIPPO – <Satz>. – im Senf nicht genannt“.
4. SM_IBL-Block „IB Lab (HIPPO):“ steht unter dem Titel SEINER Untersuchung („Röntgen des Beckens:“ bzw. „…: unauffällig“);
   der Titel steht immer da, auch wenn der Vorrang alle Senf-Sätze zum Becken gestrichen hat (RH 87). Später ankommende
   IB-Lab-Sätze ebenfalls unter ihre Untersuchung.
5. HIPPO-Beckenschiefstand/-Beinlängendifferenz unter 10 mm (bestehende Ergebnis-Schwelle ris-mods ibl/hippo_ergebnis
   ERGEBNIS_AB_MM = 10, Georg FINAL 20.11.) kommen nicht in den Senf-Block und lösen kein ⚠ aus. Der KaiScribe-Befund
   selbst ist unverändert.

## Ablauf
1. **Freigabe-Beleg** (Pflicht): `tools/uebung/freigabe.py pruefen` für 3.35.39 → `docs/freigabe/3.35.39.json` grün;
   Release per `build-exe.yml`, Windows-UI-Test grün. Offline-Gates: `tests/offline/test_sm_ibl_block_doppelt.py` (neu,
   7 Soll-Fälle A–G), `test_sm_becken.py`, `test_senf_struktur.py`, `test_senf_struktur_vorrang.py`, `test_kompakt*.py`.
   Am Hetzner waren alle 119 CI-Skripte grün außer `test_normalbefunde.py` (dort auch auf main rot – tkinter-Attrappe).
2. **EXE tauschen** ab 20:10 (`vm_tausch.py exe`); danach je Arzt (kp, rg) Log-Zeile „Wächter-Prozess 3.35.39 gestartet“
   belegen; fehlt sie an Peters PC: Kanban `--grund vorort` „KaiScribe.exe an <PC> einmal starten und offen lassen“.
3. **Browser-Probe** (Senf-Feld): Ablage wie Soll-Fall G (⚠ + LWS-Zeile) → ⚠ oben, keine Überschrift „IB Lab:“.
4. **Abnahme Testpatient 451898** (nie vidieren, sofort stornieren), echte Aufnahme in SpeechMagic (kp): Senf-Ablage wie
   Soll-Fall C (RH 87: bü, „(Senf zu HIPPO: unauffällig)“, Vergleich) + HIPPO-Baustein mit LCE-Satz und 4-mm-Beckenschiefstand →
   im Fenster: ⚠ oben, „Röntgen des Beckens:“, „IB Lab (HIPPO):“ + LCE-Satz + Ergebnis, kein 4-mm-Satz, Vergleich zuletzt.
   Zweiter Durchgang wie RH 41 (lws,bü unauffällig, HIPPO 1 mm/3 mm) → nur die zwei Titelzeilen.
5. Erster echter kp-Fall mit HIPPO/FROG nach dem Tausch als Live-Beleg (Log + Fenstertext); sonst „Live-Beleg offen“.

## Antwort an Peter
Kurz, Deutsch: live ja/nein mit Version, ein Beispiel (RH 87 bzw. RH 41), was er im SM-Fenster jetzt sieht.
