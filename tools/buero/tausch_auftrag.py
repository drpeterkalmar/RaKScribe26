#!/usr/bin/env python3
r"""Tausch-Auftrag für X:\KaiScribe\Programm bauen – nur mit grünem Freigabe-Beleg (kaiscribe-uebung-geruest-fehlt-n2).

Georg 12.12.2026: „Erst testen, dann freigeben“. Der Tausch auf X: (kaiscribe_x_tauschen.ps1 am Büro-PC) wird nur noch über
diesen Auftrags-Bauer angestoßen. Er prüft VOR jedem Text:
  1. tools/uebung/freigabe.py ok <Version> --commit <Tag/Commit>  (grüner Beleg zum selben Code, sonst rc 1, kein Auftrag)
  2. Release-Asset KaiScribe.exe: Größe + SHA256 (aus GitHub, `--groesse`/`--sha` angeben – der Bauer rechnet nichts nach)

  python3 tools/buero/tausch_auftrag.py <Version> --commit <sha|tag> --groesse <Bytes> --sha <sha256> --alt <Version> \
      --alt-sha <12 Zeichen> [--job <name>] [--abnahme <Kurztext>] > auftrag.txt

rc 0 = Auftragstext auf stdout, rc 1 = nicht freigegeben (Grund auf stderr), rc 2 = Argumente.
"""
from __future__ import annotations

import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HIER))
sys.path.insert(0, os.path.join(REPO, "tools", "uebung"))
import freigabe as FG  # noqa: E402

VORLAGE = """Auftrag "KaiScribe {v}: Lage, EXE auf X: tauschen, Start prüfen" (Job {job}). Freigabe-Beleg {v} grün (tools/uebung/freigabe.py ok {v}: {grund}); Abnahme am Testpatienten 451898: {abnahme}. Läuft gerade ein anderer Auftrag am Büro-PC: nur "KST BELEGT". Aufnahme läuft / Word oder CASSpeech in Benutzung: nichts tun, "KST PETER".

LEITPLANKEN: schreibend nichts an CAS (hier nicht nötig), NIE vidieren, Datenbank nur SELECT, KaiScribe nie hart beenden (nur das Skript schließt sanft; Fenster an ANDEREN Befund-PCs nicht anfassen), CASSpeechMagic/Formatierer/DB-Dienst/bruecke.ini/benutzer.txt nicht anfassen, config.ini NICHT ändern, keine Patientendaten in der Antwort, KEIN Computer Use. Auf X: schreibt nur kaiscribe_x_tauschen.ps1. Jeder Befehl mit Frist. -Trotzdem NICHT verwenden. Das RL (rakscribe.log) gilt für alle PCs – nur lokale Fenster/Brücke zählen.

W = %LOCALAPPDATA%\\hermes\\work\\ks_tausch. URL = https://github.com/drpeterkalmar/RaKScribe26/releases/download/{v}/KaiScribe.exe . Erwartet: {groesse} Bytes, SHA256 {sha} (SHA). Liegt W\\v{v}\\KaiScribe.exe schon da (von der Abnahme): Größe + SHA erneut prüfen; sonst neu holen (Invoke-WebRequest -UseBasicParsing, Frist 10 min, neuer Ordner). Abweichend: STOPP "KST=rot GRUND=SHA".

0. Lage (nur lesen): Uhrzeit; W\\kaiscribe_x_tauschen.ps1 ist Version 2.1 (SHA256 nennen); dann `-Schritt lage`; laufende KaiScribe/rakscribe26-Prozesse mit Fenstertitel an DIESEM PC (erwartet "KaiScribe {alt} - ..."); keine laufende Aufnahme (letzte [RECORD]-Zeile im rakscribe.log); CASSpeech/WINWORD 0.
1. kaiscribe_x_tauschen.ps1 -Schritt exe -Tag {v} -Sha SHA (Frist 5 min, ohne -Trotzdem). Erwartet KS_TAUSCH=ok und Sicherungen *.vor{v}-<Zeit>.alt (= {alt}, {alt_sha}) für KaiScribe.exe UND rakscribe26.exe. Schlusszeile wörtlich in die Antwort. Meldet das Skript "belegt": alle 3 min wiederholen, höchstens 40 min, vor jedem Versuch kurz Lage lesen; danach STOPP mit Schlusszeile. Die Ruhe-Prüfung NICHT umgehen. Zeitsperre (Mo–Fr): STOPP, Wortlaut melden, "KST=zeit".
2. 60 s nach dem Neustart: Fenstertitel (erwartet "KaiScribe {v} - Kompakt"); offene Fenster mit Titel "Error" zählen (Get-Process, MainWindowTitle; 24.12.: 9 Fehlstarts, weil der PC die neue EXE nur bis zur Länge der alten las, solange das alte KaiScribe-Fenster lief). Sind welche da: diese Fehlerfenster und das alte KaiScribe-Fenster normal schließen, KaiScribe neu starten, nach 60 s erneut zählen; bleiben welche: KST=rot. Im rakscribe.log seit dem Neustart: Zeilen mit WinError, 10013, Firewall, Netz, Traceback, Fehler (Anzahl + Kurztext ohne Inhalte); neuer ESET-Dialog ja/nein; die [INIT]-Zeilen wörtlich und alle "[SM]"-Zeilen seit dem Neustart wörtlich.
3. Wächter (nur zählen/lesen): Prozesse "KaiScribe.exe" mit "--sm-waechter" in DIESER Sitzung; SHA256 von X:\\KaiScribe\\Programm\\KaiScribe.exe und X:\\RaKScribe\\rakscribe26.exe (beide erwartet SHA); Lebenszeichen-Dateien der Wächter aller PCs (nur lesen): je PC Name, version, zustand, Alter in Minuten. Nichts an anderen PCs ändern.
4. Antwort höchstens 40 Zeilen. Letzte Zeile genau so:
   KST=<ok|teilweise|rot|belegt|peter|zeit> TAUSCH=<Schlusszeile kurz> TITEL=<Fenstertitel> NETZFEHLER=<Anzahl> FEHLERFENSTER=<Anzahl> ESET=<ja|nein> WAECHTER_PROZESSE=<n> SHA_X=<ok|abweichend> AUFNAHME_LAEUFT=<ja|nein>
Danach nichts weiter tun.
"""


def argument(a, name, muster):
    if name not in a or a.index(name) + 1 >= len(a):
        raise SystemExit(2)
    w = a[a.index(name) + 1]
    if not re.fullmatch(muster, w):
        print(f"TAUSCH_AUFTRAG FEHLER {name} {w!r}", file=sys.stderr)
        raise SystemExit(2)
    return w


def main(a):
    if not a or not FG.VERSION_RE.match(a[0]):
        print(__doc__, file=sys.stderr)
        return 2
    v = a[0]
    commit = argument(a, "--commit", r"[0-9a-f]{7,40}|\d+\.\d+\.\d+")
    groesse = argument(a, "--groesse", r"\d{6,9}")
    sha = argument(a, "--sha", r"[0-9a-f]{64}")
    alt = argument(a, "--alt", r"\d+\.\d+\.\d+")
    alt_sha = argument(a, "--alt-sha", r"[0-9a-f]{12,64}")
    job = argument(a, "--job", r"[\w.-]+") if "--job" in a else "einspielen"
    abnahme = argument(a, "--abnahme", r"[^\n]{2,300}") if "--abnahme" in a else "grün"
    gut, grund = FG.ok(v, commit)
    if not gut:
        print(f"TAUSCH_AUFTRAG {v} NICHT FREIGEGEBEN – {grund} (kein Tausch)", file=sys.stderr)
        return 1
    sys.stdout.write(VORLAGE.format(v=v, job=job, grund=grund, abnahme=abnahme, groesse=f"{int(groesse):,}".replace(",", "."), sha=sha,
                                    alt=alt, alt_sha=alt_sha[:12]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
