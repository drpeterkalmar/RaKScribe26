#!/usr/bin/env python3
r"""Übersichtsliste Untersuchungen ↔ Standardbefunde ↔ Regeln (untersuchungen-vorlagen-regeln-liste-n2, Georg 12.12.2026).

Georg: „Eine Liste aller Untersuchungen, unsere Standardbefunde und Regeln dazu … Dann kann ich checken was schon da ist,
eventuell doppelt und was noch gemacht gehört.“ KaiScribe-Logik wird NICHT verändert; das Werkzeug liest nur.

Quellen (nur lesen):
  * dieses Repo: templates.json, ordi_bausteine.json, tests/regel_register/{regeln,soll_faelle,soll_altbestand}.json,
    source_code/cas_vorlagen.py (Sonderwege Patella/Ganzwirbelsäule/Phlebo/Funktion)
  * ris-mods/katalog (privat, NICHT ins öffentliche Repo kopieren): leistungskatalog_kuerzel.tsv, kuerzel_vorlage.tsv,
    titel_katalog.tsv
  * Häufigkeit 12 Monate: Ausgabe von tools/vm/leistungen_haeufigkeit.py (nur Zähler, keine Patientendaten)
Das Ergebnis liegt NUR im Google-Sheet (Ordi-Drive, Georg + Peter) und in ~/dev/RaKScribe26-work/untersuchungen_liste/.

  python3 tools/untersuchungen_liste/bauen.py --haeufig <datei> [--ausgabe <ordner>]            → nur Daten (JSON)
  python3 tools/untersuchungen_liste/bauen.py --haeufig <datei> --sheet neu|<spreadsheetId>   → ins Google-Sheet schreiben
"""
from __future__ import annotations

import argparse
import csv
import difflib
import glob
import json
import os
import re
import subprocess
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HIER))
sys.path.insert(0, os.path.join(REPO, "source_code"))
sys.path.insert(0, HIER)
import cas_vorlagen as CV  # noqa: E402

KATALOG = os.path.expanduser("~/dev/ris-mods/katalog")
ARBEIT = os.path.expanduser("~/dev/RaKScribe26-work/untersuchungen_liste")
STANDARDBEFUNDE_ORDNER = "13yGRel0q2WPVOMvEwYCaJbaQcxGhV70N"      # Drive: Standardbefunde
_GWS = sorted(glob.glob(os.path.expanduser("~/.nvm/versions/node/*/bin/gws")))
GWS = _GWS[-1] if _GWS else "gws"

AEHNLICH = 0.90
ROT = {"red": 0.8, "green": 0.0, "blue": 0.0}
GELB = {"red": 1.0, "green": 0.97, "blue": 0.7}
GRUPPE_FARBEN = [{"red": 1.0, "green": 0.95, "blue": 0.75}, {"red": 0.85, "green": 0.93, "blue": 1.0}]
SPALTEN_U = ["Kürzel", "CAS-Text", "Häufigkeit 12 Mon.", "Modalität", "Vorlage(n)", "Titel (Langform)", "Normaltext (voll)",
             "Ähnliche Vorlage (Titel + Ähnlichkeit)", "Ähnlicher Normaltext (voll)", "Normal-Ergebnis", "Zugehörige Regeln (Region)", "Status", "Vorschlag Hermes", "Georg: ok / ändern / neu",
             "Georg: Korrektur (Freitext)"]
SPALTEN_V = ["Vorlage (Schlüssel)", "Gruppe (ähnlich)", "Anzeigename", "Leistungen, die sie nutzen", "Häufigkeit 12 Mon. (Summe)", "Status",
             "Ähnlich/doppelt zu (Titel + Ähnlichkeit)", "Normaltext (voll)", "Normal-Ergebnis", "Georg: ok / ändern / neu",
             "Georg: Korrektur (Freitext)"]
SPALTEN_R = ["Regel-ID", "Region", "Wortlaut / Titel", "Quelle", "Datum", "Status", "Soll-Fall", "Widerspruch / Hinweis",
             "Georg: ok / ändern / neu", "Georg: Korrektur (Freitext)"]
ERKLAERUNG = [
    ["Wie ausfüllen (Georg 12.12.2026) – KaiScribe liest diese Liste später selbst wieder ein."],
    ["1. Blatt „Untersuchungen“: je CAS-Leistung eine Zeile, die häufigsten oben. Spalte „Status“ zeigt: ✅ vorhanden · ⚠ ohne Vorlage · "
     "⚠ doppelt/ähnlich · ⚠ widersprüchlich · ⚠ ohne Soll-Fall · – Abrechnung (braucht keine Vorlage)."],
    ["2. Spalte „Georg: ok / ändern / neu“ per Dropdown wählen: ok = passt · ändern = Text/Titel/Regel soll anders sein · "
     "neu = fehlt, soll neu angelegt werden."],
    ["3. Spalte „Georg: Korrektur“: den richtigen Text hinschreiben (darf den Normaltext direkt umschreiben; bei „neu“ gern mit Titel "
     "in der ersten Zeile). Leer lassen, wenn „ok“."],
    ["4. Blatt „Vorlagen“: jede Vorlage und welche Leistungen sie nutzen. Ohne Leistung = verwaist/doppelt. Ähnliche Vorlagen stehen "
     "nebeneinander. Blatt „Regeln“: alle festgehaltenen Regeln (Widersprüche markiert). Dort ebenfalls ok/ändern/neu."],
    ["Spalte „Vorschlag Hermes“: nur aus vorhandenen Bausteinen/Vorlagen abgeleitet (Quelle genannt), nichts erfunden. "
     "Nichts wird ohne Georgs Wort eingespielt; keine Patientendaten in dieser Liste."],
]


def wortdiff(a, b):
    """Wortweiser Vergleich → (bereiche_a, bereiche_b, identisch). Bereiche = [(start, ende)] in Zeichen des Originaltexts."""
    ta = [(m.start(), m.end(), m.group()) for m in re.finditer(r"\S+", a or "")]
    tb = [(m.start(), m.end(), m.group()) for m in re.finditer(r"\S+", b or "")]
    sm = difflib.SequenceMatcher(None, [t[2] for t in ta], [t[2] for t in tb], autojunk=False)
    ra, rb = [], []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            continue
        if i2 > i1:
            ra.append((ta[i1][0], ta[i2 - 1][1]))
        if j2 > j1:
            rb.append((tb[j1][0], tb[j2 - 1][1]))
    return ra, rb, not ra and not rb


def u16(s, i):
    return len(s[:i].encode("utf-16-le")) // 2


def titel_key(T, k):
    return "%s (%s)" % (T[k].get("display_name") or k, k)


def tsv(pfad, enc="utf-8"):
    with open(pfad, encoding=enc, newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def kopf(s, n=140):
    s = re.sub(r"\s+", " ", s or "").strip()
    return s if len(s) <= n else s[: n - 1] + "…"


def zelle(s, n=45000):
    s = s or ""
    return s if len(s) <= n else s[:n] + " …[gekürzt]"


def _hex(h):
    try:
        b = bytes.fromhex(h)
    except ValueError:
        return h
    try:
        return b.decode("utf-8")
    except UnicodeDecodeError:
        return b.decode("cp1252", errors="replace")


def lade_haeufig(pfad):
    """→ ({kürzel: anzahl}, {kürzel: Vergütungstext}); Zeilen "H<TAB>hex<TAB>anzahl<TAB>besuche<TAB>texthex" (VM-Skript)."""
    h, txt = {}, {}
    for z in open(pfad, encoding="utf-8", errors="replace"):
        t = z.rstrip("\r\n").split("\t")
        if len(t) == 5 and t[0] == "H" and t[2].isdigit():
            k = _hex(t[1]).strip().lower()
            h[k] = h.get(k, 0) + int(t[2])
            if t[4] != "-" and k not in txt:
                txt[k] = _hex(t[4]).strip()
    return h, txt


def baue(haeufig_pfad):
    T = json.load(open(os.path.join(REPO, "templates.json"), encoding="utf-8"))
    reg = json.load(open(os.path.join(REPO, "tests/regel_register/regeln.json"), encoding="utf-8"))["regeln"]
    soll = json.load(open(os.path.join(REPO, "tests/regel_register/soll_faelle.json"), encoding="utf-8"))["faelle"]
    alt = set(json.load(open(os.path.join(REPO, "tests/regel_register/soll_altbestand.json"), encoding="utf-8"))["regeln"])
    ordi = json.load(open(os.path.join(REPO, "ordi_bausteine.json"), encoding="utf-8"))["bausteine"]
    kat = {r["kuerzel"].strip().lower(): r for r in tsv(os.path.join(KATALOG, "leistungskatalog_kuerzel.tsv"))}
    zuo = {r["kuerzel"].strip().lower(): r for r in tsv(os.path.join(KATALOG, "kuerzel_vorlage.tsv"))}
    tit = {r["kuerzel"].strip().lower(): r for r in tsv(os.path.join(KATALOG, "titel_katalog.tsv"))}
    haeuf, db_text = lade_haeufig(haeufig_pfad)

    # ── Soll-Fälle: welche Regeln / Vorlagen / Kürzel haben einen Fall
    soll_regeln, soll_kuerzel, soll_vorlagen = set(), set(), set()
    for f in soll:
        soll_regeln.update(f.get("regeln") or [])
        for l in f.get("leistungen") or []:
            soll_kuerzel.add(str(l.get("kurz") or "").lower())
            if l.get("vorlage"):
                soll_vorlagen.add(l["vorlage"])

    # ── Regeln: Region + Soll-Fall + Widerspruch
    regeln = []
    for r in reg:
        rid = str(r["id"])
        reg_set = CV.regionen(" ".join([r.get("titel") or "", r.get("notiz") or ""]))
        hinweis = []
        if r.get("status") == "ersetzt":
            hinweis.append("⚠ ersetzt durch %s – alte Regel bleibt als Beleg stehen" % r.get("ersetzt_durch"))
        if r.get("status") == "unklar":
            hinweis.append("⚠ Status unklar")
        regeln.append({"id": rid, "regionen": sorted(reg_set), "titel": r.get("titel") or "", "quelle": r.get("quelle") or "",
                       "datum": r.get("datum") or "", "status": r.get("status") or "",
                       "soll": rid in soll_regeln, "altbestand": rid in alt, "hinweis": "; ".join(hinweis),
                       "notiz": r.get("notiz") or ""})
    ersetzt = {x["id"] for x in regeln if x["status"] == "ersetzt"}

    # ── Vorlagen: Ähnlichkeit
    keys = list(T)
    bodies = {k: re.sub(r"\s+", " ", T[k].get("body") or "") for k in keys}
    aehnl = {k: [] for k in keys}
    for i, a in enumerate(keys):
        for b in keys[i + 1:]:
            A, B = bodies[a], bodies[b]
            if not A or not B or min(len(A), len(B)) / max(len(A), len(B)) < AEHNLICH:
                continue
            sm = difflib.SequenceMatcher(None, A, B, autojunk=False)
            if sm.real_quick_ratio() >= AEHNLICH and sm.quick_ratio() >= AEHNLICH:
                q = sm.ratio()
                if q >= AEHNLICH:
                    aehnl[a].append((b, q))
                    aehnl[b].append((a, q))

    # ── Leistungen
    alle = sorted(set(kat) | set(haeuf))
    zeilen, nutzt = [], {k: [] for k in keys}
    for ku in alle:
        k = kat.get(ku) or {}
        z = zuo.get(ku) or {}
        text = (k.get("kurztext (vergutung.zuhauptp)") or z.get("kurztext") or "").strip()
        if not text:
            text = (k.get("kurzbezeichnung (kuerzelliste 2025-07)") or "").strip()
        if not text:
            text = db_text.get(ku, "")
        modal = z.get("modalitaet") or ""
        v0 = (z.get("vorlage") or "").strip()
        vorl, sonder = [], []
        if v0 and v0 not in ("-", "?", "allgemein"):
            v = CV.leistung_vorlage({"vorlage": v0, "text": text, "seite": None}, T)
            vorl.append(v)
            if v != v0:
                sonder.append("Sonderweg: %s → %s (Leistungstext)" % (v0, v))
        elif v0 in ("allgemein", "?") or not z:
            v = CV.leistung_vorlage({"vorlage": None, "text": text, "seite": None}, T)
            if v:
                vorl.append(v)
                sonder.append("Sonderweg über den Leistungstext (Zuordnung war „%s“)" % (v0 or "fehlt"))
        if ("funktion" in text.lower()) and vorl:
            fr = CV.funktion_region(text, vorl[0], T)
            if fr:
                g, f = CV.FUNKTION_VORLAGEN[fr]
                vorl = [g, f]
                sonder.append("Funktion: Grund-Vorlage + Funktions-Vorlage")
        for v in vorl:
            if v in nutzt:
                nutzt[v].append(ku)
        titel = (tit.get(ku) or {}).get("titel") or ""
        if not titel and vorl:
            titel = T[vorl[0]].get("display_name") or ""

        # Status
        st, flags = [], []
        aepaare = []
        ist_abr = v0 == "-"
        tarif = (not z and ku not in kat and bool(re.fullmatch(r"r?\d{2,4}[a-z]?", ku)))
        if tarif:
            ist_abr = True
            st.append("– Tarifposition (Kassentarif-Nummer, kein Kürzel; braucht keine Vorlage)")
        elif not z and ku not in kat:
            st.append("⚠ nicht im Katalog (kommt in CAS vor)")
        if ist_abr and not tarif:
            st.append("– Abrechnung (braucht keine Vorlage)")
        if ist_abr:
            pass
        elif not vorl:
            st.append("⚠ ohne Vorlage")
        else:
            st.append("✅ vorhanden")
            paare = {}
            for v in vorl:
                for b, q in aehnl.get(v, []):
                    if b not in vorl and q > paare.get(b, (0, ""))[0]:
                        paare[b] = (q, v)
            aepaare = sorted(((b, q, v) for b, (q, v) in paare.items()), key=lambda x: (-x[1], x[0]))
            if aepaare:
                ident = bodies[aepaare[0][2]] == bodies[aepaare[0][0]]
                st.append("⚠ doppelt/ähnlich (%s zu %s; Vergleich rechts neben dem Normaltext)" % (
                    "IDENTISCH" if ident else "%d %% ähnlich" % min(99, int(aepaare[0][1] * 100)), titel_key(T, aepaare[0][0])))
            rl = CV.regionen(text)
            rv = set()
            for v in vorl:
                rv |= CV.regionen(T[v].get("display_name") or v.replace("_", " "))
            if rl and rv and not (rl & rv):
                st.append("⚠ widersprüchlich (Leistung %s ≠ Vorlage %s)" % ("/".join(sorted(rl)), "/".join(sorted(rv))))
            if ku not in soll_kuerzel and not any(v in soll_vorlagen for v in vorl):
                st.append("⚠ ohne Soll-Fall")
        # Regeln (Region-Treffer)
        rg = set(CV.regionen(text))
        for v in vorl:
            rg |= CV.regionen(T[v].get("display_name") or v.replace("_", " "))
        treffer = [r for r in regeln if r["regionen"] and set(r["regionen"]) & rg]
        regtext = "; ".join("%s: %s" % (r["id"], kopf(r["titel"], 70)) for r in treffer[:8])
        if len(treffer) > 8:
            regtext += " … +%d weitere (Blatt Regeln)" % (len(treffer) - 8)

        # Vorschlag Hermes
        vorschlag = []
        if not ist_abr and not vorl:
            cand = []
            sono = bool(re.search(r"sono|ultra|duplex", text + " " + modal, re.I))
            for kk in keys:
                dn = (T[kk].get("display_name") or kk)
                if rg and (CV.regionen(dn) & rg) and bool(re.search(r"sono|ultra|duplex", dn, re.I)) == sono:
                    cand.append(kk)
            if cand:
                vorschlag.append("Vorhandene Vorlage prüfen: " + ", ".join("%s" % T[c].get("display_name") for c in cand[:3]) +
                                 " (Quelle: templates.json, Region-Treffer)")
            ob = [bk for bk, bv in ordi.items() if rg and CV.regionen(" ".join([bk, bv.get("gruppe") or "", bv.get("titel") or ""])) & rg]
            if ob:
                vorschlag.append("Ordi-Baustein-Kandidat: " + ", ".join(ob[:4]) + " (Quelle: ordi_bausteine.json)")
            if not vorschlag:
                vorschlag.append("Keine passende Vorlage/Bausteine gefunden – Georgs Text nötig (nichts erfunden)")
        elif vorl and not titel:
            vorschlag.append("Titel fehlt im Katalog – Vorlagenname übernehmen?")
        vorschlag += sonder
        zeilen.append({"kuerzel": ku, "text": text, "haeufig": haeuf.get(ku, 0), "modalitaet": modal, "vorlagen": vorl,
                       "zuordnung": v0, "titel": titel, "status": st, "regeln_text": regtext,
                       "vorschlag": " | ".join(vorschlag), "ohne_vorlage": (not ist_abr and not vorl),
                       "aehnlich": any(s.startswith("⚠ doppelt") for s in st), "aepaare": aepaare,
                       "widerspruch": any(s.startswith("⚠ widersprüchlich") for s in st),
                       "ohne_soll": any("ohne Soll-Fall" in s for s in st), "abrechnung": ist_abr})
    zeilen.sort(key=lambda r: (-r["haeufig"], r["kuerzel"]))

    # ── Vorlagen-Blatt
    vorlagen = []
    for k in keys:
        use = nutzt[k]
        summe = sum(haeuf.get(u, 0) for u in use)
        st = ["✅ vorhanden" if use else "⚠ verwaist (keine Leistung nutzt sie) – Kandidat doppelt/löschen"]
        if aehnl[k]:
            st.append("⚠ doppelt/ähnlich")
        vorlagen.append({"key": k, "name": T[k].get("display_name") or "", "nutzer": use, "haeufig": summe, "status": st,
                         "aehnlich": sorted(aehnl[k], key=lambda x: -x[1]), "body": T[k].get("body") or "",
                         "ergebnis": T[k].get("ergebnis") or ""})
    vorlagen.sort(key=lambda v: (-v["haeufig"], v["key"]))
    return {"leistungen": zeilen, "vorlagen": vorlagen, "regeln": regeln, "ersetzt": sorted(ersetzt),
            "soll_kuerzel": sorted(soll_kuerzel), "soll_vorlagen": sorted(soll_vorlagen),
            "haeufig": haeuf}


def zahlen(D):
    L = D["leistungen"]
    mit = [x for x in L if not x["abrechnung"]]
    return {"leistungen": len(L), "davon_abrechnung": len(L) - len(mit), "ohne_vorlage": sum(x["ohne_vorlage"] for x in L),
            "doppelt_aehnlich": sum(x["aehnlich"] for x in L), "widerspruch": sum(x["widerspruch"] for x in L),
            "ohne_soll_fall": sum(x["ohne_soll"] for x in L), "vorlagen": len(D["vorlagen"]),
            "vorlagen_verwaist": sum(1 for v in D["vorlagen"] if not v["nutzer"]),
            "vorlagen_aehnlich": sum(1 for v in D["vorlagen"] if v["aehnlich"]), "regeln": len(D["regeln"]),
            "regeln_ohne_soll": sum(1 for r in D["regeln"] if not r["soll"]),
            "leistungen_ohne_vorlage_haeufig": sum(x["haeufig"] for x in L if x["ohne_vorlage"])}


def _klemme(ranges, n):
    return [(x, min(y, n)) for x, y in ranges if x < n]


def zeilen_u(D, T):
    """→ (Zeilen, rich) ; rich = [(zeile, spalte, [(start, ende)])] Zeichenbereiche, die rot/fett werden."""
    iA, iB = SPALTEN_U.index("Ähnliche Vorlage (Titel + Ähnlichkeit)"), SPALTEN_U.index("Ähnlicher Normaltext (voll)")
    iN = SPALTEN_U.index("Normaltext (voll)")
    out, rich = [SPALTEN_U], []
    for x in D["leistungen"]:
        vnamen = "; ".join(titel_key(T, v) for v in x["vorlagen"]) or ("–" if x["abrechnung"] else "(keine)")
        bodies = [T[v].get("body") or "" for v in x["vorlagen"]]
        body = "\n\n=== ".join(bodies)
        erg = "\n".join(T[v].get("ergebnis") or "" for v in x["vorlagen"])
        spA = spB = ""
        zi = len(out)
        if x["aepaare"]:
            partner, q, eigene = x["aepaare"][0]
            ba, bb = T[eigene].get("body") or "", T[partner].get("body") or ""
            ra, rb, ident = wortdiff(ba, bb)
            off = 0
            for v in x["vorlagen"]:
                if v == eigene:
                    break
                off += len(T[v].get("body") or "") + len("\n\n=== ")
            kopf_a = ("IDENTISCH – " if ident else "") + "%s – %s" % (
                titel_key(T, partner), "Wortlaut gleich" if ident else "%d %% ähnlich" % min(99, int(q * 100)))
            weitere = ["%s – %d %%" % (titel_key(T, b), min(100, int(qq * 100))) for b, qq, _v in x["aepaare"][1:6]]
            if weitere:
                kopf_a += "\nweitere ähnliche: " + "; ".join(weitere)
            spA = kopf_a
            pre = "IDENTISCH – gleicher Wortlaut wie links\n\n" if ident else ""
            spB = pre + bb
            if ident:
                rich.append((zi, iA, [(0, len("IDENTISCH"))]))
                rich.append((zi, iB, [(0, len("IDENTISCH"))]))
            rich.append((zi, iN, _klemme([(s0 + off, e0 + off) for s0, e0 in ra], 45000)))
            rich.append((zi, iB, _klemme([(s0 + len(pre), e0 + len(pre)) for s0, e0 in rb], 45000)))
        out.append([x["kuerzel"], x["text"], x["haeufig"], x["modalitaet"], vnamen, x["titel"], zelle(body), zelle(spA, 3000),
                    zelle(spB), zelle(erg), zelle(x["regeln_text"], 4000), "\n".join(x["status"]), zelle(x["vorschlag"], 3000), "", ""])
    return out, [r for r in rich if r[2]]


def vorlagen_gruppen(D):
    """Vereinigt ähnliche Vorlagen zu Gruppen → (Gruppen-Nr je Schlüssel, Reihenfolge der Vorlagen: Gruppen zuerst)."""
    par = {v["key"]: v["key"] for v in D["vorlagen"]}

    def f(k):
        while par[k] != k:
            par[k] = par[par[k]]
            k = par[k]
        return k
    for v in D["vorlagen"]:
        for k, _q in v["aehnlich"]:
            par[f(v["key"])] = f(k)
    mitglieder = {}
    for v in D["vorlagen"]:
        mitglieder.setdefault(f(v["key"]), []).append(v)
    gr = [m for m in mitglieder.values() if len(m) > 1]
    gr.sort(key=lambda m: (-max(v["haeufig"] for v in m), m[0]["key"]))
    nr, reihe = {}, []
    for i, m in enumerate(gr, 1):
        # ähnlichste direkt hintereinander: mit dem häufigsten beginnen, dann nach Ähnlichkeit zum Vorgänger
        m = sorted(m, key=lambda v: (-v["haeufig"], v["key"]))
        for v in m:
            nr[v["key"]] = i
        reihe += m
    reihe += [v for v in D["vorlagen"] if v["key"] not in nr]
    return nr, reihe


def zeilen_v(D, T):
    iN = SPALTEN_V.index("Normaltext (voll)")
    nr, reihe = vorlagen_gruppen(D)
    bodies = {v["key"]: v["body"] for v in D["vorlagen"]}
    out, rich, gruppen_zeilen = [SPALTEN_V], [], []
    for v in reihe:
        zi = len(out)
        gr = nr.get(v["key"], "")
        if v["aehnlich"]:
            k, q = sorted(v["aehnlich"], key=lambda x: -x[1])[0]
            ra, _rb, ident = wortdiff(v["body"], bodies[k])
            if ra:
                rich.append((zi, iN, _klemme(ra, 45000)))
        aeh = "; ".join("%s – %s" % (titel_key(T, k), "IDENTISCH" if bodies[k] == v["body"] else "%d %%" % min(99, int(q * 100)))
                        for k, q in sorted(v["aehnlich"], key=lambda x: -x[1])[:6])
        if gr:
            gruppen_zeilen.append((zi, gr))
        out.append([v["key"], gr, v["name"], ", ".join(v["nutzer"][:40]) + (" …" if len(v["nutzer"]) > 40 else ""), v["haeufig"],
                    "\n".join(v["status"]), aeh, zelle(v["body"]), zelle(v["ergebnis"]), "", ""])
    return out, rich, gruppen_zeilen


def zeilen_r(D):
    out = [SPALTEN_R]
    for r in D["regeln"]:
        soll = "ja" if r["soll"] else ("nein (Altbestand, wird nachgerüstet)" if r["altbestand"] else "nein")
        out.append([r["id"], ", ".join(r["regionen"]) or "allgemein", zelle(r["titel"], 3000), r["quelle"], r["datum"], r["status"], soll,
                    r["hinweis"], "", ""])
    return out


# ── Google Sheets über gws ──────────────────────────────────────────────────────────────────────────────────────────
def gws(args, body=None, params=None):
    cmd = [GWS] + args
    if params is not None:
        cmd += ["--params", json.dumps(params)]
    if body is not None:
        cmd += ["--json", json.dumps(body)]
    env = dict(os.environ, RUST_LOG="off")
    r = subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=300)
    o = "\n".join(l for l in r.stdout.splitlines() if not l.startswith("Using keyring"))
    if r.returncode != 0:
        raise RuntimeError("gws %s: %s %s" % (" ".join(args[:3]), r.stderr[-300:], o[-300:]))
    return json.loads(o) if o.strip().startswith(("{", "[")) else o


ALT_BLAETTER = ("Untersuchungen", "Vorlagen", "Regeln")
KURZLISTE = "Kurzliste Georg"
VIOLETT = {"red": 0.90, "green": 0.84, "blue": 1.0}
REGION_TON = [{"red": 0.93, "green": 0.96, "blue": 0.88}, {"red": 0.99, "green": 0.93, "blue": 0.85}]


def _sheet_titel(sid):
    info = gws(["sheets", "spreadsheets", "get"], params={"spreadsheetId": sid, "fields": "sheets(properties(sheetId,title))"})
    return {x["properties"]["title"]: x["properties"]["sheetId"] for x in info["sheets"]}


def _schluessel_spalte(kopf):
    return kopf.index("Schlüssel") if "Schlüssel" in kopf else 0


def georg_lesen(sid, namen=None):
    """Georgs Einträge aus dem laufenden Sheet: {Blatt: {schluessel: {Spaltenname: Wert}}} (nur nicht-leere „Georg…“-Zellen;
    „Kommentar“ nur, wenn er nicht der von uns vorbefüllte „Quelle: …“-Text ist). Schlüssel = Spalte „Schlüssel“, sonst Spalte A."""
    vorhanden = _sheet_titel(sid)
    if namen is None:
        namen = [n for n in vorhanden if n != "Erklärung"]
    out = {}
    for name in namen:
        if name not in vorhanden:
            continue
        r = gws(["sheets", "spreadsheets", "values", "get"], params={"spreadsheetId": sid, "range": "'%s'!A1:Z5000" % name})
        rows = r.get("values", []) if isinstance(r, dict) else []
        d = {}
        if rows:
            kopf = rows[0]
            ki = _schluessel_spalte(kopf)
            gi = [i for i, h in enumerate(kopf) if h.startswith("Georg") or h == "Kommentar"]
            for z in rows[1:]:
                if ki >= len(z) or not str(z[ki]).strip():
                    continue
                for i in gi:
                    if i < len(z) and str(z[i]).strip():
                        if kopf[i] == "Kommentar" and str(z[i]).startswith("Quelle:"):
                            continue
                        d.setdefault(str(z[ki]), {})[kopf[i]] = z[i]
        out[name] = d
    return out


def georg_zaehlen(g):
    return {n: sum(len(v) for v in d.values()) for n, d in g.items()}


def georg_uebernehmen(rows, eintraege):
    """Trägt Georgs Einträge je Schlüssel in die neuen Zeilen ein → (übernommen, nicht zuordenbar)."""
    kopf = rows[0]
    ki = _schluessel_spalte(kopf)
    ok, rest = 0, dict((k, dict(v)) for k, v in eintraege.items())
    for z in rows[1:]:
        e = rest.pop(str(z[ki]), None)
        for h, w in (e or {}).items():
            if h in kopf:
                z[kopf.index(h)] = w
                ok += 1
    return ok, rest


def rich_requests(shid, rows, rich):
    reqs = []
    for zi, ci, bereiche in rich:
        text = rows[zi][ci]
        runs, pos = [], 0
        for s0, e0 in sorted(bereiche):
            if s0 < pos or s0 >= len(text):
                continue
            e0 = min(e0, len(text))
            if s0 > pos or not runs:
                runs.append({"startIndex": u16(text, pos), "format": {}})
            runs.append({"startIndex": u16(text, s0), "format": {"bold": True, "foregroundColor": ROT}})
            if e0 < len(text):
                runs.append({"startIndex": u16(text, e0), "format": {}})
            pos = e0
        if not runs:
            continue
        reqs.append({"updateCells": {"start": {"sheetId": shid, "rowIndex": zi, "columnIndex": ci},
                                     "rows": [{"values": [{"userEnteredValue": {"stringValue": text}, "textFormatRuns": runs}]}],
                                     "fields": "userEnteredValue,textFormatRuns"}})
    return reqs


ERKLAERUNG_NEU = [
    ["Wie ausfüllen (Georg, Stand 13.12.2026) – KaiScribe liest diese Liste später selbst wieder ein."],
    ["1. Blätter „Röntgen“, „Ultraschall“, „Mammographie“, „DEXA“, „DVT“, „Durchleuchtung-Funktion“, „Infiltration-Intervention“, „MRT“, „CT“: "
     "EINE Zeile je Standardbefund (Vorlage), nach Region von Kopf bis Fuß, innerhalb der Region die häufigsten oben. "
     "Spalte „CAS-Leistungen“ zeigt, welche Kürzel diesen Befund nutzen; Filter oben an."],
    ["2. Violette Zeilen = „VORSCHLAG – bitte prüfen“: dort fehlt bisher ein Standardbefund. Titel, Normaltext und Ergebnis sind von Hermes "
     "im Stil der vorhandenen Vorlagen vorgeschlagen (Quelle in „Kommentar“). Nichts davon wirkt, solange du nichts einträgst."],
    ["3. Spalte „Georg: ok / ändern / neu“ per Dropdown: ok = passt (bei Vorschlag: so übernehmen) · ändern = Text soll anders sein "
     "(richtigen Text in „Georg: Korrektur“, erste Zeile optional „Titel: …“, letzte Zeile optional „Ergebnis: …“) · neu = fehlt noch."],
    ["4. Blatt „Vorlagen“ (je Vorlage), „Regeln“ und „Untersuchungen“ (je CAS-Leistung, Nachschlageblatt) bleiben unverändert erhalten; "
     "gelb = ⚠ doppelt/ähnlich, abweichende Wörter rot. Nichts wird ohne dein Wort eingespielt; keine Patientendaten in dieser Liste."],
]


def _std_format(shid, rows, hilfe, n):
    """Formatierung eines Modalitäts-Blatts: Kopf, Filter, Regionen-Blöcke (Ton + Linie), Vorschläge violett, Dropdown, Breiten."""
    kopf = rows[0]
    req = [{"updateSheetProperties": {"properties": {"sheetId": shid, "gridProperties": {"frozenRowCount": 1, "frozenColumnCount": 3}},
                                      "fields": "gridProperties(frozenRowCount,frozenColumnCount)"}},
           {"repeatCell": {"range": {"sheetId": shid, "startRowIndex": 0, "endRowIndex": 1},
                           "cell": {"userEnteredFormat": {"textFormat": {"bold": True}, "wrapStrategy": "WRAP",
                                                          "backgroundColor": {"red": .85, "green": .9, "blue": 1}}},
                           "fields": "userEnteredFormat(textFormat,backgroundColor,wrapStrategy)"}},
           {"repeatCell": {"range": {"sheetId": shid, "startRowIndex": 1}, "cell": {"userEnteredFormat": {
               "wrapStrategy": "WRAP", "verticalAlignment": "TOP"}}, "fields": "userEnteredFormat(wrapStrategy,verticalAlignment)"}},
           {"setBasicFilter": {"filter": {"range": {"sheetId": shid, "startRowIndex": 0, "endRowIndex": len(rows), "startColumnIndex": 0,
                                                    "endColumnIndex": n}}}}]
    breiten = {"Modalität": 95, "Region": 130, "Titel (Langform)": 230, "Normaltext (voll)": 480, "Normal-Ergebnis": 200,
               "CAS-Leistungen (Kürzel)": 170, "Häufigkeit 12 Mon. (Summe)": 85, "Regeln (IDs)": 110, "Status": 200,
               "Ähnlich/doppelt zu (Titel + Text)": 480, "Vorschlag Hermes": 240, "Georg: ok / ändern / neu": 115,
               "Georg: Korrektur (Freitext)": 320, "Kommentar": 240, "Schlüssel": 130}
    for h, w in breiten.items():
        if h in kopf:
            i = kopf.index(h)
            req.append({"updateDimensionProperties": {"range": {"sheetId": shid, "dimension": "COLUMNS", "startIndex": i, "endIndex": i + 1},
                                                      "properties": {"pixelSize": w}, "fields": "pixelSize"}})
    regs = hilfe["regionen"] + [(len(rows), None)]
    for j, (zi, _name) in enumerate(regs[:-1]):
        ende = regs[j + 1][0]
        req.append({"repeatCell": {"range": {"sheetId": shid, "startRowIndex": zi, "endRowIndex": ende, "startColumnIndex": 0,
                                             "endColumnIndex": 2},
                                   "cell": {"userEnteredFormat": {"backgroundColor": REGION_TON[j % 2], "textFormat": {"bold": True}}},
                                   "fields": "userEnteredFormat(backgroundColor,textFormat)"}})
        req.append({"updateBorders": {"range": {"sheetId": shid, "startRowIndex": zi, "endRowIndex": zi + 1, "startColumnIndex": 0,
                                                "endColumnIndex": n},
                                      "top": {"style": "SOLID_MEDIUM", "color": {"red": .3, "green": .3, "blue": .3}}}})
    for zi in hilfe["vorschlaege"]:
        req.append({"repeatCell": {"range": {"sheetId": shid, "startRowIndex": zi, "endRowIndex": zi + 1, "startColumnIndex": 2,
                                             "endColumnIndex": n},
                                   "cell": {"userEnteredFormat": {"backgroundColor": VIOLETT}},
                                   "fields": "userEnteredFormat.backgroundColor"}})
    si = kopf.index("Status")
    col = chr(ord("A") + si)
    req.append({"addConditionalFormatRule": {"index": 0, "rule": {
        "ranges": [{"sheetId": shid, "startRowIndex": 1, "endRowIndex": len(rows) + 200, "startColumnIndex": 2, "endColumnIndex": n}],
        "booleanRule": {"condition": {"type": "CUSTOM_FORMULA", "values": [{"userEnteredValue": '=REGEXMATCH($%s2;"doppelt/ähnlich")' % col}]},
                        "format": {"backgroundColor": GELB}}}}})
    ci = kopf.index("Georg: ok / ändern / neu")
    req.append({"setDataValidation": {"range": {"sheetId": shid, "startRowIndex": 1, "endRowIndex": len(rows) + 200, "startColumnIndex": ci,
                                                "endColumnIndex": ci + 1},
                                      "rule": {"condition": {"type": "ONE_OF_LIST", "values": [
                                          {"userEnteredValue": "ok"}, {"userEnteredValue": "ändern"}, {"userEnteredValue": "neu"}]},
                                          "showCustomUi": True, "strict": False}}})
    return req


def ins_sheet(D, T, sid):
    import standardbefunde as SB
    uz, urich = zeilen_u(D, T)
    vz, vrich, vgruppen = zeilen_v(D, T)
    std = SB.baue_zeilen(D, T, CV)
    std_blaetter = {}
    for m in SB.MODALITAETEN:
        if std[m]:
            rows, rich, hilfe = SB.zeilen_blatt(std[m], D, T, wortdiff, _klemme)
            std_blaetter[SB.BLATT[m]] = (rows, rich, hilfe)
    blaetter = [("Erklärung", [[x[0]] for x in ERKLAERUNG_NEU], None)]
    blaetter += [(n, std_blaetter[n][0], "Georg: ok / ändern / neu") for n in std_blaetter]
    blaetter += [("Vorlagen", vz, "Georg: ok / ändern / neu"), ("Regeln", zeilen_r(D), "Georg: ok / ändern / neu"),
                 ("Untersuchungen", uz, "Georg: ok / ändern / neu")]
    reihenfolge = [b[0] for b in blaetter]
    belege = {"vorher": {}, "uebernommen": {}, "nicht_zuordenbar": {}}
    alt = None
    if sid == "neu":
        titel = "Untersuchungen ↔ Standardbefunde ↔ Regeln (KaiScribe, Stand 13.12.2026)"
        r = gws(["sheets", "spreadsheets", "create"], body={"properties": {"title": titel},
                "sheets": [{"properties": {"title": n}} for n in reihenfolge]})
        sid = r["spreadsheetId"]
        gws(["drive", "files", "update"], params={"fileId": sid, "addParents": STANDARDBEFUNDE_ORDNER, "removeParents": "root",
                                                 "fields": "id,parents"})
    else:
        zeit = __import__("time").strftime("%Y%m%d-%H%M")
        k = gws(["drive", "files", "copy"], params={"fileId": sid, "fields": "id,name"},
                body={"name": "Untersuchungen-Standardbefunde-Regeln-Sicherung-%s" % zeit, "parents": [STANDARDBEFUNDE_ORDNER]})
        belege["sicherung"] = k
        print("SICHERUNGSKOPIE", k)
        alt = georg_lesen(sid)          # Georgs Einträge VOR dem Umbau (alle Blätter, inkl. Kurzliste)
        belege["vorher"] = georg_zaehlen(alt)
        fehlt = [n for n in reihenfolge if n not in _sheet_titel(sid)]
        if fehlt:
            gws(["sheets", "spreadsheets", "batchUpdate"], params={"spreadsheetId": sid},
                body={"requests": [{"addSheet": {"properties": {"title": n}}} for n in fehlt]})
        for name, rows, _dd in blaetter[1:]:
            if name in alt:
                ok, rest = georg_uebernehmen(rows, alt[name])
                belege["uebernommen"][name] = ok
                belege["nicht_zuordenbar"][name] = rest
        if any(belege["nicht_zuordenbar"].values()):
            os.makedirs(ARBEIT, exist_ok=True)
            json.dump(belege["nicht_zuordenbar"], open(os.path.join(ARBEIT, "georg_nicht_zuordenbar.json"), "w", encoding="utf-8"),
                      ensure_ascii=False, indent=1)
    info = gws(["sheets", "spreadsheets", "get", ], params={"spreadsheetId": sid,
               "fields": "sheets(properties(sheetId,title),conditionalFormats)"})
    ids = {x["properties"]["title"]: x["properties"]["sheetId"] for x in info["sheets"]}
    cf_alt = {x["properties"]["title"]: len(x.get("conditionalFormats") or []) for x in info["sheets"]}
    vorher_req = []
    for name, rows, dd in blaetter:       # alte Rich-Text-Läufe, Hintergründe und Regeln entfernen
        shid = ids[name]
        vorher_req.append({"updateCells": {"range": {"sheetId": shid, "startRowIndex": 1, "endRowIndex": 2000},
                                           "fields": "textFormatRuns,userEnteredFormat.backgroundColor,userEnteredFormat.textFormat"}})
        vorher_req.append({"updateBorders": {"range": {"sheetId": shid, "startRowIndex": 1, "endRowIndex": 2000},
                                             "top": {"style": "NONE"}}})
        vorher_req.append({"setDataValidation": {"range": {"sheetId": shid, "startRowIndex": 1}}})   # alte Dropdown-Spalten weg
        for _ in range(cf_alt.get(name, 0)):
            vorher_req.append({"deleteConditionalFormatRule": {"sheetId": shid, "index": 0}})
    gws(["sheets", "spreadsheets", "batchUpdate"], params={"spreadsheetId": sid}, body={"requests": vorher_req})
    for name, rows, dd in blaetter:
        gws(["sheets", "spreadsheets", "values", "clear"], params={"spreadsheetId": sid, "range": "'%s'!A1:Z5000" % name})
        for i in range(0, len(rows), 120):
            teil = rows[i:i + 120]
            gws(["sheets", "spreadsheets", "values", "update"],
                params={"spreadsheetId": sid, "range": "'%s'!A%d" % (name, i + 1), "valueInputOption": "RAW"},
                body={"values": teil})
    breiten = {"Untersuchungen": {"Kürzel": 80, "CAS-Text": 200, "Häufigkeit 12 Mon.": 80, "Modalität": 90, "Vorlage(n)": 220,
                                  "Titel (Langform)": 220, "Normaltext (voll)": 460, "Ähnliche Vorlage (Titel + Ähnlichkeit)": 240,
                                  "Ähnlicher Normaltext (voll)": 460, "Normal-Ergebnis": 200, "Zugehörige Regeln (Region)": 260,
                                  "Status": 260, "Vorschlag Hermes": 260},
               "Vorlagen": {"Vorlage (Schlüssel)": 200, "Gruppe (ähnlich)": 70, "Anzeigename": 220, "Leistungen, die sie nutzen": 220,
                            "Häufigkeit 12 Mon. (Summe)": 90, "Status": 200, "Ähnlich/doppelt zu (Titel + Ähnlichkeit)": 260,
                            "Normaltext (voll)": 500, "Normal-Ergebnis": 200}}
    req = []
    for name, rows, dd in blaetter:
        shid = ids[name]
        if name == "Erklärung":
            req.append({"repeatCell": {"range": {"sheetId": shid}, "cell": {"userEnteredFormat": {"wrapStrategy": "WRAP"}},
                                       "fields": "userEnteredFormat.wrapStrategy"}})
            req.append({"updateDimensionProperties": {"range": {"sheetId": shid, "dimension": "COLUMNS", "startIndex": 0, "endIndex": 1},
                                                      "properties": {"pixelSize": 900}, "fields": "pixelSize"}})
            continue
        kopf = rows[0]
        n = len(kopf)
        if name in std_blaetter:
            req += _std_format(shid, rows, std_blaetter[name][2], n)
            continue
        req += [{"updateSheetProperties": {"properties": {"sheetId": shid, "gridProperties": {"frozenRowCount": 1, "frozenColumnCount": 1}},
                                           "fields": "gridProperties(frozenRowCount,frozenColumnCount)"}},
                {"repeatCell": {"range": {"sheetId": shid, "startRowIndex": 0, "endRowIndex": 1},
                                "cell": {"userEnteredFormat": {"textFormat": {"bold": True}, "wrapStrategy": "WRAP",
                                                               "backgroundColor": {"red": .85, "green": .9, "blue": 1}}},
                                "fields": "userEnteredFormat(textFormat,backgroundColor,wrapStrategy)"}},
                {"repeatCell": {"range": {"sheetId": shid, "startRowIndex": 1}, "cell": {"userEnteredFormat": {"wrapStrategy": "WRAP",
                                "verticalAlignment": "TOP"}}, "fields": "userEnteredFormat(wrapStrategy,verticalAlignment)"}},
                {"updateDimensionProperties": {"range": {"sheetId": shid, "dimension": "COLUMNS", "startIndex": 0, "endIndex": n},
                                               "properties": {"pixelSize": 170}, "fields": "pixelSize"}},
                {"setBasicFilter": {"filter": {"range": {"sheetId": shid, "startRowIndex": 0, "endRowIndex": len(rows),
                                                        "startColumnIndex": 0, "endColumnIndex": n}}}}]
        for h, w in breiten.get(name, {}).items():
            if h in kopf:
                i = kopf.index(h)
                req.append({"updateDimensionProperties": {"range": {"sheetId": shid, "dimension": "COLUMNS", "startIndex": i,
                            "endIndex": i + 1}, "properties": {"pixelSize": w}, "fields": "pixelSize"}})
        if dd and dd in kopf:
            ci = kopf.index(dd)
            req.append({"setDataValidation": {"range": {"sheetId": shid, "startRowIndex": 1, "endRowIndex": len(rows) + 200,
                                                        "startColumnIndex": ci, "endColumnIndex": ci + 1},
                                              "rule": {"condition": {"type": "ONE_OF_LIST", "values": [
                                                  {"userEnteredValue": "ok"}, {"userEnteredValue": "ändern"},
                                                  {"userEnteredValue": "neu"}]}, "showCustomUi": True, "strict": False}}})
        if name == "Untersuchungen":       # ⚠ doppelt/ähnlich → ganze Zeile hellgelb
            si = kopf.index("Status")
            col = chr(ord("A") + si)
            req.append({"addConditionalFormatRule": {"index": 0, "rule": {
                "ranges": [{"sheetId": shid, "startRowIndex": 1, "endRowIndex": len(rows) + 200, "startColumnIndex": 0, "endColumnIndex": n}],
                "booleanRule": {"condition": {"type": "CUSTOM_FORMULA", "values": [
                    {"userEnteredValue": '=REGEXMATCH($%s2;"doppelt/ähnlich")' % col}]},
                    "format": {"backgroundColor": GELB}}}}})
        if name == "Vorlagen":              # Gruppen: gleiche Nr. = gleiche Farbe, abwechselnd
            for zi, gr in vgruppen:
                req.append({"repeatCell": {"range": {"sheetId": shid, "startRowIndex": zi, "endRowIndex": zi + 1, "startColumnIndex": 0,
                                                     "endColumnIndex": n},
                                           "cell": {"userEnteredFormat": {"backgroundColor": GRUPPE_FARBEN[gr % 2]}},
                                           "fields": "userEnteredFormat.backgroundColor"}})
    # Reihenfolge: Erklärung → Modalitäten → (Kurzliste Georg) → Vorlagen → Regeln → Untersuchungen; sonstige Blätter ans Ende
    pos = 0
    for n in reihenfolge[:1 + len(std_blaetter)] + ([KURZLISTE] if KURZLISTE in ids else []) + reihenfolge[1 + len(std_blaetter):]:
        req.append({"updateSheetProperties": {"properties": {"sheetId": ids[n], "index": pos}, "fields": "index"}})
        pos += 1
    gws(["sheets", "spreadsheets", "batchUpdate"], params={"spreadsheetId": sid}, body={"requests": req})
    rr = rich_requests(ids["Untersuchungen"], uz, urich) + rich_requests(ids["Vorlagen"], vz, vrich)
    for n, (rows, rich, _h) in std_blaetter.items():
        rr += rich_requests(ids[n], rows, rich)
    for i in range(0, len(rr), 40):
        gws(["sheets", "spreadsheets", "batchUpdate"], params={"spreadsheetId": sid}, body={"requests": rr[i:i + 40]})
    if alt is not None:
        nach = georg_zaehlen(georg_lesen(sid, list(alt)))
        belege["nachher"] = nach
        belege["gleich"] = belege["vorher"] == nach
        os.makedirs(ARBEIT, exist_ok=True)
        json.dump({k: v for k, v in belege.items() if k != "nicht_zuordenbar"}, open(os.path.join(ARBEIT, "georg_beleg.json"), "w"),
                  ensure_ascii=False, indent=1)
        print("GEORG-EINTRÄGE vorher=%s nachher=%s gleich=%s" % (belege["vorher"], nach, belege["gleich"]))
    zaehl = {n: sum(1 for z in std_blaetter[n][0][1:]) for n in std_blaetter}
    print("STANDARDBEFUNDE je Blatt", zaehl, "Vorschläge", {n: len(std_blaetter[n][2]["vorschlaege"]) for n in std_blaetter})
    return sid


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--haeufig", required=True)
    ap.add_argument("--ausgabe", default=ARBEIT)
    ap.add_argument("--sheet", default=None, help="neu | <spreadsheetId>")
    a = ap.parse_args()
    D = baue(a.haeufig)
    T = json.load(open(os.path.join(REPO, "templates.json"), encoding="utf-8"))
    if not a.sheet:
        zeilen_u(D, T), zeilen_v(D, T)       # Probelauf der Zeilenbildung
        import standardbefunde as SB
        for m, zl in SB.baue_zeilen(D, T, CV).items():
            if zl:
                SB.zeilen_blatt(zl, D, T, wortdiff, _klemme)
                print("Standardbefunde %-26s %3d Zeilen, davon Vorschläge %d" % (m, len(zl), sum(z["ist_vorschlag"] for z in zl)))
    os.makedirs(a.ausgabe, exist_ok=True)
    json.dump(D, open(os.path.join(a.ausgabe, "liste.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    Z = zahlen(D)
    print(json.dumps(Z, ensure_ascii=False, indent=1))
    if a.sheet:
        sid = ins_sheet(D, T, a.sheet)
        print("SHEET https://docs.google.com/spreadsheets/d/%s" % sid)


if __name__ == "__main__":
    main()
