"""Gate kaiscribe-ganzes-diktat-n1 – „Wichtig ist primär das die Struktur steht und immer funktioniert“ (Georg Riegler 25.12.2026).

 A  Prüfer ohne KI: jede Art Strukturfehler (a–g) an RH11/RH12/RH14 wird gefunden, der gute Befund hat 0
 B  Ablauf: ohne Antwort → Prompt + regelbasierter Stand sichtbar; kaputte Antwort → Reparatur → sonst Prüfzeile (nie still);
    KI weg → regelbasierter Befund + Prüfzeile; „Fertig“ ändert den Prompt nicht (in der Pause vorausgerechnet)
 C  Schalter: Ordi aus, kp aus, ohne Schalter kein Prompt „ganzes Diktat“
 D  Rückgängig/Streiche/Neu ordnen im Protokoll
Aufgezeichnete Antworten: Soll-Fälle GANZ-* (tests/regel_register/soll_faelle.json). Aufruf: python3 tests/offline/test_ganzes_diktat.py"""
import copy
import json
import pathlib
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "uebung"))
import befund_kette as BK  # noqa: E402
import soll_faelle as SF  # noqa: E402

F = BK.fassung(str(ROOT / "source_code"))
with F._eingesetzt():
    import ganzes_diktat as gd  # noqa: E402
FAELLE = {f["id"]: f for f in SF.faelle_lesen() if f["id"].startswith("GANZ-")}
fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅ " if ok else "❌ ") + name + ("" if ok else f"  → {str(detail)[:700]}"))
    fails += 0 if ok else 1


def lauf(fid, antwort=None, ev=None, uebung="rg", kz="rg", runden=6):
    """→ (Stand, gestellte Prompts). antwort(prompt, n) → Text/dict; None = aufgezeichnete Antwort."""
    f, ant, ps = FAELLE[fid], {}, []
    for _r in range(runden):
        st = F.nur_befund([dict(e) for e in ev or f["ereignisse"]], [dict(x) for x in f["leistungen"]],
                          [dict(x) for x in f["ibl"]] or None, vorbefund=f.get("vorbefund"), kuerzel=kz, senf=f.get("senf"),
                          antworten=ant, basis=f.get("basis") or "", uebung=uebung)
        offen = [p for p in st["prompts"] if p["id"] not in ant]
        if not offen:
            break
        for p in offen:
            ganz = [x for x in ps if x.get("ganz")]
            ps.append(p)
            ant[p["id"]] = antwort(p["prompt"], len(ganz)) if antwort and p.get("ganz") else SF.attrappe(p["prompt"])
    return st, ps


def D(*t):
    return [{"art": "diktat", "text": x} for x in t]


# ── A Prüfer ──
fang = {}
_o = gd.schritt


def _s(lage, antworten, nachlauf, alt):
    fang["lage"] = lage
    return _o(lage, antworten, nachlauf, alt)


def arten(fid, *ersetzen):
    gd.schritt = _s
    with F._eingesetzt():
        import rho_auto  # noqa: PLC0415  Rho-Schlussbefund kommt erst nach dieser Prüfung dazu (Georg 31.12.2026)
    rho_auto.AN = False
    try:
        st, _ = lauf(fid)
    finally:
        gd.schritt, rho_auto.AN = _o, True
    t = st["intern"] if "intern" in st else st["text"]
    for a, b in ersetzen:
        assert a in t, (fid, a)
        t = t.replace(a, b, 1)
    with F._eingesetzt():
        return {k for k, _x in gd.pruefen(t, fang["lage"])}


for fid in FAELLE:
    check(f"A0 {fid}: 0 Strukturfehler", not arten(fid), arten(fid))
R11, R12 = "GANZ-RH11", "GANZ-RH12-PNEUMOTHORAX"
FF = "Geringe Facettengelenksarthrose L5/S1."
for name, fid, soll, ers in (
        ("b Ansage im Text", R11, "ansage", [(FF, "Beckenübersicht: geringe Facettengelenksarthrose L5/S1.")]),
        ("a Titel geändert", R11, "titel", [("## Beckenübersicht stehend", "## Hüftprothese")]),
        ("d Diagnose verloren", R11, "fehlt", [(FF, "Unauffälliger Befund.")]),
        ("d Pneumothorax verloren (RH12)", R12, "fehlt", [("Pneumothorax rechts apikal mit einer maximalen Breite von 20 mm.", "Unauffälliger Befund.")]),
        ("d Höhe erfunden", R11, "erfunden", [("Geringe Osteochondrose L4/L5.", "Geringe Osteochondrose L2/L3.")]),
        ("d Grad erfunden", R11, "erfunden", [("Geringe Osteochondrose L4/L5.", "Hochgradige Osteochondrose L4/L5.")]),
        ("c/f zwei Diagnosen in einem Punkt", R11, "wurst", [("Geringe Osteochondrose L4/L5.", "Geringe Osteochondrose L4/L5, geringe Facettengelenksarthrose L5/S1.")]),
        ("b falsche Untersuchung", R11, "ort", [(FF, FF + "\nGeringe Coxarthrosezeichen links.")]),
        ("e Normalsatz widerspricht", R12, "widerspruch", [("Ansonsten glatte und scharfe Begrenzung der Kortikalis ohne", "Glatte und scharfe Begrenzung der Kortikalis ohne")]),
        ("Maß verloren", R12, "mass", [("Breite von 20 mm", "Breite"), ("Breite von 20 mm", "Breite")]),
        ("d Zahl erfunden", R12, "erfunden", [("Breite von 20 mm", "Breite von 25 mm")]),
        ("g mm und cm gemischt", "GANZ-RH14-VERGLEICH", "einheit", [("25 mm", "2,5 cm")]),
        ("a Ergebnis fehlt", R12, "leer", [("Pneumothorax rechts apikal mit einer maximalen Breite von 20 mm.", "")])):
    a = arten(fid, *ers)
    check(f"A {name} → {soll}", soll in a, a)

# ── A2 Georgs feste Beschreibungen gelten auch, wenn die KI nur den Namen wiederholt ──
arten("GANZ-RH12-PNEUMOTHORAX")
fest_in = "## Thorax in 2 Ebenen\n\n## Befund\n{b}\n\n## Ergebnis\n{e}"
fest_sch = "## Schultergelenk rechts in 2 Ebenen\n\n## Befund\n{b}\n\n## Ergebnis\n{e}"
for name, ein, soll in (
        ("Emphysem RH9", fest_in.format(b="Mäßiggradiger Emphysemaspekt.", e="Mäßiggradiges Lungenemphysem."),
         "Mäßiggradiger Emphysemaspekt mit abgeflachtem Zwerchfell und erweitertem Retrosternalraum sowie vermehrter Lungentransparenz."),
        ("Pneumothorax RH12", fest_in.format(b="Pneumothorax rechts apikal.", e="Pneumothorax rechts apikal."),
         "## Befund\nAbhebung der Pleura visceralis rechts apikal.\n\n## Ergebnis\nPneumothorax rechts apikal."),
        ("Tendinosezeichen RH85", fest_sch.format(b="Tendinosezeichen der Supraspinatussehne.", e="Tendinose der Supraspinatussehne rechts."),
         "Sklerosierung des Tuberculum majus.\n\n## Ergebnis\nTendinosezeichen der Supraspinatussehne rechts."),
        ("AC-Gelenk RH85", fest_sch.format(b="Geringe AC-Gelenksarthrose.", e="Geringe AC-Gelenksarthrose rechts."),
         "Geringe degenerative Veränderungen des AC-Gelenkes.\n\n## Ergebnis\nGeringe AC-Gelenksarthrose rechts."),
        ("Kurzform RH10", fest_in.format(b="x.", e="Geringe retikuläre Strukturvermehrung im Mittellappen pleuraseitig, kompatibel mit einer Karzinomatose."),
         "## Ergebnis\nGeringe interstitielle Zeichnungsvermehrung im Mittellappen, kompatibel mit einer Karzinomatose.")):
    with F._eingesetzt():
        aus = gd._fester_wortlaut(ein, fang["lage"])
    check(f"A2 {name}", soll in aus, aus)

# ── B Ablauf ──
st, ps = lauf(R11, runden=1)
check("B1 ohne Antwort: Prompt mit eigenem Modell, regelbasierter Stand sichtbar",
      ps[0].get("ganz") and ps[0].get("modell") == "claude-opus-5-6" and "## Ergebnis" in st["text"], ps[:1])
gut = json.dumps(FAELLE[R11]["ganz"][0]["antwort"], ensure_ascii=False)
st, ps = lauf(R11, lambda p, n: gut if "<nur_teil>" not in p else "kein JSON")
check("B2a ein Teil kaputt → ein Aufruf für alles → guter Befund", st["ganzes_diktat"]["weg"] == "neu" and len(ps) == 3, (st["ganzes_diktat"], len(ps)))
_ta, gd.teile_an = gd.teile_an, lambda: False          # ab hier ein Aufruf für alles (ohne Ansagen, Ordi)
st, ps = lauf(R11, lambda p, n: "kein JSON" if n == 0 else gut)
check("B2 kaputte Antwort → Reparatur → guter Befund", st["ganzes_diktat"]["weg"] == "repariert" and st["text"] and len(ps) == 2, st["ganzes_diktat"])
st, ps = lauf(R11, lambda p, n: "kein JSON")
check("B3 zweimal kaputt → regelbasierter Weg, genau 2 Aufrufe für das ganze Diktat", st["ganzes_diktat"]["weg"] == "alt" and sum(1 for p in ps if p.get("ganz")) == 2, (st["ganzes_diktat"], len(ps)))
gd.teile_an = _ta
schlecht = copy.deepcopy(FAELLE[R11]["ganz"][0]["antwort"])
schlecht["abschnitte"].popitem()
st, ps = lauf(R11, lambda p, n: json.dumps(schlecht, ensure_ascii=False))
g = st["ganzes_diktat"]
check("B4 Diagnose fehlt auch nach der Reparatur → nie still: Prüfzeile oder Weg ohne Verlust",
      g["pruefen"] or "oxarthrose" in st["text"], g)
check("B5 Prüfzeile steht nie im Befundtext", "Bitte prüfen" not in st["text"] and "⚠" not in st["text"], st["text"])
st, _ = lauf(R11, lambda p, n: {"ohne_ki": "Frist", "ganz": True})
check("B6 KI weg → bisheriger Befund + Prüfzeile", st["ganzes_diktat"]["pruefen"] == [gd.HINWEIS_OHNE] and "## Ergebnis" in st["text"], st["ganzes_diktat"])
ev = FAELLE[R11]["ereignisse"]
check("B7 „Fertig“ braucht keinen neuen Lauf (in der Diktatpause vorausgerechnet)",
      lauf(R11, runden=1)[1][0]["id"] == lauf(R11, ev=ev + D("Fertig."), runden=1)[1][0]["id"])

# ── C Schalter ──
for name, kw in (("Ordi (rg) aus", {"uebung": False}), ("kp in der Übung aus", {"uebung": "kp"})):
    _st, ps = lauf(R11, **kw)
    check(f"C {name}", not any(p.get("ganz") for p in ps) and not _st.get("ganzes_diktat"), ps[:1])

# ── D Protokoll ──
def diktat(*t):
    p = lauf("GANZ-LETZTE-GILT", ev=D(*t), runden=1)[1]
    return p[0]["prompt"].rsplit("<diktat>", 1)[1].split("</diktat>")[0].strip() if p else ""


A, B = "Geringe Gonarthrose medial.", "Geringer Gelenkserguss."
check("D1 Rückgängig nimmt den letzten Satz zurück", diktat(A, B, "Rückgängig.") == A, diktat(A, B, "Rückgängig."))
check("D2 „Streiche Erguss“ steht als Anweisung da", "[Anweisung] Streiche Erguss" in diktat(A, B, "Streiche Erguss."), diktat(A, B, "Streiche Erguss."))
check("D3 „Befund neu ordnen“ löst einen neuen Lauf aus", diktat(A) != diktat(A, "Befund neu ordnen."))

# ── E Teile gleichzeitig + Browser-Ablauf (kaiscribe-gross-schnell-n1, Karte #949) ──
with F._eingesetzt():
    N = {"x"}

    def lage(teile, *diktat, art="diktat"):
        t = gd.text_aus([{"titel": a, "befund": b, "ergebnis": e, "nl": set(range(1, len(b)))} for a, b, e in teile])
        return gd.Lage(t, t, N, log=[{"art": art, "text": x} for x in diktat])
    ZWEI = [("Lendenwirbelsäule in 2 Ebenen", ["LWK regelrecht."], ["Unauffällig."]), ("Beckenübersicht stehend", ["Hüften regelrecht."], ["Unauffällig."])]
    WS = [("Gesamte Wirbelsäule", ["Skoliose der BWS von 17°.", "HWS:", "HWK regelrecht.", "BWS:", "BWK regelrecht.", "LWS:", "LWK regelrecht."],
           ["Skoliose der BWS.", "Anmerkung: Weitere Winkel."])]

    def keys(l):
        return [(t["key"], len(t["saetze"])) for t in gd.aufteilen(l) or []]
    check("E1 „LWS. … Becken. …“ → zwei Aufrufe", keys(lage(ZWEI, "LWS. Geringe Osteochondrose L4/L5.", "Becken. Geringe Coxarthrose beidseits.")) == [("A", 2), ("B", 2)])
    check("E2 ohne Ansage steht die Zuordnung nicht fest → ein Aufruf", not keys(lage(ZWEI, "Geringe Osteochondrose L4/L5.", "Geringe Coxarthrose beidseits.")))
    check("E3 Anweisung/Vorschlag → ein Aufruf", not keys(lage(ZWEI, "LWS. Geringe Osteochondrose.", "Becken. Coxarthrose.", art="anweisung")))
    check("E4 Thorax ≠ Hemithorax", [gd._ansage_ziel(x, ["Thorax in 2 Ebenen", "Knöcherner Hemithorax rechts"]) for x in
                                     ("Thorax.", "Hemithorax.", "Knöcherner Hemithorax.", "Pneumothorax rechts.")] == [0, 1, 1, None])
    lw = lage(WS, "HWS. Osteochondrose C5/C6.", "LWS. Hyperlordose.")
    plan = gd.aufteilen(lw)
    check("E5 ganze WS → HWS/BWS/LWS, nur diktierte rechnen", [(t["teil"], bool(t["saetze"])) for t in plan or []] == [("HWS", True), ("BWS", False), ("LWS", True)], plan)
    j = json.loads(gd.zusammenfuehren(lw, plan, [
        '{"abschnitte":{"A1":{"befund":[2,"Neu HWS."],"ergebnis":["Osteochondrose C5/C6."]}},"gehoert":[],"pruefen":[]}', None,
        '{"abschnitte":{"A3":{"befund":[6,"Neu LWS.",7],"ergebnis":["Hyperlordose der LWS."]}},"gehoert":[],"pruefen":[]}']))["abschnitte"]["A"]
    check("E6 zusammengesetzt: Reihenfolge und Messung bleiben", j == {"befund": [1, 2, "Neu HWS.", 4, 5, 6, "Neu LWS.", 7],
          "ergebnis": ["Osteochondrose C5/C6.", 8, "Hyperlordose der LWS."]}, j)
    check("E7 ein Teil unlesbar → None (ein Aufruf für alles)", gd.zusammenfuehren(lw, plan, ["Quatsch", None, "{}"]) is None)
st, ps = lauf(R11)
check("E8 RH11: Übung rechnet zwei Teile, Befund wie aufgezeichnet", sum("<nur_teil>" in p["prompt"] for p in ps) == 2, len(ps))
_st, ps = lauf(R11, uebung=False)
check("E9 Ordi: kein Teil-Aufruf", not any("<nur_teil>" in p["prompt"] for p in ps))
gd.teile_an, _ta = (lambda: False), gd.teile_an
_st, ganz = lauf(R11)
gd.teile_an = _ta
check("E10 alte Abgabe (eine Antwort für alles) gilt weiter", not F.nur_befund([dict(e) for e in FAELLE[R11]["ereignisse"]],
      [dict(x) for x in FAELLE[R11]["leistungen"]], [dict(x) for x in FAELLE[R11]["ibl"]] or None, vorbefund=FAELLE[R11].get("vorbefund"),
      kuerzel="rg", senf=FAELLE[R11].get("senf"), basis=FAELLE[R11].get("basis") or "", uebung="rg",
      antworten={p["id"]: SF.attrappe(p["prompt"]) for p in ganz})["prompts"])
# In der echten Übung ist RH23 ein Fall von kp, diktiert von rg: es gelten rg-Schalter (Ansagen teilen → 3 Teile); kp bleibt wie bisher
def _teile(fall, arzt, angemeldet):
    x = FAELLE[fall]
    st = F.nur_befund([dict(e) for e in x["ereignisse"]], [dict(y) for y in x["leistungen"]], [dict(y) for y in x["ibl"]] or None,
                      vorbefund=x.get("vorbefund"), kuerzel=arzt, senf=x.get("senf"), basis="", uebung=angemeldet, antworten={})
    return sum(1 for p in st["prompts"] if p.get("ganz"))
check("E12 kp-Fall, rg angemeldet: RH23 in 3 Teilen", _teile("GANZ-RH23", "kp", "rg") == 3, _teile("GANZ-RH23", "kp", "rg"))
check("E13 kp angemeldet: kein ganzes Diktat", _teile("GANZ-RH23", "kp", "kp") == 0)
node = shutil.which("node")
if node:
    r = subprocess.run([node, "--experimental-strip-types", "--no-warnings", "nb_ganz_test.mjs"], cwd=ROOT / "web_app", capture_output=True, text=True, timeout=60)
    check("E11 Browser-Ablauf (nb_ganz_test.mjs)", r.returncode == 0, (r.stdout + r.stderr)[-600:])
else:
    print("– E11 übersprungen (kein node)")

# ── E Nichts doppelt (kaiscribe-ganzes-diktat-ordi-n1-uebung, echte KI-Antworten vom 30.12.2026) ──
def mit_antwort(fid, antwort):
    f = next(x for x in SF.faelle_lesen() if x["id"] == fid)
    FAELLE[fid] = dict(f, ibl=f.get("ibl") or [])
    return lauf(fid, lambda _p, _n: antwort)[0]


_t = "## Hüftgelenk rechts in 2 Ebenen\n\n## Befund\nAnsonsten regelrechte Stellung des Hüftkopfes in der Pfanne. Frakturlinie am Femur. " \
     "Anatomisch normale Form des Hüftgelenkes mit regelrechter Stellung des Hüftkopfes in der Pfanne.\n\n## Ergebnis\nFraktur."
check("E Normalsatz, der schon in einem anderen steckt, nur einmal", gd.doppelt_raus(_t, ["Fraktur"]).count("Hüftkopfes in der Pfanne") == 1
      and "## Befund\nFrakturlinie" in gd.doppelt_raus(_t, ["Fraktur"]), gd.doppelt_raus(_t, ["Fraktur"]))
check("E diktierter Satz bleibt", gd.doppelt_raus(_t, ["Regelrechte Stellung des Hüftkopfes in der Pfanne."]) == _t)
_t = "## Lendenwirbelsäule in 2 Ebenen\n\n## Befund\nIm Vergleich zur Voruntersuchung vom 3.5.2025 Befundkonstanz. Vergleich zur " \
     "Voruntersuchung vom 3.5.2025: Normale Lordose der Lendenwirbelsäule.\n\n## Ergebnis\nIm Vergleich zur Voruntersuchung vom 3.5.2025 " \
     "Befundkonstanz.\nRegelrechte Darstellung der LWS."
check("E Befundkonstanz: eine Vergleichszeile, kein „Regelrechte Darstellung“ daneben", gd.doppelt_raus(_t, ["Unverändert zur Voruntersuchung vom 3.5.2025."]) ==
      _t.replace("Vergleich zur Voruntersuchung vom 3.5.2025: ", "").replace("\nRegelrechte Darstellung der LWS.", ""),
      gd.doppelt_raus(_t, ["Unverändert zur Voruntersuchung vom 3.5.2025."]))
check("E „regelrecht“ diktiert → bleibt im Ergebnis", "Regelrechte Darstellung" in gd.doppelt_raus(_t, ["LWS regelrecht, unverändert."]))
_st = mit_antwort("KE-SELTEN-BESCHREIBUNG-GEGEN-6", json.dumps({"abschnitte": {"A": {"befund": [
    "Intertrochantäre Frakturlinie am proximalen Femur mit Unterbrechung der Kortikalis.", "Ansonsten regelrechte Stellung des Hüftkopfes in der Pfanne.",
    "Im Übrigen Mineralgehalt und Knochenstruktur regelrecht.", "Ansonsten die kortikalen Randkonturen normal breit, scharf und glatt abgrenzbar.", 5, 6, 7],
    "ergebnis": ["Intertrochantäre Femurfraktur rechts, AO 31-A3."]}}, "gehoert": [], "pruefen": []}))
check("E Hüftkopf-Satz nicht doppelt", _st["text"].count("Stellung des Hüftkopfes in der Pfanne") == 1 and "Frakturlinie" in _st["text"], _st["text"])

print("\nFEHLER:", fails)
sys.exit(1 if fails else 0)
