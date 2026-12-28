"""Gate kaiscribe-nerven-diagnose-n1 (Georg Riegler 28.12.2026 14:01): Diagnose aus der Beschreibung am Nerv – was die Soll-Fälle ND-…
nicht zeigen: Satzgrenzen, Verneinung, Grad-Zuordnung, von Hand geänderter Befund, kp/Ordi unverändert. Erfundene Diktate, kein Modell.
Aufruf: python3 tests/offline/test_nerv_diagnose.py"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/uebung"))
import befund_kette as BK  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else str(detail)[:900])
    fails += (not ok)


F = BK.fassung(str(ROOT / "source_code"))
LEER = {"arzt": "rg", "texte": [], "regeln": [], "hoerfehler": []}


def leist(v, seite):
    return {"kurz": "x", "text": v.replace("_", " "), "appc": "", "modalitaet": "Sono", "seite": seite, "vorlage": v, "ohne_vorlage": False, "bekannt": True}


def befund(t, v="sonografie_nerv_medianus", seite="rechts", q=LEER, k="rg", **kw):
    return F.nur_befund([{"art": "diktat", "text": x} for x in ([t] if isinstance(t, str) else t)], [leist(v, seite)], None, kuerzel=k, texte=q, **kw)


erg = lambda t: t.split("## Ergebnis")[1].strip() if "## Ergebnis" in t else None  # noqa: E731
LIG = "Der Nerv wird durch das Ligamentum carpi transversum {} eingeengt."

with F._eingesetzt():
    import befund_texte as bt
    import nerv_diagnose as nd
    import nervensono as ns
    S = {  # Satz → [(Ort, Grad)]
        "Der Nerv wird durch das Ligamentum carpi transversum mäßiggradig eingeengt.": [("karpal", "mäßiggradig")],
        "Gering- bis mäßiggradige Kompression im Karpaltunnel.": [("karpal", "gering- bis mäßiggradig")],
        "Engpass im Karpalkanal, hochgradig.": [("karpal", "hochgradig")],
        "Hochgradige Verdickung und Einengung im Karpaltunnel.": [("karpal", "")],
        "Hochgradige Verdickung mit geringer Einengung im Karpaltunnel.": [("karpal", "gering")],
        "Einengung im Sulcus und in der Loge de Guyon.": [("sulcus", ""), ("guyon", "")],
        "Verdickung im Sulcus und deutliche Einengung in der Loge de Guyon.": [("guyon", "deutlich")],
        "Einengung im Sulcus, nicht in der Loge de Guyon.": [("sulcus", "")],
        "Kompression des Nervs unter der Osborne-Faszie im Sulcus.": [("osborne", "")],
        "Keine Tendovaginitis, jedoch Einengung im Karpaltunnel.": [("karpal", "")],
        "Kompression des Nervs am Musculus pronator teres.": [("", "")],
        "Kein Nachweis einer Verdickung und Einengung im Karpaltunnel.": [], "Der Nerv ist im Karpaltunnel nicht verdickt oder eingeengt.": [],
        "Der Nerv wird im Karpaltunnel nicht wesentlich eingeengt.": [], "Einengung im Karpaltunnel ausgeschlossen.": [], "Im Karpaltunnel ohne Kompression.": [],
        "V. a. Einengung im Karpaltunnel.": [], "Mögliche Kompression im Sulcus.": [], "Fragliche Einengung in der Loge de Guyon.": [],
        "Zustand nach Kompression im Karpaltunnel.": [], "Kompression der Arteria ulnaris in der Loge de Guyon.": [], "Karpaltunnelsyndrom rechts.": [],
        "Einengung im Sulcus nervi radialis.": [("", "")], "Verdickung des Nervs im Karpaltunnel.": [], "Ringbandstenose A1 im Bereich der Hohlhand.": [],
    }
    for s, soll in S.items():
        check(f"A {s}", nd.einengungen(s) == soll, nd.einengungen(s))
    D = {"Mäßiggradiges Karpaltunnelsyndrom rechts.": {"karpal": "ja"}, "Kein Karpaltunnelsyndrom.": {"karpal": "nein"}, "Verdacht auf Karpaltunnelsyndrom.": {"karpal": "unsicher"},
         "Zustand nach CTS-Release.": {"karpal": "unsicher"}, "Kubitaltunnelsyndrom links.": {"sulcus": "ja"}, "Loge-de-Guyon-Syndrom.": {"guyon": "ja"}, "Pronator-teres-Syndrom.": {}}
    for s, soll in D.items():
        check(f"B {s}", nd.diagnosen(s) == soll, nd.diagnosen(s))
    check("C1 Beugung", [nd.fuellen(v, g, s) for v, g, s in (("<Grad> Karpaltunnelsyndrom <Seite>.", "gering", ""), ("<Grad> Karpaltunnelsyndrom <Seite>.", "", "links"),
          ("<Grad> Druckläsion des Nervs.", "hochgradig", ""), ("Der Nerv wird <Grad> eingeengt.", "mäßig", ""))] ==
          ["Geringes Karpaltunnelsyndrom.", "Karpaltunnelsyndrom links.", "Hochgradige Druckläsion des Nervs.", "Der Nerv wird mäßig eingeengt."])
    bt.QUELLE.set(LEER)
    check("C2 je Seite der eigene Grad", ns._grad_je_seite("N. medianus rechts wird durch das Ligamentum geringgradig, links hochgradig eingeengt.") ==
          {"rechts": "N. medianus wird durch das Ligamentum geringgradig eingeengt.", "links": "N. medianus wird durch das Ligamentum hochgradig eingeengt."})
    bt.QUELLE.set(None)
    check("C3 ohne bestätigte Texte rechnet nichts", nd.anwenden("## Sonographie des N. medianus\n\n## Befund\nX.\n\n## Ergebnis\nX.", [LIG.format("mäßig")])[1:] == ([], []))

# Seiten, die nicht zu trennen sind: nichts ableiten
x = befund("N. medianus. Der Nerv wird rechts mehr als links durch das Ligamentum carpi transversum eingeengt.")
check("D1 rechts und links untrennbar → keine Diagnose, Prüfhinweis", "syndrom" not in x["text"] and any("Seite nicht eindeutig" in h for h in x["hinweise"]), (x["text"], x["hinweise"]))
x = befund("N. medianus rechts. Geringgradige Einengung im Karpaltunnel. " + LIG.format("hochgradig"))
check("D2 zwei Grade im selben Diktat → Diagnose ohne Grad, Prüfhinweis", erg(x["text"]) == "Karpaltunnelsyndrom rechts." and any("Schweregrade" in h for h in x["hinweise"]), (erg(x["text"]), x["hinweise"]))
x = befund("Nervus medianus. Querschnittsfläche im Karpaltunnel 9 mm².")
check("D3 nur ein Maß: Normalsätze am Karpaltunnel bleiben", "Unauffällige Darstellung des Karpaltunnels." in x["text"] and "wird nicht durch das Ligamentum" in x["text"], x["text"])

# Von Hand geänderter Befund: Nachdiktat kommt dazu, der Handtext bleibt
b = befund("N. medianus rechts. Verdickung des Nervs mit 14 mm² im Karpaltunnel.")["text"].replace("Kein Nachweis von Muskel-Faszikulationen.", "Von Hand ergänzt.")
x = befund(LIG.format("geringgradig"), basis=b)
check("E1 Handtext bleibt, Diagnose aus dem Nachdiktat", "Von Hand ergänzt." in x["text"] and erg(x["text"]) == "Geringgradiges Karpaltunnelsyndrom." and x["text"].count("## Hoch") == 1, x["text"])
b = befund("N. medianus rechts. Verdickung im Karpaltunnel. N. medianus links. Verdickung im Karpaltunnel.", seite="beidseits")["text"]
x = befund(LIG.format("geringgradig"), seite="beidseits", basis=b)
check("E2 zwei Nerven im Handtext, „der Nerv“ → nichts abgeleitet", "syndrom" not in x["text"] and any("Nerv nicht eindeutig" in h for h in x["hinweise"]), (x["text"], x["hinweise"]))

# kp und Ordi
for k in ("rg", "kp"):
    x = befund("N. medianus rechts. " + LIG.format("geringgradig"), q=None, k=k)["text"]
    check(f"F {k} ohne Übungstexte wie bisher", "Karpaltunnelsyndrom" not in x and "motorische Thenarast entspringt" in x, x)
x = befund("Verdickung des N. ulnaris in der Loge de Guyon.", "sonografie_nerv_ulnaris", q=None)["text"]
check("F Ordi rg: Guyon-Regel unverändert", erg(x) == "Loge-de-Guyon-Syndrom.", x)
x = befund("N. medianus rechts unauffällig.")["text"]
check("G kein leerer Rest, keine doppelten Leerzeichen", not re.search(r"  |\n{4}|\. \.", x), x)
print("\nFEHLER:", fails)
sys.exit(1 if fails else 0)
