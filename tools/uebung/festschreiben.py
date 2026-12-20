#!/usr/bin/env python3
r"""Regeln festschreiben (kaiscribe-regeln-festschreiben-2012-n1, Georg Riegler 20.12.2026 10:05: „Prüfe alles genau und
fixiere die Regeln, die wir fixiert haben!! Behalte die Regeln – das ist ganz wichtig!“).

Gate „keine Regel darf kippen“. tests/regel_register/festschreibung.json hält fest, was gilt:
  - jede Regel-ID des Registers (regeln.json) – eine Regel verschwindet nie, sie kann nur „ersetzt“ werden,
  - jeder Soll-Fall (soll_faelle.json) mit Fingerabdruck seines Inhalts (Eingabe, Soll-Befundfeld, Regeln, Hinweise …;
    frei sind nur herkunft/soll_geaendert/browser*),
  - Georgs Dezember-Inventar (georg_dezember.json): jede Nummer bleibt, „fest“ wird nie schwächer.
Rot (pruefen), wenn
  - eine festgeschriebene Regel-ID, Inventar-Nummer oder ein Soll-Fall fehlt (Löschen nur mit Eintrag unter „entfernt“ +
    Vermerk „Georg <TT.MM.JJJJ>“ bzw. „Peter <TT.MM.JJJJ>“),
  - ein Soll-Fall geändert ist, ohne dass soll_geaendert einen NEUEN Vermerk „Georg <TT.MM.JJJJ> …“ (kp: auch „Peter …“) trägt,
  - eine Register-Regel (außer „ersetzt“ und dem eingefrorenen Altbestand) keinen Soll-Fall hat,
  - ein Inventar-Eintrag „fest“/„teil“ auf eine fehlende Regel zeigt oder eine seiner Regeln keinen Soll-Fall hat,
  - neue Regeln/Soll-Fälle noch nicht festgeschrieben sind (→ `python3 tools/uebung/festschreiben.py aktualisieren`).
aktualisieren schreibt nur, wenn pruefen bis auf „noch nicht festgeschrieben“ grün ist (nie ein Abschwächen festschreiben).

  python3 tools/uebung/festschreiben.py pruefen        → rc 0 = grün
  python3 tools/uebung/festschreiben.py aktualisieren  → neue Regeln/Fälle + vermerkte Änderungen festschreiben
Pflicht vor jedem Einspielen (tools/uebung/freigabe.py) und im Offline-Test tests/offline/test_festschreibung.py.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HIER))
REG_DIR = os.path.join(REPO, "tests", "regel_register")
SPERRE = os.path.join(REG_DIR, "festschreibung.json")
FREI = {"herkunft", "soll_geaendert", "browser", "browser_grund"}
VERMERK = re.compile(r"\b(?:Georg|Peter)\b[^|]{0,80}?\b\d{1,2}\.\s?\d{1,2}\.\s?\d{4}\b")
NEU_HINWEIS = "noch nicht festgeschrieben"


def _lies(name):
    with open(os.path.join(REG_DIR, name), encoding="utf-8") as f:
        return json.load(f)


def fingerabdruck(fall):
    inhalt = {k: v for k, v in fall.items() if k not in FREI}
    return hashlib.sha256(json.dumps(inhalt, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:16]


def _sperre():
    try:
        with open(SPERRE, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {"regeln": [], "inventar": {}, "faelle": {}, "entfernt": {}}


def stand():
    reg = _lies("regeln.json")["regeln"]
    faelle = _lies("soll_faelle.json")["faelle"]
    alt = set(_lies("soll_altbestand.json")["regeln"])
    inv = _lies("georg_dezember.json")["regeln"]
    return reg, faelle, alt, inv


def pruefen():
    """→ (fehler, neu): fehler = Abschwächungen/Lücken (rot), neu = noch nicht festgeschrieben (rot bis aktualisieren)."""
    reg, faelle, alt, inv = stand()
    sp = _sperre()
    fehler, neu = [], []
    ids = {r["id"]: r for r in reg}
    entfernt = sp.get("entfernt") or {}
    for i in sp.get("regeln") or []:
        if i not in ids:
            fehler.append(f"Regel {i} fehlt im Register (Regeln werden nie gelöscht, nur „ersetzt“)")
    for i, v in entfernt.items():
        if not VERMERK.search(str(v)):
            fehler.append(f"Eintrag „entfernt“ {i} ohne Vermerk „Georg <TT.MM.JJJJ>“")
    fall_ids = {f["id"]: f for f in faelle}
    for i, alt_f in (sp.get("faelle") or {}).items():
        f = fall_ids.get(i)
        if f is None:
            if i not in entfernt:
                fehler.append(f"Soll-Fall {i} gelöscht (nur mit „entfernt“ + Vermerk „Georg <TT.MM.JJJJ>“)")
            continue
        if fingerabdruck(f) != alt_f.get("fp"):
            v_neu = str(f.get("soll_geaendert") or "")
            zusatz = v_neu.replace(str(alt_f.get("vermerk") or ""), "") if alt_f.get("vermerk") else v_neu
            if v_neu == str(alt_f.get("vermerk") or "") or not VERMERK.search(zusatz):
                fehler.append(f"Soll-Fall {i} geändert ohne neuen Vermerk „Georg <TT.MM.JJJJ> …“ in soll_geaendert")
            else:
                neu.append(f"Soll-Fall {i} geändert (vermerkt)")
    for f in faelle:
        if f["id"] not in (sp.get("faelle") or {}):
            neu.append(f"Soll-Fall {f['id']}")
    for r in reg:
        if r["id"] not in (sp.get("regeln") or []):
            neu.append(f"Regel {r['id']}")
    # jede Regel mit Soll-Fall (Altbestand eingefroren, „ersetzt“ zählt über die gültige Regel)
    mit_fall = {x for f in faelle for x in f.get("regeln") or []}
    for r in reg:
        if r.get("status") != "ersetzt" and r["id"] not in mit_fall and r["id"] not in alt:
            fehler.append(f"Regel {r['id']} ohne Soll-Fall")
    # Georgs Dezember-Inventar
    inv_nr = {e["nr"]: e for e in inv}
    for nr, st in (sp.get("inventar") or {}).items():
        e = inv_nr.get(nr)
        if e is None:
            fehler.append(f"Inventar {nr} fehlt (Georgs Regel darf nicht verschwinden)")
        elif st in ("fest", "teil") and e["status"] not in ("fest", "teil"):
            fehler.append(f"Inventar {nr}: „{st}“ → „{e['status']}“ (fest wird nie schwächer)")
        elif st == "fest" and e["status"] == "teil":
            fehler.append(f"Inventar {nr}: „fest“ → „teil“")
    for e in inv:
        if e["nr"] not in (sp.get("inventar") or {}):
            neu.append(f"Inventar {e['nr']}")
        if e["status"] in ("fest", "teil"):
            if not e.get("register"):
                fehler.append(f"Inventar {e['nr']} „{e['status']}“ ohne Register-Regel")
            for i in e.get("register") or []:
                if i not in ids:
                    fehler.append(f"Inventar {e['nr']}: Regel {i} fehlt im Register")
                elif i not in mit_fall:
                    fehler.append(f"Inventar {e['nr']}: Regel {i} ohne Soll-Fall")
        if e["status"] in ("offen", "teil") and not str(e.get("auftrag") or "").strip():
            fehler.append(f"Inventar {e['nr']} „{e['status']}“ ohne Auftrag")
        if not str(e.get("georg") or "").strip() or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(e.get("datum") or "")):
            fehler.append(f"Inventar {e['nr']} ohne Georgs Satz oder Datum")
    return fehler, neu


def aktualisieren():
    fehler, _neu = pruefen()
    if fehler:
        return fehler
    reg, faelle, _alt, inv = stand()
    sp = _sperre()
    sp_neu = {"_doc": "Festschreibung (tools/uebung/festschreiben.py, kaiscribe-regeln-festschreiben-2012-n1, Georg 20.12.2026 "
                      "„Behalte die Regeln“). Nicht von Hand ändern – nur über `festschreiben.py aktualisieren`; Löschen nur "
                      "über „entfernt“ mit Vermerk „Georg <TT.MM.JJJJ>“.",
              "regeln": sorted({r["id"] for r in reg} | set(sp.get("regeln") or [])),
              "inventar": {e["nr"]: e["status"] for e in inv},
              "faelle": {f["id"]: {"fp": fingerabdruck(f), "vermerk": str(f.get("soll_geaendert") or "")} for f in faelle},
              "entfernt": sp.get("entfernt") or {}}
    with open(SPERRE, "w", encoding="utf-8") as f:
        json.dump(sp_neu, f, ensure_ascii=False, indent=1)
        f.write("\n")
    return []


def main():
    a = sys.argv[1:]
    if a[:1] == ["pruefen"]:
        fehler, neu = pruefen()
        for x in fehler:
            print("❌", x)
        if neu:
            print(f"❌ {len(neu)} {NEU_HINWEIS} (python3 tools/uebung/festschreiben.py aktualisieren): " + ", ".join(neu[:12]))
        print("FESTSCHREIBUNG", "GRÜN" if not fehler and not neu else "ROT")
        sys.exit(1 if fehler or neu else 0)
    if a[:1] == ["aktualisieren"]:
        fehler = aktualisieren()
        for x in fehler:
            print("❌", x)
        print("FESTSCHREIBUNG", "aktualisiert" if not fehler else "NICHT aktualisiert (erst die Abschwächung beheben)")
        sys.exit(1 if fehler else 0)
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
