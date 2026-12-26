"""Gate kaiscribe-hoerfehler-rg-n1 (Georg Riegler 26.12.2026 „Wichtig ist dass du dir mein diktieren lernst!!“): persönliche Hörfehler.
 A  Liste (misheard_words.json → person.rg): jede Regel gültig, jedes Beispiel wird zum gemeinten Text, unsichere nie ersetzt
 B  richtig erkannte Sätze bleiben Wort für Wort (falsche Ersetzungen = 0)
 C  Geltung: nur rg, nie Mammo/DEXA, in der Übung zählt der Angemeldete, Schalter leer = alter Stand
 D  Befund: richtige Beschreibung statt gehörtem Satz; Prüfzeile nur im Schreibraum
 E  „So klingt dieser Arzt“ für die KI: ohne Seite/Verneinung, andere Ärzte byte-gleich; Liste wird bei Änderung neu gelesen
Aufruf: python3 tests/offline/test_hoerfehler_person.py"""
import json
import os
import pathlib
import re
import shutil
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "source_code"), str(ROOT / "tools" / "uebung")]
import ganzes_diktat as gd  # noqa: E402
import misheard as mh  # noqa: E402
import nur_befund as nb  # noqa: E402
import stt_risiko as sr  # noqa: E402
import befund_kette as BK  # noqa: E402
import wortlaut_hoeren as WH  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅ " if ok else "❌ ") + name + ("" if ok else f"  → {str(detail)[:700]}"))
    fails += 0 if ok else 1


P = json.loads((ROOT / "misheard_words.json").read_text(encoding="utf-8"))
RG = P["person"]["rg"]["rules"]
w = lambda t: mh.person_anwenden(t, "rg", P)  # noqa: E731
norm = lambda t: re.sub(r"\s+", " ", t).strip(" .").lower()  # noqa: E731

# ── A ──
kaputt = []
for r in RG:
    try:
        ok = r["mode"] in ("auto", "hint") and r["hear"] and r["mean"] and all(mh._regex(r, h) for h in r["hear"])
    except (KeyError, re.error):
        ok = False
    if not ok:
        kaputt.append(r)
check(f"A1 {len(RG)} Regeln, alle gültig (auto/hint, Muster lesbar)", RG and not kaputt, kaputt)
FAELLE = [("Mässige kargeste Steatosis hepatis.", "Mäßiggradige Steatosis hepatis."), ("mäßig gerade gefüllt", "mäßiggradig gefüllt"),
          ("gering gerade degenerative Veränderungen", "geringgradige degenerative Veränderungen"), ("Status post HTB rechts", "Status post Hüft-TEP rechts"),
          ("keiner dorsaler Fersensporn", "kleiner dorsaler Fersensporn"), ("Keringer Gelenkerguss", "Geringer Gelenkerguss"),
          ("Lockerungszeichen oder als Materialbruch", "Lockerungszeichen oder eines Materialbruchs"), ("Gefäßgips", "Gefäßclips"),
          ("Bandscheinfach L4 L5", "Bandscheibenfach L4 L5"), ("LC-Winkel 30 Grad", "LCE-Winkel 30 Grad")]
schlecht = [(a, w(a)) for a, b in FAELLE if norm(w(a)) != norm(b)]
check("A2 Beispiele aus Georgs Diktaten werden zum gemeinten Text", not schlecht, schlecht)
noch = [(r["hear"], s) for r in RG if r["mode"] == "auto" and not r.get("regex") for s in r["hear"] if norm(w(s)) == norm(s)]
check("A3 jede sichere Regel wirkt auf das, was sie gehört hat", not noch, noch)
check("A4 zweimal angewendet = einmal angewendet", all(w(w(a)) == w(a) for a, _ in FAELLE))
unsicher = ["keiner freier Erguss", "Hypostose der Wirbel", "die Loslösung beträgt"]
check("A5 Unsicheres bleibt wörtlich und wird gemeldet", all(w(t) == t and mh.person_hinweise(t, "rg", P) for t in unsicher),
      [(w(t), mh.person_hinweise(t, "rg", P)) for t in unsicher])
check("A6 Was sicher ersetzt wird, wird nicht zusätzlich gemeldet", not mh.person_hinweise("keiner dorsaler Fersensporn", "rg", P))

# ── B ──
RICHTIG = """Mäßiggradige Coxarthrose rechts. Mäßig gerade gehen kann der Patient nicht. Arthrose mäßig Grad 2. Arthrose Grad II rechts.
In keiner der beiden Aufnahmen eine Fraktur. Kein Hinweis auf Fraktur. Keine freien Gelenkkörper. Kleiner dorsaler Fersensporn.
Antelisthese L4 L5 mit 4 mm. Spondylolisthese L5 S1. Hyperostose. Geringe Fibroostose am Ansatz der Achillessehne. Gering verschmälert.
Hüft-TEP rechts regelrecht. Zustand nach Knie-TEP links. Die Harnblase gering gefüllt. Beidseits regelrecht. Rechtsseitig kleiner Erguss.
Flachbogige rechtskonvexe Skoliose. LCE-Winkel rechts 32 Grad. Kein Hinweis auf Lockerung oder Materialbruch. Gefäßclips. Glutealsehnen.
Der gerade Verlauf der Wirbelsäule. Hochgradige Stenose. Hoch stehende Patella. Mittelgradige Gonarthrose. Kargere Zeichnung.""".split("\n")
aend = [(t, w(t)) for t in RICHTIG if w(t) != t]
check("B1 richtig erkannte Sätze: 0 Änderungen", not aend, aend)
S = json.loads((ROOT / "tests/regel_register/soll_faelle.json").read_text(encoding="utf-8"))["faelle"]
solls = [f["soll"] for f in S if isinstance(f.get("soll"), str) and "semim suspects" not in f["soll"]]   # Soll kp mit altem Hörfehler
aend = [(s[max(0, i - 40):i + 60]) for s in solls for i in [next((i for i, (a, b) in enumerate(zip(s, w(s))) if a != b), None)] if i is not None]
check(f"B2 {len(solls)} fertige Soll-Befunde: 0 Änderungen", not aend, aend[:5])
seite = re.compile(r"rechts|links|beidseit|\d+|\bkeine?\b|\bohne\b", re.I)
dik = [e["text"] for f in S for e in f.get("ereignisse") or [] if e.get("art") == "diktat" and e.get("text")]
quer = [(d, w(d)) for d in dik if [x.lower() for x in seite.findall(d)] != [x.lower() for x in seite.findall(w(d))]
        and "seitig" not in w(d)]
check(f"B3 {len(dik)} Diktate: Seite, Zahl und Verneinung bleiben", not quer, quer[:3])

# ── C ──
k = nb.hoerfehler_kuerzel
check("C1 nur rg", k("rg", ["Knie links in 2 Ebenen"]) == "rg" and k("kp", ["Knie links in 2 Ebenen"]) == "" and k("", []) == "")
check("C2 Mammo und DEXA ausgenommen", not k("rg", ["Mammographie beidseits"]) and not k("rg", ["Digitale Tomosynthese"])
      and not k("rg", ["DEXA"]) and k("rg", ["DEXA", "LWS in 2 Ebenen"]) == "rg")
tok = gd.UEBUNG.set("kp")
kp_angemeldet = k("rg", ["Knie links"])
gd.UEBUNG.reset(tok)
tok = gd.UEBUNG.set("rg")
rg_angemeldet = k("kp", ["Knie links"])
gd.UEBUNG.reset(tok)
check("C3 Übung: es zählt, wer angemeldet ist", kp_angemeldet == "" and rg_angemeldet == "rg", (kp_angemeldet, rg_angemeldet))
alt = nb.regeln()["hoerfehler_person"]["kuerzel"]
nb.regeln()["hoerfehler_person"]["kuerzel"] = []
aus = k("rg", ["Knie links"])
nb.regeln()["hoerfehler_person"]["kuerzel"] = alt
check("C4 Schalter leer = aus", aus == "" and k("rg", ["Knie links"]) == "rg")

# ── D ──
F = BK.fassung(str(ROOT / "source_code"))
FUSS = {"kurz": "fuss", "text": "Fuß rechts 2 Ebenen", "appc": "", "modalitaet": "Röntgen", "seite": "rechts", "vorlage": "fuß_in_2_ebenen",
        "ohne_vorlage": False, "bekannt": True}
FUSS = next((dict(x) for f in S for x in f.get("leistungen") or [] if x.get("kurz") == "fuss" and len(f["leistungen"]) == 1), FUSS)
def bef(text, kz):  # noqa: E302
    return F.nur_befund([{"art": "diktat", "text": text}], [dict(FUSS)], None, kuerzel=kz)["text"]
a, b, c = bef("Keringer Fersensporn", "rg"), bef("geringer Fersensporn", "rg"), bef("Keringer Fersensporn", "kp")
check("D1 verhört = gleicher Befund wie richtig verstanden (rg)", a == b and "eringer Fersensporn" in a and "Keringer" not in a, (a[-300:], b[-300:]))
check("D2 kp unverändert (Wortlaut)", "Keringer" in c, c[-300:])
u = bef("keiner freier Erguss", "rg")
check("D3 unsicher: Wortlaut bleibt, keine Prüfzeile im Befund", "gemeint" not in u and "‹" not in u, u[-300:])
Z = [{"nr": 1, "zeile": 1, "text": "Keiner freier Erguss.", "original": "keiner freier Erguss", "herkunft": "diktiert"}]
r1 = [x["grund"] for x in sr.pruefen(Z, [], person="rg") if x["art"] == "hoerfehler"]
r2 = [x for x in sr.pruefen(Z, []) if x["art"] == "hoerfehler"]
check("D4 Prüfzeile im Schreibraum: gehört ‹…› – gemeint ‹…›?", len(r1) == 1 and re.search(r"gehört ‹keiner[^›]*› – gemeint ‹[^›]+›\?", r1[0], re.I)
      and not r2, (r1, r2))
wz = {"befund": "Gonarthrose", "sag": "geringgradige Gonarthrose rechts", "struktur": "Kniegelenk"}
v, v0 = (WH.verstehen(wz, "Keringer Gonarthrose rechts", (), str(ROOT / "source_code"), kuerzel=x) for x in ("rg", ""))
check("D5 Wortlautliste nutzt dieselbe Liste", "eringe" in v["diktat"] and "Keringer" not in v["diktat"] and v["paare"] and "Keringer" in v0["diktat"], (v, v0))

# ── E ──
kl = gd.klang_block(mh.person_regeln("rg", P)["paare"])
check("E1 Block „so klingt dieser Arzt“ mit Paaren, ohne Seite/Verneinung",
      "SO KLINGT DIESER ARZT" in kl and "HTB" in kl and not re.search(r"„[^“]*(?:rechts|links|keine)[^“]*“ = ", kl), kl)
check("E2 ohne Paare (kp) kein Block", gd.klang_block(mh.person_regeln("kp", P)["paare"]) == "" == gd.klang_block(()))
with tempfile.TemporaryDirectory() as tmp:
    os.makedirs(os.path.join(tmp, "ks"))
    shutil.copy(ROOT / "source_code" / "misheard.py", os.path.join(tmp, "ks", "misheard.py"))
    ziel = os.path.join(tmp, "ks", "misheard_words.json")
    def leg(version, rules):  # noqa: E302
        pathlib.Path(ziel).write_text(json.dumps({"version": version, "rules": [], "person": {"rg": {"rules": rules}}}), encoding="utf-8")
    leg("1", [{"hear": ["Xaver"], "mean": "Yps", "mode": "auto"}])
    import importlib.util
    sp = importlib.util.spec_from_file_location("mh_probe", os.path.join(tmp, "ks", "misheard.py"))
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    e1 = m.person_anwenden("Xaver", "rg")
    leg("2", [{"hear": ["Xaver"], "mean": "Zett", "mode": "auto"}, {"hear": ["("], "mean": "x", "mode": "auto", "regex": True}])
    os.utime(ziel, (1, 1))
    m._PERSON["schau"] -= 100
    e2 = m.person_anwenden("Xaver", "rg")
check("E3 neue Liste wirkt ohne Neustart; eine kaputte Regel stört nicht", (e1, e2) == ("Yps", "Zett"), (e1, e2))

print(f"\n{'OK' if not fails else f'{fails} FEHLER'} – test_hoerfehler_person")
sys.exit(1 if fails else 0)
