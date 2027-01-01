"""Dauerhaftes Gate kaiscribe-zusatzdiktat-n1 Teil C (Georg Riegler 31.12.2026: „Wenn ich was vom Karpalkanal sage gehört dass dort hin und alles
andere vom text bleibt unberührt“): Nachdiktat mit Cursor → Vergleich vorher/nachher. Außerhalb des Zielabsatzes und des zugehörigen
Ergebnispunkts ist kein Zeichen anders, auch nicht bei Handänderungen. Aufruf: python3 tests/offline/test_nachsatz.py"""
import difflib
import json
import re

import zd_hilfe as H

check = H.Pruefer()
KTS = "Mäßiggradiges Karpaltunnelsyndrom links mit einer Querschnittsfläche von 18 mm²."
KNIE = "Mäßige Gonarthrose. Kniegelenkserguss."
HAND = lambda t: t.replace("Oberarm", "Oberarm bis zur Axilla", 1)   # noqa: E731 – Handänderung mitten in einem fremden Absatz


def anders(a, b):
    """→ (geänderte Befundabsätze [(alt, neu)], neue Ergebniszeilen)"""
    A, B = a.split("## Ergebnis"), b.split("## Ergebnis")
    x, y = A[0].split("\n"), B[0].split("\n")
    paare = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, x, y, autojunk=False).get_opcodes():
        if op != "equal":
            paare.append(("\n".join(x[i1:i2]), "\n".join(y[j1:j2])))
    nr = lambda t: [re.sub(r"^\d+\.\s*", "", z).strip() for z in t.split("\n") if z.strip()]   # noqa: E731
    return paare, [z for z in nr(B[-1]) if z not in nr(A[-1])], [z for z in nr(A[-1]) if z not in nr(B[-1])]


def pruef(name, fall, vorher, wo, sagen, absatz, neu, erg=(), k="rg", **kw):
    """Genau ein Absatz (enthält „absatz“) bekommt „neu“, sonst ist alles gleich."""
    a, st = H.am_cursor(fall, vorher, wo, sagen, k, **kw)
    p, dazu, weg = anders(a, st["text"])
    ok = len(p) == 1 and absatz in p[0][1] and neu in p[0][1] and not weg
    if ok:                                        # im Zielabsatz: nur das Neue kam dazu
        rest = " ".join(p[0][1].replace(neu, "", 1).split())
        alt = " ".join(p[0][0].split())
        ok = rest == alt
    check(f"{k}: {name}", ok and len(dazu) == len(erg) and all(any(e in d for d in dazu) for e in erg), (p, dazu, weg))
    return a, st


def gleich(name, fall, vorher, wo, sagen, grund=None, k="rg", **kw):
    a, st = H.am_cursor(fall, vorher, wo, sagen, k, **kw)
    n = st.get("nicht") or []
    check(f"{k}: {name}", st["text"] == a and (grund is None or any(grund in x["grund"] for x in n)), (anders(a, st["text"]), n))


for k in ("rg", "kp"):
    # RH7: der Ort gewinnt gegen den Cursor; ohne Ort gilt der Cursor
    a, st = H.am_cursor("medianus", KTS, "Oberarm", "Im Karpalkanal zusätzlich eine Tendovaginitis.", k)
    p, dazu, weg = anders(a, st["text"])
    check(f"{k}: Karpalkanal genannt, Cursor beim Oberarm → nur der Absatz Karpalkanal", len(p) == 1 and "arpal" in p[0][1] and "Tendovaginitis" in p[0][1] and "Oberarm" not in p[0][1]
          and len(dazu) == 1 and "endovaginitis" in dazu[0] and not weg, (p, dazu, weg))
    pruef("ohne Ort: genau beim Cursor", "medianus", KTS, "Oberarm", "Kleine Zyste neben dem Nerv.", "Oberarm", "Kleine Zyste neben dem Nerv.", ["Kleine Zyste neben dem Nerv"], k)
    pruef("Handänderung bleibt", "medianus", KTS, "Oberarm", "Kleine Zyste neben dem Nerv.", "bis zur Axilla", "Kleine Zyste neben dem Nerv.", ["Kleine Zyste neben dem Nerv"], k, hand=HAND)
    # abgebrochene Wörter
    for w in ("Bei. Bei.", "Bei", "Und.", "Im."):
        gleich(f"Wortrest „{w}“ wird nicht geschrieben", "medianus", KTS, "Oberarm", w, "abgebrochen", k)
    # einzelne Wörter an der Cursorstelle
    pruef("„links“ an der Cursorstelle", "knie", KNIE, "Kniegelenkserguss", "links", "Kniegelenkserguss links.", " links", k=k)
    pruef("„mit Synovitis“ an der Cursorstelle", "knie", KNIE, "Kniegelenkserguss", "mit Synovitis", "Kniegelenkserguss mit Synovitis.", " mit Synovitis", k=k)
    pruef("ganzer Satz hinter dem Satz des Cursors", "knie", KNIE, "Kniegelenkserguss.", "Status post Kreuzbandplastik.", "Kniegelenkserguss. Status post Kreuzbandplastik.",
          " Status post Kreuzbandplastik.", k=k)
    # mehrere Untersuchungen: das Hüftgelenk bleibt Zeichen für Zeichen
    a, st = H.am_cursor("kniehuefte", "Kniegelenk: Mäßige Gonarthrose. Hüftgelenk: Geringe Coxarthrose.", "Patella in regelrechter Position.", "Kleiner Sporn am oberen Patellapol.", k)
    check(f"{k}: Knie nachdiktiert, Hüfte unverändert", a.split("## Hüft")[1] == st["text"].split("## Hüft")[1] and "Kleiner Sporn am oberen Patellapol." in st["text"].split("## Hüft")[0], st["text"])
    # Rückgängig, Anweisung und Angabe am Cursor
    a, st = H.am_cursor("medianus", KTS, "Oberarm", "Kleine Zyste neben dem Nerv.", k, danach=["Rückgängig."])
    check(f"{k}: Rückgängig stellt den Text wieder her", st["text"] == a, anders(a, st["text"]))
    gleich("Angabe wird nicht geschrieben", "medianus", KTS, "Oberarm", "Es betrifft den Nervus medianus links.", "Angabe", k)
    a, st = H.am_cursor("medianus", KTS, "Mäßiggradige", "Korrigiere hochgradiges.", k)
    check(f"{k}: Korrektur im Satz des Cursors zieht das Ergebnis mit", "äßiggradiges Karpaltunnelsyndrom" not in st["text"] and "ochgradiges Karpaltunnelsyndrom" in st["text"].split("## Ergebnis")[1]
          and len(anders(a, st["text"])[0]) <= 1, anders(a, st["text"]))
    # von Hand gelöschter Satz: kein einzelner Punkt
    t = H.rechne("knie", KNIE, k)["text"]
    st = H.rechne("knie", "Kleine Bakerzyste.", k, basis=t.replace("Kniegelenkserguss.", ".", 1))
    check(f"{k}: gelöschter Satz lässt keinen einzelnen Punkt", not re.search(r"(?:^|[.\s])\s\.(?:\s|$)", st["text"].split("## Ergebnis")[0]) and "Bakerzyste" in st["text"], st["text"])

schalter = json.loads((H.ROOT / "nur_befund_regeln.json").read_text(encoding="utf-8"))["cursor_nachsatz"]
check("Ordi nur rg (kp nie), Übung an für rg und kp", schalter["ordi"] == ["rg"] and schalter["uebung"] == ["rg", "kp"], schalter)
check.ende()
