"""Satz → Station nach der Nervenkarte (nervenkarte.json). Probe für Teil 2; wirkt nicht auf KaiScribe."""
import functools, json, os, re

PFAD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "nervenkarte.json")


@functools.lru_cache(None)
def laden(pfad=PFAD):
    k = json.load(open(pfad, encoding="utf-8"))
    r = lambda p: re.compile("(?i)" + p) if p else None  # noqa: E731
    return {n: [(s["nr"], r(s["ort"]), r(s["muskel"]), r(s["ohne_ort"])) for s in v["stationen"]] for n, v in k["nerven"].items()}, \
        re.compile("(?i)" + k["muskelsatz"])


def station(satz, nerv, davor=None):
    """→ (Station, Grund). davor = Station des vorigen diktierten Satzes desselben Nervs."""
    karte, msatz = laden()
    S = karte[nerv]
    for nr, _, mu, _ in S:
        if mu and mu.search(satz) and (msatz.search(satz) or not any(o and o.search(satz) for _, o, _, _ in S)):
            return nr, "muskel"
    # früheste Ortsangabe im Satz zählt („Am Sulcus …“)
    t = [(m.start(), nr) for nr, o, _, _ in S if o for m in [o.search(satz)] if m]
    if t:
        return min(t)[1], "ort"
    if davor is not None:
        return davor, "davor"
    for nr, _, _, oo in S:
        if oo and oo.search(satz):
            return nr, "aussage"
    return S[0][0], "vorgabe"
