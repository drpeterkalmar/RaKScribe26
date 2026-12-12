# Bericht kaiscribe-arzt-pc-selbstupdate-n1 (12.12.2026)

## Erledigt
- **Weg von Ursula/Jenni belegt**: Deren PCs ziehen alles über RaK-Start (`X:\RaK-Start\start.cmd`, läuft bei jedem CAS-Start
  an allen PCs – die Ärzte-PCs CASWS08/10 und RAKCLIENT04 starten es schon, Protokoll `X:\RaK-Start\protokoll`). Den Weg nutzen wir jetzt für die Brücke.
- **RaK-Start 1.9** (ris-mods `fernstart/`, main 049b7a4, 34 Tests grün): vergleicht bei jedem CAS-Start die lokale Brücke
  (`C:\KaiScribe\Py\diktat\bruecke.py`) mit X:, zieht sie still nach: neue Fassung daneben auspacken → Probestart `--version` →
  erst dann umschalten; scheitert der Probestart, bleibt die alte Fassung und eine Sperrdatei verhindert Wiederholungen.
  Läuft gerade ein Diktat (Brücke aktiv) → `wartet`, nächster Start. Lokale Einstellungen (bruecke.ini u. a. Nicht-Code-Dateien)
  werden mitgenommen; danach Verknüpfung/CAS-Einträge still per `KaiScribe-einrichten.ps1 -Still` (höchstens 1×/Tag). Notschalter `kaiscribe_aus.txt`. Nie-Liste `X:\RaK-Start\kaiscribe_nie_pcs.txt` (CASWS14).
- **Windows-Probe VM** 12.12.: aktualisiert / schon / wartet / fehler (Rückfall) / gesperrt – alle fünf Wege grün (`~/cj/work/kaiscribe-arzt-pc-selbstupdate-n1/vmprobe2.txt`).
- **Eingespielt** 12.12. 10:54 (Samstag = Update-Fenster): `X:\RaK-Start\technik\start.ps1` (Sicherung `start.ps1.vor-19`), LIESMICH, Nie-Liste.
- **Trockenlauf CASWS14** (`-Probe`, Kopie in Temp): „kaiscribe=waere aktualisiert 2.5.40->2.5.42 (diktat)“, nichts geändert (`o1_out.txt`).
- **Morgen-Check** (dieses Repo, `tools/waechter_morgencheck.py` + VM-Leseteil): liest je Arzt-PC die RaK-Start-Zeile `kaiscribe=…`;
  Technik-Fehler (fehler/gesperrt) → Kanban-Karte, nur Handgriff vor Ort → eine Meldung an Georg/Peter. Tests `tests/offline/test_bruecke_stand.py`.
- Keine Windows-Adminrechte / Aufgabenplanung nötig (läuft im bestehenden RaK-Start als Benutzer).

## Offen
- **Beleg Versionsstand aller Arzt-PCs** + **Abnahme an 451898 von CASWS10**: erst nach dem nächsten CAS-Start der Ärzte (Mo 14.12. früh).
  Folgeauftrag `kaiscribe-arzt-pc-selbstupdate-n2` (not-before Mo 14.12. 17:30): Protokollzeilen CASWS08/10/RAKCLIENT04 prüfen, Abnahme 451898 (nie vidieren).
- Bis dahin: Brücke X: 2.5.42, CASWS10 2.5.40, RAKCLIENT04 2.5.35 (Stand Morgen-Check 11.12.).

## Abschluss
KaiScribe muss an den Arzt-PCs nicht mehr neu eingerichtet werden.
Bei jedem CAS-Start holt sich jeder PC die neue Brücke jetzt selbst – so wie es bei Ursula und Jenni schon lief.
Die eigenen Einstellungen (Mikrofon, Ansicht) bleiben dabei erhalten.
Während eines Diktats wird nichts getauscht. Klappt der Tausch nicht, läuft die alte Fassung weiter.
Seit heute 10:54 auf X: aktiv, am Test-PC und in der Probe-VM geprüft.
Montag früh ziehen CASWS08, CASWS10 und RAKCLIENT04 von selbst nach (heute 2.5.35–2.5.40 → 2.5.42).
Der Morgen-Check sieht das jeden Tag nach und meldet sich nur, wenn jemand vor Ort etwas tun muss.
Montagabend prüfe ich den Stand aller Arzt-PCs und mache die Abnahme an der Testpatientin.
