"""Wortlaut-Jahresauswertung (wortlaut-jahresauswertung-n1, 12.12.2026) – Stufe 1, lokal, ohne KI.

Eingabe: maskierte Befunde je Monat (JSONL von tools/wortlaut/vm/wl_extrakt.py, Zeilen „z“ = Befundteil, „Ergebnis:“
trennt das Ergebnis). Ausgabe: Abschnitte (Titel → Region), Sätze (Beschreibung/Ergebnis), Normal-Erkennung gegen
templates.json/ordi_bausteine.json, Schablonen (Seite/Grad/Zahlen/Höhen als Platzhalter) mit Häufigkeit.
Nichts davon wirkt auf KaiScribe.
"""
from __future__ import annotations

import collections
import json
import os
import re
import unicodedata

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HIER))

# ── Regionen ────────────────────────────────────────────────────────────────────────────────────────────────────────
# Reihenfolge zählt (erste passende Regel gewinnt). Schlüsselwörter auf kleingeschriebenen Titel.
REGIONEN = [
    ("Mammo", r"mammo|mamma|brust(?!wirbel|bein|korb)|axill|tomosynth"),
    ("DEXA", r"osteodensitometr|knochendichte(?!screening)|dexa|ganzkörperzusammensetzung|körperzusammensetzung|fettmessung|körperfett|tbs\b"),
    ("Phlebo", r"phlebograph"),
    ("Schluckakt", r"schluck|ösophag|oesophag|breischluck|videokinematograph"),
    ("Gefäß-Duplex", r"duplex|doppler|halsgefäß|carotis|karotis|beinvenen|beinarterien|armvenen|gefäß|aorta"),
    ("Nerven-Sono", r"\bn\.\s|nervus|nerv\b|nerven|karpaltunnel|kubitaltunnel|ultraschall n\.|ulnaris|medianus|radialis|peroneus|tibialis\b"),
    ("Schilddrüse/Hals", r"schilddrüse|halsweichteil|lymphknoten|speicheldrüse|parotis|\bhals\b"),
    ("Abdomen", r"abdomen|oberbauch|unterbauch|leber|niere|harnblase|prostata|harntrakt|bauch|milz|pankreas|gallenblase|retroperiton|urogra"),
    ("Säuglingshüfte", r"säugling|hüftsono|graf\b|neugeborenen"),
    ("Knochenalter", r"knochenalter|handwurzel.*alter|skelettalter"),
    ("Ganzbein", r"ganzbein|beinachse|beinlänge|tragelinie|lama\b"),
    ("Wirbelsäule gesamt", r"gesamte[n]? wirbelsäule|ganzwirbelsäule|gesamtwirbelsäule|^wirbelsäule|ganzaufnahme der wirbelsäule|wirbelsäulenganz|ganze wirbelsäule|skoliose|\bgws\b"),
    ("HWS", r"\bhws\b|halswirbel|zervikal|cervikal|dens\b|atlas"),
    ("BWS", r"\bbws\b|brustwirbel|thorakal"),
    ("LWS", r"\blws\b|lendenwirbel|lumbal|kreuzbein|sakrum|sacrum|steißbein|os coccygis|steissbein"),
    ("Thorax", r"thorax|lunge|rippe|sternum|brustbein|herz"),
    ("Schädel/Gesicht", r"schädel|nnh|nasennebenhöhle|orthopantomogramm|opg|jochbogen|nasenbein|kiefer|felsenbein|sella|orbita|fernröntgen|gesichtsschädel|unterkiefer|oberkiefer|zahn|panorama|volumentomograph|\bdvt\b"),
    ("Schulter", r"schulter|clavicula|klavikula|schlüsselbein|scapula|skapula|schulterblatt|ac-gelenk|acromio|akromio|humeruskopf|oberarm|humerus"),
    ("Ellbogen/Unterarm", r"ellbogen|ellenbogen|unterarm|olecranon|radiusköpfchen"),
    ("Hand", r"hand|händ|finger|daumen|kahnbein|scaphoid|skaphoid|karpal|carpal|dig\.|metacarp|metakarp|rhizarthr"),
    ("Hüfte/Becken", r"hüft|becken|\bisg\b|iliosakral|sakroiliakal|si-gelenk|symphyse|femurkopf|coxa|leiste|trochanter"),
    ("Knie", r"knie|patella|tibiakopf|femurkondyl|unterschenkel|oberschenkel|femur|tibia|fibula"),
    ("Fuß", r"fuß|fuss|füß|füss|vorfuß|zehe|großzehe|sprunggelenk|\bosg\b|\busg\b|ferse|calcaneus|kalkaneus|fersenbein|achillessehne|metatars|talus|hallux"),
    ("Weichteil-Sono", r"sonograph|ultraschall|weichteil|hernie|bauchwand|lipom|bursa"),
]
REGION_RE = [(n, re.compile(p)) for n, p in REGIONEN]
STAMM = {"kp", "rg"}

ERG_RE = re.compile(r"^\s*(ergebnis|beurteilung|zusammenfassung|diagnose|befundergebnis)\s*:?\s*$", re.I)
ERG_INLINE = re.compile(r"^\s*(ergebnis|beurteilung)\s*:\s*(\S.*)$", re.I)
SKIP_RE = re.compile(r"^-+\s*bitte wenden\s*-+$|^befundnachtrag|^nachtrag\b|^klassifikation|^klassifikationwert", re.I)
BEFUNDWORT = re.compile(r"unauffällig|regelrecht|normal|\bkein|zeigt|nachweis|arthrose|fraktur|veränder|degenerat|erguss|osteophyt|skleros|zyste|verkalk|unverändert|\bist\b|\bsind\b|hinweis|verdacht|zustand nach|z\. ?n\.", re.I)
NUMMER_RE = re.compile(r"^\s*(\d{1,2})[.)]\s+")


ERG_HINWEIS = [
    ("LWS", r"\b(?:L|LWK)\s?\d|lumbal|lumbo|sacral|sakral|lws"), ("HWS", r"\b(?:C|HWK)\s?\d|zervikal|cervikal|hws|unkovertebral"),
    ("BWS", r"\b(?:Th|BWK)\s?\d|thorakal|bws|kyphose"), ("Knie", r"gonarthr|femoropatell|femorotibial|patella|menisk|knie|tibiakopf|gerdy"),
    ("Hüfte/Becken", r"coxarthr|hüft|becken|si-gelenk|sakroiliakal|iliosakral|symphys|trochanter|acetabul"),
    ("Schulter", r"omarthr|schulter|ac-gelenk|acromio|akromio|humeruskopf|supraspinatus|rotatorenmanschette|tendinosis calcarea"),
    ("Fuß", r"fersensporn|hallux|calcane|kalkane|sprunggelenk|metatars|mtp|zehe|achilles|fuß|plantar"),
    ("Hand", r"rhizarthr|daumen|finger|\bmcp|\bpip|\bdip|heberden|bouchard|handgelenk|scaphoid|kahnbein|karpal"),
    ("Ellbogen/Unterarm", r"ellbogen|epicondyl|olecranon|radiusköpfchen"),
    ("Thorax", r"pleura|lunge|pulmo|herz|kardi|infiltrat|zwerchfell|mediastin|stauung|atelektase"),
]
ERG_HINWEIS_RE = [(n, re.compile(p, re.I)) for n, p in ERG_HINWEIS]


def region_von(titel: str):
    t = titel.lower()
    for n, r in REGION_RE:
        if r.search(t):
            return n
    return None


def ist_titel(z: str) -> bool:
    """Untersuchungstitel: kurz, ohne Schlusspunkt, keine nummerierte Ergebniszeile, keine Wertzeile."""
    s = z.strip()
    if not s or NUMMER_RE.match(s) or s.endswith(("!", "?")):
        return False
    reg = region_von(s)
    if reg is None:
        return False
    lang = reg in ("DEXA", "Mammo")
    if len(s) > (220 if lang else 110):
        return False
    if s.endswith("."):
        if len(s.split()) > 7 or BEFUNDWORT.search(s):
            return False
        s = s[:-1]
    if s.endswith(":") and len(s.split()) <= 3:        # „Rechts:“, „LWS:“ = Unterüberschrift, kein Untersuchungstitel
        return False
    if len(s.split()) > (30 if lang else 14) or re.search(r"\d+[,.]\d+\s*(?:g/cm|%|mm|cm|ml)", s):
        return False
    return not BEFUNDWORT.search(s)


# ── Satz-Zerlegung ─────────────────────────────────────────────────────────────────────────────────────────────────
ABK = ["V", "Vv", "A", "Aa", "N", "Nn", "M", "Mm", "Lig", "Ligg", "Proc", "Os", "bzw", "ca", "z.B", "z. B", "u.a", "Z.n",
       "Z. n", "St.p", "St. p", "St", "Dr", "Prof", "Doz", "Pat", "li", "re", "bds", "lat", "med", "ant", "post", "sup",
       "inf", "prox", "dist", "Dig", "Fa", "Nr", "vs", "evtl", "ggf", "max", "min", "mind", "Tub", "Lnn", "Ln", "Art",
       "Gr", "Abb", "ap", "a.p", "p.a", "Mm", "Tbc", "Ca", "susp", "DD", "Vd", "V.a", "i.v", "s.c", "v.a", "d.h", "etc",
       "re.", "li.", "dext", "sin", "inkl", "insb", "Pkt", "o.g", "ehem", "allg", "abh", "entspr", "Proc", "mittl", "seitl"]
_ABK_RE = re.compile(r"\b(" + "|".join(re.escape(a) for a in sorted(set(ABK), key=len, reverse=True)) + r")\.(?=\s)")


def saetze(zeile: str):
    s = NUMMER_RE.sub("", zeile.strip())
    s = _ABK_RE.sub(lambda m: m.group(1) + "§", s)
    s = re.sub(r"(\d)\.(?=\s*\d)", r"\1§", s)                # 3.5 / Dezimal
    s = re.sub(r"\b([IVX]{1,4}|\d{1,2})\.(?=\s+[a-zäöü])", r"\1§", s)   # „Grad II. gering“ selten; Ordnungszahlen
    teile = re.split(r"(?<=[.!?])\s+(?=[A-ZÄÖÜ0-9⟦„\"(])", s)
    return [t.replace("§", ".").strip() for t in teile if len(t.strip()) > 1]


# ── Normalisierung / Schablone ─────────────────────────────────────────────────────────────────────────────────────
SEITE = r"(?:rechts|links|beidseits|beidseitig|bds\.?|re\.|li\.|rechtsseitig|linksseitig|dext(?:ra|er)?\.?|sin(?:istra|ister)?\.?|beider(?:seits)?|rechte[nrms]?|linke[nrms]?|beide[nrms]?)"
GRAD = (r"(?:gering(?:st)?(?:gradig)?(?:e[nrms]?)?|leicht(?:gradig)?(?:e[nrms]?)?|minimal(?:e[nrms]?)?|diskret(?:e[nrms]?)?|beginnend(?:e[nrms]?)?"
        r"|mäßig(?:gradig)?(?:e[nrms]?)?|mittel(?:gradig)?(?:e[nrms]?)?|mäßiggradig(?:e[nrms]?)?|deutlich(?:e[nrms]?)?"
        r"|hochgradig(?:e[nrms]?)?|ausgeprägt(?:e[nrms]?)?|fortgeschritten(?:e[nrms]?)?|schwer(?:e[nrms]?)?|massiv(?:e[nrms]?)?|stark(?:e[nrms]?)?)")
HOEHE = r"(?:\b(?:C|Th|TH|L|S|BWK|LWK|HWK|HW|BW|LW)\s?\d{1,2}(?:\s?[/-]\s?(?:C|Th|L|S)?\s?\d{1,2})?\b)"
STRAHL = r"(?:\b(?:Dig(?:itus)?\.?\s?|D\s?|MCP\s?|MTP\s?|PIP\s?|DIP\s?|Strahl\s?|Zehe\s?|Finger\s?|MT\s?|MC\s?)(?:[IVX]{1,4}|\d)\b)"
ZAHL = r"(?:\d+(?:[.,]\d+)?(?:\s?[-–x×]\s?\d+(?:[.,]\d+)?)*\s?(?:mm|cm|ml|°|%|grad\b|mmhg|cm/s|m/s)?)"


def _ascii(s):
    return unicodedata.normalize("NFKC", s)


def norm_basis(s: str) -> str:
    s = _ascii(s).lower()
    s = re.sub(r"[„“\"'`´]", "", s)
    s = re.sub(r"[^\wäöüß⟦⟧<>/%° ]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def schablone(s: str) -> str:
    """Satz → Schablone: Seite/Grad/Höhe/Strahl/Zahl als Platzhalter, klein, ohne Satzzeichen."""
    t = _ascii(s)
    t = re.sub(HOEHE, " <Höhe> ", t)
    t = re.sub(STRAHL, " <Strahl> ", t, flags=re.I)
    t = re.sub(r"⟦[^⟧]*⟧", " <X> ", t)
    t = re.sub(ZAHL, " <Zahl> ", t, flags=re.I)
    t = re.sub(r"\b" + SEITE + r"(?=\W|$)", " <Seite> ", t, flags=re.I)
    t = re.sub(r"\b" + GRAD + r"\b", " <Grad> ", t, flags=re.I)
    t = t.lower()
    t = re.sub(r"[^\wäöüß<> ]+", " ", t)
    t = re.sub(r"(<seite>\s*)+", "<seite> ", t)
    return re.sub(r"\s+", " ", t).strip()


# ── Normalsätze aus Vorlagen ───────────────────────────────────────────────────────────────────────────────────────
def normalsaetze():
    """{schablone: (vorlage, teil)} aus templates.json (body + ergebnis) und ordi_bausteine.json."""
    out = {}
    t = json.load(open(os.path.join(REPO, "templates.json"), encoding="utf-8"))
    for k, v in t.items():
        if not isinstance(v, dict):
            continue
        for teil, text in (("B", v.get("body") or ""), ("E", v.get("ergebnis") or "")):
            for z in text.split("\n"):
                for s in saetze(z):
                    out.setdefault(schablone(s), (v.get("display_name") or k, teil))
    b = json.load(open(os.path.join(REPO, "ordi_bausteine.json"), encoding="utf-8")).get("bausteine", {})
    for k, v in b.items():
        for feld, teil in (("text", "B"), ("befund", "B"), ("ergebnis", "E")):
            for z in str(v.get(feld) or "").split("\n"):
                for s in saetze(z):
                    out.setdefault(schablone(s), ("Baustein " + k, teil))
    out.pop("", None)
    return out


# ── Befund → Abschnitte ────────────────────────────────────────────────────────────────────────────────────────────
def abschnitte(rec):
    """→ [{titel, region, b: [zeilen], e: [zeilen]}]; Ergebnis nach „Ergebnis:“ (CDA-Abschnitt oder Inline)."""
    teile, cur, im_erg = [], None, False
    erg_global = []
    letzte_titel_region = None
    for z in rec.get("z", []):
        s = z.strip()
        if not s or SKIP_RE.search(s):
            continue
        if ERG_RE.match(s):
            im_erg = True
            continue
        m = ERG_INLINE.match(s)
        if m:
            im_erg = True
            s = m.group(2)
        if not im_erg and ist_titel(s):
            cur = {"titel": s, "region": region_von(s), "b": [], "e": []}
            teile.append(cur)
            letzte_titel_region = cur["region"]
            continue
        if im_erg and ist_titel(s) and region_von(s) != letzte_titel_region and teile and any(
                t["region"] == region_von(s) for t in teile):
            # Ergebnis-Unterüberschrift einer anderen Region („HWS“ im Sammel-Ergebnis)
            cur = next(t for t in teile if t["region"] == region_von(s))
            letzte_titel_region = cur["region"]
            continue
        if im_erg and ist_titel(s) and not any(t["region"] == region_von(s) for t in teile):
            # neuer Titel nach einem Ergebnis = nächster Untersuchungsteil (Ergebnis je Teil, Inline-Format)
            cur = {"titel": s, "region": region_von(s), "b": [], "e": []}
            teile.append(cur)
            letzte_titel_region = cur["region"]
            im_erg = False
            continue
        if cur is None:
            cur = {"titel": "", "region": None, "b": [], "e": []}
            teile.append(cur)
        if im_erg:
            erg_global.append((cur, s))
        else:
            cur["b"].append(s)
    # Ergebniszeilen verteilen: eine Region → alle dorthin; mehrere → nach Stichwort, sonst zum aktuellen Teil
    regs = [t for t in teile if t["region"]]
    for cur, s in erg_global:
        ziel = cur
        if len({t["region"] for t in regs}) > 1:
            r = region_von(s)
            treffer = [t for t in regs if t["region"] == r] if r else []
            if not treffer:
                for n, rr in ERG_HINWEIS_RE:
                    if rr.search(s) and any(t["region"] == n for t in regs):
                        treffer = [t for t in regs if t["region"] == n]
                        break
            if treffer:
                ziel = treffer[0]
        ziel["e"].append(s)
    return teile


def befunder(rec):
    dd = (rec.get("dd") or rec.get("sd") or "").lower()
    if dd in STAMM:
        return dd, ""
    if re.fullmatch(r"ben\d+[kr]?", dd):
        return dd, "Vertreter (" + dd + ")"
    return dd or "?", "Vertreter (" + (dd or "?") + ")"


def blatt_fuer(rec, region):
    codes = (rec.get("codes") or "").lower()
    if region == "Mammo" or (region is None and (rec.get("mammo") or re.search(r"\bmam", codes))):
        return "Mammo"
    if region == "DEXA":
        return "DEXA"
    return region or "Sonstige"


def zerlegen(dateien, normal=None):
    """→ (saetze_liste, statistik). Ein Eintrag je Satzvorkommen:
    {id, blatt, region, titel, teil B/E, satz, schablone, normal, vertreter}."""
    normal = normal if normal is not None else normalsaetze()
    out, st = [], collections.Counter()
    for d in dateien:
        for line in open(d, encoding="utf-8"):
            rec = json.loads(line)
            st["befunde"] += 1
            kz, vertr = befunder(rec)
            st["vertreter" if vertr else "stamm"] += 1
            teile = abschnitte(rec)
            for t in teile:
                blatt = blatt_fuer(rec, t["region"])
                for teil in ("b", "e"):
                    for z in t[teil]:
                        for s in saetze(z):
                            sch = schablone(s)
                            if not sch:
                                continue
                            out.append({"id": rec["id"], "blatt": blatt, "titel": t["titel"], "teil": teil.upper(),
                                        "satz": s, "sch": sch, "normal": sch in normal, "vertreter": vertr,
                                        "kz": kz, "m": rec.get("m")})
    return out, st
