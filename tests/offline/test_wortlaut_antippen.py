"""Gate kaiscribe-wortlaut-antippen-n1 (Georg Riegler 25.12.2026: „Ich möchte beispielsweise fällt weg ändern.“ … „kompliziert“).

A Kettenfehler: „Streiche den CCD-Winkel“ ohne Satzrest; wörtlich diktierter Normalsatz nie im Ergebnis; kp unverändert (Schalter).
B Antippen (wortlaut_modul.aendern): umschalten, ein Satz neu, Stand bleibt, bestätigt bleibt, harter Widerspruch → Diktat gewinnt.
C Regel je Diagnose (wortlaut_regeln in der Kette): andere Grade/Seite ja; andere Diagnose/Untersuchung, verneint, kp nein;
  zweiter Befund gewinnt; Sätze nur bei gleichem Grad, Seite von heute.
D Einspielen (training_regeln): Regel + Soll-Fall; Zeilen ohne Grad/Seite = „nochmal“, bleiben erhalten; Beispielsätze.
Synthetische Daten. Aufruf: python3 tests/offline/test_wortlaut_antippen.py"""
import json
import os
import pathlib
import re
import shutil
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
for d_ in ("tools/uebung", "tools/wortlaut", "source_code"):
    sys.path.insert(0, str(ROOT / d_))
import befund_kette as BK  # noqa: E402
import training as T  # noqa: E402
import training_regeln as TR  # noqa: E402
import wortlaut_modul as WM  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else str(detail)[:1200])
    fails += (not ok)


LEER = tempfile.mkdtemp()
F = BK.fassung(str(ROOT / "source_code"))


def regeln_setzen(eintraege):
    p = os.path.join(LEER, f"g{len(os.listdir(LEER))}.json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump({"eintraege": eintraege}, f, ensure_ascii=False)
    os.environ["KAISCRIBE_GEORG_WORTLAUTE"] = p


def kette(l, diktat, k="rg", **leistung):
    st = F.nur_befund([{"art": "diktat", "text": diktat}], [dict(T.LEISTUNGEN[l], **leistung)], None, kuerzel=k)
    return st["text"], st["hinweise"]


def ergebnis(t):
    return t.split("## Ergebnis", 1)[1]


regeln_setzen([])
CCD = "Der CCD-Winkel ist im Normbereich."
FORM = "Anatomisch normale Form des Hüftgelenkes mit regelrechter Stellung des Hüftkopfes in der Pfanne."
SPALT = "Normal konfigurierte, glatte Gelenkflächen mit allseits normal weitem Gelenkspalt."
LORD = "Normale Lordose der Lendenwirbelsäule."

# ── A Kettenfehler ──
t, _h = kette("hüb", "Streiche den CCD-Winkel.")
check("A1 „Streiche den CCD-Winkel“: ganzer Satz weg, kein „Ist im Normbereich.“", "Normbereich" not in t and FORM in t, t)
t, _h = kette("hüb", "Streiche Weichteile.")
check("A2 „Streiche Weichteile“: kein Rest „Unauffällige.“", "Unauffällige" not in t.split("## Ergebnis")[0], t)
t, _h = kette("knie", "Streiche periartikuläre.")
check("A3 Teil einer Aufzählung: der sinnvolle Rest bleibt", "Verkalkungen." in t, t)
t, _h = kette("hüb", "Streiche den CCD-Winkel.", "kp")
check("A4 kp unverändert (Schalter wortlaut_antippen nur rg)", "Ist im Normbereich." in t, t)
for l in ("lws", "bws"):
    t, _h = kette(l, "Flachbogig rechtskonvexe Skoliose. Harmonische Kyphose der Brustwirbelsäule.")
    check(f"A5 {l}: dazudiktierter Normalsatz im Befund, nicht im Ergebnis",
          "Harmonische Kyphose der Brustwirbelsäule." in t.split("## Ergebnis")[0] and "Kyphose" not in ergebnis(t) and "Skoliose" in ergebnis(t), t)
t, _h = kette("bws", "Verstärkte Kyphose der Brustwirbelsäule.")
check("A6 echte Diagnose „Verstärkte Kyphose“ bleibt im Ergebnis", "Verstärkte Kyphose" in ergebnis(t), t)
t, _h = kette("hüb", "Zustand nach Hüft-Totalendoprothese rechts.")
check("A7 „Zustand nach …“ bleibt im Ergebnis", "Zustand nach Hüft-Totalendoprothese" in ergebnis(t), t)


# ── B Antippen ──
class Dienst:
    def __init__(self):
        self.basis = tempfile.mkdtemp()

    def manifest(self):
        return None

    def ks_quelle(self, version=None):
        return str(ROOT / "source_code"), "prog"


D = Dienst()
COX, SKO = "hüfte/becken|hüftgelenk|coxarthrose", "lws|wirbelsäule|skoliose"


def diktieren(key, text):
    e = WM.befund(D, "rg", key, text, {})
    WM.speichern(D, "rg", key, dict(e, diktat=text, roh=text, blatt="Test"))
    return e


def gesp(key):
    return WM.stand_lesen(D.basis, "rg")["zeilen"][key]


def sicht(key):
    return WM.stand_kurz(D, "rg", WM.stand_lesen(D.basis, "rg"))[key]


def weg(key):
    return [n["satz"] for n in sicht(key)["normal"] if n["weg"]]


e = diktieren(COX, "Mäßiggradige Coxarthrose rechts.")
check("B1 Normalsätze einzeln mit Stand", len(e["normal"]) == 7 and FORM in e["normal_weg"] and CCD not in e["normal_weg"], e["normal"])
r = WM.aendern(D, "rg", COX, {"satz": FORM, "soll": "bleibt"})
check("B2 „fällt weg“ antippen → bleibt, an der Stelle der Vorlage", r[1] == "" and FORM not in weg(COX)
      and gesp(COX)["text"].index(FORM) < gesp(COX)["text"].index(CCD), gesp(COX)["text"])
r = WM.aendern(D, "rg", COX, {"satz": CCD, "soll": "weg"})
check("B3 „bleibt“ antippen → fällt weg; Zeile nicht bestätigt", CCD in weg(COX) and not gesp(COX)["bestaetigt"], weg(COX))
r = WM.aendern(D, "rg", COX, {"satz": SPALT, "soll": "bleibt"})
check("B4 harter Widerspruch: „Gelenkspalt normal weit“ neben Coxarthrose bleibt draußen", "Passt nicht" in r[1] and SPALT in weg(COX)
      and SPALT not in (gesp(COX).get("wahl") or {}).get("bleibt", []), r)
alt = sicht(COX)["b"][0]
vor = gesp(COX)
NEU = "Mäßiggradig verschmälerter Gelenkspalt mit Osteophyten."
WM.aendern(D, "rg", COX, {"teil": "B", "alt": alt, "neu": "mäßiggradig verschmälerter Gelenkspalt mit Osteophyten", "roh": "x"})
n_ = gesp(COX)
check("B5 ein Satz neu diktiert → nur dieser ersetzt", n_["text"] == vor["text"].replace(alt, NEU) and n_["beschreibung"] == NEU
      and n_["ergebnis"] == vor["ergebnis"], n_["text"])
WM.aendern(D, "rg", COX, {"teil": "B", "alt": NEU, "neu": NEU, "roh": "x"})
check("B6 derselbe Satz nochmal: ein Eintrag, ursprünglicher Kettensatz gemerkt", [s["alt"] for s in gesp(COX)["saetze"]] == [alt], gesp(COX)["saetze"])
check("B7 unbekannter Satz → nichts geändert", WM.aendern(D, "rg", COX, {"teil": "B", "alt": "Gibt es nicht.", "neu": "x"}) is None
      and WM.aendern(D, "rg", COX, {"satz": "Gibt es nicht.", "soll": "weg"}) is None)
WM.bestaetigen(D.basis, "rg", COX)
WM.aendern(D, "rg", COX, {"satz": "Unauffällige Weichteile.", "soll": "weg"})
check("B8 grüne Zeile bleibt beim Ändern grün, letzter Stand gilt", gesp(COX)["bestaetigt"] and "Unauffällige Weichteile." in weg(COX))
WM.aendern(D, "rg", COX, {"satz": "Unauffällige Weichteile.", "soll": "bleibt"})
check("B9 zurückgetippt = keine Wahl mehr", all("Weichteile" not in s for x in gesp(COX)["wahl"].values() for s in x), gesp(COX)["wahl"])
vor = gesp(COX)
r = WM.aendern(D, "rg", COX, {"teil": "B", "alt": vor["beschreibung"].split(". ")[0].rstrip(".") + ".", "neu": "Übernimm hier die Beschreibung.", "roh": "x"})
r2 = WM.aendern(D, "rg", COX, {"teil": "N", "alt": CCD, "neu": "übernimm hier die Beschreibung der Coxarthrose", "roh": "x"})
check("B15 gesprochene Anweisung wird nie als Satz gespeichert", all("Anweisung" in y[1] for y in (r, r2)) and gesp(COX) == vor, (r, r2))
w_cox = json.loads(json.dumps(gesp(COX)))
diktieren(COX, "Geringgradige Coxarthrose links.")
check("B10 Zeile neu diktiert: Wahl gilt weiter, Zeile wieder offen", FORM not in weg(COX) and CCD in weg(COX) and not gesp(COX)["bestaetigt"], weg(COX))
erg_kn = diktieren("knie|kniegelenk|gelenkserguss", "Geringgradiger Gelenkerguss im Kniegelenk rechts.")
check("B11 „Ansonsten unauffällige Weichteile.“ = bleibt (eingeschränkt), keine Beschreibung", "Ansonsten" not in erg_kn["beschreibung"]
      and [n["als"] for n in erg_kn["normal"] if n["als"]] == ["Ansonsten unauffällige Weichteile."], erg_kn["normal"])
d = WM.stand_lesen(D.basis, "rg")
d["zeilen"][SKO] = {"diktat": "Flachbogige konvexe Skoliose.", "beschreibung": "Flachbogige konvexe Skoliose.", "ergebnis": "Flachbogige konvexe Skoliose.",
                    "text": kette("lws", "Flachbogige konvexe Skoliose.")[0], "normal_weg": [LORD], "bestaetigt": True, "zeit": "2026-12-25T19:00:00"}
WM._stand_schreiben(D.basis, "rg", d)
s = sicht(SKO)
check("B12 alte bestätigte Zeile: erhalten, „Seite fehlt“, Sätze antippbar", s["bestaetigt"] and s["fehlt"] == ["Seite"] and s["b"] and LORD in weg(SKO)
      and gesp(SKO) == d["zeilen"][SKO], s)
WM.aendern(D, "rg", SKO, {"satz": LORD, "soll": "bleibt"})
check("B13 alte Zeile änderbar", LORD not in weg(SKO) and gesp(SKO)["bestaetigt"], weg(SKO))
z_cox = WM.zeile(COX)
check("B14 Grad/Seite fehlen erkannt", WM.fehlt(z_cox, "Coxarthrose.") == ["Grad", "Seite"] and WM.fehlt(z_cox, "Mäßige Coxarthrose links") == []
      and WM.fehlt(WM.zeile(SKO), "Flachbogig linkskonvexe Skoliose.") == [])


# ── C Regel je Diagnose in der Kette ──
def eintrag(e_, key, l, kuerzel="rg"):
    z = WM.zeile(key)
    r_ = TR.regel(F, T.LEISTUNGEN[l], kuerzel, e_, {"diktat": e_["diktat"], "befund": z["befund"], "struktur": z["struktur"]})
    return {"id": f"wl-{kuerzel}-{l}", "aktiv": True, "kuerzel": kuerzel, "datum": "2026-12-25", "region": z["region"], "befund": z["befund"],
            "diktat": e_["diktat"], "regel": r_}


reg_cox, reg_sko = eintrag(w_cox, COX, "hüb"), eintrag(gesp(SKO), SKO, "lws")
check("C0 Regel: Diagnose ohne Grad/Seite", reg_cox["regel"]["kern"] == ["coxarthros"] and reg_sko["regel"]["kern"] == ["skolios"]
      and reg_cox["regel"]["bleibt"] == [FORM] and reg_cox["regel"]["weg"] == [CCD], (reg_cox["regel"], reg_sko["regel"]))
ohne = {x: kette(*x) for x in [("hüb", "Fraktur des Schenkelhalses rechts."), ("knie", "Mäßiggradige Gonarthrose rechts."),
                               ("hüb", "Keine Coxarthrose."), ("becken", "Mäßiggradige Coxarthrose rechts."), ("bws", "Flachbogig rechtskonvexe Skoliose.")]}
kp_vor = kette("hüb", "Mäßiggradige Coxarthrose rechts.", "kp")
regeln_setzen([reg_cox, reg_sko, dict(reg_cox, id="wl-kp-hüb", kuerzel="kp")])
for g in ("Geringgradige", "Mäßiggradige", "Hochgradige"):
    for seite in ("rechts", "links"):
        t, h = kette("hüb", f"{g} Coxarthrose {seite}.", seite=seite, text=f"Hüfte {seite}")
        check(f"C1 {g} Coxarthrose {seite}: Wahl gilt, Seite/Grad von heute, kein Hinweis", FORM in t and CCD not in t and SPALT not in t
              and f"{g} Coxarthrose {seite}" in t and ("rechts" if seite == "links" else "links") not in t and h == [], (t, h))
        check(f"C2 {g}: neu diktierter Satz nur beim gleichen Grad", (NEU in t) == (g == "Mäßiggradige"), t)
t, h = kette("lws", "S-förmige Skoliose. Mäßiggradige Osteochondrose L4/L5.")
check("C3 Skoliose + weiterer Befund: Lordose bleibt, Osteochondrose nimmt ihre Normalsätze heraus", LORD in t and "Normale Weite der Zwischenwirbelräume" not in t, t)
t, h = kette("lws", "Flachbogig rechtskonvexe Skoliose. Aufgehobene Lordose.")
check("C4 anderer Befund widerspricht dem behaltenen Satz → Diktat gewinnt", LORD not in t, t)
t, h = kette("lws", "Flachbogig rechtskonvexe Skoliose. Steilstellung der LWS.")
check("C5 Steilstellung + Skoliose → „Normale Lordose“ fällt", LORD not in t, t)
check("C6 andere Diagnose / Untersuchung / verneint: Zeichen für Zeichen wie vorher", all(kette(*x) == v for x, v in ohne.items()),
      [x for x, v in ohne.items() if kette(*x) != v])
check("C7 kp: Regel wirkt nicht (Schalter aus)", kette("hüb", "Mäßiggradige Coxarthrose rechts.", "kp") == kp_vor)
t, h = kette("hüb", "Mäßiggradige Coxarthrose rechts. Der CCD-Winkel ist im Normbereich.")
check("C8 selbst diktierter Normalsatz fällt nie durch eine Regel", CCD in t, t)

import wortlaut_regeln as WR  # noqa: E402
check("C9 neuer Satz: Seite kommt von heute", WR.satz_uebertragen("Skoliose rechtskonvex.", "Rechtskonvexe Seitausbiegung.", "Skoliose linkskonvex.",
                                                                    "Skoliose linkskonvex.") == "Linkskonvexe Seitausbiegung.")
check("C10 neuer Satz: Grad/Zahl/neuer Befund nie aus dem Übungsdiktat",
      WR.satz_uebertragen("Coxarthrose.", "Hochgradige Verschmälerung.", "Coxarthrose.", "Coxarthrose.") is None
      and WR.satz_uebertragen("Coxarthrose.", "Verschmälerung auf 2 mm.", "Coxarthrose.", "Coxarthrose.") is None
      and WR.satz_uebertragen("Coxarthrose.", "Verschmälerung mit Fraktur.", "Coxarthrose.", "Coxarthrose.") is None
      and WR.satz_uebertragen("Coxarthrose.", "Verschmälerung rechts.", "Coxarthrose.", "Coxarthrose.") is None)

# ── D Einspielen ──
regeln_setzen([])
with tempfile.TemporaryDirectory() as td:
    vorher = {}
    for n, z in (("GEORG", "g.json"), ("SOLL", "s.json"), ("REGISTER", "r.json")):
        vorher[n] = getattr(TR, n)
        shutil.copy(vorher[n], os.path.join(td, z))
        setattr(TR, n, os.path.join(td, z))
    # Kopie ohne die schon eingespielten Wortlaute, damit nur die Test-Zeile zählt
    for p, feld, weg in ((TR.GEORG, "eintraege", lambda x: True), (TR.SOLL, "faelle", lambda x: x["id"].startswith("WL-")),
                         (TR.REGISTER, "regeln", lambda x: x["id"] == "wortlaut-training-georg")):
        with open(p, encoding="utf-8") as fh:
            d = json.load(fh)
        d[feld] = [x for x in d[feld] if not weg(x)]
        with open(p, "w", encoding="utf-8") as fh:
            json.dump(d, fh, ensure_ascii=False)
    os.environ["KAISCRIBE_GEORG_WORTLAUTE"] = TR.GEORG
    ein = [{"kuerzel": "rg", "key": COX, "zeile": WM.zeile(COX), "e": w_cox}]
    zz = TR.uebernehmen(ein)
    g = json.load(open(TR.GEORG, encoding="utf-8"))["eintraege"]
    sf = [f for f in json.load(open(TR.SOLL, encoding="utf-8"))["faelle"] if f["id"].startswith("WL-")]
    check("D1 bestätigte Zeile → aktive Regel + Soll-Fall mit der Wahl", zz["soll"] == 1 and g[-1]["aktiv"] and g[-1]["regel"]["bleibt"] == [FORM]
          and FORM in sf[-1]["soll"] and CCD not in sf[-1]["soll"], (zz, g[-1].get("aus_grund")))
    check("D2 zweiter Lauf ohne Änderung: nichts neu", TR.uebernehmen(ein)["geaendert"] == 0)
    import soll_faelle as SF  # noqa: E402
    with F._eingesetzt():
        import normalgeruest as ng  # noqa: E402
        wid = ng.normalsatz_widersprueche(sf[-1]["soll"])
    check("D3 Gate Normalsatz-Widerspruch kennt die Entscheidung des Arztes",
          SF.normalsatz_gate([dict(sf[-1], ist={"text": sf[-1]["soll"]})]) == [] and wid, wid)
    for n, q in vorher.items():
        setattr(TR, n, q)
os.environ.pop("KAISCRIBE_GEORG_WORTLAUTE")
st = {"rg": {COX: {"diktat": "Coxarthrose.", "bestaetigt": True}, SKO: {"diktat": "Flachbogig rechtskonvexe Skoliose.", "bestaetigt": True}}}
check("D4 „nochmal“-Zeile (ohne Grad/Seite) wird noch keine Regel", [r["key"] for r in T.regel_eintraege(st)] == [SKO])
zeilen = [z for b in WM.liste()["blaetter"] for z in b["zeilen"]]
schlecht = [z["key"] for z in zeilen if not z.get("sag") or re.search(r"[<>{}⟨⟩⟦⟧\[\]…]", z["sag"]) or WM.fehlt(z, z["sag"])]
check(f"D5 alle {len(zeilen)} Zeilen: fertiger Beispielsatz mit Grad und Seite, ohne Platzhalter", not schlecht, schlecht[:5])
check("D6 Beispiel wie im Auftrag", WM.zeile(COX)["sag"] == "Mäßiggradige Coxarthrose rechts.", WM.zeile(COX)["sag"])
check("D7 neues Modul im EXE-Bündel", "--hidden-import=wortlaut_regeln" in (ROOT / ".github/workflows/build-exe.yml").read_text(encoding="utf-8"))

print("\n" + ("ALLE GRÜN" if not fails else f"{fails} ROT"))
sys.exit(1 if fails else 0)
