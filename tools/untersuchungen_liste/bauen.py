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
import cas_vorlagen as CV  # noqa: E402

KATALOG = os.path.expanduser("~/dev/ris-mods/katalog")
ARBEIT = os.path.expanduser("~/dev/RaKScribe26-work/untersuchungen_liste")
STANDARDBEFUNDE_ORDNER = "13yGRel0q2WPVOMvEwYCaJbaQcxGhV70N"      # Drive: Standardbefunde
_GWS = sorted(glob.glob(os.path.expanduser("~/.nvm/versions/node/*/bin/gws")))
GWS = _GWS[-1] if _GWS else "gws"

AEHNLICH = 0.90
SPALTEN_U = ["Kürzel", "CAS-Text", "Häufigkeit 12 Mon.", "Modalität", "Vorlage(n)", "Titel (Langform)", "Normaltext (voll)",
             "Normal-Ergebnis", "Zugehörige Regeln (Region)", "Status", "Vorschlag Hermes", "Georg: ok / ändern / neu",
             "Georg: Korrektur (Freitext)"]
SPALTEN_V = ["Vorlage (Schlüssel)", "Anzeigename", "Leistungen, die sie nutzen", "Häufigkeit 12 Mon. (Summe)", "Status",
             "Ähnlich/doppelt zu (Text ≥ 0,9)", "Normaltext (voll)", "Normal-Ergebnis", "Georg: ok / ändern / neu",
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
            ae = sorted({b for v in vorl for b, _q in aehnl.get(v, [])})
            if ae:
                st.append("⚠ doppelt/ähnlich (Vorlage ähnlich zu %s)" % ", ".join(ae[:3]))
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
                       "aehnlich": any(s.startswith("⚠ doppelt") for s in st),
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
    return {"leistungen": zeilen, "vorlagen": vorlagen, "regeln": regeln, "ersetzt": sorted(ersetzt)}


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


def zeilen_u(D, T):
    out = [SPALTEN_U]
    for x in D["leistungen"]:
        vnamen = "; ".join("%s (%s)" % (T[v].get("display_name"), v) for v in x["vorlagen"]) or ("–" if x["abrechnung"] else "(keine)")
        body = "\n\n=== ".join(T[v].get("body") or "" for v in x["vorlagen"])
        erg = "\n".join(T[v].get("ergebnis") or "" for v in x["vorlagen"])
        out.append([x["kuerzel"], x["text"], x["haeufig"], x["modalitaet"], vnamen, x["titel"], zelle(body), zelle(erg),
                    zelle(x["regeln_text"], 4000), "\n".join(x["status"]), zelle(x["vorschlag"], 3000), "", ""])
    return out


def zeilen_v(D):
    out = [SPALTEN_V]
    for v in D["vorlagen"]:
        out.append([v["key"], v["name"], ", ".join(v["nutzer"][:40]) + (" …" if len(v["nutzer"]) > 40 else ""), v["haeufig"],
                    "\n".join(v["status"]), "; ".join("%s (%.2f)" % (k, q) for k, q in v["aehnlich"][:4]), zelle(v["body"]),
                    zelle(v["ergebnis"]), "", ""])
    return out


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


def ins_sheet(D, T, sid):
    blaetter = [("Erklärung", [[x[0]] for x in ERKLAERUNG], None),
                ("Untersuchungen", zeilen_u(D, T), (11, 12)),
                ("Vorlagen", zeilen_v(D), (8, 9)),
                ("Regeln", zeilen_r(D), (8, 9))]
    if sid == "neu":
        titel = "Untersuchungen ↔ Standardbefunde ↔ Regeln (KaiScribe, Stand 12.12.2026)"
        r = gws(["sheets", "spreadsheets", "create"], body={"properties": {"title": titel},
                "sheets": [{"properties": {"title": n}} for n, _z, _d in blaetter]})
        sid = r["spreadsheetId"]
        gws(["drive", "files", "update"], params={"fileId": sid, "addParents": STANDARDBEFUNDE_ORDNER, "removeParents": "root",
                                                 "fields": "id,parents"})
    info = gws(["sheets", "spreadsheets", "get"], params={"spreadsheetId": sid, "fields": "sheets(properties(sheetId,title))"})
    ids = {s["properties"]["title"]: s["properties"]["sheetId"] for s in info["sheets"]}
    for name, rows, dd in blaetter:
        gws(["sheets", "spreadsheets", "values", "clear"], params={"spreadsheetId": sid, "range": "'%s'!A1:Z5000" % name})
        for i in range(0, len(rows), 120):
            teil = rows[i:i + 120]
            gws(["sheets", "spreadsheets", "values", "update"],
                params={"spreadsheetId": sid, "range": "'%s'!A%d" % (name, i + 1), "valueInputOption": "RAW"},
                body={"values": teil})
    req = []
    for name, rows, dd in blaetter:
        shid = ids[name]
        if name == "Erklärung":
            req.append({"repeatCell": {"range": {"sheetId": shid}, "cell": {"userEnteredFormat": {"wrapStrategy": "WRAP"}},
                                       "fields": "userEnteredFormat.wrapStrategy"}})
            req.append({"updateDimensionProperties": {"range": {"sheetId": shid, "dimension": "COLUMNS", "startIndex": 0, "endIndex": 1},
                                                      "properties": {"pixelSize": 900}, "fields": "pixelSize"}})
            continue
        n = len(rows[0])
        req += [{"updateSheetProperties": {"properties": {"sheetId": shid, "gridProperties": {"frozenRowCount": 1, "frozenColumnCount": 1}},
                                           "fields": "gridProperties(frozenRowCount,frozenColumnCount)"}},
                {"repeatCell": {"range": {"sheetId": shid, "startRowIndex": 0, "endRowIndex": 1},
                                "cell": {"userEnteredFormat": {"textFormat": {"bold": True},
                                                               "backgroundColor": {"red": .85, "green": .9, "blue": 1}}},
                                "fields": "userEnteredFormat(textFormat,backgroundColor)"}},
                {"repeatCell": {"range": {"sheetId": shid, "startRowIndex": 1}, "cell": {"userEnteredFormat": {"wrapStrategy": "CLIP",
                                "verticalAlignment": "TOP"}}, "fields": "userEnteredFormat(wrapStrategy,verticalAlignment)"}},
                {"updateDimensionProperties": {"range": {"sheetId": shid, "dimension": "COLUMNS", "startIndex": 0, "endIndex": n},
                                               "properties": {"pixelSize": 170}, "fields": "pixelSize"}},
                {"setBasicFilter": {"filter": {"range": {"sheetId": shid, "startRowIndex": 0, "endRowIndex": len(rows),
                                                        "startColumnIndex": 0, "endColumnIndex": n}}}}]
        if dd:
            req.append({"setDataValidation": {"range": {"sheetId": shid, "startRowIndex": 1, "endRowIndex": len(rows) + 200,
                                                        "startColumnIndex": dd[0] if name == "Untersuchungen" else dd[0],
                                                        "endColumnIndex": (dd[0] + 1)},
                                              "rule": {"condition": {"type": "ONE_OF_LIST", "values": [
                                                  {"userEnteredValue": "ok"}, {"userEnteredValue": "ändern"},
                                                  {"userEnteredValue": "neu"}]}, "showCustomUi": True, "strict": False}}})
    gws(["sheets", "spreadsheets", "batchUpdate"], params={"spreadsheetId": sid}, body={"requests": req})
    return sid


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--haeufig", required=True)
    ap.add_argument("--ausgabe", default=ARBEIT)
    ap.add_argument("--sheet", default=None, help="neu | <spreadsheetId>")
    a = ap.parse_args()
    D = baue(a.haeufig)
    T = json.load(open(os.path.join(REPO, "templates.json"), encoding="utf-8"))
    os.makedirs(a.ausgabe, exist_ok=True)
    json.dump(D, open(os.path.join(a.ausgabe, "liste.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    Z = zahlen(D)
    print(json.dumps(Z, ensure_ascii=False, indent=1))
    if a.sheet:
        sid = ins_sheet(D, T, a.sheet)
        print("SHEET https://docs.google.com/spreadsheets/d/%s" % sid)


if __name__ == "__main__":
    main()
