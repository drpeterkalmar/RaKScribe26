"""Gate kaiscribe-geruest-n2 – Übung gleich wie EXE beim Gerüst vor dem Diktat (Georg 11.12.2026).

Die Übung rechnet mit dem KaiScribe-Code der Fassung (befund_kette), nicht mit eigener JS-Logik:
 A  Fassung.geruest_live ohne Diktat = Normal-Gerüst (normalgeruest.geruest) + Grau-Stellen wie RaKScribe._grau_markieren
 B  mit Diktat = normalgeruest.live_stand (betroffener Abschnitt, Diktiertes farbig, „nicht durchgeführt“ sofort weg)
 C  Fassung.befund mit Gerüst (Modus GERUEST) = EXE-Abschluss normalgeruest.abschluss: drei Abnahmefälle bit-gleich
 D  Mammo / alte Fassung ohne normalgeruest → kein Normal-Gerüst (None), Befund wie bisher
 E  geruest.py (Vollansicht) liefert das Normal-Gerüst + Merker „normal“, Dienst-Endpunkt /api/live
Aufruf: python3 tests/offline/test_uebung_geruest_live.py"""
import json, pathlib, shutil, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parents[2]
UE = ROOT / "tools" / "uebung"
sys.path.insert(0, str(UE))
import befund_kette as BK  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅ " if ok else "❌ ") + name + ("" if ok else f"  → {str(detail)[:600]}"))
    fails += 0 if ok else 1


def ks_ordner(ziel, ohne=()):
    ziel.mkdir(parents=True)
    for p in (ROOT / "source_code").iterdir():
        if p.suffix == ".py" and p.name != "RaKScribe.py" and p.stem not in ohne:
            shutil.copy2(p, ziel / p.name)
    for p in ROOT.iterdir():
        if p.is_file() and (p.suffix == ".json" or p.name in ("config.ini", "radiology_prompt.txt")):
            shutil.copy2(p, ziel / p.name)
    return ziel


def L(kurz, text, vorlage, seite=None, ziffer=None):
    return {"kurz": kurz, "text": text, "appc": "", "modalitaet": "Röntgen", "seite": seite, "vorlage": vorlage,
            "ohne_vorlage": False, "bekannt": True, "ziffer": ziffer}


KNIE = L("kniepatr", "Knie re. 2 Ebenen + Patella axial", "kniegelenk_in_2_ebenen_mit_patella_axial", "rechts", 1)
GB = L("uex1", "Untere Extremit.steh.Ganzaufn.1", "ganzbeinaufnahme_im_stand", None, 2)
SCHULTER = L("schulterr", "Schultergelenk rechts", "schultergelenk_in_2_ebenen", "rechts", 3)
MAMMO = L("mammo", "Mammographie bds.", "mammographie_beidseits", "beidseits", 1)
DREI = [KNIE, GB, SCHULTER]


def attrappe(prompt):
    titel = prompt.rsplit("<untersuchung>", 1)[1].split("</untersuchung>")[0]
    return f"## {titel}\n\n## Befund\nGeringgradige Omarthrose laut Diktat.\n\n## Ergebnis\nGeringgradige Omarthrose."


def runden(f, diktat, leist, geruest=""):
    antworten = {}
    for _n in range(1, 7):
        r = f.befund(diktat, leist, None, antworten, geruest=geruest)
        if r["fertig"]:
            return r
        for p in r["prompts"]:
            antworten[p["id"]] = attrappe(p["prompt"])
    raise AssertionError("zu viele Runden")


with tempfile.TemporaryDirectory() as td:
    td = pathlib.Path(td)
    fa = BK.fassung(str(ks_ordner(td / "a" / "_ks")))
    vor = set(sys.modules)

    # A
    g0 = fa.geruest_live("", DREI)
    with fa._eingesetzt():
        import normalgeruest as ng  # noqa: PLC0415
        ctx = fa.kontext(DREI, None, lambda _p: "")
        g = ng.geruest(DREI, fa.templates, ctx, None)
        grau = ng.graue_stellen(g.text, ng.normal_saetze(fa.templates, g.intern))
    check("A1 Gerüst beim Öffnen = normalgeruest.geruest der Fassung (Text, Hinweise)",
          g0 is not None and g0["text"] == g.text and g0["hinweise"] == g.hinweise, g0)
    check("A2 drei Titel in CAS-Reihenfolge, Ergebnis (b)",
          g0 and g0["text"].count("## Ergebnis") == 1 and g0["text"].index("Kniegelenk") < g0["text"].index("Ganzbein")
          < g0["text"].index("Schultergelenk"), g0 and g0["text"])
    check("A3 Grau-Stellen wie die EXE, nichts farbig", g0 and g0["grau"] == [list(x) for x in grau] and g0["grau"]
          and g0["diktiert"] == [], g0 and g0["grau"][:3])

    # B
    lv = fa.geruest_live("Schulter: geringgradige Omarthrose.", DREI)
    with fa._eingesetzt():
        ref = ng.live_stand(g.intern, "Schulter: geringgradige Omarthrose.", fa.templates, ctx.cas, [])
    check("B1 Live-Stand = normalgeruest.live_stand (Text, grau, farbig)",
          lv and lv["text"] == ref.text and lv["grau"] == [list(x) for x in ref.grau]
          and lv["diktiert"] == [list(x) for x in ref.diktiert] and lv["diktiert"], lv)
    lv2 = fa.geruest_live("Schulter nicht durchgeführt.", DREI)
    check("B2 „nicht durchgeführt“ nimmt den Abschnitt sofort raus", lv2 and "Schultergelenk" not in lv2["text"]
          and "Kniegelenk" in lv2["text"], lv2 and lv2["text"])
    lv3 = fa.geruest_live("Alles unauffällig.", DREI)
    check("B3 „Alles unauffällig“: nichts mehr grau, Befehl alles", lv3 and not lv3["grau"] and lv3["befehl"] == "alles", lv3)

    # C – die drei Abnahmefälle: Übung (Gerüst-Modus) = EXE (befund_aus_diktat + normalgeruest.abschluss)
    for diktat in ("Alles unauffällig.", "Schulter: geringgradige Omarthrose. Rest unauffällig.",
                   "Schulter nicht durchgeführt. Alles unauffällig."):
        r = runden(fa, diktat, DREI, geruest=g.text)
        antw = {}
        with fa._eingesetzt():
            erg = fa.pl.befund_aus_diktat(diktat, fa.kontext(DREI, None, attrappe))
            exe, gh = ng.abschluss(erg.teile_report or erg.report, "", diktat)
        check(f"C {diktat[:28]}…: Übung = EXE (bit-gleich)", r["report"] == exe and r["hinweise"] == list(
            erg.cas_hinweise or []) + list(gh), (r["report"][:300], exe[:300]))
    r = runden(fa, "Schulter nicht durchgeführt. Alles unauffällig.", DREI, geruest=g.text)
    check("C4 GN: zwei Titel, Ergebnis mit 2 Punkten", "Schultergelenk" not in r["report"]
          and "1. " in r["report"] and "2. " in r["report"] and "3. " not in r["report"], r["report"])
    r1 = runden(fa, "Alles unauffällig.", DREI)
    check("C5 ohne Gerüst (Ergänzung/leer): Kette wie bisher, kein Abschluss erzwungen", r1["fertig"])

    # D
    check("D1 Mammo → kein Normal-Gerüst", fa.geruest_live("", [MAMMO]) is None)
    check("D3 KaiScribe-Module bleiben nicht in sys.modules", "normalgeruest" not in (set(sys.modules) - vor))
    fa.namen.discard("normalgeruest")        # Fassung ≤ 3.35.11 (ohne normalgeruest.py)
    check("D2 alte Fassung ohne normalgeruest → None, Befund wie bisher",
          fa.geruest_live("", DREI) is None and runden(fa, "Alles unauffällig.", DREI, geruest=g.text)["fertig"])
    fa.namen.add("normalgeruest")

# E
src = (UE / "geruest.py").read_text(encoding="utf-8")
check("E1 geruest.py: Normal-Gerüst vor dem IB-Lab-Gerüst (Vollansicht), Merker normal",
      "self.ng.geruest(" in src and 'aus[k]["normal"] = True' in src and "def normal_an" in src)
d = (UE / "uebung_dienst.py").read_text(encoding="utf-8")
check("E2 Dienst-Endpunkt /api/live", '"/api/live"' in d and "def geruest_live" in d)
k = (UE / "uebung_kern.py").read_text(encoding="utf-8")
check("E3 Fallkarte trägt geruest_normal", 'aus["geruest_normal"] = True' in k)

import paritaet as PA  # noqa: E402
zg = PA.geruest_pruefen(str(ROOT / "source_code"))
check("E4 Paritäts-Gate: GA/GR/GN Ordi (EXE + abschluss) = Übung", zg == {"faelle": 3, "gleich": 3, "abweichend": [],
                                                                          "fehler": []}, zg)
import befund_kette as _BK  # noqa: E402
_f = _BK.fassung(str(ROOT / "source_code"))
_o = PA.ordi_befund(_f, PA.GERUEST_FAELLE["GR"], PA.GERUEST_LEISTUNGEN, None, None, "rg", geruest=True)
# RH43 (Georg 18.12.2026, rg): Ergebnis je Untersuchung statt (b) – drei Titel, drei Ergebnisse
check("E5 … nicht leer: GR Ordi-Befund mit drei Titeln, Ergebnis je Untersuchung", _o["report"].count("## ") >= 4
      and _o["report"].count("## Ergebnis") == 3, _o["report"][:400])
print(f"\n{'ALLE GRÜN' if not fails else f'{fails} ROT'}")
sys.exit(1 if fails else 0)
