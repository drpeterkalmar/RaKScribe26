# Bericht senf-struktur-aufraeumen-n1 (KaiScribe-Teil): Senf-Struktur aufgeräumt – 3.33.11

Di 01.12.2026, Hetzner. Peter (RaK Senf): „Bitte die Senf-Struktur aufräumen, RH 109.“ Hauptbericht mit VM-Teil und Beleg RH 109:
ris-mods `BERICHT_senf_struktur_aufraeumen_n1.md`. Arbeitsdateien `~/cj/work/senf-struktur-aufraeumen-n1/` (tests.sh, tests_kurz.sh,
mit_fake_tk.py, version_kai.sh).

## Warum RH 109 in SpeechMagic flach und ohne Zusätze war
Live läuft noch KaiScribe 3.28.2 (Tausch #531 steht aus): je Zeile „[SENF] “, keine Titel/Rahmen, **höchstens 6 Senf-Zeilen**.
RH 109 hatte 3 × Befund + Ergebnis = 6 Zeilen, die Rho-Zeile (kam 2 min später) war die 7. und fiel weg. 3.33.7–3.33.10 haben
Titel/Rahmen/Blöcke schon; die VM stellt „⚠ Prüfen“ seit vm_senf 1.18.0 an den Anfang, damit sie auch in 3.28.2 sichtbar ist.

## Eingebaut (3.33.11 = 3.33.10 + Senf-Struktur)
- `senf_anzeige.gliederung`: jede Abgleich-Zeile ohne Untersuchungs-Kopf (⚠ Prüfen, Hinweis, IB Lab, RBfracture, Rho, Vara,
  „(Senf zu …)“) → **Sammelblock** am Ende, Titel aus den Quellen („IB Lab / Rho:“, „Vara:“, sonst „Zusätze:“). Zeile
  „RH n · Vergleich: …“ → **einmal ganz am Ende**. `mit_leerzeilen` setzt **eine Leerzeile vor jedem Block** (Feld und SpeechMagic
  gleich), Vergleich direkt unter dem Sammelblock. Nebenbefund-Zeilen (Kopf der Untersuchung) landen wie bisher vor dem Ergebnis.
- `sm_einfuegen`: Leerzeilen zählen in `neue_zeilen` nie selbst (nur mit einer neuen Zeile danach) → keine Fehl-Kontrollen,
  Wiederöffnen nichts doppelt. Nachzügler (Abgleich später, v + 1) kommen im Rahmen **vor die Vergleich-Zeile** (`nachtrag_anker`),
  ein neuer Block mit Leerzeile davor, nie eine zweite; steht der Sammelblock schon, kein zweiter Titel. Vergleich nie begrenzt;
  Sammelblock teilt sich die bisherige 6-Zeilen-Grenze der Blöcke ohne Ergebnis. „[SENF]“ gibt es nur noch als Altformat-Erkennung.
- Bewusste Änderung zu 3.33.7: IB-Lab/Rho-Zeilen stehen nicht mehr im Block „ihres“ Moduls, sondern im Sammelblock (Peters Soll-Bild).

## Tests
Neu `tests/offline/test_senf_struktur.py` (in test.yml): RH-109-artiger Fall = Soll-Bild in SpeechMagic und Feld, Nachzügler vor den
Vergleich, nichts doppelt, Übernehmen. Alte Erwartungen angepasst (Leerzeilen überspringen die Helfer in test_senf_titel/
test_senf_je_untersuchung, Sammelblock statt Modul-Block, test_uebung vergleicht ohne Leerzeilen). Alle 80 Python-Gates am Hetzner
grün (tkinter-Attrappe). GitHub-CI nicht geprüft (kein gh am Hetzner).

## Ausrollen
Nicht gebaut, nicht eingespielt (Büro-PC, nicht während der Ordi-Zeit). `FOLGEJOB-KAISCRIBE-SENF-JE-UNTERSUCHUNG-N1-EINSPIELEN.md` gilt
jetzt für 3.33.11, nach Tausch #531, mit Abnahmepunkt 2.g (Leerzeilen in SpeechMagic/CAS/Word).
