"""Gate kaiscribe-wortlaut-durchsicht-n1 (Georg Riegler 28.12.2026): Durchsicht der Wortlautliste – was die Soll-Fälle WD-… nicht zeigen:
Grenzen, Schreibvarianten, der Weg über das ganze Diktat (Attrappe statt KI), Liste, Eingabe, Anzeige im Browser, kp/Ordi unverändert.
Erfundene Diktate. Aufruf: python3 tests/offline/test_wortlaut_durchsicht.py"""
import json
import pathlib
import re
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
for d_ in ("tools/uebung", "tools/wortlaut", "source_code"):
    sys.path.insert(0, str(ROOT / d_))
import befund_kette as BK  # noqa: E402
import training as T  # noqa: E402
import wortlaut_modul as WM  # noqa: E402
import wortlaut_texte as WT  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else str(detail)[:900])
    fails += (not ok)


F = BK.fassung(str(ROOT / "source_code"))
WM.liste()
FAELLE = {x["id"]: x for x in json.loads((ROOT / "tests/regel_register/soll_faelle.json").read_text(encoding="utf-8"))["faelle"]}
LEER = {"arzt": "rg", "texte": [], "regeln": [], "hoerfehler": []}


def befund(t, l, q=LEER, k="rg", **kw):
    return F.nur_befund([{"art": "diktat", "text": t}], [dict(T.LEISTUNGEN[l])], None, kuerzel=k, texte=q, **kw)["text"]


def ganz(t, l, q=LEER):
    """Ganzes Diktat mit einer KI-Attrappe, die nur die diktierten Sätze wiederholt."""
    ant, st = {}, {}
    sagt = [x for x in re.split(r"(?<=[a-zäöü0-9)]\.)(?<!12\.)\s+(?=[A-ZÄÖÜ])", t) if x]
    for _ in range(4):
        st = F.nur_befund([{"art": "diktat", "text": t}], [dict(T.LEISTUNGEN[l])], None, kuerzel="rg", texte=q, uebung="rg", antworten=ant, alter=70)
        if not st.get("prompts"):
            break
        for p in st["prompts"]:
            ab = p["prompt"][p["prompt"].rindex("<abschnitt>"):p["prompt"].rindex("</abschnitt>")]
            aus = {}
            for m in re.finditer(r"\[([A-Z])\] [^\n]*\nBefund:\n(.*?)\nErgebnis:", ab, re.S):
                nr = [int(x) for x in re.findall(r"(?m)^(\d+) \(", m.group(2))]
                aus[m.group(1)] = {"befund": nr[:-1] + sagt + nr[-1:], "ergebnis": sagt}
            ant[p["id"]] = json.dumps({"abschnitte": aus, "gehoert": [], "pruefen": []}, ensure_ascii=False)
    return st["text"], (st.get("ganzes_diktat") or {}).get("weg")


erg = lambda t: t.split("## Ergebnis")[-1].strip()  # noqa: E731

with F._eingesetzt():
    import befund_texte as bt
    import befund_regeln as br
    bt.QUELLE.set(LEER)
    # ── Intima-Media ──
    g = {w: bt.intima(f"Intima-Media-Dicke beidseits {w}") for w in ("0,9 mm", "0,09 cm", "0,91 mm", "0,99 mm", "1,0 mm", "1 mm", "0,13 cm", "1,4 mm", "1,89 mm", "1,9 mm", "5 mm", "9 mm", "0 mm")}
    check("A1 bis 0,9 mm normal, auch in cm", g["0,9 mm"] == "" and g["0,09 cm"] == "", g)
    check("A2 zwischen 0,9 und 1,0 mm, 0 und ab 5 mm: nichts abgeleitet", [g[x] for x in ("0,91 mm", "0,99 mm", "9 mm", "0 mm")] == [None] * 4, g)
    check("A3 Stufen", [g[x].split()[0] for x in ("1,0 mm", "1 mm", "0,13 cm", "1,4 mm", "1,89 mm", "1,9 mm", "5 mm")] ==
          ["Geringe", "Geringe", "Geringe", "Mäßiggradige", "Mäßiggradige", "Hochgradige", "Hochgradige"], g)
    check("A4 Zahl und Einheit wie diktiert", g["0,13 cm"].endswith("(bis 0,13 cm).") and g["1,0 mm"].endswith("(bis 1,0 mm)."), g)
    check("A5 je Seite", bt.intima("Intima-Media-Dicke rechts 1,1 mm, links 1,6 mm") ==
          "Geringe Intima-Media-Hyperplasie rechts (bis 1,1 mm) und mäßiggradige Intima-Media-Hyperplasie links (bis 1,6 mm).", bt.intima("Intima-Media-Dicke rechts 1,1 mm, links 1,6 mm"))
    check("A6 ohne Einheit nichts", bt.intima("Intima-Media-Dicke 1,2") is None)
    # ── Klammern, Typ, Sehne ──
    d = dict(bt.zerlegen("Splenomegalie"), satz="", endung=None)
    f = lambda v, **kw: bt._fuellen(v, dict(d, **kw), "", True)  # noqa: E731
    check("B1 „[…]“ ohne Diktat weg, mit Wert da", f("Die Milz [mit <Wert> ]<Grad> vergrößert.") == "Die Milz vergrößert." and
          f("Die Milz [mit <Wert> ]<Grad> vergrößert.", werte=[("14", "cm")], grade=["gering"]) == "Die Milz mit 14 cm gering vergrößert.", f("Die Milz [mit <Wert> ]<Grad> vergrößert.", werte=[("14", "cm")]))
    check("B2 <Typ> ohne Diktat → Satz bleibt wörtlich (None)", f("Patella Typ <Typ>.") is None and f("Patella Typ <Typ>.", typ="III") == "Patella Typ III.")
    check("B3 <Sehne>", f("Kalk der <Sehne>.") == "Kalk der Rotatorenmanschette.")
    # ── Namen der Symphyse ──
    n = {x: bt._sym_name(x) for x in ("Osteochondrosis pubis.", "Bild mit geringer Osteochondrosis pubis.", "Keine Osteochondrosis pubis.", "Degenerative Veränderungen der Symphyse und der SI-Gelenke.", "Fraktur des Os pubis.")}
    check("C1 Symphyse: ein Name, Beugung stimmt", list(n.values()) == ["Symphysäre Osteochondrose.", "Bild mit geringer symphysärer Osteochondrose.", "Keine symphysäre Osteochondrose.",
                                                                          "Degenerative Veränderungen der Symphyse und der SI-Gelenke.", "Fraktur des Os pubis."], n)
    # ── Zeilen ohne Nummer ──
    E = ["Im Vergleich zur Voruntersuchung vom 03.05.2025 geringe Befundprogredienz.", "Mäßiggradig eingeschränkte Beurteilbarkeit aufgrund von Meteorismus.",
         "Soweit bei eingeschränkter Beurteilbarkeit aufgrund von Meteorismus beurteilbar unauffälliger Befund.", "Der Rundherd im Vergleich zur Voruntersuchung größer.", "Splenomegalie."]
    ohne = [bool(br._UNNUM_RE.match(x)) for x in E]
    r12 = [len(br.saetze_mit_lage(x, ordinal=True)) for x in ("Rudimentäre 12. Rippe.", "Arthrose Grad 3. Rippen unauffällig.", "Fraktur der 10. Rippe rechts. Pleuraerguss.")]
    bt.QUELLE.set(None)
    check("D1 Übung: Vergleich und Beurteilbarkeit ohne Nummer, anderes mit", ohne == [True, True, True, False, False], ohne)
    check("D2 kp/Ordi: Nummern wie bisher", not any(br._UNNUM_RE.match(x) for x in E))
    check("D3 „12. Rippe“ ein Satz (Übung), kp/Ordi wie bisher", r12 == [1, 2, 2] and len(br.saetze_mit_lage("Rudimentäre 12. Rippe.", ordinal=True)) == 2, r12)
    check("D4 ohne Übungstexte rechnet keine Schlussregel", bt.durchsicht("## X\n\n## Befund\nOs trigonum.\n\n## Ergebnis\nOs trigonum.", ["Os trigonum."])[1] == [])

# ── Weg über das ganze Diktat ──
for i in ("WD-NV-TRIGONUM", "WD-SYM-PUBIS", "WD-VGL-PROGREDIENZ", "WD-BEURT-ALLEIN", "WD-IMT-14", "WD-TEP", "WD-OPT-MILZ-WERT", "WD-GENANT-PROZENT", "WD-GENANT-UNFALL", "WD-NV-RIPPENPAAR"):
    x = FAELLE[i]
    l = next(k for k, v in T.LEISTUNGEN.items() if dict(v) == x["leistungen"][0])
    t, weg = ganz(x["ereignisse"][0]["text"], l, x["texte"])
    check(f"E {i}: ganzes Diktat, Ergebnis wie Einzelsatz", erg(t) == erg(x["soll"]) and not re.search(r"[<⟦\[]", t), (weg, erg(t), erg(x["soll"])))

# ── kp und Ordi ──
for t, l in (("Osteochondrosis pubis.", "becken"), ("Os trigonum.", "fuss"), ("Die Intima-Media-Dicke beträgt beidseits 1,4 mm.", "dupl"), ("Eingeschränkte Beurteilbarkeit aufgrund von Meteorismus. Splenomegalie.", "usabdm")):
    a = {k: befund(t, l, q=None, k=k) for k in ("kp", "rg")}
    check(f"F ohne Übungstexte unverändert: {t[:40]}", all("symphysär" not in x and "Hyperplasie" not in x and "Soweit bei" not in x for x in a.values()) and (l != "fuss" or "trigonum" in erg(a["rg"])), a)
check("F kp hat keine Quelle", not WT.an("kp"))

# ── Liste und Eingabe ──
z = [x["key"] for b in WM.liste()["blaetter"] for x in b["zeilen"]]
check("G1 keine Arthrose beim Abdomen in Liste, Texten und Gruppen", not any(k.startswith("abdomen|") and "arthros" in k for k in z + list(WT.daten()["zeilen"]) + list(WT._gr()["von"])))
check("G2 Neuaufbau der Liste lässt sie auch weg", ("abdomen", "coxarthrose") in T.OHNE_ZEILE)
check("G3 Eingabe behält [Teil], <Typ>, <Sehne>, <Datum>; [Grad] wird <Grad>", WT._form("Im Vergleich zur Voruntersuchung vom ⟦Datum⟧ Befundkonstanz") == "Im Vergleich zur Voruntersuchung vom <Datum> Befundkonstanz."
      and WT._form("[Grad] Arthrose der <Sehne>[, ohne Wirksamkeit]") == "<Grad> Arthrose der <Sehne>[, ohne Wirksamkeit]." and "<x>" not in WT._form("Typ <Typ> <x>") and "<Typ>" in WT._form("Typ <Typ> <x>"), WT._form("[Grad] Arthrose der <Sehne>[, ohne Wirksamkeit]"))
fest = [k for k, x in WT.daten()["zeilen"].items() for s in x["b"] + x["e"] if re.search(r"Typ II |BI-RADS: \d|in 1 Jahr|Osteochondrosis pubis", s)]
check("G4 Vorbelegung ohne feste Werte", not fest, fest)

# ── Browser: dieselben Zeilen ohne Nummer ──
if shutil.which("node"):
    js = ("import {ergebnisLueckenlos, ergebnisNummerieren, setUnnumUebung} from './src/befundRegeln.ts';"
          "const t='## Ergebnis\\n" + E[0] + "\\n" + E[1] + "\\n1. A.\\n2. B.';"
          "const u=[ergebnisLueckenlos(t,null)]; setUnnumUebung(true); u.push(ergebnisLueckenlos(t,null), ergebnisNummerieren('## Ergebnis\\n" + E[2] + "'));"
          "console.log(JSON.stringify(u));")
    r = subprocess.run(["node", "--input-type=module", "-e", js], cwd=ROOT / "web_app", capture_output=True, text=True, timeout=60)
    u = json.loads(r.stdout or "[]")
    check("H Browser: Übung rg ohne Nummer, sonst wie bisher", len(u) == 3 and "\n4. B." in u[0] and u[1].endswith("\n1. A.\n2. B.") and "\n1. Im" not in u[1] and u[2].endswith(E[2]), (u, r.stderr[-300:]))
print("\nFEHLER:", fails)
sys.exit(1 if fails else 0)
