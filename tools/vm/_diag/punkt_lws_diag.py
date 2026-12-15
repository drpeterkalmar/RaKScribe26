"""Punkt-Beleg (kaiscribe-t1-punkt-n1-einspielen-n2, 15.12.2026), nur lesen: Log-Zeilen des Tages mit [STT]/[KOMPAKT]/Punkt-Bezug,
Nummern/Namen maskiert, Texte gekürzt (nur Struktur). Aufruf: x_lauf_mac.py tools/vm/_diag/punkt_lws_diag.py <JJJJ-MM-TT> [<von>] [<bis>]"""
import re, sys, collections
tag = sys.argv[1] if len(sys.argv) > 1 else "2026-12-15"
von = sys.argv[2] if len(sys.argv) > 2 else "00:00"
bis = sys.argv[3] if len(sys.argv) > 3 else "23:59"
lp = r"X:\KaiScribe\Programm\rakscribe.log"
z = []
for l in open(lp, encoding="utf-8", errors="replace"):
    if tag in l[:30]:
        m = re.search(r"(\d\d:\d\d):\d\d", l[:40])
        if m and von <= m.group(1) <= bis:
            z.append(l.rstrip())
print("ZEILEN", len(z))
c = collections.Counter()
for l in z:
    k = re.sub(r"\d{3,}", "<n>", l[l.find("["):][:70]) if "[" in l else l[:40]
    c[k.split(":")[0][:40]] += 1
for k, v in c.most_common(25):
    print("TAG", v, k)
for l in z:
    if re.search(r"punkt|STT\]|KOMPAKT\]", l, re.I):
        print(re.sub(r"\d{5,}", "<nr>", l)[:170])
