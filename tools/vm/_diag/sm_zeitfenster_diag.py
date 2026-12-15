"""kaiscribe-sm-becken-n1, nur lesen: alle Log-Zeilen eines Zeitfensters (maskiert, gekürzt).
Aufruf: x_lauf_mac.py tools/vm/_diag/sm_zeitfenster_diag.py <JJJJ-MM-TT> <von hh:mm> <bis hh:mm> [muster]"""
import re, sys
tag, von, bis = sys.argv[1], sys.argv[2], sys.argv[3]
muster = re.compile(sys.argv[4], re.I) if len(sys.argv) > 4 else None
t8 = tag.replace("-", "")
for l in open(r"X:\KaiScribe\Programm\rakscribe.log", encoding="utf-8", errors="replace"):
    if not l.startswith("[" + tag):
        continue
    h = l[12:17]
    if von <= h <= bis and (muster is None or muster.search(l)):
        l = re.sub(t8 + r"(\d{3})\d*", lambda m: "RH" + str(int(m.group(1))), l.rstrip())
        print(re.sub(r"\d{9,}", "<N>", l)[:230])
