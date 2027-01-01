"""Gate kaiscribe-nerven-diagnose-n2 (Georg Riegler 31.12.2026): Nervensonographie je Seite in Aussagen zerlegt, gesprochene Selbstkorrektur –
was die Soll-Fälle NA-… nicht zeigen: Zeichensetzung, Reihenfolge, getrennte Leistungen, Endkontrolle, Handtext, Gegenproben in anderen
Untersuchungen, kp/Ordi unverändert. Erfundene Diktate, kein Modell.
Aufruf: python3 tests/offline/test_nerv_aussagen.py"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/uebung"))
import befund_kette as BK  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else str(detail)[:1500])
    fails += (not ok)


F = BK.fassung(str(ROOT / "source_code"))
LEER = {"arzt": "rg", "texte": [], "regeln": [], "hoerfehler": []}


def leist(v, seite):
    return {"kurz": "x", "text": v.replace("_", " "), "appc": "", "modalitaet": "Sono", "seite": seite, "vorlage": v, "ohne_vorlage": False, "bekannt": True}


def roh(t, v="medianus", seite="beidseits", q=LEER, k="rg", ls=None, **kw):
    v = "sonografie_nerv_" + v if v in ("medianus", "ulnaris") else v
    return F.nur_befund([{"art": "diktat", "text": x} for x in ([t] if isinstance(t, str) else t)], ls or [leist(v, seite)], None, kuerzel=k, texte=q, **kw)


def je_seite(t, *a, **kw):
    """{Seite: (Befund, Ergebnis)}"""
    aus = {}
    for ab in re.split(r"(?m)^## (?=Hochauflösende)", roh(t, *a, **kw)["text"])[1:]:
        kopf, _x, rest = ab.partition("\n")
        b, _x, e = rest.partition("## Ergebnis")
        aus["links" if "links" in kopf else "rechts"] = (b.strip(), e.strip())
    return aus


# ── A: mit und ohne Satzzeichen, Seiten getauscht, getrennte Leistungen: derselbe Inhalt je Seite ──
MIT = ("Mäßiggradiges Karpaltunnelsyndrom rechts mit einer Querschnittsfläche von 17 mm² sowie geringgradig links mit einer Querschnittsfläche von 13 mm². "
       "Deutlich reduzierte Nervenmotilität rechts und geringgradig links. Der motorische Thenarast entspringt beidseits vom radialen Anteil des Nervus medianus. "
       "Geringe Thenarmuskelatrophie links.")
ohne = re.sub(r"\. (\w)", lambda m: " " + m.group(1), MIT).rstrip(".")
tausch = MIT.replace("rechts", "§").replace("links", "rechts").replace("§", "links")
a, b, c, d = je_seite(MIT), je_seite(ohne), je_seite(tausch), je_seite(MIT, ls=[leist("sonografie_nerv_medianus", s) for s in ("rechts", "links")])
check("A ohne Satzzeichen wie mit", a == b, (a, b))
dreh = {{"rechts": "links", "links": "rechts"}[s]: tuple(re.sub("rechts|links", lambda m: {"rechts": "links", "links": "rechts"}[m.group(0)], x) for x in w) for s, w in c.items()}
check("A Seiten getauscht: gespiegelter Befund", a == dreh, (a, dreh))
check("A zwei Leistungen statt beidseits: derselbe Befund", a == d, (a, d))
check("A beide Seiten vorhanden", set(a) == {"rechts", "links"} and all(x and y for x, y in a.values()), a)
for s, mass, grad in (("rechts", "17 mm²", "Mäßiggradige"), ("links", "13 mm²", "Geringgradige")):
    x, e = a[s]
    kk = next((z for z in x.split("\n") if "Druckläsion" in z), "")
    check(f"A {s}: Druckläsion im Absatz Karpalkanal vor Tendovaginitis und Thenarast",
          kk.startswith(grad) and mass in kk and kk.index("Druckläsion") < kk.index("Motilität" if "Motilität" in kk else "motilität") < kk.index("Tendovaginitis") < kk.index("Thenarast"), x)
    check(f"A {s}: Pronator beim Oberarm", any("Oberarm" in z and "pronator" in z for z in x.split("\n")) and "Ansonsten" not in x, x)
    check(f"A {s}: Thenarast und Motilität nie im Ergebnis", not re.search(r"Thenarast|otilität", e), e)
    check(f"A {s}: „seitensymmetrisch“ weg", "seitensymmetrisch" not in x, x)
check("A Ergebnis links", a["links"][1] == "1. Geringgradiges Karpaltunnelsyndrom links.\n2. Geringe Thenarmuskelatrophie links.", a["links"][1])
check("A Ergebnis rechts", a["rechts"][1] == "Mäßiggradiges Karpaltunnelsyndrom rechts.", a["rechts"][1])

# ── B: Endkontrolle schlägt an, wenn Diktiertes fehlt ──
with F._eingesetzt():
    import nerv_aussagen as na
    import selbstkorrektur as sk
    import types
    TITEL, Z = "Hochauflösende Sonographie des N. medianus links", ["Unauffällig.", "## Ergebnis", "Unauffälliger Befund."]
    t = types.SimpleNamespace(titel=TITEL, b=[0], e=[2], kopf=1)
    ab = types.SimpleNamespace(t=t, z=list(Z), nerv="medianus", seite="links", dikt=["Hochgradiges Karpaltunnelsyndrom links."])
    check("B Diagnose diktiert, Abschnitt normal → Hinweis", len(na.kontrolle(ab, [])) == 1, na.kontrolle(ab, []))
    ab.dikt = []
    check("B Atrophie fehlt → Hinweis", len(na.kontrolle(ab, [("A", "Geringe Atrophie der Thenarmuskulatur links.")])) == 1)
    check("B Motilität fehlt → Hinweis", len(na.kontrolle(ab, [("M", "Reduzierte Nervenmotilität links.")])) == 1)
    check("B nichts Krankhaftes diktiert → still", na.kontrolle(ab, []) == [])

    # ── C: gesprochene Selbstkorrektur ──
    JA = [("Fraktur der 4. Rippe rechts.", "Korrigiere links.", "Fraktur der 4. Rippe links."),
          ("Zyste mit 12 mm.", "Korrektur: 14 mm.", "Zyste mit 14 mm."),
          ("Geringgradige Coxarthrose.", "Nein, mäßiggradige.", "Mäßiggradige Coxarthrose."),
          ("Motilitätsstörung des Nervs im Sulcus.", "Korrigiere im Karpalkanal.", "Motilitätsstörung des Nervs im Karpalkanal.")]
    for v, k, soll in JA:
        check(f"C {v} + {k}", sk.anwenden(v, k) == soll, sk.anwenden(v, k))
    for s in ("Korrektur der Fehlstellung.", "Zustand nach Korrekturosteotomie.", "Korrektur Hallux valgus.", "Nein.", "Kein Erguss.",
              "Korrigierter Winkel 12 Grad.", "Neinhuber-Zeichen negativ.", "Die Stellung wurde korrigiert.", "Korrekte Lage der Sonde."):
        check(f"C keine Korrektur: {s}", not sk.korrektur(s), sk.korrektur(s))
    check("C ohne Vorsatz keine Änderung", sk.anwenden("", "Korrigiere links.") is None)
    check("C zwei Seitenangaben: nichts raten", sk.anwenden("Erguss rechts und Fraktur rechts.", "Korrigiere links.") is None, sk.anwenden("Erguss rechts und Fraktur rechts.", "Korrigiere links."))
    check("C Liste mit nein bleibt", sk.im_satz("Pleuraerguss: nein, Pneumothorax: nein.") == ("Pleuraerguss: nein, Pneumothorax: nein.", []))
for v, s, t in (("roentgen_thorax", "", "Fraktur der 5. Rippe rechts. Nein, links."), ("roentgen_kniegelenk", "rechts", "Geringgradige mediale Gonarthrose. Korrigiere mäßiggradig."),
                ("sonografie_nerv_medianus", "rechts", "Geringgradiges Karpaltunnelsyndrom. Korrigiere hochgradig.")):
    x = roh(t, v, s)["text"]
    check(f"C Korrekturwort nie im Befund ({v})", not re.search(r"korrigier|korrektur|\bnein\b", x, re.I), x)

# ── D: Verhörer der Loge de Guyon nur beim N. ulnaris ──
for w in ("Losregion", "Losgegend", "Loge de Guyon"):
    x, _e = je_seite(f"Geringgradiges Sulcussyndrom. Querschnittsfläche in der {w} 4 mm².", "ulnaris", "links")["links"]
    check(f"D {w} → Vorlagensatz mit Normwert", "In der Loge de Guyon unauffällige Darstellung des Nervs mit normaler Querschnittsfläche von 4 mm² (Normwert < 6 mm²)." in x, x)
for v, s in (("sonografie_nerv_medianus", "rechts"), ("roentgen_kniegelenk", "links")):
    x = roh("Kleine Verkalkung in der Losregion.", v, s)["text"]
    check(f"D Losregion bleibt anderswo stehen ({v})", "Losregion" in x and "Verkalkung in der Loge" not in x, x)
x, e = je_seite("Querschnittsfläche in der Loge de Guyon 6 mm².", "ulnaris", "links")["links"]
check("D ab 6 mm² weder normal noch unauffällig, keine Diagnose", "von 6 mm² (Normwert < 6 mm²)" in x and "normaler Querschnittsfläche" not in x and "yndrom" not in e, (x, e))

# ── E: Luxation des N. ulnaris = Schnappen ──
x, e = je_seite("Luxation des Nervus ulnaris über den Epicondylus medialis. Geringgradiges Sulcussyndrom.", "ulnaris", "rechts")["rechts"]
check("E diktiert: kein Schnapp-Normalsatz, nur im Befund (Georg 01.01.2027, vorher zweiter Ergebnispunkt)", "Schnappens" not in x and "Luxation des Nervus ulnaris" in x and "yndrom" in e and "uxation" not in e, (x, e))
x, e = je_seite("Geringgradiges Sulcussyndrom. Kein Nachweis einer Luxation des Nervs.", "ulnaris", "rechts")["rechts"]
check("E verneint: Normalsatz bleibt, nicht im Ergebnis", "Schnappens" in x and "uxation" not in e, (x, e))

# ── F: Verneintes mit eigenem Normalsatz steht nicht doppelt ──
x, e = je_seite("Geringgradiges Karpaltunnelsyndrom. Geringe Atrophie der Thenarmuskulatur. Keine Atrophie der Lumbrikalmuskulatur. Keine Tendovaginitis.", seite="rechts")["rechts"]
check("F Verneintes nur als Normalsatz, Krankes bleibt", "Keine Atrophie" not in x and "Keine Tendo" not in x and "Kein Nachweis einer Tendovaginitis" in x
      and "Geringe Atrophie der Thenarmuskulatur" in x and "Lumbrikalmuskulatur ohne Nachweis" in x, x)

# ── G: von Hand geänderter Text, kp, Ordi ohne Übungstexte ──
D1 = "Geringgradiges Karpaltunnelsyndrom rechts. Der motorische Thenarast entspringt radial aus dem Nervus medianus."
for k in ("rg", "kp"):
    o = roh(D1, seite="rechts", q=None, k=k)["text"]
    check(f"G ohne Übungstexte ({k}): neuer Weg ruht", "vom radialen Anteil des N. medianus" not in o, o)
check("G kp als angemeldeter Arzt, Übung rg: neuer Weg greift", "vom radialen Anteil des N. medianus" in roh(D1, seite="rechts", k="kp")["text"])

print(f"\nFEHLER {fails}")
sys.exit(1 if fails else 0)
