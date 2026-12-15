# Folgeauftrag kaiscribe-nur-befund-exe-n1-einspielen (Teil 2: Generalprobe, Einspielen, Abnahme, Meldung)

Georg 15.12.2026 (wörtlich): „Ich will in der Ordi aber auch jene Version sehen die ich bei mir zuhause in der Übung habe“
und Nachtrag 05:5x: „Schau bitte dass es morgen bei mir sicher funktioniert.“
Brief Teil 1: /home/hermes/cj/briefs/kaiscribe-nur-befund-exe-n1--kaiscribe-nur-befund-exe-n1.md (Soll 1–5 + Nachtrag Georg 1–5).

## Stand nach Teil 1 (15.12.2026 vormittags, Hetzner)
- **3.35.20** auf main (Code-Commit 3f6c8f8, Versions-Commit c58ab83). Release-Bau build-exe dispatcht; Ergebnis Windows-UI-Test
  (inkl. neuem Fall N „Nur Befund“) und SHA stehen in docs/einspielen/nur_befund_exe_n1/BERICHT.md.
- Nur-Befund-Ansicht für rg (config.ini NUR_BEFUND fehlt = Standard rg aus nur_befund_regeln.json; kp unverändert):
  Diktatfenster aus (Knopf „Diktat ▸“ blendet ein), Kopf über dem Befund (● Aufnahme (F10), SpeechMike, Statuszeile, Ziel
  → Vidierliste/→ Schreibraum), Leiste links ✓ ≡ ⊘ S ⇄ ↶ ⏎ ⋯ (Tooltips), Pause/Stopp arbeitet ein (kein INS; INS in Ruhe
  ohne Funktion), EOL während Aufnahme/Einarbeitung → vorgemerkt, automatisch danach; Markierung überdiktieren; Strg+Z =
  „Rückgängig“. Ohne Gerüst (Mammo, DEXA, Mamma-Sono, Sono ohne Vorlage) → alte Ansicht für diesen Fall.
- Rechnung = nur_befund.fall_rendern – derselbe Aufruf wie der Übungsdienst (befund_kette._nb_fassung).
  Paritäts-Gate tests/offline/test_nur_befund_exe.py: 27/27 NB-Soll-Fälle EXE ≡ Übung ≡ Soll wörtlich.
- **Notausgang** (Nachtrag 2): zentraler Schalter `X:\KaiScribe\Daten\nur_befund.json` (`{"rg": "aus"}` = alte Ansicht,
  `"an"`/fehlt = Nur Befund; „aus“ gewinnt auch gegen config), gelesen beim Fall-Öffnen. ⋯ → „Alte Ansicht“ bzw. Sprachbefehl
  „alte Ansicht“ (eigener Satz) schreibt rg=aus und schaltet SOFORT um (läuft eine Aufnahme: sobald eingearbeitet); Rückweg
  ☰ → „Nur-Befund-Ansicht (wie Übung) wieder an“ (rg=an, ab nächstem Fall). Getestet offline (test_nur_befund_exe_ui 8)
  und im Windows-UI-Test Fall N. Die Datei gibt es auf X: noch NICHT (fehlt = an).
- Ziel je Arzt zentral `X:\KaiScribe\Daten\nur_befund_ziel.json`; EOL gibt `ziel`, `notizen`, `nur_befund` in der
  fertig-Antwort an die Brücke. **Brücke/Roboter werten „Schreibraum“ noch NICHT aus** (Befund geht wie bisher in die
  Vidierliste) → Kanban-Karte/Folgejob ris-mods anlegen, im Bericht an Georg NICHT als fertig anpreisen.
- Senf: für rg jetzt still gelesen (für „S Senf übernehmen“), kein Senf-Band.
- Selbsttest-/WAV-Phasen: `nb_leiste#<unauffaellig|unveraendert|nicht_durchgefuehrt|senf_alle|seite_wechseln|rueckgaengig|fertig>`,
  `nb_alte_ansicht`, `nb_wieder_an`, `nb_ziel`, `nb_diktat`, `nb_reset`, `nb_strg_z`; Zustand im Dump unter `nur_befund`
  (aktiv, ansicht, diktat_links_sichtbar, leiste_sichtbar, status, ziel, ereignisse, schalter). In der Gast-/WAV-Kopie IMMER
  `KAISCRIBE_NUR_BEFUND_DATEI` und `KAISCRIBE_NUR_BEFUND_ZIEL_DATEI` auf eigene Dateien setzen (sonst schreibt ein
  „Alte Ansicht“-Test den Ordi-Schalter!). WAV-Ablauf kann Phasen per `{"trigger": "nb_leiste#rueckgaengig"}` auslösen.

## Teil 2 – Reihenfolge (Ressourcen ordi + automaten-vm; Einspielen NUR außerhalb Mo–Fr 06:30–20:10, nie während Diktat)
1. **Freigabe-Beleg 3.35.20** (Georg-Regel 12.12.): `tools/uebung/freigabe.py pruefen` am Mac (peer-run, Beleg-Zweig, siehe
   Memory kaiscribe-freigabe-beleg-version): Soll-Fälle inkl. NB-* wörtlich, Gerüst-Gate, VM-Paritäts-Gate 618/618 (bei
   „rot ohne Zeilen“ einmal wiederholen), `--nb-aufnahme`. Rot → selbst beheben bzw. Ordi bleibt 3.35.19.
2. **Windows-UI-Test** der EXE grün (Fall N Nur Befund + Regression kp/rg-Mammo) – Lauf-ID im Bericht Teil 1 bzw. neu prüfen.
3. **Ordi-Generalprobe** (Nachtrag 1) auf der Automaten-VM, Gast/WAV-Kopie wie kaiscribe-transcribe1-umstellung-n2
   (Muster ~/cj/work/kaiscribe-transcribe1-umstellung-n2/t1abn.ps1 + vm.sh; kein CAS-Schreiben, eigener LOCALAPPDATA,
   cas_auftrag.json mit bruecke_pid null + cas_leistungen_<id>.json aus dem Übungsspiegel): **≥ 20 echte rg-Fälle des
   Ordi-Tags 15.12.** (Übungsspiegel, anonym) im Nur-Befund-Modus: Fall öffnen → Gerüst (Zustand `nur_befund.aktiv`) →
   Testdiktat per WAV „Mäßige medial betonte Femoropatellararthrose rechts. Rest unauffällig.“ (edge-tts wie
   abend_abnahme T1W/T1L; am Hetzner fehlen edge-tts/ffmpeg → Mac) → Pause → Leiste ✓/↶/⇄ (trigger) → EOL → Ablage.
   Dazu je 1 Mammo-, Sono-allein-, DEXA-Fall (alte Ansicht bzw. Sono-Gerüst) und Transcribe-1-Weg (eigene STT_DATEI
   rg=transcribe1). Ergebnis je Fall als Tabelle im Bericht, **0 Fehler Pflicht** (sonst nicht einspielen, Grund melden).
   Wörtlich prüfen: Satz in Beschreibung UND Ergebnis (bei Knie-Fällen), Leiste wirkt, EOL legt ab, keine Traceback-Zeile.
4. **Einspielen 3.35.20** spätestens **23:00** (Nachtrag 4) per vm.sh-Tausch wie n2 (tausch.ps1, -Schritt exe, Tag 3.35.20,
   SHA aus dem Release-Digest). Transcribe-1-Schalter (`X:\KaiScribe\Daten\spracherkennung.json` kp+rg=transcribe1)
   NICHT anfassen. Übung „Heute live“ = 3.35.20 (vm_uebung.py einspielen per Mac-peer-run, nie --konten).
5. **Zurücklesen** (Nachtrag 3): SHA von `X:\KaiScribe\Programm\KaiScribe.exe` = getestete; Schalter: `nur_befund.json`
   fehlt oder rg=an (bei Bedarf `{"rg": "an"}` anlegen); `spracherkennung.json` unverändert (Vorher/Nachher-Hash);
   Brücke-Version für RAKCLIENT04/CASWS10/CASWS08 bereit (Selbst-Update, kein einrichten.cmd nötig) – je PC belegen
   (bruecke_<PC>.log / Brücken-Stand; 3.35.20 braucht KEINE neue Brücke: ziel/notizen sind Zusatzfelder).
6. **Rückweg** mit einem Befehl belegen: derselbe Tausch mit Tag 3.35.19, SHA
   838d0ad026069e733043b92ff40b81e0d7799749b5c6443cfb0bfede5c958484 (Sicherung KaiScribe.exe.vor3.35.20-… liegt daneben);
   Sofort-Notausgang ohne Tausch: `{"rg": "aus"}` in X:\KaiScribe\Daten\nur_befund.json.
7. **Morgenkontrolle 16.12. 06:15** übernimmt Hermes (nicht selbst einreihen, nur im Bericht nennen, was zu prüfen ist:
   erster rg-Fall → Log-Zeilen `[NURBEFUND] … Nur Befund an`, `Abschnitt eingearbeitet`, `EOL: Ziel`).
8. **Meldung an Georg** (RaK Sonstiges, über den Abschluss der Queue, keine Patientendaten): ab wann in der Ordi, was er tun
   muss (nichts – KaiScribe holt die neue Version beim nächsten Start; ggf. CAS/KaiScribe einmal neu starten), Rückweg, und
   die Zeile: „Falls etwas klemmt: ⋯ → Alte Ansicht (oder ‚alte Ansicht‘ sagen), diktieren geht sofort weiter.“

## Offene Lücken aus Teil 1 (kein Büro-PC/keine VM in Teil 1)
- Kein Lauf der echten EXE auf einem Befund-PC/der VM mit echten Fällen (→ Schritt 3).
- Keine Browser-Probe/VM-Gate in Teil 1 (Hetzner ohne Browser) → Schritt 1.
- Schreibraum-Ziel wird von Brücke/Roboter noch nicht ausgewertet (siehe oben).
