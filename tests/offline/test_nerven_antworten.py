"""Gate kaiscribe-nerven-antworten-n1 (Georg Riegler 01.01.2027, Antworten zur Nervenkarte; nur Übung). Je Antwort mindestens ein erfundener Fall
mit Gegenprobe: nur Diktiertes steht da, nichts Diktiertes fehlt, Übungs-Schalter aus = bisheriger Text. Kein Modell.
Aufruf: python3 tests/offline/test_nerven_antworten.py"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/uebung"))
import befund_kette as BK  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else str(detail)[:1800])
    fails += (not ok)


F = BK.fassung(str(ROOT / "source_code"))
LEER = {"arzt": "rg", "texte": [], "regeln": [], "hoerfehler": []}


def lauf(t, v, q=LEER, k="rg", uebung="rg"):
    vl = v if v.startswith("sono") else "sonografie_nerv_" + v
    sd = re.search(r"rechts|links|beidseits", t.split(".")[0])
    r = F.nur_befund([{"art": "diktat", "text": t}], [{"kurz": "x", "text": vl.replace("_", " "), "appc": "", "modalitaet": "Sono", "seite": sd.group(0) if sd else None,
                                                       "vorlage": vl, "ohne_vorlage": False, "bekannt": True}], None, kuerzel=k, texte=q, uebung=uebung)
    return r["text"]


def teile(text):
    """→ [(Titel, [Befund-Absätze], Ergebnis)]"""
    aus = []
    for block in re.split(r"(?m)^(?=## Hochauf)", text):
        if not block.strip():
            continue
        titel = block.splitlines()[0]
        bef = re.search(r"## Befund\n(.*?)(?=\n## Ergebnis|\Z)", block, re.S)
        erg = re.search(r"## Ergebnis\n(.*)", block, re.S)
        aus.append((titel, [x.strip() for x in (bef.group(1) if bef else "").split("\n\n") if x.strip()], erg.group(1).strip() if erg else ""))
    return aus


def ein(t, v, **kw):
    return teile(lauf(t, v, **kw))[0]


# 1 Thenarast: nicht diktiert = ganzer Satz weg; diktiert = genau der Anteil, nur im Befund, je Seite
for t, soll in (("N. medianus rechts unauffällig.", [""]), ("N. medianus beidseits unauffällig.", ["", ""]), ("N. medianus rechts. Der motorische Thenarast entspringt radial.", ["radialen"]),
                ("N. medianus rechts. Der motorische Thenarast entspringt median.", ["medianen"]), ("N. medianus rechts. Der motorische Thenarast entspringt ulnar.", ["ulnaren"]),
                ("N. medianus beidseits. Thenarast rechts radial, links ulnar.", ["radialen", "ulnaren"]),
                ("N. medianus beidseits. Der motorische Thenarast entspringt rechts vom ulnaren Anteil. Sonst unauffällig.", ["ulnaren", ""])):
    a = teile(lauf(t, "medianus"))
    ist = [re.findall(r"Thenarast entspringt vom (\w+) Anteil", "\n".join(b)) for _t, b, _e in a]
    check(f"1 Thenarast: {t}", ist == [[x] if x else [] for x in soll] and all("henarast" not in e for _t, _b, e in a) and all("thenarast" in "\n".join(b).lower() or not x for (_t, b, _e), x in zip(a, soll))
          and not any("henarast" in "\n".join(b) for (_t, b, _e), x in zip(a, soll) if not x), (ist, [e for *_x, e in a]))

# 2 Supinator/Brachioradialis: Muskelabsatz; ausdrücklich beim Ramus profundus oder „ebendort“ danach: dort
for t, wort, absatz in (("N. radialis rechts. Atrophie des Musculus supinator.", "Atrophie des M. supinator", -1), ("N. radialis rechts. Auftreibung des Ramus profundus. Ödem des Musculus supinator.", "Ödem des M. supinator", -1),
                        ("N. radialis rechts. Verfettung des Musculus brachioradialis.", "Verfettung des M. brachioradialis", -1),
                        ("N. radialis rechts. Der Ramus profundus an der Frohse-Arkade verdickt. Ebendort Ödem des Musculus supinator.", "Ebendort Ödem des M. supinator", 3),
                        ("N. radialis links. Atrophie des Musculus supinator entlang des Ramus profundus.", "Atrophie des M. supinator entlang", 3)):
    _t, b, e = ein(t, "radialis")
    check(f"2 Radialis: {t}", wort in b[absatz] and sum(wort in x for x in b) == 1 and "supinator" in e.lower() + ("supinator" if "brachiorad" in t else "")
          and "M. supinator, M. brachioradialis" not in b[-1].replace(wort, ""), (b, e))
_t, b, e = ein("N. radialis rechts unauffällig.", "radialis")
check("2 Gegenprobe: unauffällig = Muskelsatz der Vorlage", "M. supinator, M. brachioradialis" in b[-1], b[-1])

# 3 Kennmuskeln: ohne Diktat kein Absatz; mit Muskelbefund eigener letzter Absatz + „Ansonsten die Kennmuskulatur …“
ANS = "Ansonsten die Kennmuskulatur seitensymmetrisch ohne Nachweis einer Echogenitätssteigerung im Sinne einer Denervation oder einer Atrophie."
for t, soll in (("Plexus brachialis rechts. Atrophie der Kennmuskulatur C6.", "Atrophie der Kennmuskulatur C6"), ("Plexus brachialis rechts. Verdickung der Nervenwurzel C6. Atrophie des Musculus biceps brachii.", "Atrophie des M. biceps brachii")):
    _t, b, e = ein(t, "sonografie_plexus_brachialis")
    check(f"3 Plexus: {t}", b[-1] == f"{soll}. {ANS}" and soll in e, (b[-1], e))
for t in ("Plexus brachialis rechts unauffällig.", "Plexus brachialis links. Verdickung der Nervenwurzel C7."):
    _t, b, e = ein(t, "sonografie_plexus_brachialis")
    check(f"3 Gegenprobe: {t}", "ennmuskul" not in "\n".join(b) + e, b[-1])

# 4 N. interosseus anterior beim Pronator teres, Pronator quadratus zu den Muskeln; nie als Normalsatz
_t, b, e = ein("N. medianus rechts. Verdickung des Nervus interosseus anterior.", "medianus")
check("4 Interosseus anterior im Absatz Oberarm/Pronator teres", "interosseus anterior" in b[1] and "interosseus" in e, b)
_t, b, e = ein("N. medianus rechts. Denervationsödem des Musculus pronator quadratus.", "medianus")
check("4 Pronator quadratus im Muskelabsatz", "pronator quadratus" in b[-1] and "pronator quadratus" in e, b)
check("4 Gegenprobe: nicht diktiert = nicht da", not re.search(r"interosseus|quadratus", lauf("N. medianus rechts unauffällig.", "medianus")))

# 5 Scratch-Collapse-Test: Absatz Oberarm, nie im Ergebnis
for t, v in (("N. medianus rechts. Geringgradiges Karpaltunnelsyndrom. Scratch-Collapse-Test am Karpaltunnel positiv.", "medianus"), ("N. ulnaris rechts. Verdickung im Sulcus mit 12 mm². Positiver Scratch-Collapse-Test.", "ulnaris"),
             ("N. radialis rechts. Scratch-Collapse-Test negativ.", "radialis")):
    _t, b, e = ein(t, v)
    check(f"5 Scratch-Collapse: {t}", "ollapse" in b[1] and "ollapse" not in e and sum("ollapse" in x for x in b) == 1, (b, e))
check("5 Gegenprobe: nicht diktiert = nicht da", "ollapse" not in lauf("N. ulnaris rechts unauffällig.", "ulnaris"))

# 6 zweiter Nerv: letzter Satz, keine neue Untersuchung; eigene Überschrift = eigene Untersuchung
for t, v, soll in (("N. ulnaris rechts. Verdickung im Sulcus mit 12 mm². Der Plexus brachialis unauffällig.", "ulnaris", "Der Plexus brachialis unauffällig."),
                   ("N. ulnaris rechts. Der Plexus brachialis supraclaviculär verdickt. Geringgradiges Sulcus-nervi-ulnaris-Syndrom.", "ulnaris", "Der Plexus brachialis supraclaviculär verdickt."),
                   ("N. medianus rechts. Mittelgradiges Karpaltunnelsyndrom. Der Nervus ulnaris im Sulcus regelrecht.", "medianus", "Der N. ulnaris im Sulcus regelrecht.")):
    a = teile(lauf(t, v))
    check(f"6 zweiter Nerv: {t}", len(a) == 1 and a[0][1][-1].endswith(soll) and "Unauffälliger Befund" not in a[0][2], a)
a = teile(lauf("N. medianus rechts. Verdickung am Oberarm. Nervus ulnaris rechts unauffällig.", "sonografie_nerv_allgemein"))
check("6 Gegenprobe: eigene Überschrift mit Seite = zweite Untersuchung", len(a) == 2 and "ulnaris" in a[1][0], a)

# 7 Femoralis: diktierter Querschnitt am Leistenband in Absatz 1, kein Normwert, sonst keine Lücke
_t, b, e = ein("N. femoralis rechts. Querschnittsfläche am Leistenband 22 mm².", "femoralis")
check("7 Femoralis: Querschnitt in Absatz 1, ohne Normwert", "Querschnittsfläche am Leistenband 22 mm²" in b[1] and not re.search("normwert", "\n".join(b), re.I), b)
x = lauf("N. femoralis rechts unauffällig.", "femoralis")
check("7 Gegenprobe: nicht diktiert = keine Zahl, kein Platzhalter", not re.search(r"mm²|mm2|Querschnitt|_{2,}|\[|XX|…|\.\.", x), x)

# 8 Ramus dorsalis: 7 bis 8 cm; eine diktierte Zahl gilt
x = lauf("N. ulnaris rechts unauffällig.", "ulnaris")
check("8 Ramus dorsalis ca. 7 bis 8 cm", "ca. 7 bis 8 cm oberhalb des Os pisiforme" in x and "5 cm" not in x, x)
x = lauf("N. ulnaris rechts. Der Ramus dorsalis entspringt 5 cm oberhalb des Os pisiforme.", "ulnaris")
check("8 Gegenprobe: diktierte Zahl gilt", "5 cm oberhalb des Os pisiforme" in x and "7 bis 8" not in x, x)

# 9 Saphenus-Vorlage; übrige Nerven ohne Vorlage: ein Absatz, kein Normalsatz
ALLG = "sonografie_nerv_allgemein"
_t, b, e = ein("N. saphenus rechts unauffällig.", ALLG)
check("9 Saphenus: Vorlage mit vier Absätzen, kein Muskelabsatz, kein Normwert", _t.endswith("N. saphenus rechts") and len(b) == 4 and "Adduktorenkanal" in b[1] and "infrapatellaris" in b[2] and "saphena magna" in b[3]
      and not re.search(r"Normwert|mm²|uskulatur", "\n".join(b)) and e == "Unauffälliger Befund am N. saphenus rechts.", (b, e))
for t, k, weg in (("Neurom des Ramus infrapatellaris.", 2, "Kein Nachweis eines Neuroms"), ("Narbenbildung im Adduktorenkanal.", 1, "Im Adduktorenkanal zwischen"), ("Verdickung am Unterschenkel.", 3, "Am Unterschenkel ist der N. saphenus entlang")):
    _t, b, e = ein("N. saphenus links. " + t, ALLG)
    check(f"9 Saphenus: {t}", t in b[k] and weg not in "\n".join(b) and sum(t in x for x in b) == 1 and t.split()[0] in e, (b, e))
_t, b, e = ein("N. suralis rechts. Verdickung des Nervs am distalen Unterschenkel mit 5 mm².", ALLG)
check("9 Suralis: Titel + ein Absatz mit dem Diktat", _t.endswith("N. suralis rechts") and b == ["Verdickung des N. suralis am distalen Unterschenkel mit 5 mm²."] and "Verdickung" in e, (_t, b, e))
_t, b, e = ein("N. digitalis palmaris proprius radialseitig am zweiten Finger rechts. Neurom im Bereich der Narbe mit 4 mm.", ALLG)
check("9 Fingernerv: voller Name im Titel, ein Absatz", _t.endswith("N. digitalis palmaris proprius radialseitig am zweiten Finger rechts") and b == ["Neurom im Bereich der Narbe mit 4 mm."], (_t, b, e))
x = lauf("N. medialis rechts unauffällig.", ALLG)
check("9 Gegenprobe: unbekannter Nerv bekommt keinen Titel", "N. medialis rechts\n" not in x, x)

# 10 Folgesatz und Nebenbefund bleiben an der zuletzt genannten Stelle
_t, b, e = ein("N. tibialis rechts. Verdickung am Tarsaltunnel mit 20 mm². Ebendort verwaschene Faszikelstruktur. Die Plantarfaszie verdickt.", "tibialis")
i = next(k for k, x in enumerate(b) if "20 mm²" in x)
check("10 Tibialis: „ebendort“ und Plantarfaszie beim Tarsaltunnel", "Ebendort verwaschene" in b[i] and "Plantarfaszie verdickt" in b[i], b)
_t, b, e = ein("N. ilioinguinalis rechts. Narbe an der seitlichen Bauchwand. Ebendort Verdickung des Nervs.", "sonografie_nervus_iliohypogastricus_ilioinguinalis")
check("10 Leiste/Bauchwand: Folgesatz bei der Bauchwand", [k for k, x in enumerate(b) if "Narbe an der seitlichen" in x] == [k for k, x in enumerate(b) if "Ebendort" in x], b)
LEISTE = "sonografie_nervus_iliohypogastricus_ilioinguinalis"
a = teile(lauf("N. ilioinguinalis beidseits. Kein Nachweis einer direkten oder indirekten Leistenhernie links. Kleine direkte Leistenhernie mit 2 cm rechts.", LEISTE))
x, y = (" ".join(b) for _t, b, _e in a)
check("10 Leistenhernie: kein „Inguinalregion keine Auffälligkeiten“ daneben, im Ergebnis, andere Seite bleibt", "Leistenhernie mit 2 cm" in x and "Ansonsten entlang der Inguinalregion" in x and "eistenkanal erscheint regelrecht" not in x
      and "Leistenhernie" in a[0][2] and "Kein Nachweis einer direkten oder indirekten Leistenhernie" in y and "2 cm" not in y and "hernie" not in a[1][2], a)
a = teile(lauf("N. tibialis beidseits. Verdickung in der Fossa poplitea mit 32 mm² links und 25 mm² rechts.", "tibialis"))
check("10 je Seite das eigene Maß", "25 mm²" in "".join(a[0][1]) and "32" not in "".join(a[0][1]) and "32 mm²" in "".join(a[1][1]) and "25" not in "".join(a[1][1]), a)
a = teile(lauf("N. tibialis beidseits. Rechtsseitig Verdickung am Tarsaltunnel mit 20 mm².", "tibialis"))
check("10 „Rechtsseitig“ steht nicht links", "20 mm²" in "".join(a[0][1]) and "20 mm²" not in "".join(a[1][1]), a)
x = lauf("N. tibialis rechts. Morton-Neurom im II./III. Intermetatarsalraum mit 5 mm.", "tibialis")
check("10 „II./III. Intermetatarsalraum“ bleibt ein Satz", "II./III. Intermetatarsalraum mit 5 mm" in x, x)
a = teile(lauf("N. ulnaris beidseits. Verdickung am Sulcus beidseits (links mehr als rechts).", "ulnaris"))
check("10 „(links mehr als rechts)“ bleibt ganz", len(a) == 2 and all("(links mehr als rechts)" in "".join(b) for _t, b, _e in a) and not re.search("[ıç]", str(a)), a)
a = teile(lauf("Plexus brachialis rechts. Verdickung der Nervenwurzel C6. Querschnittsfläche des Nervus medianus mit 24 mm² sowie des Nervus ulnaris mit 20 mm².", "sonografie_plexus_brachialis"))
x = " ".join(a[0][1])
check("10 zwei Nerven in einem Satz: jeder behält seine Zahl, keine zweite Untersuchung", len(a) == 1 and "medianus mit 24 mm² sowie des N. ulnaris mit 20 mm²" in x, a)
x = lauf("N. medianus links. Auftreibung am Oberarm mit 35 mm².", "medianus")
check("10 Auftreibung ohne das Wort Nerv: „Ansonsten“ bleibt", "Ansonsten am Oberarm regelrechtes" in x and not re.search(r"(?<!nsonsten )am Oberarm regelrechtes", x, re.I), x)

# nur die Übung mit Georgs Textquelle: ohne sie (kp, Ordi) bisheriger Text
ALT = (("N. medianus rechts unauffällig.", "medianus", "Der motorische Thenarast entspringt"), ("N. ulnaris rechts unauffällig.", "ulnaris", "ca. 5 cm oberhalb des Os pisiforme"))
for t, v, satz in ALT:
    for name, kw in (("kp in der Übung", {"q": None, "k": "kp", "uebung": "kp"}), ("rg ohne Übung", {"q": None, "uebung": ""})):
        x = lauf(t, v, **kw)
        check(f"unverändert {name}: {v}", satz in x, x)
gd = F.module.get("ganzes_diktat")
if gd is not None and hasattr(gd, "ORDI"):
    tok = gd.ORDI.set("rg")
    try:
        x = lauf("N. ulnaris rechts unauffällig.", "ulnaris")
        check("Ordi-Fassung mit ganzem Diktat: bisheriger Text", "ca. 5 cm oberhalb des Os pisiforme" in x, x)
    finally:
        gd.ORDI.reset(tok)
else:
    check("ganzes_diktat.ORDI vorhanden", False)

print("\nFehler:", fails)
sys.exit(1 if fails else 0)
