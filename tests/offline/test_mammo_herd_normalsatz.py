"""Gate kaiscribe-mammo-herd-normalsatz-n1 (Georg Riegler 01.01.2027): Normalsätze weichen einem diktierten Herd (nur Übung rg).

Alle Texte sind ERFUNDEN. A Schalter. B Herd neben übernommenem Vorbefund. C Gegenproben (Schalter an = aus). D BI-RADS. E von Hand
Geändertes. F Satzformen. Aufruf: python3 tests/offline/test_mammo_herd_normalsatz.py"""
import copy
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "source_code"), str(ROOT / "tools" / "uebung")]
import befund_kette as bk  # noqa: E402
import birads_auswahl as ba  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else str(detail)[:1800])
    fails += (not ok)


S = json.loads((ROOT / "nur_befund_regeln.json").read_text(encoding="utf-8"))["mammo_herd"]
check("A Schalter: Übung und Ordi nur rg (ordi-gleichstand-n1)", S["uebung"] == ["rg"] and S["ordi"] == ["rg"], S)
F = bk.fassung(str(ROOT / "source_code"))
with F._eingesetzt():
    import nur_befund as NB  # noqa: E402
SO, MA = ("mammasonographie_beidseits", "Mammasonographie beidseits"), ("mammographie_beidseits", "Mammographie beidseits")
VB = {"datum": "12.11.2025", "untersuchung": "Mammographie beidseits", "kurz": "mam2", "text": """Inspektion und Palpation: Unauffällig.

Mammographie: Mäßig dichtes Drüsenparenchym beidseits. Keine suspekten Herdbefunde oder Verkalkungen.

Sonographie: Beidseits keine Auffälligkeiten. Axillen beidseits frei.

Ergebnis:
Unauffälliger Befund.
ACR: B
BI-RADS: 1"""}


def rechne(evs, vl=(MA, SO), vb=VB, basis="", uebung="rg", kuerzel="rg", an=True, **k):
    ls = [{"kurz": "x", "text": t, "appc": "", "modalitaet": "Mammographie" if v.startswith("mammog") else "Ultraschall", "seite": "beidseits", "vorlage": v,
           "ohne_vorlage": False, "bekannt": True} for v, t in vl]
    regeln, alt = NB.regeln(), None
    if not an:
        alt = regeln.pop("mammo_herd")
    try:
        return F.nur_befund([{"art": "diktat", "text": e} if isinstance(e, str) else copy.deepcopy(e) for e in evs], ls, None, vorbefund=copy.deepcopy(vb), kuerzel=kuerzel,
                            basis=basis, uebung=uebung, antworten={}, **k)
    finally:
        if alt is not None:
            regeln["mammo_herd"] = alt


def teil(st):
    b, _x, e = st["text"].partition("## Ergebnis")
    return b, e


HINWEIS = "BI-RADS bitte diktieren"
wert = lambda st: (re.search(r"BI-?RADS\s*:\s*(\S+)", st["text"]) or [None, ""])[1]  # noqa: E731
H = "Sonographie Doppelpunkt neu aufgetretene Herdlesion mit 9 mm x 4 mm im unteren inneren Quadranten rechts"
NORMAL = ("keine Auffälligkeiten", "Unauffälliger Befund", "Herdbefunde")

# ── B ──
auf = rechne([])
check("B unberührtes Gerüst unverändert", auf["text"] == rechne([], an=False)["text"] and all(x in auf["text"] for x in NORMAL) and wert(auf) == "1" and HINWEIS not in auf["hinweise"], auf)
for ka in ("rg", "kp"):
    st = rechne([H], kuerzel=ka)              # Fall von kp ohne übernommenen Vorbefund: dort nur Hinweis und Herd
    b, e = teil(st)
    check(f"B Herd rechts, Fall von {ka}: kein Normalsatz in Befund und Ergebnis", not any(x in st["text"] for x in NORMAL), st["text"])
    check(f"B Herd rechts, Fall von {ka}: Herd mit Seite in Befund und Ergebnis", all("eu aufgetretene Herdläsion mit 9 mm x 4 mm im unteren inneren Quadranten rechts." in x for x in (b, e)), st["text"])
    check(f"B Herd rechts, Fall von {ka}: BI-RADS leer, ACR bleibt, Hinweis nur neben dem Befund", not wert(st) and ("ACR: B" in e or ka == "kp") and "BI-RADS" not in st["text"] and HINWEIS in st["hinweise"]
          and HINWEIS in (st.get("klaeren") or []), st)
    check(f"B Fall von {ka}: der Rest bleibt", all(x in b for x in ("Inspektion und Palpation: Unauffällig.", "Mäßig dichtes Drüsenparenchym beidseits.", "Axillen beidseits frei.", "Keine suspekten Verkalkungen.")) or ka == "kp", b)
VL = copy.deepcopy(VB)
VL["text"] = VL["text"].replace("Beidseits keine Auffälligkeiten.", "Rechts keine Auffälligkeiten. Links keine Auffälligkeiten.")
st = rechne([H], vb=VL)
check("B getrennte Aussage zur anderen Seite bleibt", "Links keine Auffälligkeiten." in st["text"] and "Rechts keine" not in st["text"], st["text"])
st = rechne([H, "Links unauffällig."])
check("B diktierte Aussage zur anderen Seite bleibt, keine erfundene", "Links unauffällig." in teil(st)[0] and "Links" not in rechne([H])["text"], st["text"])
st = rechne(["Gruppierte Mikroverkalkungen links oben außen."])
check("B Mikroverkalkung löst aus", "Keine suspekten" not in st["text"] and "Unauffällig" not in teil(st)[1] and not wert(st) and "Mikroverkalkungen links" in teil(st)[1], st["text"])
st = rechne(["Verdichtung links, 8 mm."])
check("B Verdichtung löst aus", "Unauffälliger" not in st["text"] and not wert(st), st["text"])
st = rechne(["Herd links, 2 Uhr, 8 mm."], (SO,), None)
check("B Mammasonographie allein: Vorlagensatz weicht, Axillen bleiben", "regelrechte" not in st["text"] and "solide" not in st["text"] and st["text"].count("Axillen beidseits frei") == 2
      and "Herd links, 2 Uhr, 8 mm." in teil(st)[1] and "⚠" not in st["text"] and HINWEIS in st["hinweise"], st)
st = rechne(["Mammographie: Unauffälliger Befund.", "Sonographie: Papillom links, 6 mm."])
check("B diktierter Normalsatz bleibt wörtlich im Befund, übernommener weicht im Ergebnis", "Unauffälliger Befund." in teil(st)[0] and "Unauffälliger" not in teil(st)[1], st["text"])
st = rechne([H, "Ergebnis: Unauffälliger Befund."])
check("B diktiertes Ergebnis gilt", "Unauffälliger Befund." in teil(st)[1], st["text"])
st = rechne(["Befundkonstanz.", H])
check("B Befundkonstanz-Satz unverändert", "Im Vergleich zum 12.11.2025 Befundkonstanz." in st["text"], st["text"])

# ── C ──
for t in ("Zyste rechts, 9 mm.", "Narbe rechts.", "Hämatom links, 9 mm.", "Kein Herd rechts.", "Zustand nach Herdexstirpation rechts.", "Mutter an Mammakarzinom erkrankt.", "Axillen beidseits frei.",
          "Unauffälliger Befund.", "Befundkonstanz.", "ACR C.", "BI-RADS 2."):
    for vl, vb in (((MA, SO), VB), ((SO,), None)):
        a, c = rechne([t], vl, vb), rechne([t], vl, vb, an=False)
        check(f"C kein Auslöser „{t}“ ({len(vl)})", a == c, (a["text"], c["text"]))
for kw in ({"uebung": False}, {"uebung": "kp", "kuerzel": "kp"}):
    check(f"C Schalter wirkt nicht bei {kw}", rechne([H], **kw) == rechne([H], an=False, **kw))
knie = (("kniegelenk_in_2_ebenen", "Kniegelenk"),)
check("C andere Untersuchung unverändert", rechne(["Verdichtung rechts, 9 mm."], knie, None) == rechne(["Verdichtung rechts, 9 mm."], knie, None, an=False))

# ── D ──
for t, w in (("BI-RADS 4.", "4"), ("BI-RADS 1.", "1"), ("BI-RADS 2.", "2")):
    for evs in ([H, t], [H + ". " + t]):
        st = rechne(evs)
        check(f"D diktiert „{t}“ bleibt, kein Hinweis ({len(evs)})", wert(st) == w and HINWEIS not in st["hinweise"] and "Unauffälliger" not in st["text"], st)
st = rechne([H, "ACR C."])
check("D ACR diktiert, BI-RADS bleibt leer", "ACR: C" in st["text"] and not wert(st), st["text"])

# ── E ──
b0 = rechne([H])["text"]
st = rechne(["Haut unauffällig."], basis=b0.replace("ACR: B", "ACR: B\nBIRADS: 1"))
check("E von Hand gesetzter Wert bleibt auch beim Nachdiktat", wert(st) == "1" and HINWEIS not in st["hinweise"], st["text"])
st = rechne(["Herd links, 7 mm."], basis=b0.replace("ACR: B", "ACR: B\nBIRADS: 1"))
check("E … auch wenn ein zweiter Herd dazukommt", wert(st) == "1", st["text"])
st = rechne(["Herd links, 7 mm."], basis=auf["text"].replace("Axillen beidseits frei.", "Axillen beidseits frei. Beidseits keine Besonderheiten."))
check("E eingefügter Satz bleibt, übernommener weicht", "Beidseits keine Besonderheiten." in st["text"] and "keine Auffälligkeiten" not in st["text"] and not wert(st), st["text"])
st = rechne(["Haut unauffällig."], basis=b0)
check("E Hinweis bleibt, solange der Wert fehlt", HINWEIS in st["hinweise"], st)
e1 = rechne([H])
check("E zweimal gerechnet = gleich", e1 == rechne([H]))

# ── F ──
R, L = {"rechts"}, {"links"}
for s, a, seiten, soll in (
        ("Symmetrisches Drüsenparenchym beidseits ohne suspekte Herdbefunde, Architekturstörungen oder Verkalkungen.", "herd", R, "Symmetrisches Drüsenparenchym beidseits ohne suspekte Architekturstörungen oder Verkalkungen."),
        ("Beidseits regelrechter echographischer Befund ohne Nachweis solider oder zystischer Läsionen.", "herd", L, "Beidseits kein Nachweis zystischer Läsionen."),
        ("Kein Nachweis zystischer oder solider Läsionen.", "herd", R, "Kein Nachweis zystischer Läsionen."),
        ("Beidseits keine Auffälligkeiten.", "herd", R, ""), ("Links keine Auffälligkeiten.", "herd", R, "Links keine Auffälligkeiten."), ("Links keine Auffälligkeiten.", "herd", set(), "Links keine Auffälligkeiten."),
        ("Rechts unauffällig, links unauffällig.", "herd", R, "Links unauffällig."), ("Kein Herdbefund, Axillen frei.", "herd", R, "Axillen frei."),
        ("Keine umschriebenen Herdbefunde und Axillen frei.", "herd", R, "Axillen frei."), ("Kein Hinweis auf Malignität.", "kalk", R, ""), ("Sonographisch beidseits o.B.", "herd", R, ""),
        ("Kein Nachweis von Malignität, Verlaufskontrolle in 12 Monaten.", "herd", R, "Verlaufskontrolle in 12 Monaten."), ("Kein Herd, keine Architekturstörung, kein suspekter Mikrokalk.", "herd", R, "Keine Architekturstörung, kein suspekter Mikrokalk."),
        ("Keine suspekten Herde oder Verkalkungen nachweisbar.", "herd", R, "Keine suspekten Verkalkungen nachweisbar."), ("Mäßig dichtes Drüsenparenchym, keine Auffälligkeiten.", "herd", R, "Mäßig dichtes Drüsenparenchym."),
        ("Ansonsten unauffälliger Befund.", "herd", R, "Ansonsten unauffälliger Befund."), ("Haut und Mamillen unauffällig.", "herd", R, "Haut und Mamillen unauffällig."), ("Weder Herde noch Verkalkungen.", "herd", R, ""),
        ("Axillen beidseits frei, kein Nachweis pathologisch vergrößerter Lymphknoten.", "herd", R, "Axillen beidseits frei, kein Nachweis pathologisch vergrößerter Lymphknoten."),
        ("Insuspekte Verkalkungen beidseits.", "herd", R, "Insuspekte Verkalkungen beidseits.")):
    check(f"F „{s}“ neben {a} {'/'.join(seiten) or 'ohne Seite'}", ba.normal_kuerzen(s, [a], seiten) == soll, ba.normal_kuerzen(s, [a], seiten))

print("FEHLER:", fails)
sys.exit(1 if fails else 0)
