"""Gate kaiscribe-nerven-kp-ergebnis-n1 (Kanban #1008): In der Übung steht eine diktierte Nervendiagnose auch bei der Anmeldung kp im Ergebnis und
der Befund im richtigen Absatz. Wie live: kp hat KEINE Textquelle (texte=None). Je Nerv mit Vorlage erfundene Fälle samt Gegenprobe; Vorlagentexte von kp
bleiben, Georg Rieglers Texte kommen nicht herüber; Ordi und rg unverändert. Kein Modell.
Aufruf: python3 tests/offline/test_nerven_kp.py"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/uebung"))
import befund_kette as BK  # noqa: E402

F = BK.fassung(str(ROOT / "source_code"))
LEER = {"arzt": "rg", "texte": [], "regeln": [], "hoerfehler": []}
WER = {"kp": dict(kuerzel="kp", uebung="kp", texte=None), "rg": dict(kuerzel="rg", uebung="rg", texte=LEER), "ordi": dict(kuerzel="kp", texte=None)}
fails = 0


def check(name, ok, detail=""):
    global fails
    print("✅" if ok else "❌", name, "" if ok else str(detail)[:1800])
    fails += (not ok)


def lauf(texte, v, wer="kp", seite="rechts", **kw):
    ls = [{"kurz": "x", "text": v.replace("_", " "), "appc": "", "modalitaet": "Sono", "seite": seite, "vorlage": v, "ohne_vorlage": False, "bekannt": True}]
    ev = [{"art": "diktat", "text": t} for t in ([texte] if isinstance(texte, str) else texte)]
    return F.nur_befund(ev, ls, None, **{**WER[wer], **kw})


def teile(text):
    """→ [(Titel, [Befund-Absätze], Ergebnis)]"""
    aus = []
    for block in re.split(r"(?m)^(?=## Hochauf)", text):
        if block.strip():
            bef, erg = re.search(r"## Befund\n(.*?)(?=\n## Ergebnis|\Z)", block, re.S), re.search(r"## Ergebnis\n(.*)", block, re.S)
            aus.append((block.splitlines()[0], [x.strip() for x in re.split(r"\n+", bef.group(1) if bef else "") if x.strip()], erg.group(1).strip() if erg else ""))
    return aus


# Vorlage, Name, [(Diktat, Wort im Ergebnis, Wort im Befund, Beginn des Normalsatzes im Absatz danach bzw. None = letzter Absatz)]
N = "sonografie_nerv_"
FAELLE = [
    (N + "medianus", "N. medianus", [("Mäßiggradiges Karpaltunnelsyndrom.", "äßiggradiges Karpaltunnelsyndrom", "im Karpaltunnel", "Die Thenarmuskulatur"), ("Karpaltunnelsyndrom.", "Karpaltunnelsyndrom", "im Karpaltunnel", "Die Thenarmuskulatur")]),
    (N + "ulnaris", "N. ulnaris", [("Geringgradiges Sulcus-nervi-ulnaris-Syndrom.", "Sulcus-nervi-ulnaris-Syndrom", "im Sulcus", "Am gesamten Unterarm"), ("Loge-de-Guyon-Syndrom.", "Guyon", "Guyon", "Die Hypothenarmuskulatur")]),
    (N + "radialis", "N. radialis", [("Supinatorlogensyndrom.", "Supinatorlogensyndrom", "upinator", None), ("Auftreibung an der Frohse-Arkade.", "Frohse", "Auftreibung", None)]),
    (N + "ischiadicus", "N. ischiadicus", [("Piriformis-Syndrom.", "Piriformis-Syndrom", "iriformis", None)]),
    (N + "peroneus", "N. peroneus", [("Verdickung am Fibulaköpfchen.", "Verdickung", "ibulaköpfchen", None)]),
    (N + "tibialis", "N. tibialis", [("Tarsaltunnelsyndrom.", "Tarsaltunnelsyndrom", "arsaltunnel", None)]),
    (N + "femoralis", "N. femoralis", [("Verdickung inguinal.", "Verdickung", "erdickung inguinal", None)]),
    (N + "femoralis_cutaneus_lateralis", "N. cutaneus femoris lateralis", [("Meralgia paraesthetica.", "Meralgia", "", None), ("Verdickung am Leistenband.", "Verdickung", "erdickung am Leistenband", None)]),
    ("sonografie_plexus_brachialis", "Plexus brachialis", [("Verdickung supraclaviculär.", "Verdickung", "erdickung supracla", None)]),
    ("sonografie_plexus_cervicalis", "Plexus cervicalis", [("Verdickung der Nervenwurzel C4.", "C4", "Nervenwurzel C4", None)]),
    ("sonografie_nervus_pudendus", "N. pudendus", [("Kompression im Alcock-Kanal.", "Alcock", "Alcock", None)]),
    ("sonografie_nervus_iliohypogastricus_ilioinguinalis", "N. iliohypogastricus", [("Narbenneurom in der Leiste.", "Narbenneurom", "Narbenneurom", None)]),
]
MUSKEL = r"(?i)muskulatur.*Denervation"

for v, name, liste in FAELLE:
    for d, erg, bef, danach in liste:
        for t in (f"{name} rechts. {d}", d):
            e = lauf(t, v)["text"]
            _t, b, g = teile(e)[0]
            treffer = [i for i, x in enumerate(b) if bef and bef in x]
            ok = erg.lower() in g.lower() and "Unauffälliger Befund" not in g and ("rechts" in g or t == d) and (not bef or treffer) and all(not re.search(MUSKEL, b[i]) for i in treffer[:1])
            if danach:
                ok = ok and any(i + 1 < len(b) and b[i + 1].startswith(danach) for i in treffer)
            check(f"{name}: {t}", ok, e)
    # Gegenprobe unauffällig: Ergebnis unauffällig, Befund = Vorlage wie in der Ordi (dort läuft die Nervenkarte nicht)
    for t in (f"{name} rechts unauffällig.", "Unauffälliger Befund."):
        e, o = lauf(t, v)["text"], lauf(t, v, "ordi")["text"]
        if v == N + "ulnaris":     # „N. ulnaris“ galt als krankhaftes Wort: der Satz stand zusätzlich hinter dem Muskelabsatz (Ordi weiter so)
            o = o.replace(f" {t}\n\n## Ergebnis\n{t}", "\n\n## Ergebnis\nUnauffälliger Befund am N. ulnaris rechts.")
        check(f"Gegenprobe {name}: {t}", e == o and re.match(r"Unauffällig|Regelrecht|Kein", teile(e)[0][2]), (e, o))

# 2 kp behält seine Vorlagentexte, Georg Rieglers Antworten kommen nicht herüber
MED, ULN, ALL = N + "medianus", N + "ulnaris", N + "allgemein"
check("kp: Satz zum Thenarast bleibt", "Der motorische Thenarast entspringt" in lauf("Karpaltunnelsyndrom.", MED)["text"])
check("rg: Satz zum Thenarast nur diktiert", "Der motorische Thenarast" not in lauf("Karpaltunnelsyndrom.", MED, "rg")["text"])
check("kp: Ramus dorsalis ca. 5 cm", "ca. 5 cm oberhalb" in lauf("Loge-de-Guyon-Syndrom.", ULN)["text"])
check("rg: Ramus dorsalis ca. 7 bis 8 cm", "ca. 7 bis 8 cm oberhalb" in lauf("Loge-de-Guyon-Syndrom.", ULN, "rg")["text"])
for w, soll in (("kp", "(Normwert < 8 bis 9 mm²)"), ("rg", "(Normwert < 10 mm²)")):
    e = lauf("Querschnittsfläche im Sulcus 11 mm².", ULN, w)["text"]
    check(f"{w}: Normwert Sulcus {soll}", soll in e, e)

# 3 Nie raten, nichts verlieren
e = lauf("N. medianus. Karpaltunnelsyndrom.", MED, seite=None)["text"]
check("ohne Seite: keine Seite, kein Grad erfunden", not re.search(r"rechts|links|beidseits|gradig", e), e)
e = lauf("N. medianus beidseits. Rechts mittelgradiges Karpaltunnelsyndrom, links unauffällig.", MED, seite="beidseits")["text"]
T = teile(e)
check("beidseits: je Seite ein Teil mit eigenem Ergebnis", len(T) == 2 and "ittelgradiges Karpaltunnelsyndrom rechts" in T[0][2] and T[1][2] == "Unauffälliger Befund am N. medianus links." and "ruckläsion" not in "".join(T[1][1]), e)
e = lauf("Der Nervus medianus ist im Karpaltunnel auf 15 mm² verdickt. Karpaltunnelsyndrom.", MED)["text"]
check("Zahl bleibt im Befund, Diagnose im Ergebnis", "15 mm²" in "".join(teile(e)[0][1]) and "Karpaltunnelsyndrom" in teile(e)[0][2] and "nicht durch das Ligamentum" not in e, e)
e = lauf("N. medianus rechts. Kein Karpaltunnelsyndrom.", MED)["text"]
check("verneint: bleibt verneint, Normalsätze bleiben", teile(e)[0][2].startswith("Kein Karpaltunnelsyndrom") and "ruckläsion" not in e and "nicht durch das Ligamentum" in e, e)
e = lauf("Sulcus-nervi-ulnaris-Syndrom. Kleines Ganglion am Handgelenk.", ULN)["text"]
check("Zusatzbefund in Befund und Ergebnis", all("Kleines Ganglion am Handgelenk" in x for x in ("".join(teile(e)[0][1]), teile(e)[0][2])) and "Sulcus-nervi-ulnaris-Syndrom" in teile(e)[0][2], e)
e = lauf("N. medianus rechts. Karpaltunnelsyndrom.\n\nErgebnis:\nKarpaltunnelsyndrom rechts.\nIntramuskuläres Lipom des Musculus pronator teres.\nVerlaufskontrolle empfohlen.", MED)["text"]
check("„Ergebnis:“ angesagt: jeder Satz steht im Ergebnis", all(x in teile(e)[0][2] for x in ("Karpaltunnelsyndrom rechts", "Lipom des M. pronator teres", "Verlaufskontrolle empfohlen")) and "Verlaufskontrolle" not in "".join(teile(e)[0][1]), e)
r = lauf(["N. medianus rechts. Geringgradiges Karpaltunnelsyndrom.", "Hochgradiges Karpaltunnelsyndrom."], MED)
check("zwei Grade: Hinweis", any("Schweregrade" in str(h) for h in r.get("hinweise") or []), r)
r = lauf("N. medianus rechts. Karpaltunnelsyndrom.", ALL, seite=None)["text"]
check("allgemein gebucht, Nerv diktiert: Vorlage des Nervs", "N. medianus rechts" in teile(r)[0][0] and "Karpaltunnelsyndrom" in teile(r)[0][2], r)
for t in ("Kleines Ganglion am Handgelenk.", "Unauffälliger Befund."):
    a, o = lauf(t, ALL, seite=None)["text"], lauf(t, ALL, "ordi", seite=None)["text"]
    check(f"allgemein gebucht, kein Nerv genannt: wie bisher – {t}", a == o, (a, o))

# 4 Schalter: Anmeldung zählt, kein Rest vom Aufruf davor, Ordi aus
a = lauf("Karpaltunnelsyndrom.", MED)["text"]
g, o = lauf("Karpaltunnelsyndrom.", MED, "rg")["text"], lauf("Karpaltunnelsyndrom.", MED, "ordi")["text"]
check("kp nach rg und Ordi gleich", lauf("Karpaltunnelsyndrom.", MED)["text"] == a and lauf("Karpaltunnelsyndrom.", MED, "rg")["text"] == g)
check("Ordi ohne Nervenkarte (unverändert)", o != a and "nicht durch das Ligamentum" in o, o)
check("anderes Kürzel: wie Ordi", lauf("Karpaltunnelsyndrom.", MED, uebung="ben17")["text"] == o)
check("kp an einem Fall von rg: Anmeldung zählt", "Karpaltunnelsyndrom" in teile(lauf("Karpaltunnelsyndrom.", MED, kuerzel="rg")["text"])[0][2])
check("Schalter nur kp", json.loads((ROOT / "nur_befund_regeln.json").read_text(encoding="utf-8"))["nerven_karte"]["uebung"] == ["kp"])

print("FEHLER", fails)
sys.exit(bool(fails))
