"""Bestätigte Texte der Wortlautliste (rg, nur Übung) gegen alle Nur-Befund-Soll-Fälle (kaiscribe-wortlaut-zusammenfassen-n1-einspielen).

Die EXE-Fälle laufen ohne diese Texte, die Browser-Fälle mit. Ein Fehler in befund_texte (27.12.2026: Diktatsätze zerrissen, „Hawkins 3.“ als
eigener Satz) fiel deshalb erst im einstündigen Browser-Lauf auf. Hier dieselbe Kette wie der Übungsdienst, ohne Browser:
Befundfeld = „soll_texte“ des Falls, sonst „soll“.
Aufruf: python3 tests/offline/test_soll_texte_rg.py [--schreiben „Georg TT.MM.JJJJ …“]  (schreibt „soll_texte“; jeden Unterschied vorher lesen)"""
import copy, difflib, json, multiprocessing, os, pathlib, re, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools" / "uebung"), str(ROOT / "tools")]


def lauf(arg):
    k, n = arg
    import soll_faelle as S, befund_kette as BK, wortlaut_modul as WM
    f, aus = BK.Fassung(str(ROOT / "source_code")), []
    with tempfile.TemporaryDirectory() as td:
        q = WM.befund_quelle(td, "rg")
        for fa in [x for x in S.faelle_lesen() if x.get("art") == "nurbefund" and x.get("browser") is not False and x.get("kuerzel") != "kp"][k::n]:
            ist = S.exe_ist(f, dict(copy.deepcopy(fa), texte=fa.get("texte") or q))["text"]
            aus.append((fa["id"], S.norm(ist), S.norm(fa["soll"]), S.norm(S.soll_uebung(fa))))
    return aus


if __name__ == "__main__":
    n = max(1, min(6, os.cpu_count() or 1))
    with multiprocessing.get_context("spawn").Pool(n) as p:
        erg = [x for t in p.map(lauf, [(k, n) for k in range(n)]) for x in t]
    if "--schreiben" in sys.argv:
        vermerk = sys.argv[sys.argv.index("--schreiben") + 1]
        assert re.match(r"Georg \d\d\.\d\d\.\d{4}", vermerk)
        import soll_faelle as S
        d = json.load(open(S.SOLL, encoding="utf-8"))
        ist = {i: (t, s, u) for i, t, s, u in erg}
        for fa in d["faelle"]:
            t, s, u = ist.get(fa["id"], (None,) * 3)
            if t is None or t == u:
                continue
            fa.pop("soll_texte", None)
            if t != s:
                fa["soll_texte"] = t
            fa["soll_geaendert"] = "; ".join(x for x in (fa.get("soll_geaendert"), vermerk) if x)
            print("geschrieben", fa["id"])
        with open(S.SOLL, "w", encoding="utf-8") as g:
            json.dump(d, g, ensure_ascii=False, indent=1)
            g.write("\n")
        sys.exit(0)
    rot = [(i, t, u) for i, t, _s, u in erg if t != u]
    for i, t, u in rot:
        print("❌", i, "mit bestätigten Texten ≠ Soll\n" + "\n".join(difflib.unified_diff(u.split("\n"), t.split("\n"), "Soll", "Ist", n=0, lineterm="")))
    print(f"{len(erg) - len(rot)} von {len(erg)} Fällen mit bestätigten Texten wie Soll")
    sys.exit(1 if rot or len(erg) < 800 else 0)
