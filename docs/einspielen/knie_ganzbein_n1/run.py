import sys, os
sys.path.insert(0, os.path.expanduser("~/.hermes/scripts"))
import importlib.util
sp = importlib.util.spec_from_file_location("rak", os.path.expanduser("~/.hermes/scripts/rak_auto_einspielen.py"))
m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
n = sys.argv[1]
d = m.peer_lauf(open(n + "_auftrag.txt", encoding="utf-8").read(), "ks3511-" + n, 3300)
open(n + "_antwort.txt", "w", encoding="utf-8").write(f"status={d.get('status')}\n{d.get('output')}")
print("fertig", d.get("status"))
