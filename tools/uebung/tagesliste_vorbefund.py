"""Tagesliste „alter Wortlaut → Standard“ (kaiscribe-grundgeruest-bau-b, Georg Riegler 12.12.2026, Konzept §9).

Beim „Unverändert zur Voruntersuchung“ standardisiert KaiScribe den Vorbefund in den Ordi-Wortlaut (nur_befund.standardisieren:
„o.B.“ → „ohne Besonderheiten“, fast gleicher Normalsatz → Vorlagen-Satz). Der Übungsdienst sammelt jede Änderung je Tag in
<basis>/teil_b/<JJJJ-MM-TT>.json (teil_b_sammeln) – nur Wortlaut + Fall-Kennung (RHn/Kürzel), keine Patientendaten. Dazu die
„Senf n falsch“-Meldungen (§8).

Abends geht daraus EINE Liste an Georg: nummeriert zum Abhaken, je Zeile alter Wortlaut → Standard und wie oft (Zahl der
Fälle). Georg hakt ab (passt) oder schreibt die Nummer mit dem richtigen Wortlaut zurück → nur_befund_regeln.json
vorbefund_standard.ersetzen.

Aufruf: python3 tools/uebung/tagesliste_vorbefund.py <basis> [--datum JJJJ-MM-TT]   → Text auf stdout (+ Datei
<basis>/teil_b/<datum>_tagesliste.txt). Ohne Einträge: eine Zeile „keine …“ (Exit 0).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys


def lesen(basis, datum):
    p = os.path.join(basis, "teil_b", f"{datum}.json")
    try:
        with open(p, encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def liste(eintraege):
    """{schlüssel: {alt, neu, faelle}} → [(nr, alt, neu, häufigkeit)] – häufigste zuerst, dann alphabetisch."""
    zeilen = []
    for e in (eintraege or {}).values():
        if not isinstance(e, dict) or not str(e.get("alt") or "").strip():
            continue
        zeilen.append((str(e["alt"]).strip(), str(e.get("neu") or "").strip(), len(e.get("faelle") or []) or 1))
    zeilen.sort(key=lambda z: (-z[2], z[0].lower()))
    return [(i, a, n, h) for i, (a, n, h) in enumerate(zeilen, 1)]


def text(d, datum):
    tag = dt.date.fromisoformat(datum).strftime("%d.%m.%Y")
    out = [f"KaiScribe – Tagesliste Vorbefund-Wortlaut {tag}", "(alter Wortlaut → Standard, Häufigkeit; bitte abhaken oder "
           "Nummer + richtigen Wortlaut zurückschreiben)", ""]
    z = liste(d.get("standard"))
    if z:
        out += [f"{nr}. ☐ „{alt}“ → „{neu}“ ({h}×)" for nr, alt, neu, h in z]
    else:
        out.append("Heute keine Vorbefund-Standardisierung.")
    sf = list((d.get("senf_falsch") or {}).values())
    if sf:
        out += ["", f"Senf als falsch markiert: {len(sf)}"]
        for k, x in enumerate(sf, 1):
            t = (x.get("befund") or "") + ((" → " + x["ergebnis"]) if x.get("ergebnis") else "")
            out.append(f"S{k}. {x.get('untersuchung') or ''}: {t}".strip())
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("basis")
    ap.add_argument("--datum", default=dt.date.today().isoformat())
    a = ap.parse_args(argv)
    t = text(lesen(a.basis, a.datum), a.datum)
    ordner = os.path.join(a.basis, "teil_b")
    if os.path.isdir(ordner):
        with open(os.path.join(ordner, f"{a.datum}_tagesliste.txt"), "w", encoding="utf-8") as f:
            f.write(t + "\n")
    sys.stdout.write(t + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
