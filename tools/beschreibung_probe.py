"""Diagnose → Beschreibung: Soll-Fälle live gegen Claude (kaiscribe-diagnose-beschreibung-n1, Georg 16.12.2026).

Rechnet jeden Fall mit DEMSELBEN Weg wie EXE und Übung (nur_befund.fall_rendern → beschreibung.schritt, Antworten über
die Produktions-Weiche llm_anbieter.Weiche mit maskiertem Claude, nur der Sender ist der Testschlüssel Konto B mit
Kostenbuch aus tools/testkosten.py), prüft die Soll-Bedingungen und schreibt
  tests/offline/beschreibung_faelle.json  (Fälle + aufgezeichnete Antworten je Abschnitt → Offline-Gate ohne Netz)
und eine Vorher/Nachher-Tabelle (Markdown) nach stdout bzw. --md <Datei>.

Aufruf:  python3 tools/beschreibung_probe.py [--nur ID,ID] [--md docs/…md] [--ohne-aufzeichnen]
"""
import argparse
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "uebung"))
sys.path.insert(0, str(ROOT / "tools"))
FALL_DATEI = ROOT / "tests" / "offline" / "beschreibung_faelle.json"


def L(kurz, text, vorlage, seite=None):
    return {"kurz": kurz, "text": text, "appc": "", "modalitaet": "Röntgen", "seite": seite, "vorlage": vorlage,
            "ohne_vorlage": False, "bekannt": True}


SCHULTER_R = [L("sch2r", "Schultergelenk re. 2 Ebenen", "schultergelenk_in_2_ebenen", "rechts")]
SCHULTER_L = [L("sch2l", "Schultergelenk li. 2 Ebenen", "schultergelenk_in_2_ebenen", "links")]
KNIE_R = [L("knie2r", "Kniegelenk re. 2 Ebenen", "kniegelenk_in_2_ebenen", "rechts")]
KNIE_L = [L("knie2l", "Kniegelenk li. 2 Ebenen", "kniegelenk_in_2_ebenen", "links")]
HUEFTE_L = [L("hue2l", "Hüftgelenk li. 2 Ebenen", "hüftgelenk_in_2_ebenen", "links")]
OSG_R = [L("osg2r", "Sprunggelenk re. 2 Ebenen", "sprunggelenk_in_2_ebenen", "rechts")]
HAND_R = [L("hand2r", "Hand re. 2 Ebenen", "hand_in_2_ebenen", "rechts")]
HWS = [L("hws2", "Halswirbelsäule 2 Ebenen", "halswirbelsäule_in_2_ebenen")]
LWS = [L("lws2", "Lendenwirbelsäule 2 Ebenen", "lendenwirbelsäule_in_2_ebenen")]
CALC_R = [L("calcsr", "Calcaneus re. seitlich", "calcaneus_seitlich", "rechts")]
FUSS_L = [L("fuss2l", "Fuß li. 2 Ebenen", "fuß_in_2_ebenen", "links")]
FUSS_R = [L("fuss2r", "Fuß re. 2 Ebenen", "fuß_in_2_ebenen", "rechts")]

# Soll: muss = Teilstrings, die im Befundteil stehen müssen (eine der Varianten je Eintrag, „|“ getrennt);
# nicht = Teilstrings, die im Befundteil NICHT stehen dürfen; ki = ob ein KI-Aufruf erwartet wird.
FAELLE = [
    {"id": "RH123-omarthrose-maessig", "leist": SCHULTER_R, "diktat": ["Mäßiggradige Omarthrose."],
     "muss": ["Mäßiggradige Gelenksspaltverschmälerung mit multiplen Osteophyten und subchondraler Sklerosierung"],
     "nicht": ["Omarthrose"], "ki": True},
    {"id": "omarthrose-links", "leist": SCHULTER_L, "diktat": ["Geringe Omarthrose."],
     "muss": ["Geringe Osteophytenbildung mit geringer Gelenksspaltverschmälerung"], "nicht": ["rechts", "Omarthrose"],
     "ki": True},
    {"id": "gonarthrose-gering", "leist": KNIE_R, "diktat": ["Geringe Gonarthrose."],
     "muss": ["eringe Osteophytenbildung mit geringer Gelenksspaltverschmälerung"], "nicht": ["Gonarthrose",
     "Der Gelenkspalt ist allseits normal weit"], "ki": True},
    {"id": "gonarthrose-maessig-medial", "leist": KNIE_L, "diktat": ["Mäßiggradige Gonarthrose medial."],
     "muss": ["Medial mäßiggradige Gelenksspaltverschmälerung"], "nicht": ["Gonarthrose", "rechts"], "ki": True},
    {"id": "gonarthrose-hochgradig", "leist": KNIE_R, "diktat": ["Hochgradige Gonarthrose."],
     "muss": ["ufgehobener Gelenksspalt"], "nicht": ["Gonarthrose"], "ki": True},
    {"id": "coxarthrose-maessig", "leist": HUEFTE_L, "diktat": ["Mäßige Coxarthrose."],
     "muss": ["äßiggradige Gelenksspaltverschmälerung mit multiplen Osteophyten"], "nicht": ["Coxarthrose", "rechts"],
     "ki": True},
    {"id": "osg-arthrose-gering", "leist": OSG_R, "diktat": ["Geringe Arthrose des oberen Sprunggelenkes."],
     "muss": ["eringe Osteophytenbildung"], "nicht": ["links"], "ki": True},
    {"id": "rhizarthrose", "leist": HAND_R, "diktat": ["Geringe Rhizarthrose."],
     "muss": ["Daumensattelgelenk|Rhizarthrose|Sattelgelenk"], "nicht": ["links"], "ki": True},
    {"id": "osteochondrose-hws", "leist": HWS, "diktat": ["Osteochondrose C5/C6."],
     "muss": ["C5/C6|C5/6|C5-C6"], "nicht": [], "ki": True},
    {"id": "osteochondrose-lws", "leist": LWS, "diktat": ["Mäßige Osteochondrose L4/L5 und L5/S1."],
     "muss": ["L4/L5|L4/5|L4 bis S1"], "nicht": [], "ki": True},
    {"id": "fersensporn", "leist": CALC_R, "diktat": ["Plantarer Fersensporn."],
     "muss": ["plantar|Plantar"], "nicht": ["links"], "ki": True},
    {"id": "RH59-arthrodese", "leist": FUSS_L, "diktat": ["Zustand nach Arthrodese des Großzehengrundgelenkes."],
     "muss": ["rthrodese|Großzehengrundgelenk|MTP", "regulär ausgebildet bei ordnungsgemäßen Gelenkwinkeln"], "nicht": ["knöchern"], "ki": True},
    {"id": "hallux-valgus", "leist": FUSS_R, "diktat": ["Hallux valgus."],
     "muss": ["algus|Valgus|Großzehe|Os metatarsale I"], "nicht": ["links"], "ki": True},
    {"id": "mehrere-diagnosen", "leist": KNIE_R,
     "diktat": ["Mäßiggradige Gonarthrose.", "Geringe Femoropatellararthrose."],
     "muss": ["äßiggradige Gelenksspaltverschmälerung", "Femoropatellar"], "nicht": ["Gonarthrose"], "ki": True},
    {"id": "eigene-beschreibung-gewinnt", "leist": KNIE_R,
     "diktat": ["Medial Gelenkspaltverschmälerung mit Osteophyten.", "Mäßige Gonarthrose."],
     "muss": ["Medial Gelenkspaltverschmälerung mit Osteophyten"], "nicht": [], "doppelt_nicht": "Osteophyt",
     "ki": True},
    {"id": "rest-unauffaellig", "leist": KNIE_R, "diktat": ["Unauffälliger Befund."], "muss": [], "nicht": [],
     "ki": False},
]


def _bef(text):
    if "## Befund" not in text:
        return text
    return "\n".join(x.split("## Ergebnis")[0] for x in text.split("## Befund")[1:])


def _erg(text):
    return text.rsplit("## Ergebnis", 1)[1].strip() if "## Ergebnis" in text else ""


def rechnen(F, fall, antworten_fn):
    """→ (vorher-Stand, nachher-Stand, Antworten {prompt-Index: Text}). antworten_fn(prompt) → Text | {"ohne_ki"}."""
    n = F._normal(fall["leist"], None, None, "rg")
    evs = [{"art": "diktat", "text": t} for t in fall["diktat"]]
    with F._eingesetzt():
        import nur_befund as nb  # noqa: PLC0415
        ctx = F.kontext(fall["leist"], None, lambda _p: "", None, "rg")
        vorher = nb.fall_rendern(n[1].intern, evs, F.templates, ctx.cas, [])
        ant, roh = {}, []
        st = nb.fall_rendern(n[1].intern, evs, F.templates, ctx.cas, [], antworten=ant)
        for _runde in range(3):
            if not st.prompts:
                break
            for p in st.prompts:
                a = antworten_fn(p["prompt"], len(roh))
                ant[p["id"]] = a
                roh.append(a)
            st = nb.fall_rendern(n[1].intern, evs, F.templates, ctx.cas, [], antworten=ant)
    return vorher, st, roh


def bewerten(fall, vorher, st, roh):
    fehler = []
    b = _bef(st.text)
    for m in fall["muss"]:
        if not any(v in b for v in m.split("|")):
            fehler.append(f"fehlt: {m}")
    for m in fall["nicht"]:
        if m in b:
            fehler.append(f"steht drin: {m}")
    if _erg(st.text) != _erg(vorher.text):
        fehler.append("Ergebnis geändert")
    if fall.get("ki") and not roh:
        fehler.append("kein KI-Aufruf")
    if not fall.get("ki") and roh:
        fehler.append("KI-Aufruf ohne Diagnose")
    if fall.get("doppelt_nicht") and b.count(fall["doppelt_nicht"]) > 1:
        fehler.append("doppelt beschrieben")
    if any("nicht automatisch" in h or "nicht verfügbar" in h for h in st.hinweise):
        fehler.append("verworfen/ohne KI: " + "; ".join(st.hinweise))
    return fehler


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nur", default="")
    ap.add_argument("--md", default="")
    ap.add_argument("--ohne-aufzeichnen", action="store_true")
    a = ap.parse_args()
    import befund_kette as BK  # noqa: PLC0415
    import testkosten as tk  # noqa: PLC0415
    F = BK.fassung(str(ROOT / "source_code"))
    with F._eingesetzt():
        import llm_anbieter as la  # noqa: PLC0415
        weiche = la.Weiche("anthropic", sender=tk._anthropic_test_sender("beschreibung"))

    def frage(prompt, _i):
        with F._eingesetzt():
            try:
                return weiche(prompt, "Du bist ein radiologischer Schreibassistent. Antworte nur mit JSON.",
                              rolle="beschreibung")
            except la.OhneKi as e:
                return {"ohne_ki": e.grund}

    nur = {x for x in a.nur.split(",") if x}
    alt = json.loads(FALL_DATEI.read_text(encoding="utf-8")) if FALL_DATEI.exists() else {"faelle": []}
    aufz = {f["id"]: f for f in alt.get("faelle", [])}
    zeilen = ["| Fall | Diktat | Vorher (Befundtext) | Nachher (Befundtext) | Soll |", "|---|---|---|---|---|"]
    rot = 0
    for fall in FAELLE:
        if nur and fall["id"] not in nur:
            continue
        vorher, st, roh = rechnen(F, fall, frage)
        fehler = bewerten(fall, vorher, st, roh)
        rot += bool(fehler)
        print(("✅ " if not fehler else "❌ ") + fall["id"] + ("" if not fehler else "  → " + "; ".join(fehler)))
        print("   VORHER:", " ".join(_bef(vorher.text).split()))
        print("   NACHHER:", " ".join(_bef(st.text).split()))
        zeilen.append(f"| {fall['id']} | {' '.join(fall['diktat'])} | {' '.join(_bef(vorher.text).split())} | "
                      f"{' '.join(_bef(st.text).split())} | {'grün' if not fehler else 'rot: ' + '; '.join(fehler)} |")
        if not a.ohne_aufzeichnen:
            aufz[fall["id"]] = {k: v for k, v in fall.items()} | {"antworten": roh}
    if not a.ohne_aufzeichnen:
        reihen = [aufz[f["id"]] for f in FAELLE if f["id"] in aufz]
        FALL_DATEI.write_text(json.dumps({"_doc": "kaiscribe-diagnose-beschreibung-n1: Soll-Fälle Diagnose → Beschreibung "
                                          "mit aufgezeichneten Claude-Antworten (tools/beschreibung_probe.py); Offline-Gate "
                                          "tests/offline/test_diagnose_beschreibung.py spielt sie ab.",
                                          "faelle": reihen}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"\n{rot} rot von {len([f for f in FAELLE if not nur or f['id'] in nur])}; Kosten Job: {tk.job_summe():.3f} $")
    if a.md:
        pathlib.Path(a.md).write_text("\n".join(zeilen) + "\n", encoding="utf-8")
    return 1 if rot else 0


if __name__ == "__main__":
    sys.exit(main())
