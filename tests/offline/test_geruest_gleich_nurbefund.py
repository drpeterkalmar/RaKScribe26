#!/usr/bin/env python3
"""Übung: das Gerüst beim Öffnen = „Nur Befund“ ohne Diktat. Sonst hält der Browser es für von Hand geändert."""
import ast
import json
import pathlib
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools" / "uebung"), str(ROOT / "tools")]
import soll_faelle as S          # noqa: E402
import uebung_dienst as D        # noqa: E402
import uebung_kern as K          # noqa: E402

# schon vor der Widerspruchssperre ungleich (Prüfzeilen, Seite aus dem Bild, TEP-Satz) – nicht mehr werden
BEKANNT = set("""NB-MAMMO-KP-AUS
NB-N8-HUEFTE-BEIDSEITS-TEP
RH23-TEP-LOCKERUNG-PNEU
1812-023-THORAX-HUEFT-TEP
1812-023-HUEFT-TEP-DIKTAT-NIE-WEG
BILD-LEISTUNG-FALSCH-RG
BILD-FALSCH-DIKTAT-LEISTUNG-EINIG
BILD-DIKTAT-GEGEN-BILD-HUEOP
BILD-GEGEN-LEISTUNG-OHNE-DIKTAT-RG
BILD-HUEOP-OHNE-DIKTATSEITE-RG
BILD-HUEOP-OEFFNEN-RG
BILD-HUEOP-OHNE-MARKER
BILD-BECKEN-HUEFTE-SEITENLOS
LB2-OHNE-SEITENDIFFERENZ-1
LB2-OHNE-SEITENDIFFERENZ-GEGEN-1""".split())

ns = {"json": json, "pathlib": pathlib}
for n in ast.parse((ROOT / "tools/uebung/e2e_uebung_web.py").read_text(encoding="utf-8")).body:
    if isinstance(n, ast.FunctionDef) and n.name in ("_alter_je_fall", "_ganz_je_fall"):
        exec(compile(ast.Module([n], []), "e2e", "exec"), ns)

with tempfile.TemporaryDirectory() as td:
    basis = pathlib.Path(td) / "basis"
    basis.mkdir()
    (basis / "konten.json").write_text(json.dumps({"rg": K.kennwort_hash("x")}))
    ids = S.basis_bauen(str(basis))
    ns["_alter_je_fall"](basis, S, ids)
    d = D.Dienst(str(basis), ablage=str(pathlib.Path(td) / "a"))
    d.ks_prog = str(ROOT / "source_code")
    ns["_ganz_je_fall"](d, {ids[f["id"]] for f in S.faelle_lesen() if f.get("uebung") and f["id"] in ids})
    geruest = (d.geruest(S.SOLL_TAG) or {}).get("faelle") or {}
    n, rot = 0, []
    for fa in S.faelle_lesen():
        if fa.get("art") != "nurbefund" or fa["id"] not in ids:
            continue
        g = (geruest.get(ids[fa["id"]]) or {}).get("rg") or {}
        if not g.get("normal") or not g.get("text"):
            continue
        r = d.nur_befund(S.SOLL_TAG, ids[fa["id"]], [], kuerzel="rg") or {}
        n += 1
        if r.get("text") != g["text"]:
            rot.append((fa["id"], g["text"], r.get("text") or ""))
    neu = [x for x in rot if x[0] not in BEKANNT]
    for fid, a, b in neu[:8]:
        za, zb = a.split("\n"), b.split("\n")
        print("ROT", fid, "| nur Gerüst:", [z for z in za if z not in zb][:3], "| nur Nur-Befund:", [z for z in zb if z not in za][:3])
    print(f"{n} Fälle, {len(rot)} bekannt/ungleich, {len(neu)} neu")
    sys.exit(1 if neu or not n else 0)
