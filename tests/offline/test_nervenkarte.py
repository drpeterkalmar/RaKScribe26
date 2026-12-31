"""Nervenkarte (kaiscribe-nerven-anatomie-n1): Karte passt zu den Vorlagen, erfundene Sätze landen am richtigen Ort."""
import os, re, sys
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO, "tools", "nerven"))
import karte, zerlegen_nerv as N  # noqa: E402,E401
import json  # noqa: E402

FAELLE = [
    ("medianus", ["Verdickung des Nervs am Pronator teres.", "Status post CTS-Release.", "Gute Motilität des Nervs.", "Geringe Atrophie der Thenarmuskulatur."], [1, 3, 3, 4]),
    ("ulnaris", ["Luxation des Nervs über den Epicondylus medialis.", "Verdickung in der Loge de Guyon auf 8 mm².", "Atrophie der Hypothenarmuskulatur."], [1, 3, 4]),
    ("radialis", ["Verdickung im Sulcus nervi radialis auf 9 mm².", "Einengung an der Frohse-Arkade.", "Atrophie des M. supinator."], [1, 3, 5]),
    ("tibialis", ["Einengung am posterioren Tarsaltunnel.", "Morton-Neurom III/IV."], [3, 5]),
    ("plexus_brachialis", ["Halsrippe rechts.", "Enger costoclaviculärer Raum."], [1, 2]),
]


def test_stationen_gibt_es_in_der_vorlage():
    V, (K, _) = N.vorlagen(), karte.laden()
    assert set(K) == set(N.VORLAGEN)
    for n, st in K.items():
        assert [s[0] for s in st] == list(range(1, len(V[n]))), n


def test_erfundene_saetze():
    for nerv, saetze, soll in FAELLE:
        d, ist = None, []
        for s in saetze:
            d, _ = karte.station(s, nerv, d)
            ist.append(d)
        assert ist == soll, (nerv, ist)


def test_muster_nur_ab_drei_patienten():
    k = json.load(open(karte.PFAD, encoding="utf-8"))
    for v in list(k["nerven"].values()) + list(k["ohne_vorlage"].values()):
        for m in v["ergebnis_haeufig"] + v.get("haeufige_saetze", []) + [x for s in v["stationen"] if isinstance(s, dict) for x in s["haeufige_saetze"]]:
            assert m["patienten"] >= 3 and not re.search(r"\d|⟦", m["muster"]), m


if __name__ == "__main__":
    for f in [v for k, v in dict(globals()).items() if k.startswith("test_")]:
        f(); print("ok", f.__name__)
