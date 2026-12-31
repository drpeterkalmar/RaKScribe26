#!/usr/bin/env python3
"""Messlatte Nervenschall: Landen Georgs eigene Sätze in KaiScribe im selben Absatz wie in seinem echten Befund?

Offline, kein KI-Aufruf (Weg „Nur Befund“ von befund_kette). Eingabe ist die maskierte Befundliste (JSONL, NICHT im
Repo); ausgegeben werden nur Zählwerte. Je Nerv-Abschnitt: eigene Sätze (Beschreibung, dann „Ergebnis: …“) = Diktat,
Vorlage = die des Nervs. Gemessen wird nur auf den fest beiseitegelegten rund 20 % (je Patient).

  absatz_pruefen.py lauf  --daten nerven.jsonl --aus lauf.jsonl --teil 1/4 [--quelle source_code] [--weg uebung|ordi]
  absatz_pruefen.py bericht --aus lauf.jsonl [--json zahlen.json]
"""
from __future__ import annotations
import argparse, collections as C, json, os, re, sys, time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HIER))
sys.path[:0] = [HIER, os.path.join(REPO, "tools", "uebung")]
import zerlegen_nerv as N  # noqa: E402
import lexikon as LX  # noqa: E402

NAME = {"medianus": "N. medianus", "ulnaris": "N. ulnaris", "radialis": "N. radialis", "ischiadicus": "N. ischiadicus",
        "peroneus": "N. peroneus", "tibialis": "N. tibialis", "femoralis": "N. femoralis",
        "cutaneus_femoris_lateralis": "N. cutaneus femoris lateralis", "plexus_brachialis": "Plexus brachialis",
        "plexus_cervicalis": "Plexus cervicalis", "pudendus": "N. pudendus",
        "iliohypogastricus_ilioinguinalis": "N. iliohypogastricus und N. ilioinguinalis"}
# Sätze der alten Vorlage, die heute nicht mehr drinstehen: nie diktiert, daher kein Prüfsatz
ALT = re.compile(r"(?i)nerven-knochenkonta|m(?:usculus|\.) subcla?vic?us seiten|langer.{0,3}schen|nerven-muskel/|knochen-?\s?nervenkonflikt|"
                 r"kein nachweis von komplikationen|schmerztagebuch|nerven-arterien.konflikt|muskel-faszikulationen")


def tok(s):
    s = re.sub(r"(\d)\.(\d)", r"\1,\2", s.lower())
    return {w for w in re.findall(r"\d+(?:,\d+)?|[a-zäöüß]{3,}", s) if w not in N.STOPP and w not in
            ("rechts", "links", "beidseits", "mm", "ohne", "wird", "normwert", "einer", "sind", "kein", "keine")}


def deckung(s, t):
    a, b = tok(s), tok(t)
    if not a:
        return 0.0
    n = sum(1 for w in a if w in b or (len(w) > 6 and any(x[:6] == w[:6] for x in b)))
    return n / len(a)


def faelle(pfad, menge="mess"):
    """menge „mess“ = beiseitegelegte 20 %, „lern“ = die übrigen 80 % (nur dort wird entwickelt)."""
    for r in N.laden(pfad):
        if N.ist_mess(r["p"]) != (menge == "mess"):
            continue
        d = N.zerlegen(r)
        ab = [a for a in d["abschnitte"] if a["nerven"]]
        for i, a in enumerate(ab):
            if len(a["nerven"]) != 1 or a["nerven"][0] not in N.VORLAGEN or re.search(r"(?i)blockade", a["titel"]):
                continue
            x = [q for q in N.saetze_mit_station(a) if q["art"] == "eigen" and "⟦" not in q["s"] and not ALT.search(q["s"])
                 and q["erlaubt"] and q["erlaubt"][0][1] > 0 and len(tok(q["s"])) >= 2]
            erg = [e for e in d["ergebnis"] if "⟦" not in e] if len(d["abschnitte"]) == 1 else []
            if x:
                yield f'{r["id"]}#{i}', a, x, erg


def seite(t):
    m = re.search(r"(?i)\b(rechts|links|beidseits|re\.|li\.|bds)", t)
    return {"re.": "rechts", "li.": "links", "bds": "beidseits"}.get(m.group(1).lower(), m.group(1).lower()) if m else ""


def ausgabe_zerlegen(text, nerv):
    """→ (Befundsätze der ersten Untersuchung mit Station, Ergebnissätze, Sätze weiterer selbst eröffneter Untersuchungen)"""
    block, teil, bef, erg, fremd = 0, "", [], [], []
    for z in text.split("\n"):
        m = re.match(r"\s*##\s*(.+?)\s*$", z)
        if m:
            if m.group(1) in ("Befund", "Ergebnis"):
                teil = m.group(1)
                block = max(block, 1)
            else:
                block, teil = block + 1, ""
            continue
        if not z.strip():
            continue
        if block > 1 and teil != "Ergebnis":
            fremd += N.saetze(z)
        elif teil == "Befund":
            bef.append(N.saetze(z))
        elif teil == "Ergebnis":
            erg += N.saetze(z)
    return N.saetze_mit_station({"nerven": [nerv], "absaetze": bef}), erg, fremd


def bewerten(q, aus, erg):
    """→ richtig | falsch | nur_ergebnis | fehlt, dazu die getroffene(n) Station(en)."""
    beste = sorted(((deckung(q["s"], o["s"]), o) for o in aus), key=lambda t: -t[0])
    gut = [o for w, o in beste if w >= 0.6 and w >= beste[0][0] - 0.05] if beste else []
    if gut:
        # Doppelt vorhandene Aussage: richtig, wenn eine Stelle stimmt
        for o in gut:
            if set(map(tuple, o["erlaubt"])) & set(map(tuple, q["erlaubt"])):
                return "richtig", o["erlaubt"]
        return "falsch", gut[0]["erlaubt"]
    if any(deckung(q["s"], e) >= 0.6 for e in erg):
        return "nur_ergebnis", []
    return "fehlt", []


def lauf(a):
    import befund_kette as BK
    F = BK.fassung(a.quelle)
    texte = {"arzt": "rg", "texte": [], "regeln": [], "hoerfehler": []} if a.weg == "uebung" else None
    i, n = map(int, a.teil.split("/"))
    t0, z = time.time(), 0
    with open(a.aus, "a", encoding="utf-8") as f:
        for k, (fid, ab, x, erg) in enumerate(faelle(a.daten, a.menge)):
            if k % n != i - 1:
                continue
            nerv = ab["nerven"][0]
            v = N.VORLAGEN[nerv]
            d = f'{NAME[nerv]} {seite(ab["titel"])}. ' + " ".join(q["s"].rstrip() + ("" if q["s"].rstrip()[-1:] in ".!?" else ".") for q in x)
            if erg and a.ergebnis:
                d += "\n\nErgebnis:\n" + "\n".join(erg)
            lst = {"kurz": "x", "text": v.replace("_", " "), "appc": "", "modalitaet": "Sono", "seite": seite(ab["titel"]),
                   "vorlage": v, "ohne_vorlage": False, "bekannt": True}
            try:
                out = F.nur_befund([{"art": "diktat", "text": d}], [lst], None, kuerzel="rg", texte=texte)["text"]
                aus, oerg, _ = ausgabe_zerlegen(out, nerv)
            except Exception as e:  # noqa: BLE001 – zählen, nicht abbrechen
                f.write(json.dumps({"f": fid, "n": nerv, "fehler": type(e).__name__}) + "\n")
                continue
            for q in x:
                u, ist = bewerten(q, aus, oerg)
                b = LX.begriffe(q["s"])
                f.write(json.dumps({"f": fid, "n": nerv, "u": u, "soll": [s[1] for s in q["erlaubt"]], "ist": [s[1] for s in ist],
                                    "pos": q["pos"], "beleg": q["beleg"], "ort": any(g == "Ort" or g == "Muskel" for g, _ in b),
                                    "b": [k2 for _, k2 in b]}, ensure_ascii=False) + "\n")
            for e in erg if a.ergebnis else []:
                if len(tok(e)) >= 2:
                    f.write(json.dumps({"f": fid, "n": nerv, "erg": any(deckung(e, o) >= 0.6 for o in oerg)}) + "\n")
            z += 1
    print(f"Teil {a.teil}: {z} Abschnitte, {time.time() - t0:.0f} s")


def bericht(a):
    R = [json.loads(l) for l in open(a.aus, encoding="utf-8")]
    S = [r for r in R if "u" in r]

    def zeile(name, l):
        c = C.Counter(r["u"] for r in l)
        n = len(l)
        return {"nerv": name, "abschnitte": len({r["f"] for r in l}), "saetze": n, **{k: c[k] for k in ("richtig", "falsch", "nur_ergebnis", "fehlt")},
                "prozent": round(100 * c["richtig"] / n, 1) if n else None}
    out = {"gesamt": zeile("gesamt", S), "auffaellig": zeile("nur Auffälligkeiten", [r for r in S if r["pos"]]),
           "mit_ort": zeile("Satz nennt Ort/Muskel", [r for r in S if r["ort"]]),
           "ohne_ort": zeile("Satz ohne Ort/Muskel", [r for r in S if not r["ort"]]),
           "eindeutig": zeile("Absatz eindeutig belegt", [r for r in S if len(r["soll"]) == 1]),
           "nerven": sorted((zeile(n, [r for r in S if r["n"] == n]) for n in {r["n"] for r in S}), key=lambda d: -d["saetze"])}
    E = [r for r in R if "erg" in r]
    out["ergebnis"] = {"punkte": len(E), "im_ergebnis": sum(r["erg"] for r in E)}
    out["programmfehler"] = sum("fehler" in r for r in R)
    f = C.defaultdict(set)
    for r in S:
        if r["u"] != "richtig":
            for b in r["b"] or ["(kein Begriff)"]:
                f[(r["n"], b, "/".join(map(str, r["soll"])), r["u"] + (" " + "/".join(map(str, r["ist"])) if r["ist"] else ""))].add(r["f"])
    out["haeufige_fehler"] = [{"nerv": k[0], "begriff": k[1], "soll": k[2], "statt": k[3], "befunde": len(v)}
                              for k, v in sorted(f.items(), key=lambda q: -len(q[1])) if len(v) >= 3]
    for d in [out["gesamt"], out["auffaellig"], out["mit_ort"], out["ohne_ort"], out["eindeutig"]] + out["nerven"]:
        print("{nerv:34} Abschn {abschnitte:4} Sätze {saetze:4} richtig {richtig:4} falsch {falsch:3} nurErg {nur_ergebnis:3} fehlt {fehlt:3}  {prozent} %".format(**d))
    print("Ergebnis:", out["ergebnis"], "Programmfehler", out["programmfehler"])
    for d in out["haeufige_fehler"][:45]:
        print(d)
    if a.json:
        json.dump(out, open(a.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("was", choices=["lauf", "bericht"])
    p.add_argument("--daten")
    p.add_argument("--aus", required=True)
    p.add_argument("--teil", default="1/1")
    p.add_argument("--quelle", default="source_code")
    p.add_argument("--weg", default="uebung", choices=["uebung", "ordi"])
    p.add_argument("--ergebnis", type=int, default=1)
    p.add_argument("--menge", default="mess", choices=["mess", "lern"])
    p.add_argument("--json")
    a = p.parse_args()
    (lauf if a.was == "lauf" else bericht)(a)
