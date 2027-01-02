"""Gate kaiscribe-nerven-regeln-0101-n1 (Georg Riegler 01.01.2027 19:30 „bauen. als regel in der Übung und in der Ordi.“). Erfundene Diktate, kein Modell.
 A Ansage nie im Befund – jede Nervenvorlage, auch verhört; andere Untersuchungen ohne Satzzeichen; Befundwörter bleiben
 M Maße – kein Rest im Ergebnis, jede Nervenvorlage
 H Hörfehler im Nervendiktat mit Gegenproben      L Osborne, Luxation, Handmuskulatur
 E Empfehlung nur ins Ergebnis, nie verloren, Verneinung bleibt ganz      D diktiertes Ergebnis nie doppelt
 W Nerv nicht erkannt: Hinweis + Auswahl, offene Punkte im Schreibraum
 O Ordi = Übung (rg), Rückweg je Funktion; kp unverändert
Aufruf: python3 tests/offline/test_nerven_regeln_0101.py"""
import json
import pathlib
import re
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import ordi_ganz as O  # noqa: E402

F, NB, NBS = O.F, O.NB, O.NBS
fails = 0
LEER = {"arzt": "rg", "texte": [], "regeln": [], "hoerfehler": []}


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else str(detail)[:1500])
    fails += (not ok)


def leist(v, sd=None, mod="Sono"):
    return {"kurz": "x", "text": v.replace("_", " ") + (f" {sd}" if sd else ""), "appc": "", "modalitaet": mod, "seite": sd, "vorlage": v, "ohne_vorlage": False, "bekannt": True}


ALLG = leist("sonografie_nerv_allgemein")
KNIE = leist("kniegelenk_in_2_ebenen", "rechts", "Röntgen")


def stand(t, ls=None, q=LEER, k="rg", uebung="rg"):
    ev = [x if isinstance(x, dict) else {"art": "diktat", "text": x} for x in ([t] if isinstance(t, (str, dict)) else t)]
    return F.nur_befund(ev, [dict(x) for x in ls or [ALLG]], None, kuerzel=k, texte=q, uebung=uebung)


def teile(t, ls=None, **kw):
    """→ [(Titel, Befund, Ergebnis)], Stand"""
    st, aus = stand(t, ls, **kw), []
    for ab in re.split(r"(?m)^## (?!Befund|Ergebnis)", st["text"])[1:]:
        ti, _x, r = ab.partition("\n")
        b, _x, e = r.partition("## Ergebnis")
        aus.append((ti, b.replace("## Befund", "").strip(), e.strip()))
    return aus, st


# ── A: jede Nervenvorlage ──
NERVEN = [("Nervus medianus", "N. medianus", "am Karpaltunnel"), ("Nervus ulnaris", "N. ulnaris", "in der Loge de Guyon"), ("Nervus radialis", "N. radialis", "am Oberarm"),
          ("Nervus ischiadicus", "N. ischiadicus", "am Oberschenkel"), ("Nervus peroneus", "N. peroneus", "am Fibulaköpfchen"), ("Nervus tibialis", "N. tibialis", "am Tarsaltunnel"),
          ("Nervus femoralis", "femoralis", "in der Leiste"), ("Nervus cutaneus femoris lateralis", "lateralis", "am Leistenband"), ("Plexus brachialis", "Plexus brachialis", "supraclaviculär"),
          ("Plexus cervicalis", "Plexus cervicalis", "am Punctum nervosum"), ("Nervus pudendus", "pudendus", "am Foramen infrapiriforme"), ("Nervus ilioinguinalis", "ilioinguinalis", "in der Leiste")]
ANSAGEN = ("Sonographie", "Hochauflösende Sonographie", "Sono Grafik", "Sohn Fotografie", "Ultra Schall")
for voll, im_titel, ort in NERVEN:
    for a in ANSAGEN:
        for punkt in (". Geringe", " geringe"):
            t = f"{a} des {voll} rechts{punkt} Verdickung {ort}."
            x, st = teile(t)
            ok = len(x) == 1 and im_titel in x[0][0] and x[0][0].endswith("rechts") and f"Geringe Verdickung {ort}" in x[0][1] and "Geringe Verdickung" in x[0][2] \
                and not re.search(r"graph|graf|schall|Sohn|Sono |des Nervus \w+ rechts", x[0][1] + x[0][2])
            check(f"A {t}", ok, (x, st["hinweise"]))
for t, rein in (("Hypoplasie des Nervus medianus rechts.", "Hypoplasie"), ("Traktionsschaden des Nervus radialis rechts. Geringe Atrophie des Musculus supinator.", "Druckläsion"),
                ("Status post Naht des Nervus ulnaris rechts.", "Status post Naht"), ("Lipom des Nervus medianus rechts am Unterarm.", "Lipom"), ("Verdickung des Nervus tibialis links am Tarsaltunnel.", "Verdickung")):
    x, st = teile(t)
    check(f"A Befundwort ist keine Ansage: {t}", rein in x[0][1] + x[0][2] and not any("als Ansage" in h for h in st["hinweise"]), (x, st["hinweise"]))
x, st = teile("Ultraschall-gezielte Blockade des Nervus suralis links, 2 ml Xylonest 1 % und 1 ml Carbostesin.")
check("A Blockade ist keine Ansage", "2 ml" in x[0][1] and "Blockade des N. suralis links" in x[0][2], x)
x, st = teile("Sonographie des Nervus medianus rechts unauffällig.")
check("A unauffällig bleibt unauffällig", x[0][2] == "Unauffälliger Befund am N. medianus rechts.", x)
x, st = teile("Sonographie des Nervus medianus rechts geringes Karpaltunnelsyndrom Sonographie des Nervus ulnaris rechts unauffällig")
check("A zwei Nerven ohne Satzzeichen", [y[2] for y in x] == ["Geringes Karpaltunnelsyndrom rechts.", "Unauffälliger Befund am N. ulnaris rechts."], x)
for v, sd, mod, t, erg in (("kniegelenk_in_2_ebenen", "rechts", "Röntgen", "Kniegelenk rechts in 2 Ebenen geringer Gelenkserguss", "Geringer Gelenkserguss."),
                           ("mr_des_kniegelenkes:", "links", "MR", "MRT des Kniegelenks links Ruptur des Innenmeniskus", "Ruptur des Innenmeniskus."),
                           ("ct_thorax:", None, "CT", "CT des Thorax kleiner Rundherd im Oberlappen rechts.", "Kleiner Rundherd im Oberlappen rechts."),
                           ("sonografie_abdomen_komplett", None, "Sono", "Sonographie des Abdomens Cholezystolithiasis.", "Cholezystolithiasis."),
                           ("sonografie_schultergelenk", "rechts", "Sono", "Ultraschall des Schultergelenks rechts, geringe Tendinose der Supraspinatussehne.", "Geringe Tendinose der Supraspinatussehne.")):
    x, st = teile(t, [leist(v, sd, mod)])
    check(f"A andere Untersuchung: {t}", x[0][2] == erg and not re.search(r"(?:MRT|CT|Sonographie|Ultraschall|Röntgen) de[sr]|In 2 Ebenen", x[0][1]), x)

# ── M: Maße ──
for voll, im_titel, ort in NERVEN:
    for mass in ("mit einer Querschnittsfläche von 25 mm² proximal und 20 mm² distal", "mit einer Querschnittsfläche von 25 mm² proximal, 22 mm² zentral sowie 20 mm² distal", "mit einer Querschnittsfläche von ca. 24 bis 25 mm²",
                 "mit einer Querschnittsfläche von 25 und 20 mm²"):
        x, st = teile(f"{voll} links. Auftreibung des Nervs {ort} {mass}.")
        check(f"M {voll}: {mass}", "mm²" in x[0][1] and "Auftreibung" in x[0][2] + x[0][1] and not re.search(r"\d|mm|proximal|distal|zentral|Querschnitt|\b(?:und|sowie|von|mit)(?: links)?\.", re.sub(r"(?m)^\d\. ", "", x[0][2])), x[0][1:])

# ── H: Hörfehler ──
with F._eingesetzt():
    import befund_texte as bt
    import cas_vorlagen as cv
    import diktat_ansage as da
    import ergebnis_ort as eo
    merk = bt.QUELLE.set(LEER)
    for roh, soll in (("an der Osborn Faszie", "an der Osborne Faszie"), ("der Ausborn-Faszie", "der Osborne Faszie"), ("Osbourne Phase", "Osborne Faszie"), ("Osborne-Faszie", "Osborne-Faszie"),
                      ("mäßiger die Sulcus nervi ulnaris Syndrom", "mäßiggradiges Sulcus nervi ulnaris Syndrom"), ("Geringer die Karpaltunnelsyndrom", "Geringgradiges Karpaltunnelsyndrom"),
                      ("messbare Einengung", "mäßiggradige Einengung"), ("messbare Querschnittsfläche", "messbare Querschnittsfläche"), ("messbarer Erguss", "messbarer Erguss"),
                      ("bei Ellbogen Extension", "bei Ellbogenextension"), ("geringes Denervations Syndrom", "geringes Denervationsödem"), ("der Handgelenks Extension", "der Handgelenksextensoren"),
                      ("bei Handgelenks Extension", "bei Handgelenks Extension"), ("Kein Nachweis in der Nerven Dehiszenz", "Kein Nachweis einer Nervendehiszenz"), ("Kein Nachweis in der Loge de Guyon", "Kein Nachweis in der Loge de Guyon"),
                      ("Nerven Adaptation", "Nervenadaptation"), ("Nervenkoaptation", "Nervenkoaptation"), ("Adaptions Stelle", "Adaptionsstelle"), ("und ist eben dort verdickt", "und ist ebendort verdickt")):
        check(f"H {roh} → {soll}", da.nerv_glaetten(roh) == soll, da.nerv_glaetten(roh))
    check("H Klammer mit Abkürzung", da.klammern("Neurapraxie Klammer auf z.B. Lagerung Klammer zu.") == "Neurapraxie (z. B. Lagerung).", da.klammern("Neurapraxie Klammer auf z.B. Lagerung Klammer zu."))
    # ── E: Empfehlung ──
    for s, soll in (("Geringer Erguss, Kontrolle in 6 Wochen empfohlen.", ("Geringer Erguss.", "Kontrolle in 6 Wochen empfohlen.")), ("Knoten 12 mm und Verlaufskontrolle in drei Monaten.", ("Knoten 12 mm.", "Verlaufskontrolle in drei Monaten.")),
                    ("Aufhellung, weiterführende Abklärung mittels MRT, allenfalls CT indiziert.", ("Aufhellung.", "Weiterführende Abklärung mittels MRT, allenfalls CT indiziert.")),
                    ("Geringe Arthrose, bei Beschwerdepersistenz MRT empfohlen.", ("Geringe Arthrose.", "Bei Beschwerdepersistenz MRT empfohlen.")), ("Keine weitere Abklärung indiziert.", ("", "Keine weitere Abklärung indiziert.")),
                    ("Verlaufskontrolle in 12 Monaten empfohlen, geringer Erguss.", ("Geringer Erguss.", "Verlaufskontrolle in 12 Monaten empfohlen.")), ("Zur Verlaufskontrolle.", ("Zur Verlaufskontrolle.", "")),
                    ("Kontrolle in 2 Ebenen.", ("Kontrolle in 2 Ebenen.", "")), ("Abklärung mittels DEXA empfohlen.", ("Abklärung mittels DEXA empfohlen.", "")), ("In der CT nicht abgrenzbar.", ("In der CT nicht abgrenzbar.", ""))):
        check(f"E {s}", eo.empfehlung_teilen(s) == soll, eo.empfehlung_teilen(s))
        w = lambda y: sorted(re.findall(r"\w+", y.lower()))   # noqa: E731
        check("E   kein Wort verloren", [y for y in w(s) if y not in ("und", "sowie")] == [y for y in w(" ".join(eo.empfehlung_teilen(s))) if y not in ("und", "sowie")])
    bt.QUELLE.reset(merk)
for t, erg, weg in (("Kleiner Gelenkserguss, Verlaufskontrolle in 4 Wochen.", "1. Kleiner Gelenkserguss.\n2. Verlaufskontrolle in 4 Wochen.", "ontrolle"), ("Kontrolle in 3 Monaten.", "Kontrolle in 3 Monaten.", "ontrolle"),
                    ("Kleiner Gelenkserguss. Ergebnis: Kleiner Gelenkserguss, Kontrolle in 3 Monaten.", None, "ontrolle")):
    x, st = teile(t, [KNIE])
    check(f"E Knie: {t}", (erg is None or x[0][2].endswith(erg)) and "ontrolle in" in x[0][2] and weg not in x[0][1], x[0][1:])
vb = {"datum": "01.02.2025", "text": "Kniegelenk rechts in 2 Ebenen\n\nGeringer Gelenkserguss.\n\nErgebnis:\nGeringer Gelenkserguss. Kontrolle in 3 Monaten empfohlen."}
x, st = teile("Kleiner Gelenkserguss.", [KNIE])
check("E nichts diktiert = nichts erfunden", "ontrolle" not in st["text"] and "empfohlen" not in st["text"], st["text"])

# ── L: Osborne, Luxation, Handmuskulatur ──
REST = "Ansonsten keine Kompression des Nervs durch die mediale Tricepsmuskulatur bei Armflexion."
VOLL = "durch die Osborne Faszie oder die mediale Tricepsmuskulatur"
for t, da_rest in (("Abflachung des Nervs durch die Osborne Faszie.", True), ("Geringes Sulcus-nervi-ulnaris-Syndrom. Einengung durch die Osborne Faszie.", True), ("Geringes Sulcus-nervi-ulnaris-Syndrom.", False),
                   ("Verdickung am Unterarm mit 9 mm².", False)):
    x, st = teile("Nervus ulnaris rechts. " + t)
    check(f"L Osborne: {t}", (REST in x[0][1]) == da_rest and (VOLL in x[0][1]) != da_rest, x[0][1])
ZUS = "ohne sichere sonographische Zeichen eines Sulcus-nervi-ulnaris-Syndroms"
for t, erg, hinw in (("Luxation des Nervs aus dem Sulcus.", f"Luxation des N. ulnaris aus dem Sulcus nervi ulnaris links {ZUS}.", False),
                     ("Subluxation des Nervs aus dem Sulcus. Querschnittsfläche im Sulcus 9 mm².", f"Subluxation des N. ulnaris aus dem Sulcus nervi ulnaris links {ZUS}.", False),
                     ("Luxation des Nervs aus dem Sulcus. Querschnittsfläche im Sulcus 12 mm².", "Luxation des N. ulnaris aus dem Sulcus nervi ulnaris links.", True),
                     ("Luxation des Nervs aus dem Sulcus. Mäßiges Sulcus-nervi-ulnaris-Syndrom.", "Mäßiges Sulcus-nervi-ulnaris-Syndrom links.", False),
                     ("Luxation des Nervs aus dem Sulcus. Geringe Atrophie der Hypothenarmuskulatur.", "Geringe Atrophie der Hypothenarmuskulatur links.", False)):
    x, st = teile("Nervus ulnaris links. " + t)
    check(f"L Luxation: {t}", x[0][2] == erg and "uxation des Nervs aus dem Sulcus" in x[0][1] and any("bitte prüfen" in h for h in st["hinweise"]) == hinw, (x[0][2], st["hinweise"]))
for n in ("medianus", "ulnaris"):
    x, st = teile(f"Nervus {n} rechts. Mäßige Atrophiezeichen der Handmuskulatur.")
    check(f"L Handmuskulatur {n}", x[0][2] == f"Mäßige Atrophie der vom N. {n} versorgten Handmuskulatur rechts." and "ohne Nachweis einer Echogenität" not in x[0][1] and "Muskel-Faszikulationen" in x[0][1], x)

# ── D: diktiertes Ergebnis ──
for t, ls, erg in (("Geringer Gelenkserguss. In das Ergebnis kommt der Gelenkserguss.", [KNIE], None), ("Geringer Gelenkserguss. Ergebnis: Gelenkserguss.", [KNIE], "Geringer Gelenkserguss."),
                   ("Nervus radialis rechts. Auftreibung des Nervs am Oberarm mit 9 mm². Geringe Atrophiezeichen des Musculus supinator. Ergebnis: Geringe Läsion des Nervus radialis und die Atrophie des Musculus supinator.", None,
                    "1. Geringe Läsion des N. radialis rechts.\n2. Geringe Atrophie des M. supinator rechts."),
                   ("Nervus radialis rechts. Auftreibung des Nervs am Oberarm. Geringe Atrophiezeichen des Musculus supinator. Ergebnis: Geringe Läsion des Nervus radialis.", None,
                    "1. Geringe Läsion des N. radialis rechts.\n2. Geringe Atrophie des M. supinator rechts.")):
    x, st = teile(t, ls)
    punkte = [re.sub(r"^\d\. ", "", z) for z in x[0][2].split("\n") if z]
    check(f"D {t}", (erg is None or x[0][2] == erg) and len(punkte) == len(set(punkte)) and sum("erguss" in p for p in punkte) <= 1, x[0][2])
x, st = teile("Geringer Gelenkserguss. Kleine Bakerzyste. Ergebnis: Kleine Bakerzyste.", [KNIE])
check("D anderer Befund bleibt Punkt", "Gelenkserguss" in x[0][2] and x[0][2].count("Bakerzyste") == 1, x[0][2])

# ── W: Nerv nicht erkannt ──
t = "Deutliche Auftreibung mit verwaschener Struktur."
x, st = teile(t)
k = st["klass_vorschlag"]
check("W Hinweis, Auswahl und Schreibraum", any(h.startswith("Nerv nicht erkannt, bitte wählen") for h in st["hinweise"]) and len(k) == 12 and not any(z["aktiv"] for z in k) and any("Nerv nicht erkannt" in h for h in st["klaeren"]), (st["hinweise"], k))
klick = {"art": "klass", "id": "nerv:tibialis", "an": True, "text": ""}
x, st = teile([t, klick])
check("W Klick: Vorlage, Befund und Ergebnis", "N. tibialis" in x[0][0] and t in x[0][1] and "Auftreibung" in x[0][2] and [z["id"] for z in st["klass_vorschlag"] if z["aktiv"]] == ["nerv:tibialis"], (x, st["klass_vorschlag"]))
x, st = teile([t, klick, dict(klick, an=False)])
check("W zweiter Klick nimmt zurück", "tibialis" not in x[0][0] and len(st["klass_vorschlag"]) == 12, x)
x, st = teile("Sonographie des Nervus medianus. Geringes Karpaltunnelsyndrom.")
check("W Seite fehlt: Hinweis daneben und im Schreibraum, nie geraten", any("Seite nicht diktiert" in h for h in st["hinweise"]) and any("Seite nicht diktiert" in h for h in st["klaeren"]) and not re.search(r"\b(?:rechts|links)\b", st["text"]), st["hinweise"])
check("W Begriffe für die Spracherkennung nur beim Nerv", "Nervenkoaptation" in st["stt_hinweise"] and "Nervenkoaptation" not in stand("Kleiner Erguss.", [KNIE])["stt_hinweise"])

# ── O: Ordi = Übung, Rückweg je Funktion, kp ──
PROBEN = [("nerven_regeln", ["Nervus ulnaris rechts. Luxation des Nervs aus dem Sulcus. Mäßiges Sulcus-nervi-ulnaris-Syndrom."], [ALLG]), ("ansage_nie_im_befund", ["MRT des Kniegelenks links Ruptur des Innenmeniskus"], [leist("mr_des_kniegelenkes:", "links", "MR")]),
          ("empfehlung_ergebnis", ["Kleiner Gelenkserguss, Kontrolle in 3 Monaten."], [KNIE]), ("ergebnis_diktiert", ["Geringer Gelenkserguss. Ergebnis: Gelenkserguss."], [KNIE])]


def ordi(texte, ls, aus=()):
    with F._eingesetzt(), tempfile.TemporaryDirectory() as td:
        import befund_texte as bt  # noqa: PLC0415
        NB.gd.UEBUNG.set(False)
        bt.QUELLE.set(None)
        p = pathlib.Path(td, "ordi_funktionen.json")
        p.write_text(json.dumps({"rg": {n: "aus" for n in aus}}), encoding="utf-8")
        NBS.funktionen_schalter(str(p), "rg")
        s = O.sitzung([dict(x) for x in ls])
        for t in texte:
            s.ereignis({"art": "diktat", "text": t}, s.letzter)
            O.einarbeiten(s)
        NBS.funktionen_schalter("", "rg")
        return s.stand


for name, texte, ls in PROBEN:
    u = O.uebung({"leistungen": ls, "texte": LEER, "ereignisse": [{"art": "diktat", "text": t} for t in texte]})
    an, aus = ordi(texte, ls), ordi(texte, ls, [name])
    check(f"O {name}: Ordi = Übung, Rückweg schaltet nur diese Funktion aus", an.text == u["text"] and aus.text != an.text and list(an.hinweise) == list(u["hinweise"]), (an.text[-500:], u["text"][-500:], aus.text[-300:]))
ALLE = [y for _n, x, _l in PROBEN for y in x]
regel_an = None
for name, texte, ls in PROBEN + [("x", ["Sohn Fotografie des Nervus radialis. Messbare Verdickung am Sulcus."], [ALLG])]:
    for kw in ({"uebung": "kp"}, {"uebung": False}):
        a = stand(texte, ls, q=None, k="kp", **kw)
        with F._eingesetzt():
            import nur_befund as nb
            regel_an, nb.regel_an = nb.regel_an, lambda *_a, **_k: False
        b = stand(texte, ls, q=None, k="kp", **kw)
        with F._eingesetzt():
            import nur_befund as nb
            nb.regel_an = regel_an
        check(f"O kp unverändert ({kw['uebung'] or 'Ordi'}): {texte[0][:50]}", a == b, (a["text"][-400:], b["text"][-400:]))

# 11d: das Freigabe-Gate findet die Auffälligkeit ohne Ergebnis und hält den langen Normalsatz nicht für auffällig
import soll_faelle as SF  # noqa: E402
NORMAL = "Am gesamten Oberarm regelrechtes Kaliber des N. ulnaris ohne Nachweis einer faszikulären oder nervalen Auftreibung."


def gate(satz, ergebnis="", hinweise=()):
    txt = "## Hochauflösende Sonographie des N. ulnaris rechts\n\n## Befund\n" + satz + (f"\n\n## Ergebnis\n{ergebnis}" if ergebnis else "")
    return len(SF.ergebnis_gate([{"id": "NR-SEITE-FEHLT", "ist": {"text": txt, "hinweise": list(hinweise)}}]))


SF.faelle_lesen = lambda *_a, **_k: [{"id": "NR-SEITE-FEHLT", "texte": {"x": 1}}]
check("11d Gate: Normalsatz ist keine Auffälligkeit", gate(NORMAL) == 0)
check("11d Gate: Verdickung ohne Ergebnis = rot", gate(NORMAL + " Verdickung des Nervs am Sulcus.") == 1)
check("11d Gate: Verdickung vor „ohne Nachweis“ = rot", gate("Verdickung des Nervs am Sulcus ohne Nachweis einer Ruptur.") == 1)
check("11d Gate: mit Ergebnis bzw. Hinweis grün", gate("Verdickung des Nervs.", "Verdickung des N. ulnaris.") == 0
      and gate("Verdickung des Nervs.", "", ["Nerv nicht erkannt, bitte wählen"]) == 0)

# W: jede Kennung der Nerv-Auswahl nimmt der Übungsdienst an (sonst bewirkt der Klick im Browser nichts)
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools" / "uebung"))
import uebung_dienst as UD  # noqa: E402
with F._eingesetzt():
    import diktat_ansage as DA
    ids = ["nerv:" + x[0] for x in DA.ns._NERV_RE]
check("W Dienst nimmt jede Nerv-Wahl an", all(UD._ereignisse([{"art": "klass", "id": i, "an": True}]) for i in ids), ids)

print("FEHLER", fails) if fails else print("ALLES GRÜN")
sys.exit(1 if fails else 0)
