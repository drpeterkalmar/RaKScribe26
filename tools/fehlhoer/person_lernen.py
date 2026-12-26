r"""Persönliche Hörfehler nachts weiterlernen (kaiscribe-hoerfehler-rg-n1, Georg Riegler 26.12.2026: „Wichtig ist dass du dir
mein diktieren lernst“). Erweitert den Fehlhör-Nachtlauf um den Zweig "person" in misheard_words.json (source_code/misheard.py).

Quellen je Arzt (nur Kürzel, die im Zweig "person" stehen):
  wortlaut  bestätigte Zeilen der Wortlautliste: gespeicherte Paare + frühere Versuche derselben Zeile gegen den bestätigten Satz
  übung     Übungs-Diktate gegen den abgegebenen Befund
  ordi      Diktate gegen den vidierten Endtext (lernen.db)
Hier reicht ein Mal (Georg: 1× korrigiert = gelernt), dafür strenger: automatisch nur, wenn das Gehörte ein Wort enthält, das
es weder im Wörterbuch noch in Vorlagen/Endtexten gibt, UND keine Seite/Zahl/Verneinung/… betroffen ist UND das Urteil
„Fehlhörer“ lautet. Sonst höchstens Prüfzeile im Schreibraum. Rechenteil läuft auf der VM, nur Wortpaare + maskierte
Kurz-Kontexte verlassen sie. Nur Standardbibliothek. Tests: tests/offline/test_fehlhoer_lernen.py
"""
from __future__ import annotations

import glob
import json
import os
import re

import kern

MAX_JE_ARZT = 30
_SICHTBAR = frozenset(("seite", "zahl", "verneinung", "einheit", "schaerfer"))


def _json(p):
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def wortlaut_paare(zeilen):
    """Bestätigte Zeilen → [{nr, kuerzel, stt, final, quelle}]: jeder frühere Versuch und jedes Paar gegen den bestätigten Satz."""
    out = []
    for i, z in enumerate(zeilen or []):
        if not z.get("bestaetigt") or not z.get("diktat"):
            continue
        ziel = z["diktat"]
        for v in {str(v.get("roh") or "").strip() for v in z.get("versuche") or []} | {str(z.get("roh") or "").strip()}:
            if v and v.lower().strip(" .") != ziel.lower().strip(" ."):
                out.append({"nr": f"w{i}", "stt": v, "final": ziel, "quelle": "wortlaut"})
        for p in z.get("paare") or []:            # tools/uebung/wortlaut_modul._paar
            g, r = (str(p.get(x) or "").strip() for x in ("gehoert", "richtig")) if isinstance(p, dict) else ("", "")
            if g and r and p.get("bestaetigt"):
                out.append({"nr": f"w{i}", "stt": g, "final": r, "quelle": "wortlaut"})
    return out


def uebung_paare(basis, kuerzel):
    """Abgegebene Übungs-Diktate: gesprochener Text der letzten Fassung ↔ abgegebener Text."""
    out = []
    for p in sorted(glob.glob(os.path.join(basis, "schreibplatz", "*", kuerzel, "*.json"))):
        d = _json(p) or {}
        f = (d.get("fassungen") or [])[-1:]
        if d.get("zustand") != "abgegeben" or not f:
            continue
        stt = " ".join(str(e.get("text") or "") for e in f[0].get("ereignisse") or [] if e.get("text")).strip()
        if stt and f[0].get("text"):
            out.append({"nr": "ü" + str(len(out)), "stt": stt, "final": f[0]["text"], "quelle": "übung"})
    return out


def sammeln(kuerzel, ordi, basis, anwenden, bekannt, maske=None):
    """→ Kandidaten wie kern.kandidaten, dazu quelle, fremd (Gehörtes enthält ein unbekanntes Wort), im_final."""
    w = _json(os.path.join(basis, "wortlaut", kuerzel + ".json")) or {}
    zeilen = w.get("zeilen") or []
    alle = wortlaut_paare(list(zeilen.values()) if isinstance(zeilen, dict) else zeilen) + uebung_paare(basis, kuerzel)
    # beim Aussprache-Üben sofort Gelerntes (tools/uebung/wortlaut_texte.lernen): der Nachtlauf prüft es und nimmt es in die feste Liste
    alle += [{"nr": f"a{i}", "stt": h, "final": r["mean"], "quelle": "wortlaut"} for i, r in enumerate(w.get("hoerfehler") or [])
             if r.get("mode") == "auto" for h in r["hear"]]
    alle += [dict(p, quelle="ordi") for p in ordi]
    alle = [dict(p, kuerzel=kuerzel, stt=anwenden(p["stt"])) for p in alle]
    quelle = {p["nr"]: p["quelle"] for p in alle}
    finals = [" ".join(x.lower() for x in kern.woerter(p["final"])) for p in alle]
    out = []
    for q in ("wortlaut", "übung", "ordi"):       # Quelle zählt nur für die Reihenfolge: die Wortlautliste ist am sichersten
        for k in kern.kandidaten([p for p in alle if quelle[p["nr"]] == q], min_diktate=1, maske=maske):
            if any(k["hear"] == o["hear"] and k["mean"] == o["mean"] for o in out):
                continue
            k["quelle"] = q
            k["fremd"] = any(len(x) >= 3 and not re.search(r"\d", x) and not bekannt(x) for x in kern.woerter(k["hear"]))
            k["ziel_fremd"] = any(len(x) >= 3 and not re.search(r"\d", x) and not bekannt(x) for x in kern.woerter(k["mean"]))
            k["im_final"] = sum(1 for f in finals if re.search(r"(?<!\w)" + re.escape(k["hear"]) + r"(?!\w)", f))
            if k["fremd"] or q == "wortlaut" or k["n"] >= 2:
                out.append(k)
    return out


def einordnen(kand, urteil, regeln, fachwoerter=frozenset(), keep_faelle=()):
    """→ ("auto"|"hint"|None, gründe)."""
    if urteil != "fehlhoerer":
        return None, [urteil or "kein_urteil"]
    if kand.get("gegen", 0) >= kand.get("n", 1) or not kern.unterscheidbar(kand["hear"]) and not kand.get("fremd"):
        return None, ["meist_richtig"]
    g = kern.gruende(kand, regeln, fachwoerter, keep_faelle)
    if "konflikt" in g:
        return None, g
    if kand.get("fremd") and len(kand["hear"].replace(" ", "")) >= 3 and "kurz" in g:
        g.remove("kurz")                       # „HTB“: kein Wort, das sonst vorkommt
    if not kand.get("fremd"):
        g.append("bekanntes_wort")
    if kand.get("im_final"):
        g.append("im_final")
    if any((x in kand["hear"]) != (x in kand["mean"]) for x in ("hypo", "hyper")):
        g.append("verneinung")                 # Gegenteil-Vorsilbe: nie von selbst drehen
    if kand.get("ziel_fremd"):
        return None, g + ["ziel_unbekannt"]    # Tippfehler im Endtext nicht lernen
    if not g:
        return "auto", g
    if kand.get("im_final") and kand.get("quelle") != "wortlaut":
        return None, g
    return ("hint" if kand.get("quelle") == "wortlaut" or kand.get("n", 1) >= 2 or _SICHTBAR & set(g) else None), g


def einbauen(daten, kuerzel, neu, rueck):
    """Zweig person.<kuerzel>.rules ergänzen (gleiche Regeln wie kern.einbauen) → (daten, protokoll, zahl)."""
    p = daten["person"][kuerzel]
    d, prot, zahl = kern.einbauen({"version": daten.get("version"), "rules": p.get("rules") or []}, neu, rueck)
    aus = json.loads(json.dumps(daten, ensure_ascii=False))
    aus["person"][kuerzel]["rules"] = d["rules"]
    aus["version"] = d["version"]
    return aus, [z.replace("- ", f"- {kuerzel}: ", 1) for z in prot], zahl
