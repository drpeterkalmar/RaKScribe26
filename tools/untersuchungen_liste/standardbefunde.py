#!/usr/bin/env python3
r"""Neue Hauptansicht „Standardbefunde“ (untersuchungen-liste-regionen-n4, Go Georg 13.12.2026):
EINE Zeile je Standardbefund (Vorlage), je Modalität ein Blatt, darin nach Region von Kopf bis Fuß.
Reine Datenfunktionen (ohne Netz) – das Schreiben ins Sheet macht bauen.ins_sheet."""
from __future__ import annotations

import re

import vorschlaege as VS

MODALITAETEN = ["Röntgen", "Ultraschall", "Mammographie", "DEXA", "DVT", "Durchleuchtung-Funktion", "Infiltration-Intervention", "MRT", "CT"]
MOD_LANG = {"Durchleuchtung-Funktion": "Durchleuchtung/Funktion", "Infiltration-Intervention": "Infiltration/Intervention"}
BLATT = {m: m for m in MODALITAETEN}
SPALTEN_S = ["Modalität", "Region", "Titel (Langform)", "Normaltext (voll)", "Normal-Ergebnis", "CAS-Leistungen (Kürzel)",
             "Häufigkeit 12 Mon. (Summe)", "Regeln (IDs)", "Status", "Ähnlich/doppelt zu (Titel + Text)", "Vorschlag Hermes",
             "Georg: ok / ändern / neu", "Georg: Korrektur (Freitext)", "Kommentar", "Schlüssel"]
VORSCHLAG_MARKE = "VORSCHLAG – bitte prüfen"

# Region je Modalität: (Reihenfolge der Regionen von Kopf bis Fuß, [(Region, Regex auf Anzeigename+Schlüssel)] in Prüfreihenfolge)
_RO_ORDER = ["Schädel/NNH/Zähne", "HWS", "Schulter/Arm/Hand", "Thorax/Abdomen", "BWS/LWS/Becken/ISG", "Hüfte/Oberschenkel", "Knie",
             "Unterschenkel/Sprunggelenk/Fuß", "Ganzbein/Gesamte WS", "Sonstige"]
_RO_RX = [("Ganzbein/Gesamte WS", r"ganzbein|gesamte wirbels|ganzaufnahme der wirbels|hws und lws|wirbelsäule_gesamt"),
          ("Hüfte/Oberschenkel", r"hüft|femurkopf|oberschenkel"),
          ("Schädel/NNH/Zähne", r"schädel|nasen|orbita|jochbogen|kiefer|orthopanto|gesicht|felsen|sella|schläfen"),
          ("HWS", r"halswirbel|schrägaufnahme der hals"),
          ("Schulter/Arm/Hand", r"schulter|clavic|akromio|scapula|oberarm|ellbogen|unterarm|hand|karpal|navicul|skaphoid|finger|daumen"),
          ("Thorax/Abdomen", r"thorax|sternum|sternoklav|hemithorax|abdomen|niere"),
          ("BWS/LWS/Becken/ISG", r"brustwirbel|lendenwirbel|becken|iliosakral|kreuzbein|steiß"),
          ("Knie", r"knie|patella|defilee"),
          ("Unterschenkel/Sprunggelenk/Fuß", r"unterschenkel|sprunggelenk|fuß|calcaneus|zehe|vorfuß|mittelfuß")]
_US_ORDER = ["Hals/Schilddrüse", "Mamma", "Abdomen", "Unterbauch/Becken", "Weichteile/Muskulatur", "Gelenke/Sehnen", "Gefäße", "Nerven",
             "Allgemein"]
_US_RX = [("Mamma", r"mamma"),
          ("Hals/Schilddrüse", r"schilddrüse|halsweichteile"),
          ("Nerven", r"nerv|plexus"),
          ("Gefäße", r"duplex|gefäß|gefaess|aorta|vene|varizen|arterie"),
          ("Gelenke/Sehnen", r"schultergelenk|achilles|sehne"),
          ("Weichteile/Muskulatur", r"weichteile|bauchdecke|muskulatur|oberschenkel|unterschenkel|gastrocnemius"),
          ("Unterbauch/Becken", r"unterbauch|skrot"),
          ("Abdomen", r"abdomen|oberbauch|nieren"),
          ("Allgemein", r"allgemein")]
_DL_ORDER = ["Schluckakt/Magen-Darm", "Urogramm", "HSG", "Phlebographie"]
_DL_RX = [("Schluckakt/Magen-Darm", r"schluck|ösophagus|oesophagus|magen|mdp"), ("Urogramm", r"urogramm"),
          ("HSG", r"hysterosalp"), ("Phlebographie", r"phlebo")]
_MR_ORDER = ["Kopf/Hals", "Thorax/Mamma", "Abdomen/Becken", "Wirbelsäule/ISG", "Schulter/Arm/Hand", "Hüfte/Knie/Fuß"]
_MR_RX = [("Wirbelsäule/ISG", r"wirbelsäule|iliosakral"),
          ("Hüfte/Knie/Fuß", r"hüft|knie|sprung|becken- und bein"),
          ("Schulter/Arm/Hand", r"schulter|handgelenk"),
          ("Thorax/Mamma", r"thorax|mamma"),
          ("Abdomen/Becken", r"leber|nebenniere|hoden|mrcp|cholangio|nierenarterien"),
          ("Kopf/Hals", r"gehirn|hypophyse|gehörg|nasennebenh|hals|kiefergelenk|craniell")]
_CT_ORDER = ["Kopf", "Thorax", "Abdomen", "Wirbelsäule", "Angiographie/Polytrauma"]
_CT_RX = [("Kopf", r"cct"), ("Thorax", r"thorax"), ("Abdomen", r"abdomen"), ("Wirbelsäule", r"wirbelsäule"),
          ("Angiographie/Polytrauma", r"angiograph|polytrauma")]
REGIONEN = {"Röntgen": (_RO_ORDER, _RO_RX), "Ultraschall": (_US_ORDER, _US_RX), "Durchleuchtung-Funktion": (_DL_ORDER, _DL_RX),
            "MRT": (_MR_ORDER, _MR_RX), "CT": (_CT_ORDER, _CT_RX),
            "Mammographie": (["Mamma"], []), "DEXA": (["LWS/Hüfte", "Ganzkörper"], []), "DVT": (["Zähne/Kiefer"], []),
            "Infiltration-Intervention": (["Weichteile/Muskulatur", "Gelenke/Sehnen", "Sonstige"], [])}


def modalitaet(key, name):
    k = (key or "").lower()
    t = ("%s %s" % (key, name)).lower()
    if k.startswith("mr"):
        return "MRT"
    if re.match(r"(cct|ct_|polytrauma)", k):
        return "CT"
    if k.startswith("mammographie"):
        return "Mammographie"
    if "dexa" in k or "knochendichte" in k:
        return "DEXA"
    if k.startswith("dvt"):
        return "DVT"
    if "gezielte_blockade" in k:
        return "Infiltration-Intervention"
    if re.search(r"durchleuchtung|videokinemato|oesophagus_magen|hysterosalp|urogramm|phlebograph", t):
        return "Durchleuchtung-Funktion"
    if re.search(r"sono|ultraschall|varizen", t):
        return "Ultraschall"
    return "Röntgen"


def region(mod, key, name):
    k = (key or "").lower()
    if mod == "DEXA":
        return "LWS/Hüfte"
    if mod == "Mammographie":
        return "Mamma"
    if mod == "DVT":
        return "Zähne/Kiefer"
    if mod == "Infiltration-Intervention":
        return "Gelenke/Sehnen"
    t = ("%s %s" % (key, name)).lower().replace("_", " ")
    order, rx = REGIONEN[mod]
    for r, p in rx:
        if re.search(p, t):
            return r
    return "Sonstige" if mod == "Röntgen" else order[-1]


def region_rang(mod, reg):
    order = REGIONEN[mod][0]
    return order.index(reg) if reg in order else len(order)


def _regeln_ids(D, reg_set):
    ids = [r["id"] for r in D["regeln"] if r["regionen"] and set(r["regionen"]) & reg_set]
    return ids


def baue_zeilen(D, T, CV):
    """→ {Modalität: [Zeilen-dict]} – eine Zeile je Vorlage + je Vorschlag, sortiert Region (Kopf→Fuß), dann Häufigkeit."""
    haeuf = D.get("haeufig", {})
    soll_k, soll_v = set(D.get("soll_kuerzel", [])), set(D.get("soll_vorlagen", []))
    bodies = {v["key"]: v["body"] for v in D["vorlagen"]}
    hinweis_inv = {}
    for vk, kl in VS.ZUORDNUNG_HINWEIS.items():
        hinweis_inv[vk] = kl
    out = {m: [] for m in MODALITAETEN}
    for v in D["vorlagen"]:
        k = v["key"]
        if k in ("allgemein",) or k.startswith("baustein:"):
            continue
        name = v["name"] or k
        mod = modalitaet(k, name)
        reg = region(mod, k, name)
        reg_set = set(CV.regionen(name + " " + k))
        rids = _regeln_ids(D, reg_set)
        nutzer = sorted(v["nutzer"], key=lambda u: (-haeuf.get(u, 0), u))
        st = []
        if v["nutzer"]:
            st.append("✅ vorhanden")
        else:
            st.append("⚠ verwaist (keine CAS-Leistung nutzt sie)")
        if v["aehnlich"]:
            kk, q = sorted(v["aehnlich"], key=lambda x: -x[1])[0]
            st.append("⚠ doppelt/ähnlich (%s)" % ("IDENTISCH" if bodies[kk] == v["body"] else "%d %% ähnlich" % min(99, int(q * 100))))
        if not (any(u in soll_k for u in v["nutzer"]) or k in soll_v):
            st.append("⚠ ohne Soll-Fall")
        vor = []
        if k in hinweis_inv:
            vor.append("Mögliche weitere Zuordnung (CAS-Kürzel ohne Vorlage): %s – bitte prüfen%s" % (
                ", ".join(hinweis_inv[k]), "; Mammographie hat eigene Regeln, nur von Hand" if mod == "Mammographie" else ""))
        out[mod].append({"mod": mod, "region": reg, "titel": name, "body": v["body"], "ergebnis": v["ergebnis"],
                         "kuerzel": nutzer, "haeufig": v["haeufig"], "regeln": rids, "status": st, "aehnlich": v["aehnlich"],
                         "vorschlag": " | ".join(vor), "kommentar": "", "key": k, "ist_vorschlag": False})
    for p in VS.VORSCHLAEGE:
        mod = {"Infiltration/Intervention": "Infiltration-Intervention", "Durchleuchtung/Funktion": "Durchleuchtung-Funktion"}.get(p["mod"], p["mod"])
        reg = p["region"]
        reg_set = set(CV.regionen(p["titel"]))
        out[mod].append({"mod": mod, "region": reg, "titel": p["titel"], "body": p["body"], "ergebnis": p["ergebnis"],
                         "kuerzel": sorted(p["kuerzel"], key=lambda u: (-haeuf.get(u, 0), u)),
                         "haeufig": sum(haeuf.get(u, 0) for u in p["kuerzel"]), "regeln": _regeln_ids(D, reg_set),
                         "status": [VORSCHLAG_MARKE, "(keine Vorlage vorhanden – %d CAS-Kürzel ohne Standardbefund)" % len(p["kuerzel"])],
                         "aehnlich": [], "vorschlag": "Stil nach Ordi-Vorlage: " + p["stil"],
                         "kommentar": "Quelle: " + p["stil"] + "; " + p["quelle"] + "; Wortlaut-Jahresauswertung (CAS) auf dem Mac nicht verfügbar",
                         "key": "VORSCHLAG-" + p["id"], "ist_vorschlag": True})
    for m in out:
        out[m].sort(key=lambda z: (region_rang(m, z["region"]), -z["haeufig"], z["titel"].lower()))
    return out


def zeilen_blatt(z_liste, D, T, wortdiff, klemme):
    """→ (Zeilen mit Kopfzeile, rich [(zeile, spalte, [(s,e)])], Hilfsdaten {"regionen": [(zeile, regionsname)], "vorschlaege": [zeile]})."""
    iN, iA = SPALTEN_S.index("Normaltext (voll)"), SPALTEN_S.index("Ähnlich/doppelt zu (Titel + Text)")
    rows, rich, regs, vors = [SPALTEN_S], [], [], []
    bodies = {v["key"]: v["body"] for v in D["vorlagen"]}
    for z in z_liste:
        zi = len(rows)
        spA = ""
        if z["aehnlich"]:
            kk, q = sorted(z["aehnlich"], key=lambda x: -x[1])[0]
            ra, rb, ident = wortdiff(z["body"], bodies[kk])
            kopf = ("IDENTISCH – " if ident else "") + "%s (%s) – %s" % (T[kk].get("display_name") or kk, kk,
                                                                       "Wortlaut gleich" if ident else "%d %% ähnlich" % min(99, int(q * 100)))
            weitere = ["%s – %d %%" % (T[b].get("display_name") or b, min(100, int(qq * 100)))
                       for b, qq in sorted(z["aehnlich"], key=lambda x: -x[1])[1:6]]
            if weitere:
                kopf += "\nweitere ähnliche: " + "; ".join(weitere)
            spA = kopf + "\n\n" + bodies[kk]
            if ra:
                rich.append((zi, iN, klemme(ra, 45000)))
            off = len(kopf) + 2
            if ident:
                rich.append((zi, iA, [(0, len("IDENTISCH"))]))
            if rb:
                rich.append((zi, iA, klemme([(s0 + off, e0 + off) for s0, e0 in rb], 45000)))
        if z["ist_vorschlag"]:
            vors.append(zi)
        if not regs or regs[-1][1] != z["region"]:
            regs.append((zi, z["region"]))
        rows.append([MOD_LANG.get(z["mod"], z["mod"]), z["region"], z["titel"], z["body"][:45000], z["ergebnis"] or "",
                     ", ".join(z["kuerzel"][:60]) + (" …" if len(z["kuerzel"]) > 60 else ""), z["haeufig"],
                     ", ".join(z["regeln"][:14]) + (" …+%d" % (len(z["regeln"]) - 14) if len(z["regeln"]) > 14 else ""),
                     "\n".join(z["status"]), spA[:45000], z["vorschlag"][:3000], "", "", z["kommentar"][:3000], z["key"]])
    return rows, [r for r in rich if r[2]], {"regionen": regs, "vorschlaege": vors}
