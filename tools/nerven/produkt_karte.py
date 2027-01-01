"""Nervenkarte ins Produkt: tools/nerven/karte_quelle.py → source_code/nerven_karte.py (nur der Tabellenteil MUSKELSATZ, KARTE und ANTWORTEN).
Aufruf: python3 tools/nerven/produkt_karte.py [--pruefen]. tests/offline/test_nerven_ort.py verlangt, dass beide gleich sind."""
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import karte_quelle as kq  # noqa: E402

ZIEL = os.path.join(HIER, "..", "..", "source_code", "nerven_karte.py")
NAME = {"cutaneus_femoris_lateralis": "cfl", "iliohypogastricus_ilioinguinalis": "iliohypogastricus"}


def tabelle(karte):
    return {NAME.get(n, n): [(s["nr"], s["name"], s["ort"], s["muskel"], s["ohne_ort"], s["vorrang"], s["fest"]) for s in st] for n, st in karte.items()}


def text():
    z = [f"MUSKELSATZ = {kq.MUSKELSATZ!r}"]
    for titel, karte in (("KARTE", kq.KARTE), ("ANTWORTEN", kq.ANTWORTEN)):
        z += ["", f"{titel} = {{"]
        for n, st in tabelle(karte).items():
            z.append(f"    {n!r}: [")
            for nr, name, *m in st:
                z.append(f"        ({nr}, {name!r},")
                z += [f"         {x!r}{')' if k == 4 else ''}," for k, x in enumerate(m)]
            z.append("    ],")
        z.append("}")
    return "\n".join(z)


if __name__ == "__main__":
    alt = open(ZIEL, encoding="utf-8").read()
    neu = re.sub(r"^MUSKELSATZ = .*?^}$(?:\n+ANTWORTEN = .*?^}$)?", lambda _m: text(), alt, count=1, flags=re.S | re.M)
    if "--pruefen" in sys.argv:
        sys.exit(neu != alt)
    open(ZIEL, "w", encoding="utf-8").write(neu)
