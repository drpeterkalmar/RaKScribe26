"""Bestätigte Zeilen der Wortlautliste → Regeln im Repo (kaiscribe-wortlaut-training-n1, Georg Riegler 20.12.2026).

Je bestätigter Zeile (Kürzel + Zeile, letzter Stand):
  1. georg_wortlaute.json (Repo-Wurzel): Eintrag wl-<kürzel>-<hash> mit Diktat, Beschreibung, Ergebnis, Untersuchung und den
     bestätigten Antworten des Beschreibungs-Schritts je Abschnitt (source_code/beschreibung.py spielt sie ohne KI ab).
  2. Soll-Fall WL-… in tests/regel_register/soll_faelle.json (art nurbefund, Regel `wortlaut-training-georg`): Diktat +
     Untersuchung → Befundfeld wörtlich, gerechnet mit der Repo-Kette. Kann die Kette den bestätigten Wortlaut nicht
     wiedergeben (Beschreibung/Ergebnis nicht im Befund), wird der Eintrag NICHT aktiv (aus_grund) und kein Soll-Fall
     angelegt – Liste im Bericht.
  3. Regel-Register `wortlaut-training-georg` (Quelle „Georg … Wortlaut-Training“): Prüfwort je Eintrag-Kennung.
Danach: Tests/Gates, Commit, nächster Release/Tausch (Auftrag aus dem Nachtlauf).
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HIER))
sys.path.insert(0, os.path.join(REPO, "tools", "uebung"))
GEORG = os.path.join(REPO, "georg_wortlaute.json")
SOLL = os.path.join(REPO, "tests", "regel_register", "soll_faelle.json")
REGISTER = os.path.join(REPO, "tests", "regel_register", "regeln.json")
REGEL_ID = "wortlaut-training-georg"
NAME = {"rg": "Georg Riegler", "kp": "Peter Kalmar"}


def _lies(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def _schreib(p, d, indent=1):
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=indent)
        f.write("\n")
    os.replace(tmp, p)


def eintrag_id(kuerzel, key):
    return f"wl-{kuerzel}-{hashlib.sha256(key.encode('utf-8')).hexdigest()[:10]}"


def _n(t):
    return " ".join(re.sub(r"^\s*\d+\.\s+", "", z) for z in str(t or "").split("\n")).replace("  ", " ").strip()


def _datum(e):
    z = str(e.get("bestaetigt_zeit") or e.get("zeit") or "")[:10]
    try:
        return dt.date.fromisoformat(z)
    except ValueError:
        return dt.date.today()


def uebernehmen(eintraege, leistungen=None):
    """eintraege = training.regel_eintraege(...) → Repo-Dateien schreiben. → Zähler {neu, geaendert, soll, ohne_soll, liste}."""
    import befund_kette as BK  # noqa: PLC0415
    import soll_faelle as SF  # noqa: PLC0415
    if leistungen is None:
        sys.path.insert(0, HIER)
        import training as T  # noqa: PLC0415
        leistungen = T.LEISTUNGEN
    g = _lies(GEORG) if os.path.isfile(GEORG) else {"_doc": "", "eintraege": []}
    alt = {e["id"]: e for e in g["eintraege"]}
    zz = {"neu": 0, "geaendert": 0, "soll": 0, "ohne_soll": 0, "liste": []}
    neue = []
    for r in eintraege:
        e, z, k = r["e"], r["zeile"] or {}, r["kuerzel"]
        L = leistungen.get(z.get("l") or e.get("leistung") or "")
        if not L:
            continue
        d = _datum(e)
        eid = eintrag_id(k, r["key"])
        ein = {"id": eid, "aktiv": True, "kuerzel": k, "region": z.get("region") or e.get("region") or "",
               "struktur": z.get("struktur") or "", "befund": z.get("befund") or e.get("befund") or "",
               "vorlage": L.get("vorlage"), "leistung": dict(L), "diktat": e["diktat"].strip(),
               "beschreibung": (e.get("beschreibung") or "").strip(), "ergebnis": (e.get("ergebnis") or "").strip(),
               "normal_weg": list(e.get("normal_weg") or []),
               "abschnitte": [x for x in e.get("abschnitte") or [] if isinstance(x, dict) and x.get("schluessel")],
               "quelle": f"{NAME.get(k, k)} {d.strftime('%d.%m.%Y')} Wortlaut-Training (Reiter Wortlautliste der Übung, "
                         f"Blatt {e.get('blatt') or z.get('region') or '?'} Nr. {z.get('nr') or '?'})",
               "datum": d.isoformat(), "fassung": e.get("fassung") or ""}
        vorher = alt.get(eid)
        if vorher and all(vorher.get(x) == ein.get(x) for x in ("diktat", "beschreibung", "ergebnis", "abschnitte")):
            continue
        if vorher:
            ein["frueher"] = (vorher.get("frueher") or []) + [{x: vorher.get(x) for x in ("diktat", "beschreibung", "ergebnis",
                                                                                          "datum")}]
            zz["geaendert"] += 1
        else:
            zz["neu"] += 1
        alt[eid] = ein
        neue.append(ein)
    if not neue:
        return zz
    g["eintraege"] = sorted(alt.values(), key=lambda x: x["id"])
    _schreib(GEORG, g)

    # Soll-Fälle mit der Repo-Kette (liest die eben geschriebene georg_wortlaute.json)
    f = BK.fassung(os.path.join(REPO, "source_code"))
    soll = _lies(SOLL)
    faelle = {x["id"]: x for x in soll["faelle"]}
    for ein in neue:
        fid = "WL-" + ein["id"][3:].upper()
        fall = {"id": fid, "herkunft": ein["quelle"] + " – kaiscribe-wortlaut-training-n1", "regeln": [REGEL_ID],
                "leistungen": [ein["leistung"]], "ereignisse": [{"art": "diktat", "text": ein["diktat"]}],
                "art": "nurbefund", "kuerzel": ein["kuerzel"]}
        ist = SF.exe_ist(f, fall)
        txt = _n(ist.get("text"))
        fehlt = [x for x in (ein["beschreibung"], ein["ergebnis"]) if x and _n(x) not in txt]
        if fehlt:
            ein["aktiv"] = False
            ein["aus_grund"] = "Kette gibt den bestätigten Wortlaut nicht wieder: " + " | ".join(fehlt)[:300]
            faelle.pop(fid, None)
            zz["ohne_soll"] += 1
            zz["liste"].append((ein["id"], ein["befund"], "ohne Soll-Fall: " + ein["aus_grund"]))
            continue
        fall["soll"] = ist["text"]
        fall["soll_ziel"] = ist.get("ziel")
        fall["soll_fertig"] = bool(ist.get("fertig"))
        faelle[fid] = fall
        zz["soll"] += 1
        zz["liste"].append((ein["id"], ein["befund"], "Soll-Fall " + fid))
    soll["faelle"] = list(faelle.values())
    _schreib(SOLL, soll)
    g["eintraege"] = sorted(alt.values(), key=lambda x: x["id"])
    _schreib(GEORG, g)

    # Regel-Register
    reg = _lies(REGISTER)
    aktiv = [e for e in g["eintraege"] if e.get("aktiv", True)]
    r = next((x for x in reg["regeln"] if x["id"] == REGEL_ID), None)
    if aktiv:
        if r is None:
            r = {"id": REGEL_ID}
            reg["regeln"].append(r)
        heute = max(e["datum"] for e in aktiv)
        r.update({"titel": "Bestätigte Wortlaute aus dem Reiter „Wortlautliste“ der Übung: gleiche Untersuchung + gleiches "
                           "Diktat → bestätigte Beschreibung + Ergebnis ohne KI (beschreibung.georg_antwort), sonst als "
                           f"Ordi-Wortlaut im Prompt; {len(aktiv)} Zeilen",
                  "quelle": f"Georg Riegler {dt.date.fromisoformat(heute).strftime('%d.%m.%Y')} Wortlaut-Training (Reiter "
                            "Wortlautliste der KaiScribe-Übung) – kaiscribe-wortlaut-training-n1",
                  "datum": heute, "status": "ergänzt",
                  "pruefwort": {"georg_wortlaute.json": [e["id"] for e in aktiv],
                                "source_code/beschreibung.py": ["def georg_antwort(prompt):", "g = georg_antwort(p)"]}})
        _schreib(REGISTER, reg)
    return zz
