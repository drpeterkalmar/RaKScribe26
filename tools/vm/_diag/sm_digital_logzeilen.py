# nur lesen: Roboter-Logzeilen (gekürzt) zu den genannten Diktatnummern seit 18.12. – nur Nummern/Statuswörter
import glob, os, re, sys
nrs = sys.argv[1].split(",")
d = os.path.join(os.environ.get("LOCALAPPDATA") or r"C:\Users\rakauto\AppData\Local", "RaK-Befund")
for f in sorted(glob.glob(os.path.join(d, "db-dienst.log*")), reverse=True):
    for z in open(f, encoding="utf-8", errors="replace"):
        if "2026-12-18" in z[:30] and any(n in z for n in nrs) and "[roboter]" in z:
            print(re.sub(r"(?<!\d)\d{5,10}(?!\d)", "#", z.rstrip())[:230])
