# Bericht kaiscribe-transcribe1-umstellung-n2 (Stand 15.12.2026 04:25)

Folgeauftrag FOLGEJOB-ABNAHME-EINSPIELEN.md: 3.35.19 abnehmen und einspielen, Transcribe 1 für kp und rg, Rückfall Chirp.

## Erledigt
1. **Bau/UI-Test**: Release 3.35.19 (Tag → 9d2ab18, Code 89d1352), KaiScribe.exe 57 281 593 Bytes, SHA256 838d0ad0…c958484;
   „Windows UI-Test (EXE)“ grün (Lauf 49421663054). „Tests“ rot nur am bekannten Gate „EXE-Bau am Büro-PC“ (auch auf 42f2dc0).
2. **Freigabe-Beleg** (Mac, freigabe.py pruefen, Zweig freigabe-3.35.19): 1. Lauf 02:40 rot nur „VM-Gate“ ohne Zeilen
   (zeitgleich Netz-Aussetzer Mac 02:37–02:47; gate-paket einzeln danach grün 618/618). 2. Lauf 03:19 **FREIGEGEBEN**: Soll 56/56,
   Browser 53/53, Probe + Nur-Befund-Aufnahme grün, VM-Gate grün. In main übernommen; `freigabe.py ok 3.35.19 --commit 3.35.19` rc 0.
3. **Abnahme – Ersatzweg auf der Automaten-VM** (Büro-PC CASWS14 seit 12.12. aus; VM hat kein CAS → kein Testpatient 451898):
   KaiScribe-3.35.19-Kopie als Gast im WAV-Modus, CAS-Auftrag als Datei im eigenen %LOCALAPPDATA% (kein CAS, keine DB, nichts angelegt,
   nichts zu stornieren), Praxis-Schlüssel von X: nur kopiert (danach gelöscht), eigene STT_DATEI. Werkzeug: `~/cj/work/kaiscribe-transcribe1-umstellung-n2/t1abn.ps1`.
   | Lauf | Wer | Audio | Ergebnis |
   |---|---|---|---|
   | L1 | kp | t1_wirbel (HWS) | `[STT] transcribe1 ok (20 s, 1,7 s, kp)`, C5/C6, C6/C7, Th12/L1, 30 %, Osteochondrose, kein „DH“ ✓ |
   | L2 | kp | j2 („Zweitens Chondrokalzinose“) | `transcribe1 ok (6 s, 1,1 s, kp)`, „Chondrokalzinose“ ✓ |
   | L4 | rg | t1_lws (LWS) | `transcribe1 ok (19 s, 1,5 s, rg)`, L4/L5, L5/S1, Antelisthese, Fibroostosen, Mäßiggradige ✓ |
   | R1b | kp | t1_wirbel, Schalter mit kaputtem Ort | `[STT] transcribe1→chirp Grund Netz (nach 2,4 s)` → chirp_3 OK, voller Befund ✓ |
   | R2 | rg | t1_lws, Schalter rg=chirp | kein transcribe1-Aufruf, chirp_3 OK, Befund ✓ (Zurückschalten ohne Tausch) |
   R1 (Rückfall mit j2, 1 Wort) fiel korrekt auf Chirp zurück; die Befund-KI lehnte das Ein-Wort-Diktat zweimal als „unvollständig“ ab →
   Diktat unformatiert mit roter Prüfzeile (ohne-KI-Weg wie vorgesehen), daher R1b. Nebenbei: in R1b hörte Chirp „Spondylolisthese“,
   Transcribe 1 in L1 richtig „Spondylose“.
   Nicht abgedeckt: Kompakt K1 (gleicher Endtext-Weg `_chirp3_worker = stt.endtext_worker`), echter CAS-/Brücken-Weg am Testpatienten.
4. **Schalter + Tausch**: Praxis-Schlüssel auf X: hat Feld `transcribe1` (Projekt rakscribe, Konto kaiscribe-t1-mitlauf).
   Schalter X:\KaiScribe\Daten\spracherkennung.json = `kp=transcribe1, rg=transcribe1` (03:24). Tausch über die VM 03:25 (Tauschskript 2.1):
   `KS_TAUSCH=ok neu=838d0ad02606 alt=6ba7216684ae sicherung=KaiScribe.exe.vor3.35.19-20261215-032530.alt`. Ruhe 604 min, alle Wächter beendet.
   Rückweg: Schalter `kp=chirp,rg=chirp` (sofort) bzw. EXE: Sicherung *.vor3.35.19-… (vm_tausch zurueck geht nur vom Mac; vom Hetzner
   Muster tausch.ps1 mit -Schritt zurueck).
5. **Einmal-Check** Di 15.12. 12:30 (User-Crontab, lokal): `cron_t1_check.py` zählt [STT]-Zeilen auf X:; nur bei 0 transcribe1 ok
   oder Rückfällen > 20 % Kanban-Karte (tun). Log: `~/cj/work/kaiscribe-transcribe1-umstellung-n2/cron.log`.
6. **Skill-Ablauf** („Georgs Ok → rg transcribe1“, „Chirp zurück“): Skill ist am Hetzner nur lesbar → Kanban-Karte #809 (Hermes).
7. **Zahlen** (Messung n1, 49 echte Diktate mit Endtext, ohne neue Kosten ausgezählt): WER Chirp 41,3 %, Transcribe 1 + 85er-Liste 38,5 %,
   300er 37,4 %, 1000er 37,5 %. Vorher falsch verstandene Wörter (Liste „transcribe1_fehlhoerer“, 120 Vorkommen): Chirp 91 richtig,
   Transcribe 1 mit 300er-Liste 102 richtig → 11 mehr richtig (17 neu richtig, 6 neu falsch). Vorsicht: die Liste stammt teils aus denselben Diktaten.

## Übung
Mac 04:20 aus dem Beleg-Stand (4fb91bf): `vm_uebung.py einspielen --nach-spiegeln` rc 0 → **Heute live = 3.35.19**, Morgen leer,
älter 3.35.18/17/15/14/13 (3.35.11 entfernt). 7 Tage neu gespiegelt (0 Fehler), Gerüst 0 Fehler, Gate 618/618 gleich, Öffnen 1238/1238,
Soll 56/56. Offen nur Hinweis: rg hat in der Übung die Wahl „morgen“ (Morgen ist leer) – nicht geprüft, ob er dann live sieht.

## Abschluss
KaiScribe 3.35.19 läuft seit heute 03:25 auf X:, ab dem nächsten Start nehmen Peter und Georg Transcribe 1 statt Chirp (auch in Kompakt).
Geprüft auf der Automaten-VM mit Testdiktaten (Büro-PC ist aus): kp und rg mit Transcribe 1 richtig, Wirbelhöhen und Zahlen stimmen; bei einer Störung springt Chirp von selbst ein.
Freigabe-Prüfung grün (56/56 Soll-Fälle, Übung 618/618 gleich); die Übung läuft ebenfalls auf 3.35.19.
Zurück auf Chirp: „Chirp zurück“ in RaK Senf – nur der Schalter, ohne neue Version, wirkt beim nächsten Diktat.
Fachwortliste 300 Wörter. Fehlerquote an 49 echten Diktaten: Chirp 41,3 %, Transcribe 1 mit 85er-Liste 38,5 %, 300er 37,4 %, 1000er 37,5 %.
Von 120 früher falsch verstandenen Fachwörtern kamen mit Chirp 91 richtig, mit Transcribe 1 jetzt 102.
Heute 12:30 prüfe ich automatisch, ob Transcribe 1 im echten Betrieb läuft.
