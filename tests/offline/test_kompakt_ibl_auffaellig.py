"""Gate kaiscribe-kompakt-ibl-auffaellig-n1 (Peter 17.12.2026, RH 34 kp knier+patdef1: Senf „unauffällig“, IB Lab KOALA KL 2 →
Kompakt zeigte nur „sonst unauffällig“ + 3 rote Zeilen). Ergänzt die Soll-Fälle (tests/regel_register/soll_faelle.json,
RH34-KP-IBL-KOALA … KP-RBFRACTURE-POSITIV) um Logik-Prüfungen: Senf-Rest = unauffällig, Vorschlagsfarbe, EINE Hinweiszeile,
Rückweg-Schalter, Senf-Nachtrag nach Edit ohne „Senf auffällig“. Aufruf: python3 tests/offline/test_kompakt_ibl_auffaellig.py"""
import json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "source_code"))
import cas_vorlagen as cv  # noqa: E402
import ibl_bausteine as I  # noqa: E402
import kompakt as K  # noqa: E402
import pipeline as pl  # noqa: E402
import config  # noqa: E402

T = json.loads((ROOT / "templates.json").read_text(encoding="utf-8"))
F = {f["id"]: f for f in json.loads((ROOT / "tests" / "regel_register" / "soll_faelle.json").read_text(encoding="utf-8"))["faelle"]}
fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else f"\n{detail}\n")
    fails += 0 if ok else 1


def lauf(fall, **kw):
    leist = [dict(x) for x in fall["leistungen"]]
    bs = I.aus_liste([dict(x) for x in fall.get("ibl") or []])
    ctx = pl.Kontext(templates=T, display_names=[], prompt="", llm=lambda p: "", log=lambda *a: None,
                     cas=cv.CasHinweis(leist, T), ibl=I.IblKontext(bs, cas_leistungen=leist) if bs else None)
    return K.vorschlag(leist, T, senf=json.loads(json.dumps(fall["senf"])), ctx=ctx, ibl_bausteine=bs,
                       ibl_roh=[dict(x) for x in fall.get("ibl") or []], **kw)


rh34 = F["RH34-KP-IBL-KOALA"]
v = lauf(rh34)
knie = v.text.split("## Defileeaufnahmen")[0]
check("RH 34: kein Senf-Rest „sonst unauffällig“, keine ⚠-Zeile, kein „(Senf zu …)“ im Feld",
      "sonst unauffällig" not in v.text and "⚠" not in v.text and "Senf zu" not in v.text, v.text)
check("RH 34: K&L-Beschreibung KL 2 statt Gelenkspalt-Normalsatz, Ergebnis mit Seite aus der Leistung",
      I.br.KL_TABELLE[2] in knie and "Der Gelenkspalt ist allseits normal weit." not in knie
      and "Geringgradige Gonarthrose rechts (Arthrose Grad 2 nach Kellgren & Lawrence)." in knie, knie)
check("RH 34: Patella-Defilee bleibt Normaltext", "Unauffällige Darstellung der Patella und des Femoropatellargelenkes."
      in v.text.split("## Defileeaufnahmen")[1], v.text)
prue = [h for h in v.hinweise + v.senf_hinweise if "bitte prüfen" in h]
check("höchstens EINE „bitte prüfen“-Zeile, nur in der Hinweisleiste", len(prue) == 1
      and prue[0] == "IB Lab übernommen – bitte prüfen (Röntgen des rechten Kniegelenks in 2 Ebenen)", prue)
check("„Senf ohne Ergebnis“ entfällt (Vorschlag hat ein Ergebnis)", K.SENF_OHNE_ERGEBNIS not in v.text
      and not any(K.SENF_OHNE_ERGEBNIS in h for h in v.hinweise + v.senf_hinweise))
check("Vorschlagsfarbe: Befund- und Ergebniszeile des Knie-Abschnitts markiert, Defilee nicht",
      any(I.br.KL_TABELLE[2] in z for z in v.senf_zeilen) and any(z.startswith("Geringgradige Gonarthrose") for z in v.senf_zeilen)
      and not any("Patellarückfläche" in z for z in v.senf_zeilen), v.senf_zeilen)
check("Herkunft zählt IB Lab", v.zaehlen().get("ibl", 0) >= 2, v.zaehlen())

# Rückweg: ibl_vorschlag=False = 3.35.37 (Senf-Rest bleibt unauffällig, aber kein IB-Lab-Vorschlag)
alt = lauf(rh34, ibl_vorschlag=False)
check("Rückweg ibl_vorschlag=False: kein K&L-Vorschlag", "Gonarthrose" not in alt.text, alt.text)
check("Schalter config.ini KOMPAKT_IBL_VORSCHLAG (Standard an, „aus“ = Rückweg)",
      config.Config().kompakt_ibl_vorschlag is True and "KOMPAKT_IBL_VORSCHLAG" in (ROOT / "source_code" / "config.py")
      .read_text(encoding="utf-8"))

# Senf-Rest: nur Reste ohne Bezug zählen als unauffällig – echte Befunde nicht
b = K.SenfBlock(befund=["sonst unauffällig"])
b2 = K.SenfBlock(befund=["Rest unauffällig."])
b3 = K.SenfBlock(befund=["Kleiner Gelenkerguss, sonst unauffällig."])
b4 = K.SenfBlock(befund=["sonst unauffällig"], ergebnis=["Gonarthrose."])
check("nur_fragment: „sonst unauffällig“/„Rest unauffällig.“ ja; Erguss-Satz bzw. mit Ergebnis nein",
      K.nur_fragment(b) and K.nur_fragment(b2) and not K.nur_fragment(b3) and not K.nur_fragment(b4))
st = K.senf_stand(json.loads(json.dumps(rh34["senf"])), rh34["leistungen"])
check("senf_stand: RH-34-Block gilt als unauffällig (kein „Senf auffällig“)",
      all(not K.senf_auffaellig(x, st) for x in st.bloecke), [(x.status, x.befund) for x in st.bloecke])
einf, _k = K.senf_nachtrag("## Knie\n\n## Befund\nMein Text.", json.loads(json.dumps(rh34["senf"])), rh34["leistungen"],
                           nur_pruef=True)
check("Senf nach Peters Edit: keine „Senf auffällig“-Prüfzeile für den Senf-Rest", not any(K.SENF_AUFFAELLIG in z for _p, z
                                                                                         in einf), einf)

# KL-Grade: Baustein je Seite vor der Kurzform „KL 3 bds.“ (höchster Grad beider Seiten, nie je Seite)
check("_kl_aus: „KL 3 bds.“ ist kein Grad je Seite", K._kl_aus(["IB Lab: KL 3 bds."]) == {"": 3})
check("_kl_aus: Baustein-Zeilen je Seite", K._kl_aus(["Kellgren-Lawrence-Grad rechts 2 (IB Lab KOALA).",
                                                      "Kellgren-Lawrence-Grad links 3 (IB Lab KOALA)."]) == {"rechts": 2, "links": 3})
bds = lauf(F["KP-KOALA-BDS-904"])
check("Knie beidseits KL 2/3: je Seite, rechts zuerst, nie beidseits 3",
      "1. Geringgradige Gonarthrose rechts" in bds.text and "2. Mäßiggradige Gonarthrose links" in bds.text
      and "beidseits (Arthrose Grad 3" not in bds.text, bds.text)
kl1 = lauf(F["KP-KOALA-KL1-901"])
check("KL 1: Normaltext, kein Hinweis", "Gonarthrose" not in kl1.text and not kl1.senf_hinweise, kl1.text)
mix = lauf(F["KP-SENF-KOALA-GEMISCHT"])
check("gemischt: Senf-Erguss + KOALA, jede Aussage einmal", mix.text.count("Gelenkerguss im Recessus") == 1
      and mix.text.count("Gonarthrose") == 1 and mix.senf_hinweise[0].startswith(K.SENF_IBL_UEBERNOMMEN), mix.text)
nennt = lauf(F["KP-SENF-NENNT-GONARTHROSE"])
check("Senf nennt Gonarthrose schon: KOALA nicht dazu (keine Doppelung)", "Kellgren" not in nennt.text, nennt.text)
hip = lauf(F["KP-HIPPO-SENF-UNAUFFAELLIG"])
check("HIPPO mit Baustein: Kette setzt ein, widersprechender Normalsatz weg statt ⚠, Info in der Hinweisleiste",
      "⚠" not in hip.text and "Regelrechte Abbildung beider Pfannendächer" not in hip.text
      and "Grenzwertige Überdachung des rechten Hüftkopfes." in hip.text
      and any("weggelassen – widerspricht IB Lab" in h for h in hip.hinweise), hip.text + str(hip.hinweise))

print("\n" + ("✅ alle Prüfungen bestanden" if not fails else f"❌ {fails} FAIL"))
sys.exit(1 if fails else 0)
