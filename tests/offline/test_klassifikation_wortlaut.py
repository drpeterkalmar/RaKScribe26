"""Gate kaiscribe-gelerntes-einbauen-n1 (Georg Riegler 26.12.2026 „Du sollst es schon in Kaiscribe einbauen. Das ist ja der
Sinn dahinter.“): diktierte Klassifikation/Krankheitsbild → Befund = Definition des Typs, Ergebnis = Diagnose + Typ + Seite.

A Daten: jeder Eintrag vollständig, jede Beschreibung ohne Lehrtext (Therapie, Ursache, „typisch“ …).
B Je Eintrag ein Diktat, das trifft; der Typ steht so im Ergebnis, wie er diktiert wurde.
C Gegenproben je Eintrag: falsche Region, Verneinung, Verdacht; je Eintrag mit Typen: ohne Typ → wie diktiert.
D Schalter: rg an, kp aus, Übung = angemeldeter Arzt, Mammo/DEXA nie.
E Ganzes Diktat: Beschreibung ersetzt den KI-Satz, bleibt beim zweiten Mal gleich, fehlende Diagnose wird gemeldet.
F Eigennamen: Hörvarianten eindeutig ersetzt, Alltagswörter bleiben.
Synthetische Daten. Aufruf: python3 tests/offline/test_klassifikation_wortlaut.py"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "source_code"))
import ganzes_diktat as gd  # noqa: E402
import misheard as mh  # noqa: E402
import nur_befund as nb  # noqa: E402
import satz_bibliothek as sb  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else str(detail)[:1500])
    fails += (not ok)


KL = json.loads((ROOT / "satz_bibliothek.json").read_text(encoding="utf-8"))["klassifikationen"]
JE = {e["id"]: e for e in KL}

# ── A ──
check("A: Einträge vorhanden, Nummern eindeutig", len(KL) >= 40 and len(JE) == len(KL), len(KL))
LEHR = re.compile(r"therap|operat|\bop\b|ursach|typisch|häufig|meist|prognos|instabil(?!ität\.)|verdacht|empf|kontroll|klinisch|cave|z\. ?b\.", re.I)
schlecht = [(e["id"], t, b) for e in KL for t, b in e["befund"].items() if LEHR.search(b) or not b.strip()]
check("A: keine Beschreibung mit Lehrtext", not schlecht, schlecht)
check("A: jede Beschreibung mit Quelle", all(e.get("quelle") and e.get("lehrbuch") for e in KL))

# ── B ── (Abschnitt, Diktat, erwartet im Ergebnis)
H, S, HG, K, L, B, F = ("Hüftgelenk rechts in 2 Ebenen", "Sprunggelenk rechts in 2 Ebenen", "Handgelenk rechts in 2 Ebenen",
                        "Kniegelenk rechts in 2 Ebenen", "Lendenwirbelsäule in 2 Ebenen", "Beckenübersicht stehend", "Fuß rechts in 2 Ebenen")
M, SB, G = "Sonographie der dorsalen Oberschenkelmuskulatur rechts", "Steißbein in 2 Ebenen", "Röntgen Gesichtsschädel"
SATZ = {
    "pipkin": (H, "Pipkin 2.", "Pipkin II"), "garden": (H, "Schenkelhalsfraktur Garden 3.", "Garden III"),
    "femurhals-subkapital": (H, "Subkapitale Schenkelhalsfraktur.", "ubkapitale"),
    "femurhals-transzervikal": (H, "Transzervikale Schenkelhalsfraktur.", "ranszervikale"),
    "femurhals-basiszervikal": (H, "Basiszervikale Schenkelhalsfraktur.", "asiszervikale"),
    "pertrochantaer": (H, "Pertrochantäre Femurfraktur.", "Pertrochantäre"),
    "intertrochantaer": (H, "Intertrochantäre Femurfraktur.", "Intertrochantäre"),
    "fai-cam": (H, "Cam-Impingement.", "Cam"), "fai-pincer": (H, "Pincer-Impingement.", "Pincer"),
    "fai-mixed": (H, "Mixed-Impingement.", "Mixed"), "sufe": (H, "Epiphysiolysis capitis femoris.", "Epiphysiolysis"),
    "judet-hinterwand": (B, "Acetabulumfraktur der hinteren Wand rechts.", "hinteren Wand"),
    "judet-vorderwand": (B, "Acetabulumfraktur der vorderen Wand rechts.", "vorderen Wand"),
    "judet-hinterer-pfeiler": (B, "Acetabulumfraktur des hinteren Pfeilers rechts.", "hinteren Pfeiler"),
    "judet-vorderer-pfeiler": (B, "Acetabulumfraktur des vorderen Pfeilers rechts.", "vorderen Pfeiler"),
    "judet-quer": (B, "Quere Acetabulumfraktur rechts.", "uere Acetabulumfraktur"),
    "sakrumfraktur": (B, "Sakrumfraktur links.", "Sakrumfraktur"),
    "steissbein": (SB, "Steißbein Typ 3 nach Postacchini.", "Typ III"),
    "colles": (HG, "Colles-Fraktur.", "Colles"), "smith": (HG, "Smith-Fraktur.", "Smith"),
    "chauffeur": (HG, "Chauffeur-Fraktur.", "Chauffeur"), "die-punch": (HG, "Die-Punch-Fraktur.", "Punch"),
    "torus": (HG, "Torusfraktur des distalen Radius.", "Torus"), "lichtman": (HG, "Lichtman 2.", "Stadium II nach Lichtman"),
    "slac": (HG, "SLAC-Wrist Stadium 2.", "Stadium II"), "snac": (HG, "SNAC-Wrist Stadium 1.", "Stadium I"),
    "segond": (K, "Segond-Fraktur.", "Segond"), "eminentia": (K, "Ausriss der Eminentia intercondylaris.", "Eminentia"),
    "lipohaemarthros": (K, "Lipohämarthros.", "Lipohämarthros"), "pellegrini": (K, "Pellegrini-Stieda-Schatten.", "Pellegrini"),
    "patella-bipartita": (K, "Patella bipartita.", "bipartita"), "patella-tripartita": (K, "Patella tripartita.", "tripartita"),
    "patella-alta": (K, "Patella alta.", "alta"), "patella-baja": (K, "Patella baja.", "baja"),
    "le-fort": (G, "Le Fort 2.", "Le Fort II"), "meyerding": (L, "Anterolisthese L4/L5 Meyerding Grad 1.", "Meyerding Grad I"),
    "listhese-grad": (L, "Anterolisthese L4/L5 Grad 2.", "Grad II"), "baastrup": (L, "Morbus Baastrup L4/L5.", "Baastrup"),
    "weber": (S, "Weber B.", "Weber B"), "salter-harris": (S, "Distale Tibiafraktur Salter-Harris 2.", "Salter-Harris II"),
    "berndt-harty": (S, "Osteochondrale Läsion des Talus Stadium 3 nach Berndt und Harty.", "Stadium III"),
    "freiberg": (F, "Köhler-Freiberg Stadium 2 des MTP-Gelenkes 2.", "Köhler-Freiberg II"),
    "bamic": (M, "2b Verletzung des M. biceps femoris nach BAMIC.", "Verletzung des M. biceps femoris"),
}
AB, MG, UG = "Abdomen leer stehend", "Magenröntgen", "Intravenöse Urographie"
SATZ.update({
    "pilon": (S, "Pilonfraktur.", "Pilon"), "talushals": (S, "Talushalsfraktur.", "Talushals"), "tillaux": (S, "Tillaux-Fraktur.", "Tillaux"),
    "calcaneus-extra": (F, "Extraartikuläre Calcaneusfraktur.", "Extraartikuläre"), "pseudo-jones": (F, "Pseudo-Jones-Fraktur.", "Pseudo-Jones"),
    "chopart": (F, "Chopart-Verletzung.", "Chopart"), "os-subtibiale": (S, "Os subtibiale.", "subtibiale"),
    "os-subfibulare": (S, "Os subfibulare.", "subfibulare"), "brodie": (K, "Brodie-Abszess der distalen Femurmetaphyse.", "Brodie"),
    "seronegativ": (HG, "Seronegative Spondyloarthropathie.", "eronegative"),
    "seronegativ-grad": (HG, "Seronegative Spondyloarthropathie Grad 2.", "Grad II"),
    "dickdarmileus": (AB, "Dickdarmileus.", "Dickdarmileus"), "volvulus": (AB, "Sigmavolvulus.", "Sigmavolvulus"),
    "megakolon": (AB, "Toxisches Megakolon.", "Megakolon"), "pfortadergas": (AB, "Pfortadergas.", "Pfortadergas"),
    "achilles-midportion": ("Sonographie der Achillessehne rechts", "Midportion-Tendinopathie der Achillessehne.", "ortion"),
    "ulkus-maligne": (MG, "Malignes Magenulkus an der kleinen Kurvatur.", "ulkus"), "linitis": (MG, "Linitis plastica.", "Linitis"),
    "magenkarzinom-polypoes": (MG, "Polypöses Magenkarzinom.", "karzinom"), "magenlymphom": (MG, "Magenlymphom.", "ymphom"),
    "urolithiasis": (UG, "Nephrolithiasis links.", "ithiasis"), "doppelniere": (UG, "Doppelniere links.", "Doppelniere"),
    "pes-planovalgus": (F, "Pes planovalgus/Knick-Senkfuß.", "planovalgus"),
    "fussgewoelbe-abgeflacht": (F, "Abgeflachtes Fußgewölbe.", "Fußgewölbe"),
})
# Teil 2 (kaiscribe-gelerntes-einbauen-n2): das Diktat je Eintrag steht als Soll-Fall LB2-* im Regel-Register
# (dort mit ganzem Befund geprüft); hier zusätzlich dieselben Gegenproben wie für Teil 1.
SATZ2 = {}
for f in json.loads((ROOT / "tests/regel_register/soll_faelle.json").read_text(encoding="utf-8"))["faelle"]:
    if f["id"].startswith(("LB2-", "LB3-")):
        for t in re.findall(r"^## (?!Befund|Ergebnis)(.+)$", f["soll"], re.M):
            for s in re.split(r"(?<=[^\d]\.)\s+", " ".join(e.get("text", "") for e in f["ereignisse"])):
                r = sb.klassifikation(s, t)
                if r and r["id"] not in SATZ and r["id"] in JE:
                    SATZ2.setdefault(r["id"], (t, s, r["befund"]))
check("B: jeder Eintrag hat ein Diktat", set(SATZ) | set(SATZ2) == set(JE), sorted((set(SATZ) | set(SATZ2)) ^ set(JE)))
for i, (t, s, b) in SATZ2.items():
    check(f"B2 {i}: „{s}“", b.endswith(".") and "{" not in b, b)
    for v in ("Kein Hinweis auf ", "Verdacht auf "):
        check(f"C2 {i}: „{v}…“ bleibt wörtlich", sb.klassifikation(v + s, t) is None, sb.klassifikation(v + s, t))
    fremd = "Hand rechts in 2 Ebenen" if re.search("thorax|abdomen|lunge|magen|nieren|schädel|wirbel|becken", t, re.I) else "Thorax in 2 Ebenen"
    check(f"C2 {i}: falsche Region bleibt wörtlich", sb.klassifikation(s, fremd) is None, sb.klassifikation(s, fremd))
SONST = re.compile(r"weichteil|erguss|syndesmos|stabil", re.I)
for i, (t, s, w) in SATZ.items():
    r = sb.klassifikation(s, t)
    check(f"B {i}: „{s}“", bool(r) and r["id"] == i and w in r["ergebnis"] and r["befund"].endswith(".") and "{" not in r["befund"] + r["ergebnis"], r)
    # ── C ── Gegenproben
    check(f"C {i}: falsche Region bleibt wörtlich", sb.klassifikation(s, "Thorax in 2 Ebenen") is None, sb.klassifikation(s, "Thorax in 2 Ebenen"))
    for v in ("Kein Hinweis auf ", "Verdacht auf "):
        check(f"C {i}: „{v}…“ bleibt wörtlich", sb.klassifikation(v + s, t) is None, sb.klassifikation(v + s, t))
    if JE[i].get("typen") and i != "bamic":
        o = re.sub(r"\s*(?:Typ|Stadium|Grad)?\s*(?<![\wL/])(?:\d|B)(?=\s*(?:\.|nach|des))", "", s, count=1)
        r = sb.klassifikation(o, t)
        check(f"C {i}: ohne Typ „{o}“ bekommt keinen Typ", o != s and (r is None or (i == "seronegativ-grad" and r["id"] == "seronegativ")), r)
# diktierte Typen: jeder Typ gibt genau seinen eigenen Text
for i, vor in (("pipkin", "Pipkin {}."), ("garden", "Garden {}."), ("weber", "Weber {}."), ("slac", "SLAC-Wrist Stadium {}."),
               ("berndt-harty", "Berndt und Harty {}."), ("lichtman", "Lichtman {}.")):
    for typ, text in JE[i]["befund"].items():
        r = sb.klassifikation(vor.format(typ), SATZ[i][0])
        kern = text.split("{")[0]
        check(f"B {i} {typ}", bool(r) and r["befund"].startswith(kern) and re.search(r"(?<!\w)%s(?!\w)" % typ, r["ergebnis"]), r)
check("C: Meyerding 6, Weber D, Pipkin 5 gibt es nicht", not any(sb.klassifikation(s, t) for s, t in
      (("Anterolisthese L4/L5 Meyerding Grad 6.", L), ("Weber D.", S), ("Pipkin 5.", H))))
r = sb.klassifikation("Anterolisthese L4/L5.", L)
check("C: Listhese ohne Grad bekommt keinen", r is None, r)
r = sb.klassifikation("Weber C.", S)
check("C: Weber C ohne diktierte Syndesmose", r and not SONST.search(r["befund"]), r)
r = sb.klassifikation("Weber B links.", B)
check("C: Weber B in der Beckenübersicht bleibt wörtlich", r is None, r)

# ── D ──
check("D: rg an, kp aus, ohne Kürzel aus", nb.klassifikation_an("rg") and not nb.klassifikation_an("kp") and not nb.klassifikation_an(None))
for wer, fall, soll in (("rg", "kp", True), ("kp", "rg", False)):
    tok = gd.UEBUNG.set(wer)
    try:
        check(f"D: Übung – {wer} angemeldet, Fall von {fall} → {'an' if soll else 'aus'}", nb.klassifikation_an(fall) is soll)
    finally:
        gd.UEBUNG.reset(tok)
check("D: Mammo/DEXA nie", not any(sb.klassifikation(s, t) for _t, s, _w in SATZ.values()
      for t in ("Mammographie beidseits", "Sonographie der Mamma beidseits", "DEXA", "Knochendichtemessung")))

# ── E ──
n_ = lambda x: re.sub(r"\s+", " ", x.strip().lower())  # noqa: E731
NORM = {n_("Normale Stellung."), n_("Unauffällige Weichteile.")}


def ganz(befund, ergebnis, diktat, titel=S):
    t = {"titel": titel, "befund": list(befund), "ergebnis": list(ergebnis), "nl": set()}
    g, f = sb.klassifikation_ganz([t], diktat, NORM, n_)
    return t, g, f


t, g, f = ganz(["Normale Stellung.", "Laterale Malleolusfraktur vom Typ Weber B.", "Unauffällige Weichteile."], ["Weber B rechts."], ["Weber B."])
check("E: KI-Satz wird zur Definition, Ergebnis vereinheitlicht", "Fraktur der Fibula auf Höhe des Sprunggelenkspalts." in t["befund"]
      and len(t["befund"]) == 3 and "Weber B" in t["ergebnis"][0] and not f, (t, g, f))
t2, _g, f2 = ganz(t["befund"], t["ergebnis"], ["Weber B."])
check("E: zweiter Lauf ändert nichts", t2["befund"] == t["befund"] and t2["ergebnis"] == t["ergebnis"] and not f2, t2)
t, g, f = ganz(["Normale Stellung.", "Unauffällige Weichteile."], ["Unauffällig."], ["Weber B."])
check("E: Diagnose fehlt im KI-Ergebnis → gemeldet, nichts erfunden", bool(f) and len(t["befund"]) == 2, (t, f))
t, g, f = ganz(["Normale Stellung."], ["Verdacht auf Weber B."], ["Verdacht auf Weber B."])
check("E: Gegenproben Verdacht → unverändert", t["befund"] == ["Normale Stellung."] and not g and not f, (t, g, f))

# ── F ── Eigennamen: Hörvarianten
P = mh.person_regeln("rg")
hoer = lambda s: nb.hoerfehler(s)  # noqa: E731
tok = nb._LAUF_KUERZEL.set("rg")
try:
    for a, b in (("Anterolisthese L4/L5 Meierding Grad 1.", "Meyerding"), ("Pippkin 2.", "Pipkin"), ("Schenkelhalsfraktur Garten 3.", "Garden"),
                 ("Acetabulumfraktur nach Jüdet.", "Judet"), ("Fraktur des Skafoids.", "Skaphoid"), ("Lichtmann 2.", "Lichtman 2")):
        check(f"F Eigennamen: „{a}“ → {b}", b in hoer(a), hoer(a))
    for a in ("Sturz im Garten.", "Weber B.", "Keine Fraktur im Bereich des Garten."):
        check(f"F Eigennamen: „{a}“ bleibt", hoer(a) == a, hoer(a))
finally:
    nb._LAUF_KUERZEL.reset(tok)

print("\nALLES GRÜN" if not fails else f"\n{fails} ROT")
sys.exit(1 if fails else 0)
