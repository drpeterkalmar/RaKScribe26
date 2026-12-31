#!/usr/bin/env python3
"""nervenkarte.json aus karte_quelle.py + Zählwerten der Lernbefunde (80 %, ohne Messbefunde) bauen.
Aufruf: karte_bauen.py --daten nerven.jsonl. Es werden nur Zählwerte ab 3 verschiedenen Patienten übernommen."""
import argparse, collections as C, json, os, re, sys
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HIER)
import zerlegen_nerv as N, lexikon as LX, karte_quelle as Q  # noqa: E402,E401


def muster(s):
    s = re.sub(r"\d+(?:[.,]\d+)?", "#", s)
    s = re.sub(r"(?i)\b(rechts|links|beidseits|re\.|li\.|bds\.?)(?!\w)", "<Seite>", s)
    return " ".join(N.Z.NUMMER_RE.sub("", re.sub(r"^#\.\s*", "", s)).split())


def main():
    a = argparse.ArgumentParser(); a.add_argument("--daten", required=True); a = a.parse_args()
    begr = C.defaultdict(lambda: C.defaultdict(set)); satz = C.defaultdict(lambda: C.defaultdict(set)); weg = C.defaultdict(lambda: C.defaultdict(set))
    pat, bef, sorte = C.defaultdict(set), C.Counter(), C.Counter()
    V = N.vorlagen()
    for r in N.laden(a.daten):
        if N.ist_mess(r["p"]):
            continue
        d = N.zerlegen(r); alle = set()
        for ab in d["abschnitte"]:
            alle |= set(ab["nerven"])
            if len(ab["nerven"]) != 1:
                continue
            n = ab["nerven"][0]; pat[n].add(r["p"])
            x = N.saetze_mit_station(ab)
            for q in x:
                if q["art"] == "normal":
                    continue
                o = "/".join(str(e[1]) for e in q["erlaubt"][:2]) or "frei"
                if "⟦" not in q["s"]:
                    satz[(n, o)][muster(q["s"])].add(r["p"])
                for _, b in LX.begriffe(q["s"]):
                    begr[(n, b)][o].add(r["p"])
            # welche Normalsätze fehlen, wenn an der Station etwas Auffälliges steht?
            for nr, absatz in enumerate(V.get(n, [])):
                if nr and any(q["pos"] and [e[1] for e in q["erlaubt"]] == [nr] for q in x):
                    weg[(n, nr)]["_"].add(r["p"])
                    da = {i for q in x for i, s in enumerate(absatz) if N.aehnlich(N._w(q["s"]), N._w(s)) >= 0.72}
                    for i, s in enumerate(absatz):
                        if i not in da:
                            weg[(n, nr)][s].add(r["p"])
        for n in alle:
            bef[n] += 1
        if len(alle) == 1:
            n = next(iter(alle))
            for e in d["ergebnis"]:
                if "⟦" not in e:
                    for s in N.saetze(e):
                        satz[(n, "ergebnis")][muster(s)].add(r["p"])
                for _, b in LX.begriffe(e):
                    begr[(n, b)]["ergebnis"].add(r["p"])
    top = lambda k, m=8: [{"muster": s, "patienten": len(p)} for s, p in sorted(satz[k].items(), key=lambda t: -len(t[1])) if len(p) >= 3][:m]  # noqa: E731
    out = {"stand": "2026-12-31", "auftrag": "kaiscribe-nerven-anatomie-n1", "grundlage": "rg-Befunde, 80 % je Patient; Zählwerte = verschiedene Patienten, erst ab 3",
           "anatomie_beleg": "aus Lehrbuchwissen gegengelesen, Fundstellen NICHT nachgeschlagen (kein Netzzugriff im Auftrag) – vor dem Bau belegen",
           "muskelsatz": Q.MUSKELSATZ, "regeln": Q.REGELN, "nerven": {}, "ohne_vorlage": {}}
    for n, sts in Q.KARTE.items():
        L = []
        for s in sts:
            s = dict(s); nr = s["nr"]; w = weg[(n, nr)]; g = len(w.get("_", ()))
            s["haeufige_saetze"] = top((n, str(nr)))
            s["normalsatz_entfaellt"] = {"befunde_mit_auffaelligkeit": g, "saetze": [{"satz": t, "entfallen": len(p)} for t, p in w.items() if t != "_" and len(p) >= 3]} if g >= 3 else None
            L.append(s)
        out["nerven"][n] = {"vorlage": N.VORLAGEN[n], "lernbefunde": bef[n], "stationen": L, "ergebnis_haeufig": top((n, "ergebnis"), 10),
                            "begriffe": {b: {o: len(p) for o, p in sorted(v.items(), key=lambda t: -len(t[1])) if len(p) >= 3} for (m, b), v in begr.items() if m == n and any(len(p) >= 3 for p in v.values())}}
    for n, v in Q.OHNE_VORLAGE.items():
        out["ohne_vorlage"][n] = {**v, "lernbefunde": bef[n] if bef[n] >= 3 else "<3", "haeufige_saetze": top((n, "frei")), "ergebnis_haeufig": top((n, "ergebnis"))}
    json.dump(out, open(os.path.join(HIER, "nervenkarte.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print({n: v["lernbefunde"] for n, v in out["nerven"].items()})


if __name__ == "__main__":
    main()
