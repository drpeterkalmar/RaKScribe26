#!/usr/bin/env python3
r"""Transcribe-1-Schalter vom Hetzner aus (kaiscribe-transcribe1-umstellung-n1, 14.12.2026).

  python3 tools/transcribe1/schalter.py zeigen
  python3 tools/transcribe1/schalter.py setzen kp=transcribe1,rg=transcribe1     („Chirp zurück“: kp=chirp,rg=chirp)
  python3 tools/transcribe1/schalter.py schluessel                                 Dienstkonto ins Feld „transcribe1“
  python3 tools/transcribe1/schalter.py protokoll [JJJJ-MM-TT]                     [STT]-Zeilen zählen (nur Zahlen)

Läuft auf der Automaten-VM als rakauto mit X: (tools/vm/x_lauf_hetzner.py). Die EXE liest die Schalter-Datei
X:\KaiScribe\Daten\spracherkennung.json je Diktat (höchstens alle 30 s neu) → wirkt ohne EXE-Tausch beim nächsten Diktat.
Schlüssel: ~/cj/secrets/kaiscribe-t1-mitlauf-key.json (Dienstkonto nur mit Vertex-AI-Nutzerrolle im Praxis-Projekt
rakscribe); zur VM nur als Temp-Datei, die das VM-Skript sofort löscht (und hier zur Sicherheit noch einmal).
"""
import os
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
VM_DIR = "C:\\RaK\\t1_mitlauf\\prog"
VM_SCP = "dexa-rakauto:C:/RaK/t1_mitlauf/prog/"
SKRIPT = ROOT / "tools" / "vm" / "transcribe1" / "t1_schalter_x.py"
SCHLUESSEL = pathlib.Path.home() / "cj" / "secrets" / "kaiscribe-t1-mitlauf-key.json"
SSH = ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=20", "dexa-rakauto"]


def sh(cmd, timeout=300, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, **kw)


def vm(args):
    sh(SSH + [f"if not exist {VM_DIR} mkdir {VM_DIR}"], timeout=60)
    r = sh(["scp", "-q", "-o", "BatchMode=yes", str(SKRIPT), VM_SCP], timeout=120)
    if r.returncode:
        raise SystemExit("scp: " + r.stderr[-300:])
    sh(["scp", "-q", "-o", "BatchMode=yes", str(ROOT / "tools" / "vm" / "x_lauf_huelle.ps1"),
        "dexa-rakauto:C:/RaK/einrichtung/frogdiag/"], timeout=120)
    r = sh([sys.executable, str(ROOT / "tools" / "vm" / "x_lauf_hetzner.py"), VM_DIR + "\\t1_schalter_x.py", *args],
           timeout=400, env=dict(os.environ, VM_TIMEOUT="300"))
    return "\n".join(z for z in (r.stdout + "\n" + r.stderr).splitlines() if z.startswith("T1X_"))


def main(a):
    cmd = a[0] if a else "zeigen"
    if cmd == "zeigen":
        out = vm(["zeigen"])
    elif cmd == "setzen":
        out = vm(["schalter", a[1]])
    elif cmd == "protokoll":
        out = vm(["protokoll"] + a[1:2])
    elif cmd == "schluessel":
        with tempfile.TemporaryDirectory() as t:
            tmp = os.path.join(t, "t1sa.json")
            with open(os.open(tmp, os.O_WRONLY | os.O_CREAT, 0o600), "w") as f:
                f.write(SCHLUESSEL.read_text())
            r = sh(["scp", "-q", "-o", "BatchMode=yes", tmp, VM_SCP], timeout=120)
            if r.returncode:
                raise SystemExit("scp: " + r.stderr[-300:])
        try:
            out = vm(["schluessel", VM_DIR + "\\t1sa.json"])
        finally:
            sh(SSH + [f"del /q {VM_DIR}\\t1sa.json 2>nul"], timeout=60)
    else:
        raise SystemExit(__doc__)
    print(out)
    return 0 if "T1X_OK" in out else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
