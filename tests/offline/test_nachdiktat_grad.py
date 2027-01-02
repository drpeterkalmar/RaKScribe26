"""Gate kaiscribe-nachdiktat-grad-n1 (Georg Riegler 02.01.2027 „Ja so machen“): ändert ein Diktat in einem Befund aus der Vidierliste den Grad
einer Diagnose im Ergebnis, folgt der Grad ihrer Beschreibung im Befund. Die Wortlaute stehen als Soll-Fälle ND-GRAD-…; hier: viele
Diagnosen × Grade × Diktatwege (nur Gradwörter und Hauswortlaute ändern sich, Zahlen und Seiten nie, „Rückgängig“ holt alles zurück), von
Hand getippt = nur Hinweis, Schalter, kp, EXE-Sitzung = Übung. Erfundene Texte, kein Modell. Aufruf: python3 tests/offline/test_nachdiktat_grad.py"""
import copy
import json
import os
import pathlib
import re
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools" / "uebung")]
import befund_kette as BK  # noqa: E402
import soll_faelle as S  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅ " if ok else "❌ ") + name + ("" if ok else f"  → {str(detail)[:1500]}"))
    fails += (not ok)


F = BK.fassung(str(ROOT / "source_code"))
SOLL = {f["id"]: f for f in S.faelle_lesen()}
KNIE = SOLL["ND-GRAD-ERSETZEN"]


def fall(text, leistung="Kniegelenk re. 2 Ebenen", mod="Röntgen", seite="rechts"):
    return dict(KNIE, leistungen=[dict(KNIE["leistungen"][0], text=leistung, modalitaet=mod, seite=seite, vorlage=None, ohne_vorlage=True)],
                bestand={"text": text, "datum": "2026-12-28"})


def lauf(fa, ev, basis="", kz="rg", ue="rg"):
    return F.nur_befund(ev, [dict(x) for x in fa["leistungen"]], None, kuerzel=kz, uebung=ue, bestand=dict(S.bestand_feld(fa)), basis=basis)


def dik(*t):
    return [{"art": "diktat", "text": x} for x in t]


# ── A Diagnosen × Grade × Diktatwege ──
GRAD = {1: "geringgradige", 2: "mäßiggradige", 3: "hochgradige"}
KURZ = {1: "geringe", 2: "mäßige", 3: "hochgradige"}
WORT = re.compile(r"(?i)(?:geringgradig|mäßiggradig|hochgradig|gering|mäßig)(?:e[rsnm]?)?")
PROBEN = (   # (Überschrift, Beschreibung mit {}, übriger Befund, Diagnose ohne Grad, übriges Ergebnis, Leistung, Art, Seite)
    ("Röntgen des Kniegelenks rechts in 2 Ebenen", "{} Gelenksspaltverschmälerung medial", "Mäßiger Gelenkserguss, 8 mm.", "Gonarthrose medial", "Mäßiger Gelenkserguss.", "Kniegelenk re.", "Röntgen", "rechts"),
    ("Röntgen des Kniegelenks links", "{} Gelenkspaltverschmälerung femorotibial", "Femoropatellar geringe Osteophyten.", "Gonarthrose links", "Geringe Femoropatellararthrose.", "Kniegelenk li.", "Röntgen", "links"),
    ("Röntgen des Hüftgelenks rechts", "{} Gelenksspaltverschmälerung", "CCD-Winkel 128°. Geringe Verkalkung am Trochanter.", "Coxarthrose", "Geringe Verkalkung am Trochanter major.", "Hüftgelenk re.", "Röntgen", "rechts"),
    ("Röntgen der Lendenwirbelsäule", "{} Verschmälerung des Intervertebralraums L4/5", "Mäßige Verschmälerung des Intervertebralraums L5/S1 auf 3,5 mm.", "Osteochondrose L4/5", "Mäßige Osteochondrose L5/S1.", "LWS", "Röntgen", None),
    ("Röntgen der Hand rechts", "{} Gelenkspaltverschmälerung am Daumensattelgelenk", "Geringe Gelenkspaltverschmälerung STT.", "Rhizarthrose", "Geringe STT-Arthrose.", "Hand re.", "Röntgen", "rechts"),
    ("Sonographie des Oberbauchs", "{} Steatosis der Leber", "Mäßige Ektasie des Nierenbeckens rechts, 14 mm.", "Steatosis hepatis", "Mäßige Ektasie des Nierenbeckens rechts.", "Oberbauch", "Sonographie", None),
)
n = soll_n = 0
for titel, bes, rest, diag, erg2, leist, mod, seite in PROBEN:
    for a in GRAD:
        for b in GRAD:
            if a == b:
                continue
            form = GRAD if a == 3 else KURZ              # „hochgradige“ → „geringgradige“, „mäßige“ → „geringe“ (Form des alten Wortes)
            g = lambda s, t: t.format(form[s][:1].upper() + form[s][1:])   # noqa: E731
            dx = lambda s: f"{GRAD[s][:1].upper() + GRAD[s][1:]} {diag}"   # noqa: E731
            text = f"{titel}\n\n{g(a, bes)}. {rest}\n\nErgebnis:\n1. {dx(a)}.\n2. {erg2}"
            fa = fall(text, leist, mod, seite)
            t0 = lauf(fa, [])["text"]
            ziel = t0.replace(g(a, bes), g(b, bes), 1).replace(dx(a), dx(b), 1)
            i = t0.index("1. " + dx(a)) + 3
            for weg, ev in (("Ersetze", dik(f"Ersetze {GRAD[a]} {diag} durch {GRAD[b]} {diag}.")), ("Punkt", dik(f"Korrigiere Punkt 1: {dx(b)}.")),
                            ("Markierung", [{"art": "ersetzen", "alt": dx(a), "nr": 0, "text": dx(b) + "."}]),
                            ("Cursor", [{"art": "cursor", "text": f"Korrigiere {GRAD[b][:-1]}.", "pos": i + len(GRAD[a]) + 3, "gesehen": t0}])):
                soll_n += 1
                st = lauf(fa, ev)
                zu = lauf(fa, ev + dik("Rückgängig."))
                ok = (st["text"] == ziel and zu["text"] == t0 and WORT.sub("#", st["text"]).lower() == WORT.sub("#", t0).lower()
                      and re.findall(r"\d+", st["text"]) == re.findall(r"\d+", t0)
                      and sum(h.startswith("Im Befund mitgeändert: ") for h in st["hinweise"]) == 1
                      and not any("mitgeändert" in h or "unverändert" in h for h in zu["hinweise"])
                      and F.nachdiktat_eol(st["nachdiktat"], st["text"])["aktion"] == "korrektur")
                if weg == "Cursor":
                    ok = ok and st["text"][:st["cursor"]["pos"]].endswith(dx(b) + ".")
                n += ok
                if not ok:
                    check(f"A {diag} {a}→{b} {weg}", False, (st["text"], st["hinweise"], st.get("cursor")))
check(f"A {n} Proben: nur Gradwörter ändern sich, ein Schritt zurück holt beides", n == soll_n, f"{n} von {soll_n}")

# ── B Cursor bleibt an seinen Wörtern, auch wenn sich davor der Befund mitändert ──
T = lauf(KNIE, [])["text"]
for wo in ("Mäßige", "Kein Gelenkserguss", "Weichteile", "Verkalkung"):
    st = lauf(KNIE, [{"art": "cursor", "text": KNIE["ereignisse"][0]["text"], "pos": T.index(wo), "gesehen": T}])
    check(f"B Cursor vor „{wo}“ bleibt", st["text"][st["cursor"]["pos"]:].startswith(wo if wo != "Mäßige" else "Geringe"), st["text"][st["cursor"]["pos"]:][:60])

# ── C von Hand getippt: nur Hinweis, kein Zeichen anders ──
E, B = "Grad im Ergebnis geändert – Beschreibung „Mäßige Gelenksspaltverschmälerung medial.“ steht unverändert im Befund", \
    "Grad im Befund geändert – „Mäßiggradige Gonarthrose medial.“ steht unverändert im Ergebnis"
hand_e, hand_b = T.replace("Mäßiggradige", "Geringgradige"), T.replace("Mäßige Gelenk", "Geringe Gelenk")
for name, feld, h in (("Ergebnis", hand_e, E), ("Befund", hand_b, B), ("beides", hand_e.replace("Mäßige Gelenk", "Geringe Gelenk"), ""),
                      ("anderes", T.replace("Weichteile unauffällig", "Weichteile zart"), "")):
    st = lauf(KNIE, [], basis=feld)
    check(f"C von Hand im {name}", st["text"] == feld and [x for x in st["hinweise"] if x.startswith("Grad im")] == ([h] if h else []), (st["text"], st["hinweise"]))
st = lauf(KNIE, dik("Ersetze Quadrizepssehne durch Patellarsehne."), basis=hand_e)
check("C danach diktiert: getippter Grad ändert den Befund weiter nicht", st["text"] == hand_e.replace("Quadrizeps", "Patellar") and E in st["hinweise"], st["hinweise"])
st = lauf(KNIE, dik("Ersetze geringgradige Gonarthrose durch hochgradige Gonarthrose."), basis=hand_e)
check("C getippt, dann anderer Grad diktiert: Beschreibung hatte den getippten Grad nicht → nichts ändern", "Mäßige Gelenk" in st["text"] and "⚠" in st["text"], st["text"])

# ── D Wortlaut des neuen Grades aus georg_wortlaute.json ──
eintrag = lambda i, d, b: {"id": i, "aktiv": True, "kuerzel": "rg", "struktur": "Kniegelenk", "leistung": {"text": "Kniegelenk re. 2 Ebenen"},   # noqa: E731
                           "diktat": d, "beschreibung": b, "ergebnis": d + ".", "abschnitte": []}
with tempfile.TemporaryDirectory() as td:
    p = os.path.join(td, "georg_wortlaute.json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump({"eintraege": [eintrag("t1", "Mäßiggradige Gonarthrose rechts", "Mäßiggradige Testverschmälerung. Zusatz bleibt."),
                                 eintrag("t2", "Hochgradige Gonarthrose rechts", "Ausgeprägte Testverschmälerung bis auf den Knochen.")]}, f, ensure_ascii=False)
    os.environ["KAISCRIBE_GEORG_WORTLAUTE"] = p
    try:
        fa = fall("Röntgen des Kniegelenks rechts\n\nMäßiggradige Testverschmälerung. Zusatz bleibt.\n\nErgebnis:\nMäßiggradige Gonarthrose rechts.")
        t0 = lauf(fa, [])["text"]
        st = lauf(fa, dik("Ersetze mäßiggradige Gonarthrose durch hochgradige Gonarthrose."))
        check("D sein Satz des neuen Grades", "Ausgeprägte Testverschmälerung bis auf den Knochen. Zusatz bleibt." in st["text"], st["text"])
        st = lauf(fa, dik("Ersetze mäßiggradige Gonarthrose durch geringgradige Gonarthrose."))
        check("D kein Satz für diesen Grad: nur das Gradwort", "Geringgradige Testverschmälerung. Zusatz bleibt." in st["text"], st["text"])
    finally:
        os.environ.pop("KAISCRIBE_GEORG_WORTLAUTE")

# ── E kp: wie ohne Feld „bestand“; Knochendichte unberührt ──
for ev in ([], KNIE["ereignisse"]):
    ohne = F.nur_befund(ev, [dict(x) for x in KNIE["leistungen"]], None, kuerzel="kp", uebung="kp")
    check(f"E kp unverändert ({len(ev)} Diktat)", lauf(KNIE, ev, kz="kp", ue="kp") == ohne)

with F._eingesetzt():
    import cas_auftrag as ca  # noqa: E402
    import nachdiktat as nd  # noqa: E402
    import nb_sitzung as nbs  # noqa: E402
    import nur_befund as nb  # noqa: E402

    # ── F EXE-Sitzung = Übung ──
    nb.gd.UEBUNG.set(False)
    nd.AN_ORDI = ["rg"]

    def sitzung(fa):
        leist, b = ca.mit_bestand(copy.deepcopy(fa["leistungen"]), S.bestand_feld(fa), "rg", False)
        g = F._normal(leist, None, None, "rg", nur_befund=True)[1]
        s = nbs.Sitzung(g.intern, F.templates, leistungen=leist, kuerzel="rg", bestand=b, neu={"intern": g.intern, "cas": None, "ibl_saetze": [], "leistungen": leist})
        s.start()
        return s
    try:
        for i, fa in SOLL.items():
            if not i.startswith("ND-GRAD-") or "STEATOSE" in i or fa.get("basis"):       # ohne Gerüst bzw. von Hand (siehe unten)
                continue
            s = sitzung(fa)
            for e in fa["ereignisse"]:
                s.ereignis(dict(e), s.stand.text)
            hin = " | ".join(s.stand.hinweise)
            check(f"F EXE = Soll: {i}", S.norm(s.stand.text) == S.norm(fa["soll"]) and all(h in hin for h in fa.get("soll_hinweise") or []), (s.stand.text, hin))
        s = sitzung(KNIE)
        zeilen = lambda feld: [z["teile"][0] for z in nbs.unten(s.stand, feld) if z["typ"] == "hinweis" and str(z["teile"][0]).startswith("Grad im")]   # noqa: E731
        check("F EXE: beim Tippen steht der Hinweis unten, zurückgetippt ist er weg", zeilen(hand_e) == [E] and zeilen(hand_b) == [B] and zeilen(T) == [], (zeilen(hand_e), zeilen(hand_b)))
        nb.gd.funktionen_sperren("rg", ["nachdiktat_grad"])
        s = sitzung(KNIE)
        s.ereignis(dict(KNIE["ereignisse"][0]), s.stand.text)
        check("F Rückweg-Datei „aus“: wie vorher, rote Prüfzeile", s.stand.text == hand_e + "\n\n⚠ Prüfen: " + E, s.stand.text)
    finally:
        nb.gd.funktionen_sperren("rg", [])
        nd.AN_ORDI = []

print(f"\n{'ALLE GRÜN' if not fails else f'{fails} ROT'}")
sys.exit(1 if fails else 0)
