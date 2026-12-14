#!/usr/bin/env python3
"""transcribe1-mitlauf-n1 (Peter 14.12.2026 „Ja“): stiller Mitlauf Gemini Transcribe 1 an echten KaiScribe-Diktaten.

Am MAC starten; gerechnet und an Google geschickt wird NUR auf der Automaten-VM (tools/vm/transcribe1/t1_mitlauf.py):
  python3 tools/transcribe1/mitlauf_mac.py [ab_JJJJMMTT]
Holt einen 1-h-Token des Testprojekts (tools/testkosten.py, Job transcribe1-mitlauf-n1, Ausnahme GCP_JOB_AUSNAHMEN,
harte Grenze 3 $), lädt Skript + Listen auf die VM (tools/mac/chirp_vm.py, als rakauto), bucht danach die Tokens.
Nur außerhalb der Ordi-Zeit starten (Cron 22:30). KaiScribe bleibt unverändert bei chirp_3.
Ergebnis (nur Summen) → ~/.hermes/work/transcribe1-mitlauf-n1/<JJJJMMTT-HHMM>.txt und stdout.
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import time

os.environ["KAISCRIBE_TEST_JOB"] = "transcribe1-mitlauf-n1"
os.environ.setdefault("KAISCRIBE_TEST_LIMIT_USD", "3")
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import testkosten as tk  # noqa: E402

DL = os.path.expanduser("~/.hermes/work/chirp-fachwortliste-n1/dl/de_50k.txt")
WORK = os.path.expanduser("~/.hermes/work/transcribe1-mitlauf-n1")
USD_JE_MIN = 0.0035          # Listenpreis ~0,0032 $/min + Text, für den Minuten-Deckel


def main():
    ab = sys.argv[1] if len(sys.argv) > 1 else "20261214"
    os.makedirs(WORK, exist_ok=True)
    grenze = tk.GCP_JOB_AUSNAHMEN["transcribe1-mitlauf-n1"]
    summe = tk.job_summe()
    rest = grenze - summe
    if rest < 0.05:
        sys.exit("ABBRUCH: Job hat schon %.2f $ von %.2f $" % (summe, grenze))
    tk.vorab(0.01)
    max_min = "0" if os.environ.get("T1_TROCKEN") else "%.0f" % min(400, rest / USD_JE_MIN)   # trocken: kein Google-Aufruf
    with tempfile.TemporaryDirectory() as t:
        tokf = os.path.join(t, "tok.json")
        with open(tokf, "w") as f:
            json.dump({"projekt": tk.projekt(), "token": tk.bearer()}, f)
        os.chmod(tokf, 0o600)
        cmd = [sys.executable, os.path.join(ROOT, "tools", "mac", "chirp_vm.py"),
               os.path.join(ROOT, "tools", "vm", "transcribe1", "t1_mitlauf.py"),
               os.path.join(ROOT, "phrases.json"), DL, tokf,
               os.path.join(ROOT, "source_code", "misheard.py"), os.path.join(ROOT, "misheard_words.json"),
               "--", max_min, ab]
        env = dict(os.environ, FRIST=os.environ.get("FRIST", "3000"))
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=int(env["FRIST"]) + 400, env=env)
    aus = r.stdout + r.stderr
    keep = re.compile(r"^(FAELLE|MINUTEN_GESENDET|USAGE|GRUPPE|ERG|JEFALL|T1_OK|PY_RC|Traceback|  File|[A-Za-z]+Error)")
    zeilen = [re.sub(r"^([A-Za-z]+Error).*", r"\1", z) for z in aus.splitlines() if keep.match(z)]
    m = re.search(r"^USAGE (\{.*\})$", aus, re.M)
    if m:
        u = json.loads(m.group(1))
        if u.get("totalTokenCount"):
            usd = tk.buche_vertex("gemini-transcribe-1", "eu", {"usageMetadata": u})
            zeilen.append("GEBUCHT %.3f $ | Job gesamt %.2f $ von %.2f $" % (usd, tk.job_summe(), grenze))
    text = "\n".join(zeilen)
    with open(os.path.join(WORK, time.strftime("%Y%m%d-%H%M") + ".txt"), "w") as f:
        f.write(text + "\n")
    print(text)
    sys.exit(0 if "T1_OK" in aus and "PY_RC=0" in aus else 1)


if __name__ == "__main__":
    main()
