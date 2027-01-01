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

# Bis 3.35.122 standen hier 15 Ausnahmen. Seit kaiscribe-handsatz-wortlaut-n1 (#969) liefert der Dienst beim Öffnen für rg denselben
# Text wie „Nur Befund“ ohne Diktat (Dienst.fall_offen) – keine Ausnahme mehr. Woher der Unterschied zum vorgerechneten Gerüst kommt:
#   Hüft-TEP          der Normalsatz „Kein Nachweis von Lockerungszeichen (kein … Aufhellungssaum)“ löschte sich selbst → in der Übung behoben
#   Seite im Bild     Titel-Seite und Prüfzeile „Seite im Bild …“ kennt erst „Nur Befund“ (Bild liegt dem Gerüst nicht vor)
#   Karpaltunnel      „ohne Nachweis einer Seitendifferenz“ bleibt ohne Seitenvergleich weg (Lehrbuch 2)
#   Plexus/Pudendus   zwei Wörter im Normaltext („C2/C3“, „ansonsten“) schreibt für rg seit jeher erst „Nur Befund“ anders; kp unberührt
VORGERECHNET = {"BILD-LEISTUNG-FALSCH-RG", "BILD-FALSCH-DIKTAT-LEISTUNG-EINIG", "BILD-DIKTAT-GEGEN-BILD-HUEOP", "BILD-GEGEN-LEISTUNG-OHNE-DIKTAT-RG",
                "BILD-HUEOP-OHNE-DIKTATSEITE-RG", "BILD-HUEOP-OEFFNEN-RG", "BILD-BECKEN-HUEFTE-SEITENLOS",
                "NKP-PLEXUS-CERVICALIS", "NKP-PUDENDUS",
                "LB2-OHNE-SEITENDIFFERENZ-1", "LB2-OHNE-SEITENDIFFERENZ-GEGEN-1", "LB2-KP-2"}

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
    geruest = (d.geruest(S.SOLL_TAG) or {}).get("faelle") or {}
    faelle = [fa for fa in S.faelle_lesen() if fa.get("art") == "nurbefund" and fa["id"] in ids]

    def lauf(name):
        n, rot, vor = 0, [], set()
        for fa in faelle:
            g = (geruest.get(ids[fa["id"]]) or {}).get("rg") or {}
            if not g.get("normal") or not g.get("text"):
                continue
            r = (d.nur_befund(S.SOLL_TAG, ids[fa["id"]], [], kuerzel="rg") or {}).get("text") or ""
            karte = d.fall_offen(S.SOLL_TAG, {"id": ids[fa["id"]]}, "rg")
            n += 1
            if g["text"] != r:
                vor.add(fa["id"])
            if karte.get("geruest") != r:
                rot.append((fa["id"], karte.get("geruest") or "", r))
        for fid, a, b in rot[:8]:
            za, zb = a.split("\n"), b.split("\n")
            print("ROT", name, fid, "| nur Gerüst:", [z for z in za if z not in zb][:3], "| nur Nur-Befund:", [z for z in zb if z not in za][:3])
        print(f"{name}: {n} Fälle, {len(rot)} ungleich, vorgerechnet anders {len(vor)}")
        return n, rot, vor

    n1, rot1, vor1 = lauf("Übung")                       # wie der echte Dienst: angemeldet rg
    neu = sorted(vor1 - VORGERECHNET)
    if neu:
        print("ROT vorgerechnetes Gerüst neu anders:", neu[:12])
    kp = [fa["id"] for fa in faelle if (geruest.get(ids[fa["id"]]) or {}).get("kp")
          and (d.fall_offen(S.SOLL_TAG, {"id": ids[fa["id"]]}, "kp").get("geruest") or "") != (geruest[ids[fa["id"]]]["kp"].get("text") or "")]
    if kp:
        print("ROT kp verändert:", kp[:8])
    ns["_ganz_je_fall"](d, {ids[f["id"]] for f in S.faelle_lesen() if f.get("uebung") and f["id"] in ids})
    n2, rot2, _v = lauf("Browser-Soll")                  # wie im Browser-Lauf der Soll-Fälle
    sys.exit(1 if rot1 or rot2 or neu or kp or not n1 or not n2 else 0)
