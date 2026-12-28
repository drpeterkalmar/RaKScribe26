"""Gate Widerspruchssperre (kaiscribe-widerspruchssperre-n1, Georg Riegler 27.12.2026): Kein Normalsatz steht uneingeschränkt neben
einem Befund, dem er widerspricht. Ein einziger Widerspruch blockiert die Version. Synthetische Eingaben, ohne KI.

  A Zuordnung: jede Diagnose der Wortlautliste ist zugeordnet, jede Vorlage ohne Befund bleibt Zeichen für Zeichen
  B Kreuztest: jede Diagnose (je Grad, Seite, Höhe) × alle Normalsätze ALLER Vorlagen ihrer Region, Wirbelsäule × HWS/BWS/LWS/gesamt
  C ganze Kette: jede Diagnose als Diktat über Fassung.nur_befund; mit --voll i n auch jeder Grad, jede Seite, jede Höhe, jeder Name
  D eigene Gegenliste UNAB (von Hand, unabhängig von der Zuordnung)
  E gemeldete Fälle (RH1, RH3, RH6, RH8, RH11, RH31), F Grenzen (verneint, Seite, Höhe, Z. n., Hand, Abgabe, kp, Mammo)
Aufruf: python3 tests/offline/test_widerspruchssperre.py [--voll i n]"""
import collections
import functools
import json
import pathlib
import re
import sys
import tempfile
import time

ROOT = pathlib.Path(__file__).resolve().parents[2]
for d_ in ("tools/uebung", "tools/wortlaut", "source_code"):
    sys.path.insert(0, str(ROOT / d_))
import befund_kette as BK  # noqa: E402
import wortlaut_modul as WM  # noqa: E402
import wortlaut_texte as WT  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else str(detail)[:3000])
    fails += (not ok)


F = BK.fassung(str(ROOT / "source_code"))
F.nur_befund([], [], None, kuerzel="rg")
with F._eingesetzt():
    import nur_befund as NB  # noqa: E402
W, GD = NB.ws, NB.gd


class Dienst:
    def __init__(self):
        self.basis = tempfile.mkdtemp()

    def manifest(self):
        return None

    def ks_quelle(self, version=None):
        return str(ROOT / "source_code"), "prog"


D = Dienst()
L = WM.liste()["leistungen"]
Q = WM.befund_quelle(D.basis, "rg")
Z = WT.daten()["zeilen"]
T = json.loads((ROOT / "templates.json").read_text(encoding="utf-8"))
HOEHE = {"hws": "C5/C6", "bws": "Th7/Th8", "lws": "L4/L5"}
WS = ("hws", "bws", "lws", "gws")
OHNE_DIAGNOSE = re.compile(r"technik|messwert|segmentangabe|gliederung|empfehlung|hinweis|beurteil", re.I)


def titel(lst):
    v = lst.get("vorlage")
    return (T.get(v) or {}).get("display_name") or lst["text"]


def rechne(diktat, l, kuerzel="rg", **mehr):
    lst = [dict(L[x]) for x in ([l] if isinstance(l, str) else l)]
    kw = dict(kuerzel=kuerzel, antworten={})
    if kuerzel == "rg":
        kw.update(texte=Q, uebung="rg")
    kw.update(mehr)
    return F.nur_befund([{"art": "diktat", "text": x} for x in ([diktat] if isinstance(diktat, str) else diktat)], lst, None, **kw)


def saetze(text):
    b, _, e = text.partition("## Ergebnis")
    f = lambda x: [y.strip() for z in x.split("\n") if not z.startswith("## ")
                   for y in re.split(r"(?<=[a-zäöüßA-Z)“\d][.])\s+(?=[A-ZÄÖÜ])", z) if y.strip()]
    return f(b), f(e)


REST = re.compile(r"ansonst|übrig|\bsonst|abgesehen|soweit", re.I)
# D: Diagnose (im Befund oder Ergebnis) → dieser Normalsatz darf nicht uneingeschränkt daneben stehen
UNAB = [(k, re.compile(d, re.I), re.compile(n, re.I)) for k, d, n in (
    ("Osteochondrose/Platten", r"osteochondrose(?!.*(pubis|symph|femor|tal|knie))", r"einschließlich der (grund|deck)-? ?.*glatt"),
    ("Bandscheibe/Höhe", r"osteochondrose .*[CLT]h?\d|[dc]is[ck]opathie", r"bandscheibenräume .*(normal|regelrecht)"),
    ("Spondylose/Kanten", r"\bspondylose", r"randkonturen.*glatt"),
    ("Spondylarthrose/Wirbelgelenke", r"spondylarthrose|facettengelenksarthrose", r"(zwischen)?wirbelgelenke .*(ohne auff|unauff|regelrecht)"),
    ("Unkovertebral", r"un[ck]overtebral(gelenks)?arthrose", r"un[ck]overtebralgelenke .*(ohne auff|unauff)"),
    ("Gleiten/Stellung", r"listhese|listhesis", r"stellung zueinander regelrecht|form, größe und stellung"),
    ("Haltung/Lordose", r"skoliose|streckfehlhaltung|steilstellung|hyperlordose|hyperkyphose", r"^(normale|harmonische|regelrechte) (lordose|kyphose)"),
    ("Haltung selbst/Ansonsten", r"streckfehlhaltung|streckhaltung|steilstellung|hyperlordose|hyperkyphose", r"^ansonsten (normale|harmonische|regelrechte) (lordose|kyphose)"),
    ("Fraktur/Form", r"^(?!.*(rippe|klavik|clavic|s[ck]apula|wirbel|[hbl]wk|dens|fortsatz|platten|status post)).*fraktur", r"^(skelett: )?(anatomisch )?(normale|regelrechte)( und symmetrische)? form (und stellung )?(de[rs]|von|am)|skelett (ist )?nach .*form"),
    ("Kompression/Form", r"(kompressions|berstungs)fraktur|keilwirbel", r"(hwk|bwk|lwk|wirbelkörper) .*form, ?größe"),
    ("Baastrup/Dornfortsätze", r"baastrup|nearthrosis inter", r"dorn-.*fortsätze .*ordnungsgemäß"),
    ("Spinalkanal", r"spinalkanalstenose|vertebrostenose", r"spinalkanal .*normal"),
    ("Osteoporose/Mineral", r"osteoporose|osteopenie", r"mineralgehalt .*(unauff|normal|regelrecht)"),
    ("Emphysem/Zwerchfell", r"^(?!.*(haut|weichteil)).*emphysem", r"zwerchfell.*(regelrecht|normal|in höhe)"),
    ("Infiltrat/Lunge", r"\binfiltrat|pneumonie|rundherd|atelektase", r"(lunge|lungenfelder|lungenparenchym).*(frei|unauff|regelrecht|kein\w* (infil|verd))"),
    ("Pleuraerguss/Winkel", r"pleuraerguss|randwinkelerguss", r"(randwinkel|sinus).* frei|kein\w* .*erguss"),
    ("Herz", r"kardiomegalie|cor .*(dilat|vergr)|herzvergr", r"herz.*(normal|regelrecht|unauff)"),
    ("Arthrose/Gelenkspalt", r"(gon|cox|om)arthrose", r"gelenks?spalt\w* .*(normal|regelrecht)|gelenkflächen .*glatt"),
    ("SI-Gelenke", r"(isg|si-gelenks?|iliosa[ck]ral\w*)-?arthrose|sakroiliitis", r"(iliosakral|si-|sa[ck]roilia[ck]al)gelenke? .*(regelrecht|unauff|normal)"),
    ("Kniegelenkerguss/Weichteile", r"gelenks?erguss|hämarthros", r"weichteil.* (unauff|regelrecht|ohne)"),
    ("Steatose/Leber", r"steatos|hepatopathie|hepatomegalie", r"^(die )?leber .*(normal|homogen|regelrecht)"),
    ("Gallenstein", r"cholezystolithiasis|cholelithiasis|gallenblasenpolyp", r"gallenblase .*(konkrementfrei|unauff|ohne)"),
    ("Milz", r"splenomegalie", r"^(die )?milz .*normal"),
    ("Niere", r"nephrolithiasis|nierenzyste|schrumpfniere|harnstau", r"^(beide |die )?nieren .*(normal|unauff|ohne|regelrecht)"),
    ("Supraspinatus", r"(tendin\w*|ruptur) .*supraspinatus", r"supraspinatussehne .*(intakt|regelrecht|unauff)|^regelrechte darstellung der .*supraspinatus"),
    ("Struma", r"\bstruma", r"schilddrüse .*(normal groß|normgroß|regelrecht)|beide lappen .*normal"),
    ("Thrombose", r"beinvenenthrombose", r"^(?!oberfl).*(ven\w+) .*(frei|gut|vollständig) ?(durchgängig|komprimierbar)"),
    ("Septum", r"septumdeviation", r"septum .*(median|mittelständig|gerade)"),
    ("Sinusitis", r"sinusitis", r"(nasennebenhöhlen|sinus) .*(frei|regelrecht pneum|lufthaltig)"),
    ("Patella", r"patella\w* .*(lateralis|tilt)|patellalateralisation", r"patella .*(zentriert|regelrecht|mittelständig)"),
    ("Karpaltunnel", r"karpaltunnelsyndrom|(druckläsion|eingeengt).*(karpal|carpi)|ligamentum carpi.*eingeengt", r"^unauffällige darstellung des karpal|wird nicht durch das ligamentum carpi"),
    ("Fußgewölbe", r"pes (planus|cavus|trans)|senkfuß|spreizfuß", r"fußgewölbe .*(regelrecht|normal|erhalten)|^(normales|regelrechtes) fußgewölbe"),
)]


def unabhaengig(text):
    """Gegenliste + Ergebniszeile: „Unauffälliger Befund“ neben einer Diagnose."""
    out = []
    for t in GD._teile(text):
        if W.gruppe(t["titel"])[0] is None:
            continue
        el = W._elemente(t)
        bf, bl = [s for _n, s in el], W._bloecke(el)
        for_seg = {} if "gesamt" not in t["titel"].lower() else {s: {b} for s, b in zip(bf, bl) if b in ("h", "b", "l")}
        if not for_seg and W._segmente(t["titel"]) and len(W._segmente(t["titel"])) == 1:
            for_seg = {s: W._segmente(t["titel"]) for s in bf}
        for name, d, n in UNAB:
            da = [s for s in bf + t["ergebnis"] if d.search(s) and not re.search(r"\b(kein|ohne|nicht durch|z\. ?n\.|zustand nach)", s, re.I)]
            for s in bf:
                m = n.search(s)
                da_h = [x for x in da if not (for_seg.get(s) and W._segmente(x) and not for_seg[s] & W._segmente(x))
                        and not (W._seiten(x) and W._seiten(s) and not W._seiten(x) & W._seiten(s))]
                if da_h and m and (not REST.search(s) or name.endswith("/Ansonsten")) and not d.search(s):
                    out.append((name, da_h[0], s))
    return out


def ergebnis_falsch(text):
    return [u for t in GD._teile(text) for u in _erg_teil(t["ergebnis"])]


def _erg_teil(e):
    norm = [x for x in e if re.search(r"^(\d+\. )?(unauffällige[rs]?|regelrechte[rs]?|normale[rs]?) (darstellung|befund|\w*befund)", x, re.I) and not REST.search(x)]
    return [(x, y) for x in norm for y in e if y != x and len(y) > 4 and not re.search(r"unauff|regelrecht|normal|kein|ohne", y, re.I)][:1]


def satz(s, z, grad="Mäßiggradige", seite="rechts", h=None):
    s = re.sub(r"<Höhe>", h or HOEHE.get(z["l"], "L4/L5"), s).replace("<Seite>", seite).replace("<Wert>", "6")
    return re.sub(r"\s+([.,])", r"\1", re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", s.replace("<Grad>", grad)))).strip()


def titel_zeile(k):
    return titel(L[WM.zeile(k)["l"]])


VOLL = "--voll" in sys.argv
if VOLL:
    I, N = (int(x) for x in sys.argv[sys.argv.index("--voll") + 1:][:2])
KEYS = sorted(Z)

if not VOLL:
    # ── A ──
    unb = []
    for k in KEYS:
        z = WM.zeile(k)
        t = titel_zeile(k)
        i, g = W.gruppe(t)
        if OHNE_DIAGNOSE.search(k):
            continue
        for s in Z[k]["b"] + Z[k]["e"] + [x[1] for x in Z[k].get("s", [])]:
            s = satz(s, z)
            _t, _i, bekannt = W.diagnosen(s, g, t) if g else (0, 0, False)
            if s and not bekannt and not W.neutral(s) and not W._NORMAL.search(s) and not W._AUFFAELLIG.search(s) and not W._ZN.search(s):
                unb.append((k, s))
    check(f"A1 jede Diagnose der Wortlautliste ist zugeordnet ({len(KEYS)} Zeilen)", not unb, unb[:10])
    fund, geprueft = [], 0
    for k, v in T.items():
        t = v.get("display_name") or ""
        i, g = W.gruppe(t)
        if g is None:
            continue
        geprueft += 1
        text = NB.intern_aus_text(f"## {t}\n{v['body']}\n\n## Ergebnis\n{v.get('ergebnis') or ''}") if hasattr(NB, "intern_aus_text") else v["body"]
        r = W.pruefen(text, GD._teile, GD.text_aus)
        if r[0] != text or r[2]:
            fund.append((k, r[1], r[2]))
    fund = [x for x in fund if "prothese" not in x[0]]
    check(f"A2 {geprueft} Vorlagen ohne Befund bleiben unverändert", not fund and geprueft > 100, fund[:10])
    leer = [l for l in L if (lambda a: W.pruefen(a, GD._teile, GD.text_aus)[0] != a)(rechne([], l)["text"])]
    check("A3 31 Untersuchungen ohne Diktat: nichts eingeschränkt", not leer and len(L) == 31, leer)

    # ── B ── (nur Tempo: gleiche Sätze nicht mehrfach lesen)
    echt_d, echt_n, gr = W.diagnosen, W._normal_eintrag, {id(g): g for g in W.daten()["gruppen"].values()}
    c_d = functools.lru_cache(None)(lambda s, g, t: echt_d(s, gr[g], t))
    c_n = functools.lru_cache(None)(lambda s, g: echt_n(s, gr[g]))
    W.diagnosen, W._normal_eintrag = (lambda s, g, t="": c_d(s, id(g), t)), (lambda s, g: c_n(s, id(g)))
    t0 = time.time()
    norm = collections.defaultdict(dict)       # Gruppe → Vorlage → Normalsätze (einzeln)
    for k, v in T.items():
        t = v.get("display_name") or ""
        i, g = W.gruppe(t)
        if g is None:
            continue
        for y in (x for zl in v["body"].split("\n")[1:] for x in W._TRENN.split(zl.strip())):
            if y and W.ist_normal(y, g, t):
                norm[i].setdefault(t, []).append(y)
    paare, offen, gegen = 0, [], []
    gesehen = set()
    for k in KEYS:
        z = WM.zeile(k)
        i, g = W.gruppe(titel_zeile(k))
        if g is None or OHNE_DIAGNOSE.search(k):
            continue
        for h in (HOEHE.values() if i == "ws" else (None,)):
            for grad in ("Hochgradige",):              # Grade und Seiten vollständig in Teil C --voll
                for seite in ("rechts", "beidseits"):
                    b = " ".join(satz(x, z, grad, seite, h) for x in Z[k]["b"])
                    e = " ".join(satz(x, z, grad, seite, h) for x in Z[k]["e"])
                    if (i, b, e) in gesehen:
                        continue
                    gesehen.add((i, b, e))
                    for t, ns in norm[i].items():
                        if i == "skelett" and t != titel_zeile(k) and not set(re.findall(r"\w{4,}", t.lower())) & set(re.findall(r"\w{4,}", (titel_zeile(k) + " " + z["region"]).lower())) - {"ebenen", "rechts", "links"}:
                            continue
                        teil = {"titel": t, "befund": [b] + list(ns), "nl": set(range(len(ns) + 1)), "ergebnis": [e] if e else []}
                        paare += len(ns)
                        neu = W._teil_pruefen(teil, set(), False)[0]
                        if neu is not None:
                            teil["befund"], teil["nl"] = [s for _n, s in neu], {j for j, (n0, _s) in enumerate(neu) if n0}
                        offen += [(k, t, o[0]) for o in W._teil_pruefen(teil, set(), False)[3]]
                        gegen += [(k, t) + u for u in unabhaengig("\n".join([f"## {t}"] + teil["befund"] + ["", "## Ergebnis"] + teil["ergebnis"]))]
                        if b not in " ".join(teil["befund"]):
                            offen.append((k, t, "BEFUND VERLOREN " + b))
    check(f"B1 Kreuztest {paare} Paare Befund × Normalsatz: 0 Widersprüche ({time.time() - t0:.0f} s)", not offen and paare > 30000, (len(offen), offen[:8]))
    check("B2 Gegenliste über dieselben Paare: 0", not gegen, (len(gegen), collections.Counter(x[2] for x in gegen), gegen[:8]))

# ── C ──
laeufe, offen, gegen, erg, weg = 0, [], [], [], []
an_alt = W.an
AUFGABEN = []
for k in KEYS:
    z = WM.zeile(k)
    if not VOLL:
        AUFGABEN.append((k, z["sag"], z["l"]))
        continue
    var = {z["sag"]}
    for g in ("Geringgradig", "Hochgradig"):
        var.add(re.sub(r"Mäßiggradig", g, z["sag"]))
    for s in list(var):
        if re.search(r"\brechts\b", s):
            var |= {re.sub(r"\brechts\b", "links", s), re.sub(r"\brechts\b", "beidseits", s)}
    if z["l"] in WS:
        for s in list(var):
            ohne = re.sub(r"\s+(C|Th|L)\d+(/(C|Th|L|S)\d+)?(?=\W|$)", "", s)
            var.add(ohne)
        for s in sorted(var):
            for l in WS:
                hs = HOEHE.values() if l == "gws" else (HOEHE[l],)
                for h in hs:
                    AUFGABEN.append((k, re.sub(r"\b(C|Th|L)\d+/(C|Th|L|S)\d+", h, s), l))
    else:
        AUFGABEN += [(k, s, z["l"]) for s in sorted(var)]
AUFGABEN = list(dict.fromkeys(AUFGABEN))
if VOLL:
    AUFGABEN = AUFGABEN[I::N]
for k, s, l in AUFGABEN:
    r = rechne(s, l)["text"]
    laeufe += 1
    offen += [(k, l, s) + o[:2] for o in W.widersprueche(r, GD._teile)]
    gegen += [(k, l, s) + u for u in unabhaengig(r)]
    erg += [(k, l, s) + u for u in ergebnis_falsch(r)]
    if VOLL:                                   # nichts Diktiertes verschwindet: Vergleich ohne Sperre
        W.an = lambda _k: False
        a = rechne(s, l)["text"]
        W.an = an_alt
        g = W.gruppe(titel(L[l]))[1]
        n = {x for y in saetze(r) for x in y}
        weg += [(k, l, x) for y in saetze(a) for x in y if len(x) > 12 and x not in n and g and not W.ist_normal(x, g, titel(L[l])) and not W._NORMAL.search(x) and not REST.search(x)]
check(f"C1 ganze Kette, {laeufe} Diktate: 0 Widersprüche", not offen, (len(offen), offen[:8]))
check("C2 Gegenliste: 0", not gegen, (len(gegen), collections.Counter(x[3] for x in gegen), gegen[:8]))
check("C3 Ergebnis nennt nie „unauffällig“ neben einer Diagnose", not erg, (len(erg), erg[:8]))
if VOLL:
    check("C4 kein diktierter Befund verschwindet", not weg, (len(weg), weg[:8]))
sys.exit(1 if fails else 0) if VOLL else None

# ── E gemeldete Fälle ──
RAND = "Ansonsten die kortikalen Randkonturen einschließlich der Grund- und Deckplatten glatt und scharf abgrenzbar."


def pruef(titel_, befund, ergebnis="", **kw):
    return W.pruefen(f"## {titel_}\n\n## Befund\n{befund}\n\n## Ergebnis\n{ergebnis}", GD._teile, GD.text_aus, **kw)


OC = "Geringe Verschmälerung der Intervertebralräume C3 bis C5 mit vermehrter Sklerosierung und Unschärfe der Deck- und Grundplatten."
r = rechne(OC, "hws")["text"]
check("E1 RH31 HWS: Platten-Satz eingeschränkt und direkt nach dem Befund", OC + " " + RAND in r and "Die kortikalen Randkonturen sind einschließlich" not in r, r)
r = pruef("Halswirbelsäule in 2 Ebenen", OC + " Die kortikalen Randkonturen sind einschließlich der Grund- und Deckplatten glatt und scharf abgrenzbar. Die Bandscheibenräume sind normal hoch.",
          "Geringe Osteochondrose C3 bis C5.")[0]
check("E2 RH31 auch auf fertigem Text (jeder Ausgang)", RAND in r and "sind normal hoch" not in r.replace("übrigen", ""), r)
for n, l, d, weg_ in (("RH1 LWS", "lws", "Mäßige Osteochondrose L5/S1.", r"(?<!Ansonsten )[Dd]ie kortikalen Randkonturen sind einschließlich"),
                      ("RH3 Emphysem", "thorax", "Emphysem.", r"Zwerchfell in normaler Lage"),
                      ("RH8 Spondylarthrose", "lws", "Mäßige Spondylarthrosen L4 bis S1.", r"Zwischenwirbelgelenke sind ohne"),
                      ("RH6 SI-Gelenke", "becken", "Mäßige SI-Gelenksarthrose beidseits.", r"Iliosakralgelenke? (sind|und).*normal weit"),
                      ("RH11 Gleitwirbel", "lws", "Anterolisthese L5 über S1 um 9 mm.", r"Form, Größe und Stellung")):
    r = rechne(d, l)["text"]
    check(f"E3 {n}: kein Widerspruch", not re.search(weg_, r) and not W.widersprueche(r, GD._teile) and not unabhaengig(r), r)

# Fund einer unabhängigen Durchsicht mit frei erfundenen Diktaten (27.12.2026): je Fall darf der Normalsatz nicht uneingeschränkt stehen
for l, d, weg_ in (("hws", "Erosion am Dens axis.", r"Darstellung des Dens axis"),
                   ("lws", "Sakralisation L5 und Osteochondrose L4/L5.", r"(?<!Ansonsten sind )[Dd]ie Abgänge der Bogenwurzeln"),
                   ("lws", "Osteoporotische Sinterung LWK 2 und LWK 3.", r"(?<!Ansonsten )[Dd]ie kortikalen Randkonturen"),
                   ("lws", "Hypertrophe Facettengelenke L4 bis S1.", r"Wirbelgelenke sind ohne"),
                   ("becken", "Femurkopfnekrose links.", r"Mineralgehalt und Knochenstruktur sind regelrecht|glatte Gelenkflächen"),
                   ("thorax", "Verbreitertes oberes Mediastinum.", r"Mediastinum normweit"),
                   ("schultr", "Hill-Sachs-Delle.", r"^Normale Form der|Gelenkflächen sind regelrecht"),
                   ("soschr", "Bizepssehne luxiert.", r"Sulcus intertubercularis verankert|Pulleys erscheinen intakt")):
    r = rechne(d, l)["text"].split("## Befund\n")[1]
    check(f"E4 {d}", not re.search(weg_, r) and d[:-1].split()[-1] in r, r)
# Wort ohne eigenen Eintrag: über die genannte Struktur zugeordnet; ganz unbekannt: Prüfzeile
r = rechne("Bizarre Formation am Spinalkanal.", "hws")
check("E5 unbekannte Beschreibung trifft den Satz ihrer Struktur", "Der Spinalkanal ist normal weit" not in r["text"], r["text"])

# ── F Grenzen ──
HWS_N = "Normale Lordose der HWS. Die kortikalen Randkonturen sind einschließlich der Grund- und Deckplatten glatt und scharf abgrenzbar. Die Bandscheibenräume sind normal hoch."
for n, s in (("verneint", "Kein Nachweis einer Osteochondrose."), ("Verdacht", "Verdacht auf Osteochondrose C5/C6."), ("andere Höhe", "Osteochondrose L4/L5."),
             ("empfohlen", "Verlaufskontrolle der Osteochondrose empfohlen.")):
    check(f"F1 {n}: Normalsätze bleiben", pruef("Halswirbelsäule in 2 Ebenen", s + " " + HWS_N)[1:] == ([], []), pruef("Halswirbelsäule in 2 Ebenen", s + " " + HWS_N))
s = "Erguss im Randwinkel rechts. Der rechte Randwinkel frei. Der linke Sinus frei."
r = pruef("Thorax in 2 Ebenen", s, "Randwinkelerguss rechts.")[0]
check("F2 andere Seite bleibt", "Der linke Sinus frei." in r, r)
check("F3 Zustand nach zählt nicht als frischer Befund", pruef("Handgelenk rechts in 2 Ebenen", "Zustand nach Fraktur. Ihre kortikalen Randkonturen sind normal breit, glatt und scharf begrenzt.")[1] == [])
for t in ("Mammographie beidseits", "Sonographie der Mamma", "Knochendichtemessung (DEXA)", "Tomosynthese"):
    check(f"F4 {t} ausgenommen", W.gruppe(t) == (None, None))
u = "Bizarre Schmetterlingose C5/C6."
r = pruef("Halswirbelsäule in 2 Ebenen", u + " " + HWS_N, u)
check("F5 unbekannte Diagnose: Normalsatz eingeschränkt + Prüfzeile", re.search("ansonsten", r[0], re.I) and r[2] and u in r[0], r)
h = pruef("Halswirbelsäule in 2 Ebenen", OC + " Die kortikalen Randkonturen sind einschließlich der Grund- und Deckplatten glatt und scharf begrenzbar.", hand=True, vorlage=(), geschuetzt=())
check("F6 von Hand Geändertes: Text unverändert, nur Prüfzeile", h[1] == [] and h[2] and "Randkonturen sind einschließlich" in h[0], h)
rn = "Die kortikalen Randkonturen sind einschließlich der Grund- und Deckplatten glatt und scharf abgrenzbar."
h = pruef("Halswirbelsäule in 2 Ebenen", OC + " " + rn, hand=True, vorlage=(rn,), geschuetzt=(OC,))
check("F7 Handgrundlage: Vorlagensatz neben neuem Diktat wird eingeschränkt", RAND in h[0], h)
grund = rechne([], "hws")["text"].replace("Der Spinalkanal ist normal weit.", "Der Spinalkanal ist meiner Meinung nach normal weit.")
h = rechne("Mäßige Osteochondrose C5/C6.", "hws", basis=grund)["text"]
check("F8 ganze Kette nach Handänderung: eigener Satz bleibt, Vorlage eingeschränkt", "meiner Meinung nach" in h and not W.widersprueche(h, GD._teile), h)
a = F.widerspruch_abgabe(f"## Halswirbelsäule in 2 Ebenen\n\n## Befund\n{OC} {rn}\n\n## Ergebnis\nOsteochondrose C3 bis C5.", "rg")
check("F9 Abgeben: rote Prüfzeile", a and a[0].startswith("Prüfen: Normalsatz") and F.widerspruch_abgabe(rechne(OC, "hws")["text"], "rg") == [], a)
check("F10 kp: keine Prüfzeile beim Abgeben", F.widerspruch_abgabe(f"## Halswirbelsäule in 2 Ebenen\n\n## Befund\n{OC} {rn}\n\n## Ergebnis\nOsteochondrose C3 bis C5.", "kp") == [])
anders = []
for k in KEYS[::9]:
    z = WM.zeile(k)
    for kw in ({"kuerzel": "kp"}, {"kuerzel": "rg", "texte": None, "uebung": False}):          # Peter und Ordi (Georg an der EXE)
        mit = rechne(z["sag"], z["l"], **kw)
        W.an = lambda _k: False
        ohne = rechne(z["sag"], z["l"], **kw)
        W.an = an_alt
        if mit != ohne:
            anders.append((k, kw))
check("F11 kp und Ordi Zeichen für Zeichen unverändert", not anders, anders[:5])
r = pruef("Hochauflösende Sonographie des N. medianus rechts", "Druckläsion des N. medianus im Karpaltunnel rechts.\n\nUnauffällige Darstellung des Karpaltunnels. Kein Nachweis einer Tendovaginitis.",
          "Karpaltunnelsyndrom rechts.")[0]
check("F12 Karpaltunnel; Absätze bleiben", "Unauffällige Darstellung" not in r and "rechts.\n\nKein Nachweis" in r, r)
t0 = time.time()
for _i in range(20):
    pruef("Halswirbelsäule in 2 Ebenen", OC + " " + HWS_N, "Osteochondrose C3 bis C5.")
check("F13 Schlussprüfung unter 20 ms je Befund", time.time() - t0 < 0.4, time.time() - t0)
r = rechne("Streck-Steilhaltung.", "hws")
check("F14 Steilhaltung ist zugeordnet: Lordose weg, HWK uneingeschränkt, keine Prüfzeile",
      "ansonsten" not in r["text"] and "Normale Lordose" not in r["text"] and not any("Normalsatz" in h for h in r.get("hinweise") or []),
      (r["text"], r.get("hinweise")))
h = pruef("Beckenübersicht und Hüftgelenk rechts in 2 Ebenen",
          "Zustand nach rechtsseitiger Hüft-Totalendoprothese (Hüft-TEP).\nHüftgelenk (nicht prothetisch versorgt): Glatte Gelenkflächen mit normal weitem Gelenkspalt. Keine Coxarthrosezeichen.",
          "Unauffällige HTEP rechts.")[0]
check("F15 Prothese schränkt die andere Hüfte nicht ein", "Glatte Gelenkflächen" in h and "Ansonsten glatte Gelenkflächen" not in h, h)
alt = "## Lendenwirbelsäule\n\n## Befund\nLordose normal.\n\nBewegungsdiagramm: Segmentale Instabilität L4/L5.\n\n## Ergebnis\n1. Segmentale Instabilität L4/L5.\n2. Osteochondrose L4/L5."
neu = alt.replace("Lordose normal.\n\n", "Lordose normal.\n")
h = W._absaetze_zurueck(alt, neu)
check("F16 keine Leerzeile zwischen Ergebnispunkten", h.split("## Ergebnis")[1] == alt.split("## Ergebnis")[1] and "normal.\n\nBewegungsdiagramm" in h, h)

# ── G Georg 28.12.2026: Fraktur → „Ansonsten normale Form …“, Skoliose → „Ansonsten harmonische Kyphose/Lordose …“ (kaiscribe-widerspruchssperre-n3) ──
FUSS_F = "Ansonsten ist das Fußskelett nach Form, Größe, Anzahl und Stellung der Phalangen, Ossa metatarsalia und der Fußwurzelknochen normal."
HAND_F = "Ansonsten ist das dargestellte Handskelett nach Form, Größe, Anzahl und Stellung der Phalangen und Metakarpalia sowie der Handwurzelknochen normal."
for l, d, soll in (("fuss", "Nicht dislozierte Fraktur der Basis des 5. Mittelfußknochens.", FUSS_F),
                   ("fuss", "Nicht dislozierte Fraktur des Os naviculare.", FUSS_F),
                   ("hand", "Nicht dislozierte Kahnbeinfraktur.", HAND_F),
                   ("hgl", "Nicht dislozierte Fraktur des Os scaphoideum.", "Ansonsten nach Form, Größe und Anzahl regelrechte Abbildung der Skelettanteile des Handgelenkes."),
                   ("fuss", "Dislozierte Fraktur des 5. Mittelfußknochens.", FUSS_F.replace(", Anzahl und Stellung", " und Anzahl")),
                   ("knie", "Nicht dislozierte Fraktur der Patella.", "Ansonsten normale Form und Stellung der dargestellten Skelettabschnitte."),
                   ("knie", "Dislozierte Fraktur der Patella.", "Ansonsten normale Form der dargestellten Skelettabschnitte."),
                   ("schultr", "Subkapitale Humerusfraktur.", "Ansonsten normale Form der am Schultergelenk beteiligten Skelettabschnitte."),
                   ("uex1", "Dislozierte Fraktur der Tibia.", "Ansonsten regelrechte Form des Beines."),
                   ("bws", "Rechtskonvexe Skoliose der BWS.", "Ansonsten harmonische Kyphose der Brustwirbelsäule."),
                   ("lws", "Linkskonvexe Skoliose der LWS.", "Ansonsten normale Lordose der Lendenwirbelsäule."),
                   ("hws", "Skoliose.", "Ansonsten normale Lordose der HWS."),
                   ("lws", "Skoliotische Fehlhaltung.", "Ansonsten normale Lordose der Lendenwirbelsäule."),
                   ("lws", "Linkskonvexe Seitausbiegung.", "Ansonsten normale Lordose der Lendenwirbelsäule."),
                   ("gws", "Linkskonvexe Skoliose der BWS.", "Ansonsten harmonische Kyphose.")):
    x = rechne(d, l)
    b = x["text"].split("## Befund\n")[1].split("## Ergebnis")[0]
    check(f"G1 {l} {d}", d + " " + soll in b and b.count(soll[10:40]) == 1 and not re.match(r"ansonsten", b, re.I)
          and not any("Normalsatz" in h for h in x.get("hinweise") or []), (b, x.get("hinweise")))
LK = re.compile(r"(normale|harmonische) (lordose|kyphose)", re.I)
for l, d in (("lws", "Skoliose und Streckhaltung."), ("lws", ["Skoliose.", "Streckhaltung."]), ("lws", "Streckhaltung."), ("hws", "Skoliose. Steilhaltung."), ("bws", "Kyphoskoliose."),
             ("bws", "Skoliose. Hyperkyphose."), ("bws", "Skoliose. Rundrücken."), ("lws", "Skoliose mit abgeflachter Lordose."), ("lws", "Skoliose. Verstärkte Lordose."),
             ("bws", "Skoliose. Morbus Scheuermann mit vermehrter Kyphose."), ("bws", ["Skoliose.", "Streiche harmonische Kyphose."])):
    r = rechne(d, l)["text"]
    check(f"G2 {l} {d}: Kyphose/Lordose-Satz weg", not LK.search(r) and "⚠" not in r, r)
for l, d, bleibt in (("lws", "Keine Skoliose.", "Normale Lordose der Lendenwirbelsäule."), ("bws", "Kein Hinweis auf Skoliose.", "Harmonische Kyphose der Brustwirbelsäule."),
                     ("knie", "Keine Fraktur.", "Normale Form und Stellung der dargestellten"), ("fuss", "Kein Nachweis einer Fraktur.", "Das Fußskelett ist nach Form"),
                     ("fuss", "Plantarer Fersensporn.", "Das Fußskelett ist nach Form"), ("gws", "Linkskonvexe Skoliose der LWS.", "\nHarmonische Kyphose.")):
    r = rechne(d, l)["text"]
    check(f"G3 {l} {d}: Satz unverändert", bleibt in r and "nsonsten" not in r, r)
r = rechne("Rippenfraktur.", "schultr")["text"]
check("G4 Rippenfraktur an der Schulter: wie bisher", "nsonsten normale Form" not in r, r)
r = rechne("Streckhaltung.", "bws", basis=rechne("Skoliose.", "bws")["text"].replace("Der Spinalkanal", "Der  Spinalkanal"))["text"]
check("G5 Nachdiktat Streckhaltung nimmt auch den eingeschränkten Satz weg", not LK.search(r), r)
r = pruef("Lendenwirbelsäule in 2 Ebenen", "Skoliose. Ansonsten normale Lordose der Lendenwirbelsäule. Streckhaltung.", "Skoliose.")[0]
check("G6 auch auf fertigem Text", not LK.search(r) and "Skoliose. Streckhaltung." in r, r)
r = rechne("Skoliose.", "gws")["text"]
check("G7 Wirbelsäule gesamt ohne Höhe: Kyphose eingeschränkt in ihrem Abschnitt", "BWS:\nAnsonsten harmonische Kyphose. Wirbelkörper" in r, r)
r = rechne("Skoliose. Harmonische Lordose.", "lws")
check("G8 selbst Diktiertes bleibt, nichts doppelt", "Harmonische Lordose." in r["text"] and "nsonsten" not in r["text"] and not any("Normalsatz" in h for h in r.get("hinweise") or []), r["text"])
print("\nALLES GRÜN" if not fails else f"\n{fails} ROT")
sys.exit(1 if fails else 0)
