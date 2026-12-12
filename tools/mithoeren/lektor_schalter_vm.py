r"""Lektor-Schalter X:\KaiScribe\Daten\lektor.json lesen / für EIN Kürzel setzen (kaiscribe-grundgeruest-bau-c-mitlauf,
Georg-Go 12.12.2026: Lektor für rg an, Monatsdeckel 40 $ unverändert). Läuft auf der VM als rakauto (x_lauf_mac.py).

  python3 tools/vm/x_lauf_mac.py tools/mithoeren/lektor_schalter_vm.py            (nur lesen)
  python3 tools/vm/x_lauf_mac.py tools/mithoeren/lektor_schalter_vm.py rg=an      (setzen, vorher/nachher-Beleg)

Nur kp/rg (lektor.ERLAUBT). Andere Kürzel und der Monatsdeckel bleiben, wie sie sind; fehlt der Deckel, wird 40 gesetzt.
Vorher wird die alte Datei als lektor.json.vor-<Zeit> daneben gesichert. Schreiben über Temp-Datei + os.replace.
"""
import json
import os
import sys
import time

P = r"X:\KaiScribe\Daten\lektor.json"


def lesen():
    if not os.path.exists(P):
        return None, "fehlt"
    try:
        return json.load(open(P, encoding="utf-8-sig")), "ok"
    except Exception as e:
        return None, "unlesbar " + type(e).__name__


d, st = lesen()
print("VORHER", st, json.dumps(d, ensure_ascii=False, sort_keys=True),
      time.strftime("%Y-%m-%d %H:%M", time.localtime(os.path.getmtime(P))) if os.path.exists(P) else "-")
setzen = [a for a in sys.argv[1:] if "=" in a]
if not setzen:
    sys.exit(0)
neu = dict(d or {})
bef = dict(neu.get("befunder") or {})
for a in setzen:
    k, v = a.split("=", 1)
    if k not in ("kp", "rg") or v not in ("an", "aus"):
        sys.exit("unzulässig: " + a)
    bef[k] = v == "an"
neu["befunder"] = bef
neu.setdefault("monatsdeckel_usd", 40)
if d is not None:
    sich = P + ".vor-" + time.strftime("%Y%m%d-%H%M%S")
    with open(sich, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    print("SICHERUNG", os.path.basename(sich))
tmp = P + ".neu"
with open(tmp, "w", encoding="utf-8") as f:
    json.dump(neu, f, ensure_ascii=False, indent=1)
os.replace(tmp, P)
d2, st2 = lesen()
print("NACHHER", st2, json.dumps(d2, ensure_ascii=False, sort_keys=True))
sys.exit(0 if d2 == neu else 1)
