#!/usr/bin/env python3
"""Auszug der Wortlautliste (Übungsdienst) für die Ordi-EXE: bestätigte Wortlaute, Normalsatz-Wahl und sofort gelernte Hörfehler
eines Arztes → eine JSON-Datei, die nb_sitzung.texte_laden liest (config: befund_texte_datei).

  python befund_texte_export.py --basis <Übungs-Basis> --arzt rg --ziel X:\\KaiScribe\\Daten\\befund_texte_rg.json [--pruefen]

Nur lesen auf der Übungsseite; die Zieldatei wird in einem Zug ersetzt (nie halb lesbar). Gleicher Inhalt → nichts schreiben.
Leere oder stark geschrumpfte Liste (weniger als die Hälfte der bisherigen Zeilen) → nichts schreiben, Exit 3.
--pruefen: nur vergleichen (Exit 0 = Ziel ist aktuell, 1 = nicht)."""
import argparse
import datetime
import hashlib
import json
import os
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HIER, os.path.join(HIER, "..", "..", "source_code"), os.path.dirname(HIER)]
FELDER = ("arzt", "texte", "regeln", "hoerfehler")


def auszug(q):
    """→ (dict für die Datei ohne Stand, Fassung). Fehler, wenn JSON den Inhalt verändern würde."""
    fremd = sorted(set(q) - set(FELDER))
    if fremd:
        raise ValueError("unbekannte Felder in befund_quelle: " + ", ".join(fremd))
    d = {f: q.get(f) if f == "arzt" else list(q.get(f) or []) for f in FELDER}
    roh = json.dumps(d, ensure_ascii=False, sort_keys=True)
    if json.loads(roh) != d:
        raise ValueError("Auszug ist nicht verlustfrei als JSON speicherbar")
    return d, hashlib.sha256(_geordnet(d).encode("utf-8")).hexdigest()[:16]


def _geordnet(d):
    """Inhalt ohne Reihenfolge: befund_quelle läuft über Mengen, die Reihenfolge wechselt von Start zu Start."""
    return json.dumps({f: sorted(json.dumps(x, ensure_ascii=False, sort_keys=True) for x in d.get(f) or []) if f != "arzt" else d.get(f)
                       for f in FELDER}, ensure_ascii=False, sort_keys=True)


def lesen(ziel):
    try:
        with open(ziel, encoding="utf-8-sig") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def schreiben(q, ziel, pruefen=False, stand=None):
    d, fassung = auszug(q)
    alt = lesen(ziel) or {}
    zahl = f"{len(d['texte'])} Zeilen, {sum(1 for x in d['texte'] if x.get('aktiv'))} bestätigt, {len(d['regeln'])} Regeln, {len(d['hoerfehler'])} Hörfehler, Fassung {fassung}"
    if alt.get("fassung") == fassung and _geordnet(alt) == _geordnet(d):
        return 0, "aktuell: " + zahl
    if pruefen:
        return 1, "NICHT aktuell: " + zahl
    if not d["texte"] or len(d["texte"]) * 2 < len(alt.get("texte") or []):
        return 3, f"nicht geschrieben, Liste zu klein: {zahl} (bisher {len(alt.get('texte') or [])})"
    aus = dict(d, stand=stand or datetime.datetime.now().isoformat(timespec="seconds"), fassung=fassung)
    neu = f"{ziel}.neu{os.getpid()}"
    try:
        with open(neu, "w", encoding="utf-8") as f:
            json.dump(aus, f, ensure_ascii=False)
            f.flush()
            os.fsync(f.fileno())
        os.replace(neu, ziel)
    finally:
        if os.path.exists(neu):
            os.remove(neu)
    return (0, "geschrieben: " + zahl) if lesen(ziel) == aus else (4, "Gegenlesen weicht ab")


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--basis", required=True)
    p.add_argument("--arzt", default="rg")
    p.add_argument("--ziel", required=True)
    p.add_argument("--pruefen", action="store_true")
    a = p.parse_args(argv)
    import wortlaut_modul as WM
    if not os.path.exists(WM._stand_pfad(a.basis, a.arzt)):
        print("kein Stand:", WM._stand_pfad(a.basis, a.arzt))
        return 2
    q = WM.befund_quelle(a.basis, a.arzt)
    if not q:
        print("keine Wortlautliste für", a.arzt)
        return 2
    rc, text = schreiben(q, a.ziel, a.pruefen)
    print(text)
    return rc


if __name__ == "__main__":
    sys.exit(main())
