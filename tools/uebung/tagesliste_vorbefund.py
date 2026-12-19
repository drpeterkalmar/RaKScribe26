"""Tagesliste „alter Wortlaut → Standard“ (kaiscribe-grundgeruest-bau-b, Georg Riegler 12.12.2026, Konzept §9).

Beim „Unverändert zur Voruntersuchung“ standardisiert KaiScribe den Vorbefund in den Ordi-Wortlaut (nur_befund.standardisieren:
„o.B.“ → „ohne Besonderheiten“, fast gleicher Normalsatz → Vorlagen-Satz). Der Übungsdienst sammelt jede Änderung je Tag in
<basis>/teil_b/<JJJJ-MM-TT>.json (teil_b_sammeln) – nur Wortlaut + Fall-Kennung (RHn/Kürzel), keine Patientendaten. Dazu die
„Senf n falsch“-Meldungen (§8).

Abends geht daraus EINE Liste an Georg: nummeriert zum Abhaken, je Zeile alter Wortlaut → Standard und wie oft (Zahl der
Fälle). Georg hakt ab (passt) oder schreibt die Nummer mit dem richtigen Wortlaut zurück → nur_befund_regeln.json
vorbefund_standard.ersetzen.

Ordi (kaiscribe-besprochenes-bauen-n3): die EXE sammelt dasselbe im selben Format in X:\\KaiScribe\\Daten\\tagesliste\\
<datum>_<PC>.json (source_code/tagesliste_ordi.py, Fall-Kennung „ordi/…“). Mit --ordi <ordner> wird daraus zusammen mit der
Übung EINE Liste (gleicher Wortlaut = eine Zeile, Häufigkeit über beide; „davon Ordi n“). Jede Zeile wird vor der Ausgabe
noch einmal geprüft (Ziffernfolge ≥ 5, Datum, „@“ → Zeile fällt weg) – die Liste geht aus der Praxis hinaus.

Aufruf: python3 tools/uebung/tagesliste_vorbefund.py <basis> [--datum JJJJ-MM-TT] [--ordi <ordner>] [--still]
→ Text auf stdout (+ Datei <basis>/teil_b/<datum>_tagesliste.txt). Ohne Einträge: eine Zeile „keine …“ (Exit 0);
mit --still dann gar keine Ausgabe (Abend-Cron: leere Ausgabe = keine Nachricht).
"""
from __future__ import annotations

import argparse
import datetime as dt
import glob
import json
import os
import re
import sys

_UNSICHER = re.compile(r"\d{5,}|(?<!\d)\d{1,2}\.\d{1,2}\.\d{2,4}(?!\d)|@")


def lesen(basis, datum):
    p = os.path.join(basis, "teil_b", f"{datum}.json")
    try:
        with open(p, encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def ordi_lesen(ordner, datum):
    """Alle Tagesdateien der Ordi (<datum>.json, <datum>_<PC>.json) → Liste von dicts."""
    out = []
    for p in sorted(glob.glob(os.path.join(ordner, f"{datum}.json")) + glob.glob(os.path.join(ordner, f"{datum}_*.json"))):
        try:
            with open(p, encoding="utf-8") as f:
                d = json.load(f)
        except (OSError, ValueError):
            continue
        if isinstance(d, dict):
            out.append(d)
    return out


def zusammen(uebung, ordi=()):
    """Übung + Ordi → EIN dict im selben Format (gleicher Wortlaut = ein Eintrag, Fall-Kennungen vereint)."""
    d = {"standard": {}, "senf_falsch": dict((uebung or {}).get("senf_falsch") or {})}
    for quelle in [uebung or {}] + list(ordi or []):
        for k, e in ((quelle.get("standard") or {}).items() if isinstance(quelle.get("standard"), dict) else ()):
            if not isinstance(e, dict):
                continue
            z = d["standard"].setdefault(k, {"alt": e.get("alt"), "neu": e.get("neu"), "faelle": []})
            for f in e.get("faelle") or []:
                if f not in z["faelle"]:
                    z["faelle"].append(f)
    return d


def liste(eintraege):
    """{schlüssel: {alt, neu, faelle}} → [(nr, alt, neu, häufigkeit, davon_ordi)] – häufigste zuerst, dann alphabetisch.
    Zeilen, die nach Personendaten aussehen, fallen weg."""
    zeilen = []
    for e in (eintraege or {}).values():
        if not isinstance(e, dict) or not str(e.get("alt") or "").strip():
            continue
        a, n = str(e["alt"]).strip(), str(e.get("neu") or "").strip()
        if _UNSICHER.search(a) or _UNSICHER.search(n):
            continue
        f = [str(x) for x in e.get("faelle") or []]
        zeilen.append((a, n, len(f) or 1, sum(1 for x in f if x.startswith("ordi/"))))
    zeilen.sort(key=lambda z: (-z[2], z[0].lower()))
    return [(i, a, n, h, o) for i, (a, n, h, o) in enumerate(zeilen, 1)]


def _haeufig(h, o):
    if not o:
        return f"({h}×)"
    return f"({h}×, Ordi)" if o == h else f"({h}×, davon Ordi {o})"


def text(d, datum):
    tag = dt.date.fromisoformat(datum).strftime("%d.%m.%Y")
    out = [f"KaiScribe – Tagesliste Vorbefund-Wortlaut {tag}", "(alter Wortlaut → Standard, Häufigkeit; bitte abhaken oder "
           "Nummer + richtigen Wortlaut zurückschreiben)", ""]
    z = liste(d.get("standard"))
    if z:
        out += [f"{nr}. ☐ „{alt}“ → „{neu}“ {_haeufig(h, o)}" for nr, alt, neu, h, o in z]
    else:
        out.append("Heute keine Vorbefund-Standardisierung.")
    ns = d.get("normalsatz") or []
    if ns:                                  # kaiscribe-normalsatz-raus-allgemein-n1 (Regel 4): gelöschte Normalsätze
        out += ["", f"Normalsatz gelöscht (Kandidat „Diagnose ↔ Normalsatz raus“, bitte bestätigen): {len(ns)}"]
        for k, x in enumerate(ns, 1):
            out.append(f"N{k}. {x['rh']} {x['kuerzel']}: „{x['geloescht']}“ ↔ {' / '.join(x['diagnosen'])}")
    sf = list((d.get("senf_falsch") or {}).values())
    if sf:
        out += ["", f"Senf als falsch markiert: {len(sf)}"]
        for k, x in enumerate(sf, 1):
            t = (x.get("befund") or "") + ((" → " + x["ergebnis"]) if x.get("ergebnis") else "")
            out.append(f"S{k}. {x.get('untersuchung') or ''}: {t}".strip())
    return "\n".join(out)


def normalsatz_heute(basis, datum):
    """kaiscribe-normalsatz-raus-allgemein-n1 (Regel 4): heute gespeicherte Übungs-Korrekturen, in denen ein Normalsatz
    gelöscht wurde → Kandidaten (korrekturen.normalsatz_kandidaten). Zeilen mit Ziffernfolge/Datum/@ fallen weg."""
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import korrekturen as KO  # noqa: PLC0415
        import uebung_kern as K  # noqa: PLC0415
        seit = datum.replace("-", "")
        liste = K.korrekturen_sammeln(KO.abgaben_lesen(basis), seit=seit, mit_text=True)
        liste = [x for x in liste if x.get("tag") == seit or (x.get("zeit") or "").replace("-", "")[:8] == seit]
        return [x for x in KO.normalsatz_kandidaten(liste)
                if not _UNSICHER.search(x["geloescht"] + " ".join(x["diagnosen"]))]
    except Exception:   # noqa: BLE001 — Abendliste darf daran nie scheitern
        return []


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("basis")
    ap.add_argument("--datum", default=dt.date.today().isoformat())
    ap.add_argument("--ordi", action="append", default=[], help="Ordner der Ordi-Tagesdateien (X:\\KaiScribe\\Daten\\tagesliste)")
    ap.add_argument("--still", action="store_true", help="ohne Einträge keine Ausgabe")
    a = ap.parse_args(argv)
    d = lesen(a.basis, a.datum)
    if a.ordi:
        d = zusammen(d, [x for o in a.ordi for x in ordi_lesen(o, a.datum)])
    d["normalsatz"] = normalsatz_heute(a.basis, a.datum)
    if a.still and not liste(d.get("standard")) and not d.get("senf_falsch") and not d["normalsatz"]:
        return 0
    t = text(d, a.datum)
    ordner = os.path.join(a.basis, "teil_b")
    if os.path.isdir(ordner):
        with open(os.path.join(ordner, f"{a.datum}_tagesliste.txt"), "w", encoding="utf-8") as f:
            f.write(t + "\n")
    sys.stdout.write(t + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
