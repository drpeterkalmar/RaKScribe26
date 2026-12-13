#!/usr/bin/env python3
r"""Rücklauf der Übersichtsliste (untersuchungen-vorlagen-regeln-liste-n2, Georg 12.12.2026: „falls was fehlt gleich direkt
zu korrigieren“).

Liest Georgs Einträge aus dem Google-Sheet (Spalten werden über die Kopfzeile gefunden, nicht über die Position –
neue Spalten wie „Ähnliche Vorlage…“ stören nicht) (Spalten „Georg: ok / ändern / neu“ + „Georg: Korrektur“) und macht daraus einen
ÄNDERUNGSPLAN – er ändert NIE die echte templates.json und spielt nichts ein:
  Blatt Untersuchungen / Vorlagen:  ändern → Normaltext der Vorlage ersetzen (Korrektur = neuer Normaltext; eine Zeile
                                     „Ergebnis: …“ am Ende setzt das Normal-Ergebnis, „Titel: …“ in der ersten Zeile den
                                     Anzeigenamen); neu → neue Vorlage (Titel aus „Titel: …“ bzw. CAS-Text) + Zuordnungs-
                                     Zeile Kürzel → Vorlage (gehört in ris-mods/katalog/kuerzel_vorlage.tsv, privat).
  Blatt Regeln:                     ändern/neu → Regel-Auftrag (Wortlaut) für das Regel-Register.
  Je Änderung ein Soll-Fall-Gerüst für tests/regel_register/soll_faelle.json (Soll = Befundfeld wörtlich bleibt von Hand
  zu bestätigen – nie erfunden).
Ausgabe: <ordner>/plan.json + plan.md. Mit --kopie wird der Plan zusätzlich auf eine KOPIE von templates.json angewandt
(<ordner>/templates.neu.json) und geprüft (Felder unverändert, Normaltext nicht leer).
Danach der übliche Weg (Freigabe-Regel Georg 12.12.): Übung zuerst, dann
  python3 tools/uebung/freigabe.py pruefen   (Soll-Fälle + Browser + VM-Gate), erst dann Einspielen auf Georgs Wort.

  python3 tools/untersuchungen_liste/ruecklauf.py --sheet <spreadsheetId> [--kopie] [--ausgabe <ordner>]
  python3 tools/untersuchungen_liste/ruecklauf.py --aus-datei zeilen.json --kopie   (Trockentest ohne Netz)
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HIER))
sys.path.insert(0, HIER)
ARBEIT = os.path.expanduser("~/dev/RaKScribe26-work/untersuchungen_liste")
SPALTE_ENTSCHEIDUNG = "Georg: ok / ändern / neu"
SPALTE_KORREKTUR = "Georg: Korrektur (Freitext)"
AKTIV = {"ändern", "neu"}
ALT_BLAETTER = ("Untersuchungen", "Vorlagen", "Regeln")


def _slug(s):
    s = re.sub(r"[^\wäöüß]+", "_", (s or "").strip().lower()).strip("_")
    return s[:60] or "neue_vorlage"


def zerlege(korrektur):
    """Korrektur-Freitext → (titel|None, normaltext, ergebnis|None)."""
    zeilen = (korrektur or "").replace("\r\n", "\n").split("\n")
    titel = ergebnis = None
    if zeilen and re.match(r"^\s*titel\s*:", zeilen[0], re.I):
        titel = zeilen[0].split(":", 1)[1].strip()
        zeilen = zeilen[1:]
    while zeilen and not zeilen[-1].strip():
        zeilen.pop()
    if zeilen and re.match(r"^\s*ergebnis\s*:", zeilen[-1], re.I):
        ergebnis = zeilen[-1].split(":", 1)[1].strip()
        zeilen = zeilen[:-1]
    return titel, "\n".join(zeilen).strip(), ergebnis


def _zeilen_dict(rows):
    if not rows:
        return []
    kopf = rows[0]
    out = []
    for r in rows[1:]:
        r = list(r) + [""] * (len(kopf) - len(r))
        out.append(dict(zip(kopf, r)))
    return out


def _vorlage_keys(zelle, templates):
    """„Mammographie beidseits (mammographie_beidseits); …“ → [Schlüssel]"""
    return [k for k in re.findall(r"\(([^()]+)\)", zelle or "") if k in templates]


def _entscheidung(z):
    return (z.get(SPALTE_ENTSCHEIDUNG) or "").strip().lower(), (z.get(SPALTE_KORREKTUR) or "").strip()


def _kuerzel_liste(zelle):
    return [k.strip() for k in re.split(r"[,;\n]+", re.sub(r"…", "", zelle or "")) if k.strip()]


def _standardbefund_zeile(plan, ignoriert, blatt, z, templates):
    """Eine Zeile der Modalitäts-Blätter („Standardbefunde“, eine Zeile je Vorlage).
    Vorschlag (Schlüssel VORSCHLAG-…): ok → neue Vorlage aus der Zeile + Zuordnung aller Kürzel → Vorlage; ändern/neu → Korrektur-Text.
    Vorhandene Vorlage: ändern → Normaltext ersetzen; neu → zusätzliche neue Vorlage aus der Korrektur; ok → nichts."""
    ent, kor = _entscheidung(z)
    key = (z.get("Schlüssel") or "").strip()
    if ent not in AKTIV and not (ent == "ok" and key.startswith("VORSCHLAG-")):
        return
    ist_vorschlag = key.startswith("VORSCHLAG-")
    quelle = "%s/%s" % (blatt, key)
    titel_zeile = (z.get("Titel (Langform)") or "").strip()
    if ent == "ok":                     # Vorschlag unverändert übernehmen
        body, erg, titel = (z.get("Normaltext (voll)") or "").strip(), (z.get("Normal-Ergebnis") or "").strip() or None, titel_zeile
    else:
        if not kor:
            ignoriert.append({"blatt": blatt, "kuerzel": key, "grund": "%s ohne Korrektur-Text" % ent})
            return
        titel, body, erg = zerlege(kor)
        titel = titel or titel_zeile
    if ent == "ändern" and not ist_vorschlag:
        if key not in templates:
            ignoriert.append({"blatt": blatt, "kuerzel": key, "grund": "Schlüssel nicht in templates.json"})
            return
        plan.append({"art": "vorlage_aendern", "quelle": quelle, "vorlage": key, "titel": titel if titel != titel_zeile else None,
                     "normaltext": body, "ergebnis": erg})
        return
    nk, n = _slug(titel), 2
    while nk in templates or any(p.get("vorlage") == nk for p in plan):
        nk = "%s_%d" % (_slug(titel), n)
        n += 1
    kl = _kuerzel_liste(z.get("CAS-Leistungen (Kürzel)")) if ist_vorschlag else []
    plan.append({"art": "vorlage_neu", "quelle": quelle, "vorlage": nk, "titel": titel, "normaltext": body, "ergebnis": erg,
                 "ergebnis_default": False,
                 "zuordnung": {"kuerzel": kl[0] if kl else None, "kuerzel_liste": kl, "kurztext": titel, "vorlage": nk,
                               "ziel": "ris-mods/katalog/kuerzel_vorlage.tsv"} if kl else None,
                 "vorschlag": ist_vorschlag})


def plan_aus_zeilen(blaetter, templates):
    """blaetter = {"Untersuchungen": rows, "Vorlagen": rows, "Regeln": rows} (rows = Liste von Listen inkl. Kopfzeile).
    → Plan; reine Funktion, ohne Netz/Dateien."""
    plan, ignoriert = [], []
    for z in _zeilen_dict(blaetter.get("Untersuchungen")):
        ent, kor = _entscheidung(z)
        if ent not in AKTIV:
            continue
        ku = z.get("Kürzel")
        if not kor:
            ignoriert.append({"blatt": "Untersuchungen", "kuerzel": ku, "grund": "%s ohne Korrektur-Text" % ent})
            continue
        keys = _vorlage_keys(z.get("Vorlage(n)"), templates)
        titel, body, erg = zerlege(kor)
        if ent == "ändern" and len(keys) == 1:
            plan.append({"art": "vorlage_aendern", "quelle": "Untersuchungen/" + str(ku), "vorlage": keys[0], "titel": titel,
                         "normaltext": body, "ergebnis": erg})
            ae = (z.get("Ähnliche Vorlage (Titel + Ähnlichkeit)") or "").strip()
            if ae:      # Spalte neben dem Normaltext: ähnliche/doppelte Vorlage mitnennen, damit sie ggf. angeglichen wird
                plan[-1]["hinweis_aehnlich"] = ae.split("\n")[0]
        elif ent == "ändern" and len(keys) > 1:
            ignoriert.append({"blatt": "Untersuchungen", "kuerzel": ku,
                              "grund": "mehrere Vorlagen (%s) – bitte im Blatt Vorlagen korrigieren" % ", ".join(keys)})
        else:   # neu, oder ändern ohne Vorlage
            name = titel or z.get("CAS-Text") or str(ku)
            key, n = _slug(name), 2
            while key in templates or any(p.get("vorlage") == key for p in plan):
                key = "%s_%d" % (_slug(name), n)
                n += 1
            plan.append({"art": "vorlage_neu", "quelle": "Untersuchungen/" + str(ku), "vorlage": key, "titel": name,
                         "normaltext": body, "ergebnis": erg,
                         "zuordnung": {"kuerzel": ku, "kurztext": z.get("CAS-Text"), "vorlage": key,
                                       "ziel": "ris-mods/katalog/kuerzel_vorlage.tsv"}})
    for bname, rows in blaetter.items():
        if bname in ALT_BLAETTER or bname in ("Erklärung", "Kurzliste Georg") or not rows or "Schlüssel" not in rows[0] \
                or "Titel (Langform)" not in rows[0]:
            continue
        for z in _zeilen_dict(rows):
            _standardbefund_zeile(plan, ignoriert, bname, z, templates)
    for z in _zeilen_dict(blaetter.get("Vorlagen")):
        ent, kor = _entscheidung(z)
        if ent not in AKTIV or not kor:
            continue
        key = (z.get("Vorlage (Schlüssel)") or "").strip()
        titel, body, erg = zerlege(kor)
        if ent == "ändern" and key in templates:
            plan.append({"art": "vorlage_aendern", "quelle": "Vorlagen/" + key, "vorlage": key, "titel": titel, "normaltext": body,
                         "ergebnis": erg})
        else:
            plan.append({"art": "vorlage_neu", "quelle": "Vorlagen/" + key, "vorlage": _slug(titel or key), "titel": titel or key,
                         "normaltext": body, "ergebnis": erg, "zuordnung": None})
    for z in _zeilen_dict(blaetter.get("Regeln")):
        ent, kor = _entscheidung(z)
        if ent not in AKTIV or not kor:
            continue
        plan.append({"art": "regel_aendern" if ent == "ändern" else "regel_neu", "quelle": "Regeln/" + str(z.get("Regel-ID")),
                     "regel": z.get("Regel-ID"), "wortlaut_alt": z.get("Wortlaut / Titel"), "wortlaut_neu": kor,
                     "hinweis": "Regel-Register + Prüfwort in Code/Prompt ändern und Soll-Fall ergänzen (Folgejob je Rücklauf)"})
    for p in plan:
        p["soll_fall_geruest"] = {"id": "RUECKLAUF-" + _slug(p.get("vorlage") or p.get("regel") or "x").upper()[:40],
                                  "herkunft": "Georg Rücklauf Übersichtsliste (%s)" % p["quelle"],
                                  "soll": "TODO: Befundfeld wörtlich – vor Freigabe aus gerendertem Ergebnis übernehmen, Georg bestätigt"}
    return {"aenderungen": plan, "ignoriert": ignoriert}


def anwenden_kopie(plan, templates):
    """Wendet die Vorlagen-Änderungen auf eine KOPIE an → (neue templates, Prüfmeldungen)."""
    neu = json.loads(json.dumps(templates))
    fehler = []
    for p in plan["aenderungen"]:
        if p["art"] not in ("vorlage_aendern", "vorlage_neu"):
            continue
        if not p["normaltext"]:
            fehler.append("%s: leerer Normaltext" % p["quelle"])
            continue
        if p["art"] == "vorlage_aendern":
            v = neu[p["vorlage"]]
            v["body"] = p["normaltext"]
            if p.get("titel"):
                v["display_name"] = p["titel"]
            if p.get("ergebnis") is not None:
                v["ergebnis"] = p["ergebnis"]
        else:
            neu[p["vorlage"]] = {"display_name": p["titel"], "body": p["normaltext"],
                                 "ergebnis": p.get("ergebnis") or ("Unauffälliger Befund." if p.get("ergebnis_default", True) else None)}
            if neu[p["vorlage"]]["ergebnis"] is None:
                del neu[p["vorlage"]]["ergebnis"]
    for k, v in neu.items():
        if not {"display_name", "body"} <= set(v) or set(v) - {"display_name", "body", "ergebnis"}:
            fehler.append("%s: Felder %s" % (k, sorted(v)))
    return neu, fehler


def bericht_md(plan, fehler):
    z = ["# Rücklauf-Plan (nichts eingespielt)", ""]
    for p in plan["aenderungen"]:
        z.append("- **%s** (%s): %s%s" % (p["art"], p["quelle"], p.get("vorlage") or p.get("regel"),
                 "  – ⚠ ähnlich zu: " + p["hinweis_aehnlich"] if p.get("hinweis_aehnlich") else ""))
    for i in plan["ignoriert"]:
        z.append("- übersprungen (%s %s): %s" % (i["blatt"], i["kuerzel"], i["grund"]))
    z += ["", "Prüfung der Kopie: " + ("grün" if not fehler else "; ".join(fehler))]
    return "\n".join(z) + "\n"


def sheet_lesen(sid):
    import bauen
    out = {}
    for name in [n for n in bauen._sheet_titel(sid) if n not in ("Erklärung", "Kurzliste Georg")]:
        r = bauen.gws(["sheets", "spreadsheets", "values", "get"], params={"spreadsheetId": sid, "range": "'%s'!A1:Z5000" % name})
        out[name] = r.get("values", [])
    return out


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--sheet")
    g.add_argument("--aus-datei")
    ap.add_argument("--kopie", action="store_true")
    ap.add_argument("--ausgabe", default=ARBEIT)
    a = ap.parse_args()
    T = json.load(open(os.path.join(REPO, "templates.json"), encoding="utf-8"))
    blaetter = sheet_lesen(a.sheet) if a.sheet else json.load(open(a.aus_datei, encoding="utf-8"))
    plan = plan_aus_zeilen(blaetter, T)
    os.makedirs(a.ausgabe, exist_ok=True)
    fehler = []
    if a.kopie:
        neu, fehler = anwenden_kopie(plan, T)
        json.dump(neu, open(os.path.join(a.ausgabe, "templates.neu.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(plan, open(os.path.join(a.ausgabe, "plan.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    md = bericht_md(plan, fehler)
    open(os.path.join(a.ausgabe, "plan.md"), "w", encoding="utf-8").write(md)
    print(md)
    sys.exit(1 if fehler else 0)


if __name__ == "__main__":
    main()
