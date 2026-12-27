"""Gate kaiscribe-titel-seite-becken-hueft-kombi-n1 – Georg Riegler 18.12.2026 (stehende Regeln):
„Die Seite muss auch in der Überschrift stehen. Eine Überschrift Hüftprothese gibt es nicht! Nur ein Hüftgelenk.
 Kombinationsbefund Beckenübersicht mit Hüfte fehlt auch noch. Wenn Becken und Hüfte kommt mach immer einen
 Kombinationsbefund.“
Geprüft im Gerüst (normalgeruest.geruest = EXE + Übung) und im Nur-Befund-Weg (nur_befund.fall_rendern, rg):
 1  Seite im Titel (CAS-Leistung, sonst Diktat; fehlt sie überall → Hinweis „Seite weder … – bitte prüfen“, nie raten)
 2  nie ein Titel „Hüftprothese …“ – „Hüftgelenk <Seite> in 2 Ebenen“, die Prothese steht im Befund/Ergebnis
 3  Beckenübersicht + Hüfte (auch Endoprothese) → EIN Kombibefund (Titel Wortlaut rg Nov 2026, ISG + Symphyse, HIPPO)
 +  kp (Kompakt) und der klassische Weg bleiben unverändert
CAS-Leistungen wie die Brücke sie liefert (ris-mods katalog/kuerzel_vorlage.tsv), keine Patientendaten.
Aufruf: python3 tests/offline/test_titel_seite_kombi.py"""
import copy
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import exe_stubs as S  # noqa: E402,F401

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "source_code"))
import cas_vorlagen as cv  # noqa: E402
import ibl_bausteine as I  # noqa: E402
import kompakt as kp  # noqa: E402
import normalgeruest as ng  # noqa: E402
import nur_befund as nb  # noqa: E402
import pipeline as pl  # noqa: E402

T = json.loads((ROOT / "templates.json").read_text(encoding="utf-8"))
DISPLAY = [v.get("display_name", "") for v in T.values()]
fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else f"\n{detail}\n")
    fails += 0 if ok else 1


def L(kurz, text, vorlage, seite=None, ziffer=1):
    return {"kurz": kurz, "text": text, "appc": "", "modalitaet": "Röntgen", "seite": seite, "vorlage": vorlage,
            "ohne_vorlage": False, "bekannt": True, "ziffer": ziffer}


BUE = L("bü", "Becken", "beckenübersicht_stehend", None, 1)
HUER = L("hür", "Hüftgelenk rechts", "hüftgelenk_in_2_ebenen", "rechts", 2)
HUEL = L("hül", "Hüftgelenk links", "hüftgelenk_in_2_ebenen", "links", 2)
HUE2 = L("hü2", "Hüftgelenke bds. ap/ax.", "hüftgelenk_in_2_ebenen", None, 2)
HUEOP = L("hüop", "Hüftgelenk bei Endoprothese", "hüftprothese", None, 2)
HUEPL = L("hüpl", "Hüfte li./Endoproth.", "hüftprothese", "links", 2)
HUEPB = L("hüpb", "Hüfte bds./Endoproth.", "hüftprothese", None, 2)
BUEHUE = L("bühü", "Becken + Hüften bds. axial", "beckenübersicht_und_hüfte", None, 1)
KNIER = L("knier", "Kniegelenk rechts", "kniegelenk_in_2_ebenen", "rechts", 1)
SCHULTL = L("schultl", "Schultergelenk links", "schultergelenk_in_2_ebenen", "links", 1)
ZA24 = {"kurz": "za24", "text": "Format 24x30", "ohne_vorlage": True}
SEITE_FEHLT = "Seite weder in der CAS-Leistung noch im Diktat – bitte prüfen"


def titel(text):
    return [z[3:] for z in (text or "").split("\n") if z.startswith("## ") and z[3:] not in ("Befund", "Ergebnis")]


def befund(text):
    return text.split("## Befund\n", 1)[1].split("## Ergebnis")[0] if "## Befund" in text else ""


def ergebnis(text):
    return text.split("## Ergebnis\n", 1)[1].strip() if "## Ergebnis" in text else ""


def kontext(leist, bausteine=None, kuerzel="rg"):
    cas = cv.CasHinweis(leist, T)
    ibl = I.IblKontext(I.aus_liste(bausteine), cas_leistungen=leist) if bausteine else None
    return pl.Kontext(templates=T, display_names=DISPLAY, prompt="", llm=lambda p: "", log=lambda *a: None, cas=cas,
                      ibl=ibl, leistungen=leist, kuerzel=kuerzel)


def gerueste(leist, bausteine=None):
    """Gerüst ohne und mit Kontext (EXE/Übung rufen mit Kontext, Tests teils ohne) – beide müssen gleich titeln."""
    g0 = ng.geruest(leist, T)
    g1 = ng.geruest(leist, T, kontext(leist, bausteine), I.aus_liste(bausteine) if bausteine else None)
    return g0, g1


def nb_stand(g, leist, diktat=""):
    ev = [{"art": "diktat", "text": diktat}] if diktat else []
    return nb.fall_rendern(g.intern, ev, T, cas=cv.CasHinweis(leist, T), leistungen=leist, kuerzel="rg")


def rot(hinweise):
    return [h for h in hinweise if SEITE_FEHLT in h]


# ── 1 + 2: Einzel-Untersuchungen ──
FAELLE = [  # (Name, Leistungen, Soll-Titel, Prothese im Befund)
    ("Hüfte re. allein", [HUER], ["Hüftgelenk rechts in 2 Ebenen"], False),
    ("Hüfte li. allein", [HUEL], ["Hüftgelenk links in 2 Ebenen"], False),
    ("Hüften bds. (hü2)", [HUE2], ["Hüftgelenk beidseits in 2 Ebenen"], False),
    ("Hüft-TEP li. (hüpl)", [HUEPL], ["Hüftgelenk links in 2 Ebenen"], True),
    ("Hüft-TEP bds. (hüpb)", [HUEPB], ["Hüftgelenk beidseits in 2 Ebenen"], True),
    ("Knie re.", [KNIER], ["Kniegelenk rechts in 2 Ebenen"], False),
    ("Schulter li.", [SCHULTL], ["Schultergelenk links in 2 Ebenen"], False),
    # 3: Becken + Hüfte
    ("Becken + Hüfte re.", [BUE, HUER], ["Beckenübersicht und Hüftgelenk rechts in 2 Ebenen"], False),
    ("Becken + Hüfte li. + Filmformat", [BUE, ZA24, HUEL], ["Beckenübersicht und Hüftgelenk links in 2 Ebenen"], False),
    ("Hüfte re. vor Becken (CAS-Reihenfolge)", [HUER, BUE], ["Beckenübersicht und Hüftgelenk rechts in 2 Ebenen"], False),
    ("Becken + Hüften bds. (hü2)", [BUE, HUE2], ["Beckenübersicht und Hüftgelenke beidseits in 2 Ebenen"], False),
    ("Becken + Hüfte re. + Hüfte li.", [BUE, HUER, dict(HUEL, ziffer=3)],
     ["Beckenübersicht und Hüftgelenke beidseits in 2 Ebenen"], False),
    ("bühü (eine Leistung)", [BUEHUE], ["Beckenübersicht und Hüftgelenke beidseits in 2 Ebenen"], False),
    ("Becken + Hüft-TEP li.", [BUE, HUEPL], ["Beckenübersicht und Hüftgelenk links in 2 Ebenen"], True),
    ("Becken + Hüft-TEP bds.", [BUE, HUEPB], ["Beckenübersicht und Hüftgelenke beidseits in 2 Ebenen"], True),
    ("Becken + Knie re. (keine Kombi)", [BUE, KNIER], ["Beckenübersicht stehend", "Kniegelenk rechts in 2 Ebenen"], False),
]
for name, leist, soll, tep in FAELLE:
    for art, g in zip(("ohne Kontext", "mit Kontext"), gerueste(leist)):
        t = titel(g.text)
        check(f"{name} ({art}): Titel {soll}", t == soll, t)
        check(f"{name} ({art}): kein Titel „Hüftprothese“", not any("prothese" in x.lower() for x in t), t)
        check(f"{name} ({art}): kein Seiten-Hinweis", not rot(g.hinweise), g.hinweise)
        if tep:
            check(f"{name} ({art}): Prothese steht im Befund", "Hüft-TEP" in befund(g.text) or
                  "Totalendoprothese" in befund(g.text), befund(g.text)[:200])
        if any(x.startswith("Beckenübersicht und") for x in soll):
            check(f"{name} ({art}): EIN Befund, EIN Ergebnis", g.text.count("## Befund") == 1
                  and g.text.count("## Ergebnis") == 1, g.text)
            check(f"{name} ({art}): Iliosakralgelenk + Symphyse im Befund",
                  re.search(r"Iliosakralgelenk\w*\s+(?:und|sowie)\s+(?:der\s+)?Symphysenspalt", befund(g.text)) is not None,
                  befund(g.text))
    # Nur-Befund-Weg (rg): Titel bleiben, auch nach einem Diktat
    g = ng.geruest(leist, T, kontext(leist))
    st = nb_stand(g, leist)
    check(f"{name}: Nur-Befund-Ansicht zeigt dieselben Titel", titel(st.text) == soll, titel(st.text))

# ── Seite fehlt in der CAS-Leistung (hüop, Hüft-OP) ──
for name, leist, soll0 in (("Hüft-OP ohne Seite", [HUEOP], "Hüftgelenk in 2 Ebenen"),
                           ("Becken + Hüft-OP ohne Seite", [BUE, HUEOP], "Beckenübersicht und Hüftgelenk in 2 Ebenen")):
    g0, g1 = gerueste(leist)
    for art, g in (("ohne Kontext", g0), ("mit Kontext", g1)):
        check(f"{name} ({art}): Titel ohne Seite, nie geraten", titel(g.text) == [soll0], titel(g.text))
        check(f"{name} ({art}): rote Prüfzeile „Seite weder …“ in der Hinweisleiste", len(rot(g.hinweise)) == 1,
              g.hinweise)
        check(f"{name} ({art}): Prüfzeile nie im Befundtext", SEITE_FEHLT not in g.text, g.text)
    st = nb_stand(g1, leist)
    check(f"{name}: Nur Befund beim Öffnen → Prüfzeile in der Leiste", len(rot(st.hinweise)) == 1, st.hinweise)
    lr = "Beckenübersicht und Hüftgelenk links in 2 Ebenen" if len(leist) == 2 else "Hüftgelenk links in 2 Ebenen"
    for diktat in ("Zustand nach Hüft-TEP links. Regelrechter Sitz.", "Hüftprothese links ohne Lockerungszeichen.",
                   "Seite links."):
        st = nb_stand(g1, leist, diktat)
        check(f"{name}: „{diktat}“ → Titel „{lr}“", titel(st.text) == [lr], titel(st.text))
        check(f"{name}: „{diktat}“ → Prüfzeile weg", not rot(st.hinweise), st.hinweise)
    for diktat in ("Kein Lockerungssaum.", "Coxarthrose rechts und links.", "Beckenschiefstand 5 mm rechts tieferstehend."):
        st = nb_stand(g1, leist, diktat)
        check(f"{name}: „{diktat}“ → keine Seite geraten, Prüfzeile bleibt",
              titel(st.text) == [soll0] and len(rot(st.hinweise)) == 1, (titel(st.text), st.hinweise))

# ── Kombi mit Diktat: weiter EIN Befund, Pathologie im Befund und im Ergebnis ──
g = ng.geruest([BUE, HUER], T, kontext([BUE, HUER]))
st = nb_stand(g, [BUE, HUER], "Mäßige Coxarthrose rechts.")
check("Becken + Hüfte re. + Diktat: EIN Abschnitt", titel(st.text) == ["Beckenübersicht und Hüftgelenk rechts in 2 Ebenen"]
      and st.text.count("## Befund") == 1, st.text)
check("Becken + Hüfte re. + Diktat: Coxarthrose im Ergebnis, Beschreibung im Befund (K&L-Regel)",
      "Gelenksspaltverschmälerung" in befund(st.text) and "Coxarthrose rechts" in ergebnis(st.text), st.text)

# ── HIPPO (IB Lab) im Kombibefund: Sätze im EINEN Abschnitt, Ergebnis = HIPPO-Punkt, Anmerkung unten ──
HB = next(x["baustein"] for x in json.loads((ROOT / "tests/offline/hippo_bausteine.json").read_text(encoding="utf-8"))
          if x["nr"] == 52)
for zif in (1, 2):                                  # HIPPO an der Becken- bzw. an der Hüft-Leistung
    b = copy.deepcopy(HB)
    b["ziffer"] = zif
    g = ng.geruest([BUE, HUER], T, kontext([BUE, HUER], [b]), I.aus_liste([b]))
    check(f"HIPPO (Ziffer {zif}) + Becken + Hüfte re.: EIN Kombi-Abschnitt",
          titel(g.text) == ["Beckenübersicht und Hüftgelenk rechts in 2 Ebenen"], titel(g.text))
    check(f"HIPPO (Ziffer {zif}): Beckenschiefstand-Satz im Befund", "Beckenschiefstand von 7 mm" in befund(g.text),
          befund(g.text))
    check(f"HIPPO (Ziffer {zif}): ISG/Symphyse bleibt", "Das Iliosakralgelenk und der Symphysenspalt" in befund(g.text),
          befund(g.text))
    check(f"HIPPO (Ziffer {zif}): HIPPO-Ergebnis als Ergebnis", ergebnis(g.text).startswith("Grenzwertige Überdachung"),
          ergebnis(g.text))

# ── Funktionen direkt ──
for alt, neu in (("## Hüftprothese", "## Hüftgelenk in 2 Ebenen"), ("## Hüftprothese links", "## Hüftgelenk links in 2 Ebenen"),
                 ("## Hüftprothese beidseits", "## Hüftgelenk beidseits in 2 Ebenen"),
                 ("## Becken sowie Hüftgelenk in 2 Ebenen rechts", "## Beckenübersicht und Hüftgelenk rechts in 2 Ebenen"),
                 ("## Becken sowie Hüftgelenk in 2 Ebenen links nach Hüft-TEP",
                  "## Beckenübersicht und Hüftgelenk links in 2 Ebenen"),
                 ("## Beckenübersicht und Hüfte beidseits", "## Beckenübersicht und Hüftgelenke beidseits in 2 Ebenen"),
                 ("## Becken a.-p. (im Stand) mit beidseitiger Hüftprothese",
                  "## Beckenübersicht und Hüftgelenke beidseits in 2 Ebenen"),
                 ("## Beckenübersicht mit einseitiger Hüftprothese", "## Beckenübersicht und Hüftgelenk in 2 Ebenen"),
                 ("## Becken a.-p. (im Stand) mit einseitiger Hüftprothese", "## Beckenübersicht und Hüftgelenk in 2 Ebenen"),
                 ("## Hüftgelenk rechts in 2 Ebenen", "## Hüftgelenk rechts in 2 Ebenen"),
                 ("## Kniegelenk links in 2 Ebenen", "## Kniegelenk links in 2 Ebenen")):
    check(f"titel_normieren: {alt[3:]} → {neu[3:]}", ng.titel_normieren(alt + "\n\n## Befund\nx")[0].split("\n")[0] == neu,
          ng.titel_normieren(alt)[0])
check("seite_fehlt: Ganzbein/Nervensono/„beider“ ohne Hinweis",
      not ng.seite_fehlt("## Ganzbeinaufnahme im Stand\n\n## Hochauflösende Nervensonographie\n\n"
                         "## Röntgen beider Kiefergelenke\n\n## Beide Schultergelenke a.-p. unter Belastung"))
check("seite_fehlt: Kniegelenk ohne Seite → Hinweis", len(ng.seite_fehlt("## Kniegelenk in 2 Ebenen")) == 1)
check("seite_fehlt: Becken/Wirbelsäule nie", not ng.seite_fehlt("## Beckenübersicht stehend\n\n## Lendenwirbelsäule in 2 Ebenen"))

# ── kp (Kompakt) und der klassische Weg bleiben unverändert ──
v = kp.vorschlag([BUE, HUER], T, senf=None, ctx=kontext([BUE, HUER], kuerzel="kp"))
check("kp Kompakt: Becken + Hüfte bleiben zwei Abschnitte (unverändert)",
      titel(v.text) == ["Beckenübersicht stehend", "Hüftgelenk rechts in 2 Ebenen"], titel(v.text))
import befund_regeln as br  # noqa: E402
check("klassischer Weg: KOMBI_TITEL unverändert (Regel georg-becken-huefte-kombi)",
      br.KOMBI_TITEL == "## Becken sowie Hüftgelenk in 2 Ebenen {seite}")

# ── Nachtrag 1 (Georg 18.12.2026 12:05, RH63): „Funktionsaufnahmen“ = Titel-Zusatz der Wirbelsäule, kein Befundsatz ──
LWS = L("lws", "LWS 2 Ebenen", "lendenwirbelsäule_in_2_ebenen")
LWSMF = L("lwsmf", "LWS mit Funktionsaufnahmen", "lendenwirbelsäule_in_2_ebenen")
HWS = L("hws", "HWS 2 Ebenen", "halswirbelsäule_in_2_ebenen")
HWSF = L("hwsf", "HWS Funktionsaufnahmen", "funktionsaufnahmen_der_halswirbelsäule", None, 2)
BWS = L("bws", "BWS 2 Ebenen", "brustwirbelsäule_in_2_ebenen")
for name, leist, soll in (("CAS LWS mit Funktion (eine Leistung)", [LWSMF], ["Lendenwirbelsäule in 2 Ebenen mit Funktionsaufnahmen"]),
                          ("CAS HWS + HWS-Funktion (zwei Leistungen)", [HWS, HWSF],
                           ["Halswirbelsäule in 2 Ebenen mit Funktionsaufnahmen"])):
    for art, g in zip(("ohne Kontext", "mit Kontext"), gerueste(leist)):
        check(f"{name} ({art}): EIN Abschnitt „{soll[0]}“", titel(g.text) == soll and g.text.count("## Ergebnis") == 1, g.text)
        check(f"{name} ({art}): Befund mit Funktions-Normaltext (Beugeaufnahmen)", "Beugeaufnahmen" in befund(g.text),
              befund(g.text))
        check(f"{name} ({art}): Ergebnis ohne Doppel", ergebnis(g.text).count("Regelrechte Darstellung") == 1, ergebnis(g.text))
for ws, leist, soll in (("LWS", [LWS], "Lendenwirbelsäule in 2 Ebenen mit Funktionsaufnahmen"),
                        ("HWS", [HWS], "Halswirbelsäule in 2 Ebenen mit Funktionsaufnahmen"),
                        ("BWS", [BWS], "Brustwirbelsäule in 2 Ebenen mit Funktionsaufnahmen")):
    g = ng.geruest(leist, T, kontext(leist))
    for diktat in ("Funktionsaufnahmen.", "Mit Funktionsaufnahmen.", "Funktion.", "Flexion/Extension.",
                   "Inklination und Reklination.", "Afinktionsaufnahmen.", f"{ws} mit Funktionsaufnahmen.",
                   "Osteochondrose L4/5. Funktionsaufnahmen."):
        st = nb_stand(g, leist, diktat)
        check(f"{ws} + „{diktat}“ → Titel „{soll}“", titel(st.text) == [soll], titel(st.text))
        rest = st.text.split("\n", 1)[1]
        check(f"{ws} + „{diktat}“ → kein Satz „Funktion…“ im Befund/Ergebnis",
              not re.search(r"(?i)(?<![a-zäöü])(?:a?f[iu]nktion|flexion/|inklination und)", rest), rest)
st = nb_stand(ng.geruest([LWS, HWS], T), [LWS, HWS], "LWS mit Funktionsaufnahmen.")
check("LWS + HWS, „LWS mit Funktionsaufnahmen“ → nur die LWS bekommt den Zusatz",
      titel(st.text) == ["Lendenwirbelsäule in 2 Ebenen mit Funktionsaufnahmen", "Halswirbelsäule in 2 Ebenen"], titel(st.text))
st = nb_stand(ng.geruest([LWS, HWS], T), [LWS, HWS], "Funktionsaufnahmen.")
check("LWS + HWS, „Funktionsaufnahmen“ ohne Region → kein Titel geraten, rote Prüfzeile",
      titel(st.text) == ["Lendenwirbelsäule in 2 Ebenen", "Halswirbelsäule in 2 Ebenen"]
      and "nicht eindeutig" in st.text, st.text)
for satz in ("Dysfunktion des ISG.", "Funktionsaufnahmen zeigen keine Instabilität."):
    check(f"„{satz}“ ist ein Befundsatz, kein Befehl", nb.befehl(satz) is None or nb.befehl(satz).art != "funktion")
check("kp Kompakt LWS mit Funktion: Titel unverändert",
      titel(kp.vorschlag([LWSMF], T, senf=None, ctx=kontext([LWSMF], kuerzel="kp")).text)
      == ["Lendenwirbelsäule in 2 Ebenen mit Funktionsaufnahmen"])

print(f"\nFEHLER: {fails}")
sys.exit(1 if fails else 0)
