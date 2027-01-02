"""Gate kaiscribe-nachdiktat-cursor-n1 (Georg Riegler 01.01.2027 „Wenn ich mit dem cursor in den text gehe und diktiere steht das ergebnis
irgendwo“): Diktat bei gesetztem Cursor in einem Befund aus der Vidierliste. Genau dort, sonst Zeichen für Zeichen gleich – an JEDER
Cursorstelle mehrerer Textformen; Übung = EXE-Sitzung. Erfundene Texte, kein Modell. Aufruf: python3 tests/offline/test_nachdiktat_cursor.py"""
import copy
import difflib
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools" / "uebung")]
import befund_kette as BK  # noqa: E402
import soll_faelle as S  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅ " if ok else "❌ ") + name + ("" if ok else f"  → {str(detail)[:1500]}"))
    fails += (not ok)


F = BK.fassung(str(ROOT / "source_code"))
SOLL = {f["id"]: f for f in S.faelle_lesen()}
KNIE, SCHULTER, OFFEN = SOLL["ND-OEFFNEN"], SOLL["ND-OEFFNEN-SCHREIBKRAFT"], SOLL["ND-VERGESSEN"]
ZWEI = SOLL["ND-SATZ-REGION"]


def lauf(fall, ev, basis="", kz="rg", ue="rg"):
    return F.nur_befund(ev, [dict(x) for x in fall["leistungen"]], None, kuerzel=kz, uebung=ue, bestand=dict(S.bestand_feld(fall)), basis=basis)


def cur(text, gesehen, wo, vorne=False, nr=0):
    i = -1
    for _ in range(nr + 1):
        i = gesehen.index(wo, i + 1)
    return {"art": "cursor", "text": text, "pos": i + (0 if vorne else len(wo)), "gesehen": gesehen}


def dik(t):
    return {"art": "diktat", "text": t}


T, T2 = lauf(KNIE, [])["text"], lauf(SCHULTER, [])["text"]


def eins(name, fall, alles, wo, sagen, alt, neu, **kw):
    """Cursor hinter „wo“, „sagen“ diktiert: im Text wird genau alt → neu, sonst ist jedes Zeichen gleich."""
    st = lauf(fall, [cur(sagen, alles, wo, **kw)])
    check(name, alles.count(alt) >= 1 and st["text"] == alles.replace(alt, neu, 1), st["text"])
    return st


# ── A die genannten Fälle ──
ERG = "1. Mäßiggradige Gonarthrose."
st = eins("A Georgs Fall: „medial“ hinter Gonarthrose im Ergebnispunkt", KNIE, T, "Gonarthrose", "Medial.", ERG, "1. Mäßiggradige Gonarthrose medial.")
check("A Zeile unten und Meldung „Eingefügt: …“", "Eingefügt: „medial“" in st["hinweise"] and st["meldungen"][-1] == "✓ Eingefügt: „medial“", (st["hinweise"], st["meldungen"]))
check("A Cursor steht hinter dem Eingefügten", st["text"][:st["cursor"]["pos"]].endswith("Gonarthrose medial"), st["cursor"])
check("A eingefügte Stelle ist markiert", any(st["text"][a:b] == "medial" for a, b in st["diktiert"]) or "medial" in "".join(st["text"][a:b] for a, b in st["diktiert"]), st["diktiert"])
eins("A hinter dem Satzpunkt: gleich, kein zweiter Punkt", KNIE, T, ERG, "Medial.", ERG, "1. Mäßiggradige Gonarthrose medial.")
eins("A Satzmitte", KNIE, T, "Mäßige", "Deutliche", "Mäßige Gelenks", "Mäßige deutliche Gelenks")
eins("A mitten im Wort → hinter das Wort", KNIE, T, "Gonarth", "medial", ERG, "1. Mäßiggradige Gonarthrose medial.")
eins("A „mit Synovitis“ am Satzende", KNIE, T, "Gonarthrose", "Mit Synovitis.", ERG, "1. Mäßiggradige Gonarthrose mit Synovitis.")
eins("A Maß in der Satzmitte", KNIE, T, "Verkalkung", "Bis 5 mm", "Verkalkung der", "Verkalkung bis 5 mm der")
eins("A Hauptwort bleibt groß", KNIE, T, "2. Verkalkung der Quadrizepssehne", "Patellarsehne", "der Quadrizepssehne.", "der Quadrizepssehne Patellarsehne.")
eins("A ganzer Satz am Satzende = eigener Satz in derselben Zeile", KNIE, T, "Regelrechte Stellung.", "Kleine Bakerzyste.", "Regelrechte Stellung.", "Regelrechte Stellung. Kleine Bakerzyste.")
eins("A ganzer Satz vor dem Satzpunkt ebenso", KNIE, T, "Regelrechte Stellung", "Kleine Bakerzyste.", "Regelrechte Stellung.", "Regelrechte Stellung. Kleine Bakerzyste.")
eins("A zwei Sätze zwischen zwei Sätzen", KNIE, T, "medial.", "Kleine Bakerzyste. Zarte Plica.", "medial. Kein", "medial. Kleine Bakerzyste. Zarte Plica. Kein")
eins("A ganzer Satz im Ergebnispunkt: kein neuer Punkt", KNIE, T, ERG, "Kleine Bakerzyste.", ERG, ERG + " Kleine Bakerzyste.")
eins("A Wort vor den Satz", KNIE, T, "Mäßige", "Medial", "Mäßige Gelenks", "Medial mäßige Gelenks", vorne=True)
eins("A Cursor vor der Nummer → hinter die Nummer", KNIE, T, "1. ", "Medial", ERG, "1. Medial mäßiggradige Gonarthrose.", vorne=True)
eins("A Titel: ohne Punkt", KNIE, T, "in 2 Ebenen", "Im Stehen.", "in 2 Ebenen", "in 2 Ebenen im Stehen")
eins("A Zeile der Schreibkraft ohne Satzpunkt", SCHULTER, T2, "Geringe AC-Gelenksarthrose", "Rechts.", "Geringe AC-Gelenksarthrose\n", "Geringe AC-Gelenksarthrose rechts\n")
eins("A Eigenheiten der Schreibkraft bleiben", SCHULTER, T2, "zart", "verdickt", "zart , 4 mm ;", "zart verdickt , 4 mm ;")
h2 = T2.replace("4 mm", "4,5 mm")
x = lauf(SCHULTER, [cur("knapp", h2, "zart , 4")], basis=h2)
check("A nie mitten in eine Zahl", x["text"] == h2.replace("4,5 mm", "4,5 knapp mm"), x["text"])
st = lauf(KNIE, [cur("Kein Meniskusriss.", T, "## Ergebnis", vorne=True)])
check("A Cursor auf der Überschrift „Ergebnis“: Anfang des Abschnitts, Punkte bleiben", st["text"].count("\n1. ") == 1 and "Kein Meniskusriss." in st["text"].split("## Ergebnis")[1], st["text"])

# ── B Alles andere bleibt: jede Cursorstelle, mehrere Texte, mehrere Diktate ──
SAGEN = ("Medial.", "Kleine Bakerzyste.", "Mit Erguss.", "5 mm", "Kein Meniskusriss. Zarte Plica.")
n = rot = 0
for fall, t in ((KNIE, T), (SCHULTER, T2), (ZWEI, lauf(ZWEI, [])["text"])):
    for pos in range(0, len(t) + 1):
        sagen = SAGEN[pos % len(SAGEN)]
        st = lauf(fall, [{"art": "cursor", "text": sagen, "pos": pos, "gesehen": t}])
        neu, n = st["text"], n + 1
        ops = [o for o in difflib.SequenceMatcher(None, t, neu, autojunk=False).get_opcodes() if o[0] != "equal"]
        worte = re.findall(r"\w+", t.lower())
        ist = re.findall(r"\w+", neu.lower())
        dazu = re.findall(r"\w+", sagen.lower())
        # genau die diktierten Wörter kommen dazu, an EINER Stelle; kein Wort fehlt, kein doppelter Punkt, Cursor dahinter
        k = next((k for k in range(len(ist) + 1) if ist[:k] + ist[k + len(dazu):] == worte and ist[k:k + len(dazu)] == dazu), None)
        nr = k is None and next((k for k in range(len(ist)) if ist[:k] + ist[k + len(dazu) + 1:] == worte), None) is not None    # neue nummerierte Zeile
        zeilen = sum(1 for z in t.split("\n") if z.strip() and z not in neu.split("\n"))
        c = st["cursor"].get("pos")
        ok = (k is not None or nr) and zeilen <= 1 and ops and not re.search(r"\.\.|\. \.|[a-zäöü]\.[A-Z]| \.(?:\s|$)", neu) and "⚠" not in neu \
            and c is not None and neu[:c].rstrip(" .").lower().endswith(dazu[-1]) and not re.search(r"(?m)^\s*\d+\.\s*$", neu)
        rot += not ok
        if not ok and rot <= 6:
            check(f"B Stelle {pos} „{sagen}“ hinter „{t[max(0, pos - 20):pos]}“", False, neu)
check(f"B {n} Cursorstellen: nur das Diktierte kommt dazu, an genau einer Stelle", rot == 0, rot)

# ── C mehrere Diktate, Markierung, Befehle, Rückgängig ──
a = lauf(KNIE, [cur("Medial.", T, "Gonarthrose")])
e1, p1 = cur("Medial.", T, "Gonarthrose"), a["cursor"]["pos"]
e2 = {"art": "cursor", "text": "mit Synovitis", "pos": p1, "gesehen": a["text"]}
b = lauf(KNIE, [e1, e2])
check("C zweites Diktat geht hinter dem ersten weiter", b["text"] == T.replace(ERG, "1. Mäßiggradige Gonarthrose medial mit Synovitis."), b["text"])
weg = {"art": "cursor", "text": "Rückgängig.", "pos": b["cursor"]["pos"], "gesehen": b["text"]}
z = lauf(KNIE, [e1, e2, weg])
check("C Rückgängig nimmt nur das letzte Diktat, Cursor steht wieder dort", z["text"] == a["text"] and z["cursor"]["pos"] == p1, (z["text"], z["cursor"], p1))
z = lauf(KNIE, [e1, e2, weg, dict(weg, gesehen=a["text"], pos=p1)])
check("C zweimal Rückgängig = Stand davor, EOL schreibt nichts", z["text"] == T and F.nachdiktat_eol(z["nachdiktat"], z["text"])["aktion"] == "nichts", z["text"])
eol = F.nachdiktat_eol(b["nachdiktat"], b["text"])
check("C EOL danach: Korrektur mit der gelesenen Prüfsumme", eol["aktion"] == "korrektur" and eol["korrektur"]["pruefsumme"] == S.bestand_feld(KNIE)["pruefsumme"], eol)
for s in ("Ersetze Quadrizepssehne durch Patellarsehne.", "Streiche Verkalkung der Quadrizepssehne.", "Streiche Punkt 1.", "Korrigiere Punkt 2: Verkalkung der Patellarsehne."):
    x, y = lauf(KNIE, [cur(s, T, "Regelrechte")]), lauf(KNIE, [dik(s)])
    check(f"C Befehl gilt trotz Cursor: {s}", x["text"] == y["text"] != T, x["text"])
x = lauf(KNIE, [cur("Ersetze Quadrizepssehne durch Patellarsehne. Medial.", T, "Gonarthrose")])
check("C Befehl und Wort in einem Diktat", x["text"] == T.replace("Quadrizepssehne", "Patellarsehne").replace(ERG, "1. Mäßiggradige Gonarthrose medial."), x["text"])
for s in ("Füge medial an.", "Füge noch medial hinzu.", "Ergänze medial."):
    x = lauf(KNIE, [cur(s, T, "Gonarthrose")])
    check(f"C „{s}“ am Cursor", x["text"] == T.replace(ERG, "1. Mäßiggradige Gonarthrose medial."), x["text"])
for s in ("Füge bei Gonarthrose medial an.", "Füge nach Gonarthrose medial an.", "Füge medial bei Gonarthrose an.", "Füge bei Punkt 1 medial an.", "Ergänze bei der Gonarthrose medial."):
    for ev in ([dik(s)], [cur(s, T, "Weichteile")]):
        x = lauf(KNIE, ev)
        check(f"C „{s}“ ({ev[0]['art']})", x["text"] == T.replace(ERG, "1. Mäßiggradige Gonarthrose medial."), x["text"])
x = lauf(KNIE, [dik("Füge bei Meniskusriss medial an.")])
check("C Füge … an: Stelle nicht da → nichts geändert, Prüfzeile", x["text"].startswith(T) and "nicht gefunden" in x["text"], x["text"])
x = lauf(KNIE, [cur("Korrigiere hochgradig.", T, "Mäßiggradige Gon")])
check("C „Korrigiere hochgradig“ im Satz des Cursors", x["text"] == T.replace("Mäßiggradige Gon", "Hochgradige Gon").replace("Mäßige Gelenk", "Hochgradige Gelenk"), x["text"])
x = lauf(KNIE, [{"art": "ersetzen", "alt": "Kein Gelenkserguss", "nr": 0, "text": "Kleiner Gelenkserguss."}])
check("C Markierung ersetzt: nur diese Stelle, kein Ergebnispunkt", x["text"] == T.replace("Kein Gelenkserguss", "Kleiner Gelenkserguss"), x["text"])
x = lauf(KNIE, [{"art": "ersetzen", "alt": "Mäßiggradige", "nr": 0, "text": "Hochgradige"}])
check("C markiertes Wort ersetzt", x["text"] == T.replace("Mäßiggradige Gon", "Hochgradige Gon").replace("Mäßige Gelenk", "Hochgradige Gelenk"), x["text"])
x = lauf(KNIE, [cur("Kleiner Gelenkserguss.", T, "Regelrechte Stellung.")])
check("C Widerspruch: nichts verschwindet, Hinweis unten", x["text"] == T.replace("Regelrechte Stellung.", "Regelrechte Stellung. Kleiner Gelenkserguss.")
      and any("Kein Gelenkserguss." in h and "passt nicht mehr" in h for h in x["hinweise"]), (x["text"], x["hinweise"]))
x = lauf(KNIE, [cur("Befund neu.", T, "Gonarthrose")])
check("C „Befund neu“ gilt trotz Cursor", x["nachdiktat"]["neu"] and "Gonarthrose" not in x["text"], x["text"])
x = lauf(KNIE, [cur("Bei.", T, "Gonarthrose")])
check("C Wortrest „Bei.“ wird nicht geschrieben", x["text"] == T, x["text"])

# ── D ohne Cursor: ein einzelnes Wort wird nie ein Satz oder Punkt ──
x = lauf(KNIE, [dik("Links.")])
check("D „Links.“ bei einem rechten Knie: nicht eingefügt, Prüfzeile wie bisher", x["text"].startswith(T) and "andere Seite" in x["text"], x["text"])
for s in ("Medial.", "medial", "Hinterhorn.", "Medial betont.", "Füge medial an.", "Ergänze medial.", "Geringe"):
    x = lauf(KNIE, [dik(s)])
    check(f"D „{s}“ ohne Cursor: nichts geändert, Hinweis unten", x["text"] == T and "Stelle unklar" in x["nicht"][0]["grund"] and "nicht eingefügt" in x["meldungen"][-1], (x["text"], x.get("nicht")))
check("D ganzer Satz ohne Cursor wie bisher", S.norm(lauf(KNIE, [dik("Fraktur der Patella.")])["text"]) == S.norm(SOLL["ND-SATZ-DAZU"]["soll"]))

# ── E von Hand geändert, mehrere Untersuchungen, vergessene Untersuchung, Knochendichte, Schalter ──
hand = T.replace("Weichteile unauffällig.", "Weichteile zart.")
x = lauf(KNIE, [cur("Medial.", hand, "Gonarthrose")], basis=hand)
check("E Handänderung bleibt", x["text"] == hand.replace(ERG, "1. Mäßiggradige Gonarthrose medial."), x["text"])
t = lauf(ZWEI, [])["text"]
x = lauf(ZWEI, [cur("Medial betont.", t, t.split("## ")[1].rstrip())])
check("E zwei Untersuchungen: die andere bleibt", x["text"].count("medial betont") == 1 and len(x["text"]) == len(t) + len(" medial betont"), x["text"])
t = lauf(OFFEN, [])["text"]
x = lauf(OFFEN, [cur("Medial.", t, "Gonarthrose")])
check("E vergessene Untersuchung offen: Cursor im bestehenden Teil", x["text"] == t.replace("Gonarthrose.", "Gonarthrose medial.", 1), x["text"])
x0 = lauf(OFFEN, [dik("Lendenwirbelsäule: Geringe Osteochondrose L5/S1.")])["text"]
x = lauf(OFFEN, [dik("Lendenwirbelsäule: Geringe Osteochondrose L5/S1."), cur("Medial.", x0, "Gonarthrose")])
check("E … auch nach dem Diktat der offenen Untersuchung", x["text"] == x0.replace("Gonarthrose.", "Gonarthrose medial.", 1), x["text"])
x = lauf(KNIE, [cur("Medial.", T, "Gonarthrose")], kz="kp", ue="kp")
check("E kp: unverändert (kein Befund aus der Vidierliste)", not x.get("nachdiktat"), x.get("nachdiktat"))
with F._eingesetzt():
    import cas_auftrag as ca
    import nachdiktat as nd
    import nb_sitzung as nbs
    import nur_befund as nb
    nb.gd.UEBUNG.set("rg")
    D = "## Osteodensitometrie (DEXA)\n\n## Befund\nLWS: T-Score -2,1, 0,850 g/cm². Regelrechte Lagerung.\n\n## Ergebnis\nOsteopenie."
    def dexa(ev):
        return nd.rendern({"text": D, "pruefsumme": "0" * 16}, [ev], F.templates, kuerzel="rg").text
    check("E Knochendichte: Messwerte gesperrt", dexa(cur("minus 3", D, "T-Score")).startswith(D) and "gesperrt" in dexa(cur("minus 3", D, "T-Score"))
          and dexa({"art": "ersetzen", "alt": "-2,1", "nr": 0, "text": "-3,1"}).startswith(D), dexa(cur("minus 3", D, "T-Score")))
    check("E Knochendichte: übriger Text geht", dexa(cur("Links", D, "Osteopenie")) == D.replace("Osteopenie.", "Osteopenie links."), dexa(cur("Links", D, "Osteopenie")))

    for alt, neu, soll in (("mäßigen", "Deutlich ausgeprägte", "deutlich ausgeprägten"), ("Mäßige", "stark ausgeprägt", "Stark ausgeprägte"),
                           ("mäßigen", "geringe", None), ("mäßigen", "gering bis mäßige", None), ("Erguss", "deutlich ausgeprägte", None)):
        check(f"C Steigerung „{neu}“ statt „{alt}“", nd._grad_paar(alt, neu) == soll, nd._grad_paar(alt, neu))

    # ── F EXE-Sitzung = Übung (Ordi: ganzes Diktat an, NACHDIKTAT = rg) ──
    nb.gd.UEBUNG.set(False)
    nd.AN_ORDI = ["rg"]
    try:
        def sitzung(fa):
            leist, b = ca.mit_bestand(copy.deepcopy(fa["leistungen"]), S.bestand_feld(fa), "rg", False)
            g = F._normal(leist, None, None, "rg", nur_befund=True)[1]
            s = nbs.Sitzung(g.intern, F.templates, leistungen=leist, kuerzel="rg", bestand=b, neu={"intern": g.intern, "cas": None, "ibl_saetze": [], "leistungen": leist})
            s.start()
            return s
        s = sitzung(KNIE)
        check("F Cursor gilt sofort nach dem Öffnen", s.ganz and s.cursor_festhalten(T.index("Gonarthrose") + 11, T), (s.ganz, s.stand.cursor))
        v = s.vorschau("Medial", T)
        s.ereignis(dik("Medial."), T)
        check("F erstes Diktat = Übung (auch die Vorschau)", s.stand.text == a["text"] == v.text, s.stand.text)
        s.ereignis(dik("mit Synovitis"), s.stand.text)
        check("F zweites Diktat geht dahinter weiter = Übung", s.stand.text == b["text"] and s.cursor["pos"] == b["cursor"]["pos"], s.stand.text)
        s.ereignis(dik("Rückgängig."), s.stand.text)
        check("F Rückgängig je Schritt", s.stand.text == a["text"], s.stand.text)
        s.ereignis(dik("Rückgängig."), s.stand.text)
        check("F … bis zum gelesenen Befund", s.stand.text == T, s.stand.text)
        h = T.replace("Weichteile unauffällig.", "Weichteile zart.")
        s.cursor_festhalten(h.index("Gonarthrose") + 11, h)
        s.ereignis(dik("Medial."), h)
        check("F von Hand geändert + Cursor", s.stand.text == h.replace(ERG, "1. Mäßiggradige Gonarthrose medial."), s.stand.text)
        s = sitzung(KNIE)
        s.ereignis(dik("Befund neu."), T)
        check("F nach „Befund neu“: leeres Gerüst wird normal diktiert", not s.cursor_festhalten(5, s.stand.text))
        s = sitzung(KNIE)
        s.ereignis(dik("Medial."), T)
        check("F ohne Cursor: nichts geändert", s.stand.text == T and s.stand.nicht, s.stand.text)
        # Abnahme am echten Brief 02.01.2027: in der Ordi fehlte der Arzt im Lauf – der Satz verschwand ohne Meldung
        s = sitzung(KNIE)
        s.ereignis(dik("Patellahochstand rechts."), T)
        check("F „Patellahochstand rechts.“ kommt auch in der Ordi dazu", s.stand.text.count("Patellahochstand rechts.") >= 1, s.stand.text)
        check("F … und danach ist der Arzt des Laufs wieder frei", nb._LAUF_KUERZEL.get() is None, nb._LAUF_KUERZEL.get())
    finally:
        nd.AN_ORDI = []

print(f"\n{'ALLE GRÜN' if not fails else f'{fails} ROT'}")
sys.exit(1 if fails else 0)
