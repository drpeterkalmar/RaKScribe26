"""Nervenschall-Befunde (maskierte Zeilen, JSONL) in Nerv-Abschnitte, Stationen (= Absätze der Vorlage) und
Normal-/eigene Sätze zerlegen. Reines Lesen, keine KI, wirkt nicht auf KaiScribe. Enthält keine Patientendaten."""
from __future__ import annotations
import functools, hashlib, json, os, re, sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HIER))
sys.path.insert(0, os.path.join(REPO, "tools", "wortlaut"))
import zerlegen as Z  # noqa: E402

VORLAGEN = {
    "medianus": "sonografie_nerv_medianus", "ulnaris": "sonografie_nerv_ulnaris", "radialis": "sonografie_nerv_radialis",
    "ischiadicus": "sonografie_nerv_ischiadicus", "peroneus": "sonografie_nerv_peroneus",
    "tibialis": "sonografie_nerv_tibialis", "femoralis": "sonografie_nerv_femoralis",
    "cutaneus_femoris_lateralis": "sonografie_nerv_femoralis_cutaneus_lateralis",
    "plexus_brachialis": "sonografie_plexus_brachialis", "plexus_cervicalis": "sonografie_plexus_cervicalis",
    "pudendus": "sonografie_nervus_pudendus",
    "iliohypogastricus_ilioinguinalis": "sonografie_nervus_iliohypogastricus_ilioinguinalis",
}
# Reihenfolge zählt: erst die langen, eindeutigen Namen
TITEL = [
    ("cutaneus_femoris_lateralis", r"femor\w*\s+cutan\w*\s+later|cutan\w*\s+femor\w*\s+later|meralgia"),
    ("iliohypogastricus_ilioinguinalis", r"iliohypogast|ilioinguin"),
    ("pudendus", r"pudend"), ("plexus_cervicalis", r"plexus\s+cervic"), ("plexus_brachialis", r"plexus"),
    ("medianus", r"\bmedian"), ("ulnaris", r"\bulnar"), ("radialis", r"\bradial"),
    ("ischiadicus", r"ischiad"), ("peroneus", r"peron|fibular"), ("tibialis", r"\btibial"),
    ("saphenus", r"saphen"), ("suralis", r"\bsural"), ("femoralis", r"\bfemoral"),
    ("genitofemoralis", r"genitofem"), ("axillaris", r"axillar"), ("musculocutaneus", r"musculoc"),
    ("suprascapularis", r"suprascap"), ("obturatorius", r"obturat"), ("occipitalis", r"occipit"),
    ("accessorius", r"accessor"), ("digitalis", r"digital"), ("plantaris", r"plantar"),
    ("cutaneus_antebrachii", r"antebrach"), ("thoracicus_longus", r"thoracicus"),
]
UNTERSUCHUNG = re.compile(r"ultraschall|sonogra(?:ph|f)|blockade", re.I)


def nerven_im_titel(t: str):
    t, out = t.lower(), []
    for n, p in TITEL:
        t2 = re.sub(p, " ", t)
        if t2 != t and not (n == "genitofemoralis" and "iliohypogastricus_ilioinguinalis" in out):
            out.append(n)
        t = t2
    return out


def saetze(zeile):
    """Wie wortlaut.zerlegen.saetze, aber ohne die Fehltrennungen „Rr. | plantares“, „4. | Strecksehnenfach“, „mm². | (Normwert …“."""
    out = []
    for s in Z.saetze(zeile):
        if out and (re.search(r"(?:\bRr|\bNn|\bR|\bVv|\b\d|\b[IVX]+|\bca|\bSt)\.$", out[-1]) and len(out[-1].split()) > 1
                    or re.match(r"\(|\d+(?:[.,]\d+)? ?mm²", s)):
            out[-1] += " " + s
        else:
            out.append(s)
    return out


@functools.lru_cache(None)
def vorlagen():
    """{nerv: [Absatz = [Sätze]]}; Absatz 0 = Einleitung."""
    t = json.load(open(os.path.join(REPO, "templates.json"), encoding="utf-8"))
    out = {}
    for n, k in VORLAGEN.items():
        abs_ = [a for a in t[k]["body"].split("\n\n")[1:] if a.strip()]
        if not abs_[0].startswith("Darstellung"):       # Plexus cervicalis hat keine Einleitung
            abs_.insert(0, "")
        out[n] = [[s for z in a.split("\n") for s in saetze(z)] for a in abs_]
    return out


STOPP = set("der die das des dem den ein eine einer eines einem einen und oder sowie im in am an vom von zu zur zum auf bis mit "
            "ist sich nach aus es als auch bei ca nachweis nervus nervs nerv n m musculus".split())


def _w(s):
    s = Z.norm_basis(re.sub(r"\[[^\]]*\]", " ", s))
    s = s.replace("supracalviculär", "supraclaviculär").replace("loge des guyon", "loge de guyon").replace(" nw ", " nachweis ")
    s = re.sub(r"echogenitätsteig", "echogenitätssteig", s).replace("fuss", "fuß")
    s = re.sub(r"\d+", " ", s)
    return frozenset(w for w in s.split() if len(w) > 1 and w not in STOPP and w not in
                     ("rechts", "links", "beidseits", "mm", "mm²", "ohne", "wird", "sind", "normwert"))


def aehnlich(a, b):
    return 2 * len(a & b) / (len(a) + len(b)) if a and b else 0.0


@functools.lru_cache(None)
def _normal(nerven):
    V = vorlagen()
    return [(n, i, _w(s)) for n in nerven if n in V for i, a in enumerate(V[n]) for s in a]


# Aussagen, die einen Satz nie zum Normalsatz machen, auch wenn er der Vorlage ähnelt
BEFUND = re.compile(
    r"(?i)verdick|einengung|eingeengt|(?<!kein nachweis einer )atroph|verfett|ödem|status post|\bst\.? ?p|zustand nach|verlagert|"
    r"luxat|subluxat|echoarm|echogenitäts?steigerung|neurom|auftreibung|kompri|kompress|tendovagin|bursitis|narb|motilit|ganglion|"
    r"zyst|lipom|konflikt|schnapp|echoverm|vermehrt|aufgetrieben|syndrom|läsion|axonot|variante|akzessor|raumford|hypertroph")
VERNEINT = re.compile(r"(?i)\bkein\w*|\bohne\b|\bnicht\b|unauffällig|regelrecht|normal|seitensymm|\bnw\b|erhalten")


def ist_positiv(s):
    """Beschreibt der Satz eine Auffälligkeit (und nicht nur deren Fehlen)?"""
    for m in BEFUND.finditer(s):
        davor = s[:m.start()]
        davor = re.split(r"(?i),|;|\bjedoch\b|\baber\b|\bbei\b", davor)[-1]
        if not re.search(r"(?i)\bkein\w*|\bohne\b|\bnicht\b|\bnw\b|unauffällig", davor):
            return True
    return False


def zuordnen(satz, nerven):
    """→ (nerv, absatz, ähnlichkeit) des ähnlichsten Vorlagensatzes."""
    w = _w(satz)
    best = (None, None, 0.0)
    for n, i, nw in _normal(nerven):
        a = aehnlich(w, nw)
        if a > best[2]:
            best = (n, i, a)
    return best


ERG = re.compile(r"(?i)^\s*(?:gesamt)?(?:ergebnis|beurteilung|zusammenfassung|diagnose)\s*:?\s*$")
SKIP = re.compile(r"(?i)^[-\s]*bitte wenden|mit bestem dank|herzlichem gruß|priv\. ?doz|^anmerkung:|^einschätzung:|^⟦|^mit freundlich")


def ist_titel(z):
    s = z.strip()
    if re.match(r"(?i)^(?:N\.|Nn\.|Nervus|Plexus)\s[^.,;]{3,45}:?$", s) and nerven_im_titel(s) and len(s.split()) <= 5:
        return True
    if re.match(r"(?i)^hochauf\w+ (?:ultraschall|sonogra)", s) and len(s.split()) <= 14:
        s = s.rstrip(".")
    return bool(UNTERSUCHUNG.search(s)) and len(s) < 190 and not s.endswith(".") and not Z.NUMMER_RE.match(s) \
        and bool(re.match(r"(?i)(hochauf|sono|ultraschall|nerven|duplex)", s))


def zerlegen(rec):
    """→ {abschnitte:[{titel,nerven,absaetze:[[satz]]}], ergebnis:[punkt]}"""
    ab, erg, cur, im_erg = [], [], None, False
    for z in rec["z"]:
        s = z.strip()
        if not s or SKIP.search(s):
            continue
        if ERG.match(s):
            im_erg = True
            continue
        m = re.match(r"(?i)^(?:ergebnis|beurteilung)\s*:\s*(\S.*)$", s)
        if m:
            im_erg = True
            s = m.group(1)
        if ist_titel(s):
            im_erg = False
            cur = {"titel": s, "nerven": nerven_im_titel(s), "absaetze": []}
            ab.append(cur)
            continue
        if im_erg:
            erg.append(s)
        else:
            if cur is None:
                cur = {"titel": "", "nerven": [], "absaetze": []}
                ab.append(cur)
            # Titel ohne Nerv („Nervenultraschall“, Bereich): der Einleitungssatz nennt ihn
            m = re.match(r"(?i)darstellung\s+(?:des|der)\s+((?:nn?\.|nervus|plexus)\s.{3,60}?)\s+(?:vo[mn]|ab|an|bis|inkl|sowie|infra|supra)\b", s)
            if m and (not cur["nerven"] or cur.get("abgeleitet")):
                n = nerven_im_titel(m.group(1))
                if n and n != cur["nerven"]:
                    cur = {"titel": cur["titel"], "nerven": n, "absaetze": [], "abgeleitet": True}
                    ab.append(cur)
            cur["absaetze"].append(saetze(s))
    return {"abschnitte": ab, "ergebnis": erg}


SCHWELLE = 0.72


def erlaubt(x, ner):
    """Mögliche Stationen eines Satzes: belegt = genau eine; Absatz ohne Vorlagensatz = die Lücke zwischen den Nachbarn."""
    if x["station"]:
        return [x["station"]]
    d, n = x.get("davor"), x.get("danach")
    if not d and not n:
        return []
    nerv = (d or n)[0]
    if d and n and d[0] != n[0]:
        return [d, n]
    letzte = len(vorlagen()[nerv]) - 1
    a, b = (d[1] if d else 0), (n[1] if n else letzte + 1)
    mitte = [(nerv, i) for i in range(a + 1, b)]
    if mitte:
        return mitte                                    # Absatz ersetzt den/die fehlenden Vorlagenabsätze
    return [t for t in ((nerv, a), (nerv, b)) if 0 < t[1] <= letzte]   # eigener Absatz dazwischen


def saetze_mit_station(ab):
    """Je Satz: Absatz-Nr., Station (nerv, vorlagenabsatz) oder None, Art normal|eigen, ob Station aus Normalsätzen
    desselben Absatzes belegt („anker“) oder nur aus der Lage („lage“)."""
    ner = tuple(n for n in ab["nerven"] if n in VORLAGEN)
    out, stationen = [], []
    for ai, absatz in enumerate(ab["absaetze"]):
        stimmen, zeilen = {}, []
        for s in absatz:
            n, i, a = zuordnen(s, ner)
            pos = ist_positiv(s)
            # umformulierter Vorlagensatz („… mit Echogenitätssteigerung …“) trägt die Station, bleibt aber eigener Satz
            if a >= 0.6:
                stimmen[(n, i)] = stimmen.get((n, i), 0) + a
            zeilen.append({"s": s, "a": ai, "art": "normal" if a >= SCHWELLE and not pos else "eigen", "pos": pos,
                           "vorlage": (n, i) if a >= 0.6 else None})
        st = max(stimmen, key=stimmen.get) if stimmen else None
        stationen.append(st)
        for x in zeilen:
            x["station"], x["beleg"] = st, "anker" if st else None
        out += zeilen
    for x in out:
        if x["station"] is None:
            x["davor"] = next((stationen[j] for j in range(x["a"] - 1, -1, -1) if stationen[j]), None)
            x["danach"] = next((stationen[j] for j in range(x["a"] + 1, len(stationen)) if stationen[j]), None)
        x["erlaubt"] = erlaubt(x, ner)
    return out


def ist_mess(p, anteil=20, samen="nervenkarte-n1"):
    """Feste, zufällige ~20 % je Patient (nicht je Befund, sonst lernt man am selben Patienten)."""
    return int(hashlib.sha256((samen + str(p)).encode()).hexdigest(), 16) % 100 < anteil


def laden(pfad, dd="rg"):
    return [r for r in map(json.loads, open(pfad, encoding="utf-8")) if dd is None or r["dd"] == dd]
