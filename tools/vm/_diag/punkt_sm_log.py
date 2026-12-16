"""kaiscribe-punkt-satzende-n1 (16.12.2026), nur lesen: alle Log-Zeilen des Tages mit [SM]/[SMEIN]/[IBL]/Punkt-Bezug,
Nummern maskiert (RH bleibt). Aufruf: x_lauf_mac.py tools/vm/_diag/punkt_sm_log.py <JJJJMMTT> [<muster>]"""
import re, sys

tag = sys.argv[1] if len(sys.argv) > 1 else "20261216"
muster = sys.argv[2] if len(sys.argv) > 2 else r"\[SM|IBL|IB.Lab|punkt|HIPPO|LAMA|BAUSTEIN|Einf"
iso = f"{tag[:4]}-{tag[4:6]}-{tag[6:]}"


def m(s):
    s = re.sub(r"\d{4}(?:0[1-9]|1[0-2])\d\d(\d{3})\d*", lambda x: "RH" + str(int(x.group(1))), str(s))
    return re.sub(r"\d{9,}", "<N>", s)


for lp in (r"X:\KaiScribe\Programm\rakscribe.log",):
    for l in open(lp, encoding="utf-8", errors="replace"):
        if l.startswith("[" + iso) and re.search(muster, l, re.I):
            print(m(l.rstrip())[:260].encode("ascii", "backslashreplace").decode())
