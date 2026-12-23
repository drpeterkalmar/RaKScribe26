#!/usr/bin/env python3
"""Abnahme-Fälle (a)–(e) aus den Soll-Fällen „Stufe bild“ (erfundene Texte), je rg und kp → faelle.json."""
import json, pathlib
HIER = pathlib.Path(__file__).resolve().parent
d = json.loads((HIER.parents[3] / "tests/regel_register/soll_faelle.json").read_text(encoding="utf-8"))
F = {f["id"]: f for f in (d if isinstance(d, list) else d["faelle"])}
WAHL = [("a", "BILD-ALLE-EINIG"), ("a", "BILD-FALSCH-DIKTAT-LEISTUNG-EINIG"),
        ("b", "BILD-DIKTAT-GEGEN-BEIDE-RG"), ("b", "BILD-DIKTAT-GEGEN-BEIDE-KP"),
        ("c", "BILD-LEISTUNG-FALSCH-RG"), ("c", "BILD-LEISTUNG-FALSCH-KP"),
        ("d", "BILD-HUEOP-OHNE-DIKTATSEITE-RG"), ("d", "BILD-HUEOP-OEFFNEN-KP"),
        ("d", "BILD-HUEOP-OEFFNEN-RG"), ("b", "BILD-GEGEN-LEISTUNG-OEFFNEN-KP"),
        ("e", "BILD-KEIN-MARKER"), ("e", "BILD-NOCH-NICHT-DA")]
out = []
for gruppe, fid in WAHL:
    f = F[fid]
    kuerzel = [f["kuerzel"]]
    if fid in ("BILD-ALLE-EINIG", "BILD-KEIN-MARKER", "BILD-NOCH-NICHT-DA"):
        kuerzel = ["rg", "kp"]
    for k in kuerzel:
        x = {s: f.get(s) for s in ("leistungen", "ereignisse", "senf", "soll")}
        x.update(id=f"{gruppe}-{fid}-{k}", gruppe=gruppe, kuerzel=k)
        if k != f["kuerzel"]:
            x["soll"] = None
        out.append(x)
(HIER / "faelle.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(out), "Fälle")
