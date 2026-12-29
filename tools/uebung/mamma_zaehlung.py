#!/usr/bin/env python3
"""Zählt nur lesend, wie viele Brustfälle der Übung für rg mit Gerüst und Knopf „BI-RADS ein/aus“ öffnen (kaiscribe-uebung-
mamma-geruest-oeffnen-n1). Ausgabe: nur Zahlen, nie Texte oder Fall-Kennungen.

  py -3.12 -X utf8 mamma_zaehlung.py --basis C:\\RaK\\kaiscribe_uebung [--version 3.35.120] [--kuerzel rg]"""
import argparse
import collections
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import befund_kette as BK  # noqa: E402
import uebung_dienst as D  # noqa: E402
import uebung_kern as K  # noqa: E402


def grund(text):
    """Art des Gerüsts beim Öffnen – nur die Klasse, kein Inhalt."""
    if "⚠ Prüfen: Vorbefund vom" in text:
        return "Vorbefund übernommen"
    if "Befund bitte diktieren" in text:
        return "Befund bitte diktieren"
    return "Normaltext (Mamma-Sono allein) oder andere Untersuchung"


def zaehlen(d, version=None, kuerzel="rg", tage=None):
    d.teil_b_sammeln = d.satz_falsch_schalten = lambda *a, **k: None      # nur lesen
    quelle, fassung = d.ks_quelle(version)
    f = BK.fassung(quelle)
    z, art, ohne, aerzte = collections.Counter(), collections.Counter(), collections.Counter(), collections.Counter()
    tage = tage or K.tage(os.path.join(d.basis, "daten"))
    for tag in tage:
        vor = (d.geruest(tag, version) or {}).get("faelle") or {}
        for r in (d._json_tag(tag, "roh.json") or {}).get("faelle") or []:
            fid = str(r.get("id") or "")
            if not f.mammo_sicht(r.get("leistungen"), kuerzel):
                continue
            z["brustfaelle"] += 1
            aerzte["eigener Fall" if str(r.get("kuerzel") or "").lower() == kuerzel else "anderer Arzt"] += 1
            v = (vor.get(fid) or {}).get(kuerzel) or {}
            try:
                st = d.nur_befund(tag, fid, [], version, kuerzel=kuerzel)
            except Exception as ex:   # noqa: BLE001 – nur die Art
                ohne[f"Fehler {type(ex).__name__}"] += 1
                continue
            z["knopf"] += bool(st and "birads" in st)
            if st and str(st.get("text") or "").strip():
                z["mit_geruest"] += 1
                art[grund(st["text"])] += 1
                z["gleich_vorgerechnet"] += st["text"].strip() == str(v.get("text") or "").strip()
                if not v:
                    z["ohne_vorgerechnete_datei"] += 1
            elif any("bereits befundet" in str(h) for h in v.get("hinweise") or []):
                ohne["alle Leistungen schon befundet"] += 1
            else:
                ohne["Gerüst leer" if st else "kein Gerüst"] += 1
    return {"fassung": fassung, "tage": len(tage), **{k: z[k] for k in ("brustfaelle", "mit_geruest", "knopf", "gleich_vorgerechnet",
            "ohne_vorgerechnete_datei")}, "aerzte": dict(aerzte), "art": dict(art), "ohne": dict(ohne)}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--basis", required=True)
    ap.add_argument("--version", default=None)
    ap.add_argument("--kuerzel", default="rg")
    ap.add_argument("--tag", action="append", help="nur diese Tage")
    a = ap.parse_args()
    if any(not re.fullmatch(r"\d{8}", t) for t in a.tag or []):
        sys.exit("tag")
    print("MAMMA_ZAEHLUNG " + json.dumps(zaehlen(D.Dienst(a.basis), a.version, a.kuerzel, a.tag), ensure_ascii=False))
