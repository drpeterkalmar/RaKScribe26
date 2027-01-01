"""Gate kaiscribe-brust-regeln-0101-n1 (Georg Riegler 01.01.2027): Regeln für Mammographie und Mammasonographie (nur rg, Übung = Ordi).

Alle Texte sind ERFUNDEN. 1 Standardbefund, 2 Zusatz zum Standard, 3 Abschnitt streichen, 4 Titel und Ultraschall, 5 Empfehlung nur im Ergebnis,
6 Wertung und BI-RADS, 7 eine Läsion aus zwei Untersuchungen, 8 Nachdiktat (Maß, ACR, BI-RADS), 9 kp zeichengleich.
Aufruf: python3 tests/offline/test_brust_regeln.py"""
import copy
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "source_code"), str(ROOT / "tools" / "uebung")]
sys.path.append(str(ROOT / "tests" / "offline"))
import befund_kette as bk  # noqa: E402
from katalog_attrappe import KAT  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else str(detail)[:2600])
    fails += (not ok)


F = bk.fassung(str(ROOT / "source_code"))
with F._eingesetzt():
    import nur_befund as NB  # noqa: E402


def ls(kurz, text, vorlage, seite="beidseits"):
    return {"kurz": kurz, "text": text, "appc": "", "modalitaet": "", "seite": seite, "vorlage": vorlage, "ohne_vorlage": False, "bekannt": True}


SCR = ls("mams", "Mammographie bds. Screening", "mammographie_beidseits")
KUR = ls("mam4", "Mammographie Kontrolle bds.", "mammographie_beidseits")
RE = ls("mam2", "Mammographie rechts", "mammographie_beidseits", "rechts")
SOS = ls("mss", "Sonographie Mamma bds. Screening", "mammasonographie_beidseits")
THX = ls("thx", "Thorax in 2 Ebenen", "thorax_2_ebenen", "")
VB = {"datum": "12.05.2025", "untersuchung": "Mammographie beidseits", "kurz": "mam2", "text": """Inspektion und Palpation: O.B..

Mammographie: Aufgelockertes Drüsenparenchym beidseits. Verglichen mit 03.04.2023 ergibt sich keine Änderung. Kein suspekter Mikrokalk.

Sonographie: Kleine Zyste rechts. Unauffällige Lymphknoten beidseits axillär.

Ergebnis:
Mastopathie beidseits.
ACR: B
BIRADS: 2"""}
NEU = "Verglichen zur Voruntersuchung neu aufgetretene spekulierte Herdlesion im unteren inneren Quadranten links."
OHNE_US = "Mammographie beidseits – Screening"
MIT_US = "Mammographie beidseits und Mammasonographie beidseits – Screening"


def r(evs, l=(SCR, SOS), vb=VB, basis="", kz="rg", ueb="rg", an=True, **k):
    regeln, alt = NB.regeln(), None
    if not an:
        alt = regeln.pop("brust_regeln")
    try:
        return F.nur_befund([{"art": "diktat", "text": e} if isinstance(e, str) else copy.deepcopy(e) for e in evs], copy.deepcopy(list(l)), None,
                            vorbefund=copy.deepcopy(vb), kuerzel=kz, basis=basis, uebung=ueb, antworten={}, **k)
    finally:
        if alt is not None:
            regeln["brust_regeln"] = alt


def teile(st):
    t = st["text"]
    b, _x, e = t.partition("## Ergebnis")
    return t.split("\n")[0].lstrip("# "), b, e.strip()


def hat(st, wort):
    return any(wort in h for h in (st.get("hinweise") or []))


def cur(b, hinter, text):
    i = b.find(hinter) + len(hinter)
    return {"art": "cursor", "text": text, "pos": i, "gesehen": b}


S = json.loads((ROOT / "nur_befund_regeln.json").read_text(encoding="utf-8"))["brust_regeln"]
check("0 Schalter: Übung und Ordi nur rg", S["uebung"] == ["rg"] and S["ordi"] == ["rg"], S)

# ---------- 1 Standardbefund
INS, LK = "Inspektion und Palpation: Unauffällig. Keine palpablen Resistenzen.", "Unauffällige Lymphknoten beidseits axillär."
MAM = ("Mammographie: Symmetrisches Drüsenparenchym beidseits. Kein Nachweis einer suspekten Herdläsion, einer Architekturstörung oder suspekter "
       "Verkalkungen. Subcutis und Cutis unauffällig.")
US = "Sonographie: Kein Nachweis einer soliden oder zystischen Herdläsion. " + LK
for n, d in (("kurz", "unauffälliger Befund."), ("o. B.", "Mammographie unauffällig und Sonographie unauffällig"),
             ("nachgestellt", "Unauffälliger Befund in der Mammographie und Sonographie")):
    t, b, e = teile(st := r([d], vb=None))
    check(f"1 Standard mit Ultraschall ({n})", t == MIT_US and INS in b and MAM in b and US in b and e == "Unauffälliger Befund.", st["text"])
t, b, e = teile(st := r(["unauffälliger Befund."], [SCR], None))
check("1 Standard ohne Ultraschall: kein Absatz, kein Titel", t == OHNE_US and INS in b and MAM in b and "Sonograph" not in st["text"]
      and "Lymphknoten" not in b and e == "Unauffälliger Befund.", st["text"])
check("1 ACR und BI-RADS nie vorbelegt, Hinweis daneben", "ACR" not in st["text"] and "RADS" not in st["text"] and hat(st, "ACR bitte diktieren")
      and hat(st, "BI-RADS bitte diktieren"), st)
st = r(["unauffälliger Befund. ACR B. BIRADS 1"], [SCR], None)
check("1 diktierte Werte je in eigener Zeile", teile(st)[2].split("\n")[1:] == ["ACR: B", "BIRADS: 1"] and not hat(st, "ACR"), st["text"])
st = r(["unauffälliger Befund. Herdläsion im oberen äußeren Quadranten rechts."], [SCR], None)
check("1 diktierter Herd verdrängt den Normalsatz", "suspekten Herdläsion" not in st["text"] and "Verkalkungen" in teile(st)[1]
      and "Unauffälliger" not in teile(st)[2] and "Herdläsion im oberen" in teile(st)[2], st["text"])
st = r(["unauffälliger Befund."], [RE], None)
check("1 einseitig: Seite aus dem CAS, kein „beidseits“", teile(st)[0].startswith("Mammographie rechts") and "beidseits" not in st["text"]
      and "Subcutis und Cutis unauffällig" in st["text"], st["text"])

# ---------- 2 Zusatz
for n, d in (("korrigiere", "unauffälliger Befund, korrigiere bei der Inspektion und Palpation positive Familienanamnese"),
             ("Satz", "Unauffälliger Befund. Inspektion und Palpation positive Familienanamnese.")):
    st = r([d], [SCR], None)
    check(f"2 Familienanamnese unter Inspektion ({n})", INS + " Positive Familienanamnese." in teile(st)[1] and MAM in teile(st)[1]
          and "⚠" not in st["text"] and teile(st)[2] == "Unauffälliger Befund.", st["text"])

# ---------- 3 Abschnitt streichen
g = r([])
for d in ("Mammographie beidseits Screening die Sonographie bitte rauslöschen", "die Sonografie bitte streichen", "Ultraschall weg",
          "Bitte die Sonographie löschen."):
    st = r([d])
    soll = g["text"].replace(MIT_US, OHNE_US).replace("Sonographie: Kleine Zyste rechts. Unauffällige Lymphknoten beidseits axillär.\n\n", "")
    check(f"3 Ultraschall streichen: {d[:32]}", st["text"] == soll and "Sono" not in st["text"], st["text"])
    check("3 … Rückgängig holt ihn zurück", r([d, "Rückgängig."])["text"] == g["text"], r([d, "Rückgängig."])["text"])
st = r(["Inspektion und Palpation bitte rauslöschen"])
check("3 Inspektion streichen, Titel bleibt", "Inspektion" not in st["text"] and "## Befund\nMammographie:" in st["text"] and teile(st)[0] == MIT_US and "Mikrokalk" in st["text"], st["text"])
st = r(["Mammographie bitte streichen"])
check("3 Mammographie streichen", "Mikrokalk" not in st["text"] and "Kleine Zyste" in st["text"] and "Mammographie" not in teile(st)[0], st["text"])
st = r(["Sonographie Kleine Zyste links weg vom Drüsenkörper."])
check("3 Gegenprobe: Ortsangabe ist kein Befehl", "Sonographie:" in st["text"], st["text"])
check("3 doppelter Punkt aus dem Vorbefund", "O.B..." not in g["text"] and "O.B.." not in g["text"] and "O.B." in g["text"], g["text"])
hand = g["text"].replace("Aufgelockertes", "Deutlich aufgelockertes")
st = r(["die Sonographie bitte rauslöschen"], basis=hand)
check("3 auch nach Handänderung, Handtext bleibt", "Sono" not in st["text"] and "Deutlich aufgelockertes" in st["text"], st["text"])
st = r([cur(g["text"], "Mikrokalk.", "die Sonographie bitte streichen")], basis=g["text"])
check("3 auch an der Cursorstelle", "Sonographie:" not in st["text"] and teile(st)[0] == OHNE_US and "streichen" not in st["text"], st["text"])

# ---------- 4 Titel und Ultraschall
check("4 Titel kurativ", teile(r([], [KUR]))[0] == "Mammographie beidseits, kurativ", teile(r([], [KUR]))[0])
st = r([], [SCR])
check("4 ohne Leistung kein Ultraschall aus dem Vorbefund", "Sono" not in st["text"] and "Lymphknoten" not in st["text"] and teile(st)[0] == OHNE_US, st["text"])
st = r(["Sonographie Doppelpunkt kleine Zyste im oberen äußeren Quadranten links."], [SCR])
check("4 diktiert ohne Leistung: Absatz, Titel, Hinweis", "Zyste im oberen äußeren Quadranten links" in st["text"] and "Mammasonographie" in teile(st)[0]
      and hat(st, "Ultraschall im CAS nicht eingetragen") and "CAS" not in st["text"], (st["text"], st.get("hinweise")))
st = r(["Mammographie Doppelpunkt aufgelockertes Drüsenparenchym beidseits."], vb=None)
check("4 Leistung da, nichts diktiert: kein erfundener Text, Hinweis", "zystischen Herdläsion" not in st["text"] and "Lymphknoten" not in st["text"]
      and hat(st, "Sonographie bitte diktieren"), (st["text"], st.get("hinweise")))

# ---------- 5 Empfehlung nur im Ergebnis
for n, d, rest in (("Brust", "Herdläsion im unteren inneren Quadranten links, weitere Abklärung empfohlen.", "abklärung empfohlen"),
                   ("Kontrolle", "Herdläsion im unteren inneren Quadranten links, Verlaufskontrolle in 6 Monaten.", "verlaufskontrolle in 6 monaten")):
    t, b, e = teile(st := r([d]))
    check(f"5 {n}: nur im Ergebnis", rest not in b.lower() and rest in e.lower() and st["text"].lower().count(rest) == 1, st["text"])
t, b, e = teile(st := r(["Verschattung im linken Unterlappen, Verlaufskontrolle in 3 Wochen empfohlen."], [THX], None))
check("5 Thorax: Empfehlung nur im Ergebnis", "Verlaufskontrolle" not in b and "Verschattung im linken Unterlappen" in b
      and e.count("Verlaufskontrolle in 3 Wochen empfohlen") == 1, st["text"])
t, b, e = teile(st := r(["Verschattung im linken Unterlappen zur Verlaufskontrolle."], [THX], None))
check("5 Gegenprobe: Anlass bleibt stehen", "zur Verlaufskontrolle" in b, st["text"])

# ---------- 6 Wertung, BI-RADS
for n, d, kern, wert in (
        ("suspekt", "Verglichen zur Voruntersuchung neu aufgetretene lanzettenförmige Verkalkungszone im unteren inneren Quadranten links als suspekt zu werten, "
                    "weiterführende Abklärung empfohlen.", "lanzettenförmige Verkalkungszone im unteren inneren Quadranten links", "als suspekt zu werten"),
        ("hoch suspekt", "Neu aufgetretene gruppierte Verkalkungen im oberen inneren Quadranten rechts. Als hoch suspekt zu werten. Abklärung empfohlen.",
         "gruppierte Verkalkungen im oberen inneren Quadranten rechts", "als hochsuspekt zu werten")):
    t, b, e = teile(st := r([d]))
    check(f"6 {n}: Wertung nur im Ergebnis, Läsion ist Punkt 1", kern in b and "zu werten" not in b and "empfohlen" not in b and e.startswith("1. ")
          and kern in e.split("\n")[0] and "Die Veränderung " + wert + "." in e.split("\n")[0] and "2. Mastopathie beidseits." in e, st["text"])
    check(f"6 {n}: BI-RADS geleert, Hinweis neben dem Befund", "RADS" not in st["text"] and "ACR: B" in e and "⚠" not in st["text"]
          and hat(st, "BI-RADS bitte diktieren"), (st["text"], st.get("hinweise")))
st = r(["Insuspekte Verkalkungen links. Kein suspekter Mikrokalk."])
check("6 Gegenprobe: Verneintes und Gutartiges bleibt im Befund", "nsuspekte Verkalkungen links" in teile(st)[1] and "BIRADS: 2" in st["text"]
      and "zu werten" not in st["text"], st["text"])

# ---------- 7 eine Läsion aus zwei Untersuchungen
D7 = NEU + " Sonographie Doppelpunkt 7 mm messende echoarme unscharf begrenzte Herdlesion im unteren inneren Quadranten links. Als hoch suspekt zu werten weiterführende bioptische Abklärung empfohlen."
t, b, e = teile(st := r([D7]))
z1 = e.split("\n")[0]
check("7 Hörfehler „spekuliert“", "spikulierte Herdläsion" in b and "spekulier" not in st["text"], st["text"])
check("7 Datum wandert in den neuen Satz, alter Vergleich weg", "Verglichen zur Voruntersuchung vom 12.05.2025 neu aufgetretene" in b and "keine Änderung" not in b
      and "Kein suspekter Mikrokalk." in b, b)
check("7 Ultraschall bleibt stehen", "Sonographie: Kleine Zyste rechts. Unauffällige Lymphknoten beidseits axillär. 7 mm messende echoarme" in b, b)
check("7 Ergebnis ist EIN Punkt mit allen Merkmalen", z1.startswith("1. ") and all(w in z1 for w in ("spikulierte", "sonographisch", "echoarm", "unscharf begrenzt", "7 mm",
      "Die Veränderung als hochsuspekt zu werten. Weiterführende bioptische Abklärung empfohlen.")) and "3." not in e and "2. Mastopathie beidseits." in e, e)
st = r([D7.replace("echoarme unscharf begrenzte Herdlesion im unteren inneren Quadranten links", "echoarme Herdlesion im oberen äußeren Quadranten links")])
check("7 Gegenprobe: anderer Ort bleibt getrennt, mit Hinweis", "sonographisch" not in teile(st)[2] and "oberen äußeren Quadranten links" in teile(st)[2]
      and "unteren inneren Quadranten links" in teile(st)[2] and hat(st, "äsion"), (st["text"], st.get("hinweise")))
st = r([NEU.replace("links", "rechts") + " Sonographie Doppelpunkt echoarme Herdläsion im unteren inneren Quadranten links."])
check("7 Gegenprobe: andere Seite bleibt getrennt", "sonographisch" not in teile(st)[2], st["text"])

S7 = " Sonographie Doppelpunkt 7 mm messende echoarme Herdläsion im unteren inneren Quadranten links."
z = r([NEU + S7], birads=copy.deepcopy(KAT))["birads"]["zeilen"]
check("7 Auswahl kommt für Mammographie und Ultraschall", len(z) == 2 and "sono" in [q["mod"] for q in z], z)
zs = [q for q in z if q["mod"] == "sono"][0]
klicks = [{"art": "birads", "id": zs["id"], "an": True, "text": "", "anker": zs["anker"], "merkmal": m, "wert": w} for m, w in (("lage", "nquer"), ("form", "kantig"))]
a = r([NEU + S7, *klicks], birads=copy.deepcopy(KAT))
b = r([NEU + " Sonographie Doppelpunkt 9 mm große Raumforderung mit Schallschatten im unteren inneren Quadranten links.", *klicks], birads=copy.deepcopy(KAT))
check("7 Auswahl bleibt beim Neudiktat derselben Läsion", "nicht quer zur Haut" in teile(a)[1] and "nicht quer zur Haut" in teile(b)[1] and "kantig" in teile(b)[1]
      and "nicht quer zur Haut" in teile(b)[2] and "9 mm" in teile(b)[2], (a["text"], b["text"]))
z = r(["Neu aufgetretene lanzettenförmige Verkalkungszone im unteren inneren Quadranten links."], birads=copy.deepcopy(KAT))["birads"]["zeilen"]
check("7 Auswahl kommt auch bei „Verkalkungszone“", len(z) == 1, z)

# ---------- 8 Nachdiktat
D8 = "Neu aufgetretene unscharf begrenzte Herdläsion im unteren inneren Quadranten links."
v = r([D8], [SCR])
for m in ("mit 14 mm x 9 mm", "Mit 14 x 9 mm.", "misst 14 x 9 mm", "14 x 9 mm groß", "die Läsion ist 14 x 9 mm groß", "Die Größe beträgt 14 x 9 mm."):
    t, b, e = teile(st := r([D8, m], [SCR]))
    check(f"8 Maß in den Satz der Läsion: {m}", b.count("14 x 9 mm") == 1 and e.count("14 x 9 mm") == 1 and "14 x 9 mm große Herdläsion im unteren" in b
          and "14 x 9 mm große Herdläsion im unteren" in e and len(e.split("\n")) == len(teile(v)[2].split("\n")), st["text"])
check("8 … Rückgängig", r([D8, "mit 14 mm x 9 mm", "Rückgängig."], [SCR])["text"] == v["text"])
st = r([cur(v["text"], "Quadranten links.", "mit 14 mm x 9 mm")], [SCR], basis=v["text"])
check("8 Maß an der Cursorstelle", st["text"].count("14 x 9 mm große Herdläsion") == 2, st["text"])
zwei = r([D8 + " Neu aufgetretene Herdläsion im oberen äußeren Quadranten rechts.", "mit 14 mm x 9 mm"], [SCR])
check("8 zwei Läsionen: Hinweis statt raten", "14 x 9 mm große" not in zwei["text"] and "14" in zwei["text"] + json.dumps(zwei, ensure_ascii=False, default=str)
      and hat(zwei, "Läsion"), (zwei["text"], zwei.get("hinweise")))
W = "hoch suspekt zu werten weiterführende bioptische Abklärung empfohlen AC3 BIRADS 4"
for n, st in (("angehängt", r([D8, W], [SCR])), ("an der Cursorstelle", r([cur(v["text"], "Quadranten links.\n2. Mastopathie", W)], [SCR], basis=v["text"]))):
    e = teile(st)[2].split("\n")
    check(f"8 Wertung {n} gehört zur Läsion", "Die Veränderung als hochsuspekt zu werten. Weiterführende bioptische Abklärung empfohlen." in e[0]
          and "zu werten" not in teile(st)[1], st["text"])
    check(f"8 ACR und BI-RADS {n} je eigene Zeile am Ende", e[-2:] == ["ACR: 3", "BIRADS: 4"] and len(e) == 4, e)
check("8 Wertung … Rückgängig", r([D8, W, "Rückgängig."], [SCR])["text"] == v["text"])
t, b, e = teile(st := r([D8 + " Keine palpablen Resistenzen."], [SCR]))
check("8 „Keine palpablen Resistenzen“ unter Inspektion", "Keine palpablen Resistenzen." in b.split("Mammographie:")[0], b)

# ---------- 8b Text schon im Feld (von Hand geändert oder nach einem Diktat am Cursor): Übung und Ordi rechnen vom gezeigten Text weiter
FELD = """## Mammographie beidseits – Screening

## Befund
Inspektion und Palpation: O.B.

Mammographie: Dichtes Drüsenparenchym beidseits. Neu aufgetretene Herdläsion im unteren inneren Quadranten links.

## Ergebnis
Neu aufgetretene Herdläsion im unteren inneren Quadranten links."""
st = r(["mit 14 mm x 9 mm"], (SCR,), basis=FELD)
check("8b Maß kommt im Feld in Befund und Ergebnis", st["text"].count("14 x 9 mm große Herdläsion im unteren inneren Quadranten links.") == 2 and "Mit 14" not in st["text"], st["text"])
st = r([W], (SCR,), basis=FELD)
check("8b Wertung, Empfehlung, ACR und BI-RADS beim Punkt der Läsion", st["text"].endswith("## Ergebnis\nNeu aufgetretene Herdläsion im unteren inneren Quadranten links. Die Veränderung als hochsuspekt zu werten. "
      "Weiterführende bioptische Abklärung empfohlen.\nACR: 3\nBIRADS: 4"), st["text"])
ZWEI = FELD.replace("## Ergebnis\n", "## Ergebnis\n1. ") + "\n2. Neu aufgetretene Herdläsion im oberen äußeren Quadranten rechts."
st = r([W], (SCR,), basis=ZWEI)
check("8b zwei Läsionen im Feld: nicht raten, Hinweis", "links. Die" not in st["text"] and "rechts. Die" not in st["text"] and any("ohne erkennbare Läsion" in h for h in st["hinweise"]), (st["text"], st["hinweise"]))
SUS = "Neu aufgetretene Herdläsion im oberen äußeren Quadranten rechts, als suspekt zu werten."
st = r([SUS], (SCR,), basis=FELD + "\nACR: 3\nBIRADS: 4")
check("8b eigener BI-RADS-Wert im Feld bleibt", "BIRADS: 4" in st["text"], st["text"])
st = r([SUS], (SCR,), basis=FELD + "\nACR: B\nBIRADS: 2")
check("8b übernommener BI-RADS-Wert im Feld wird geleert", "BIRADS" not in st["text"], st["text"])

# ---------- 9 kp und abgeschalteter Schalter
alle = [["unauffälliger Befund."], ["die Sonographie bitte rauslöschen"], [D7], [D8, "mit 14 mm x 9 mm"], [D8, W], []]
for n, evs in enumerate(alle):
    for l, vb in (((SCR, SOS), VB), ((SCR,), None)):
        a, b = r(evs, l, vb, kz="kp", ueb="kp"), r(evs, l, vb, kz="kp", ueb="kp", an=False)
        check(f"9 kp zeichengleich {n}{'v' if vb else 'o'}", a is None and b is None or a and b and a["text"] == b["text"] and a.get("hinweise") == b.get("hinweise"), (a, b))
print("ALLES GRÜN" if not fails else f"{fails} FEHLER")
sys.exit(1 if fails else 0)
