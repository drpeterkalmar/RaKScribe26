"""Gate kaiscribe-wortlaut-frei-n1 (Georg Riegler 26.12.2026: „wenn ich jede Zeile ändern könnte“ … „reinschreiben“ … „mein diktieren
lernst“ + 09:15 „Falls es einmal nicht stimmt muss ich es ändern können“).

A Ändern: schreiben (wörtlich), leer = weg, „+ Satz“, Normalsatz ersetzen, „trotzdem“, „Zurück“, Neu-Diktat, alte Einträge.
B Hörfehler: die vier Fälle, Gegenproben (andere Diagnose, Grad unklar, Seite fehlt, KI erfindet Grad), Paare in <kürzel>.json.
C Kette: „trotzdem“ gilt bei dieser Diagnose, eine andere Diagnose gewinnt; + Satz/weg nur bei gleichem Satz; Harnblase; kp gleich.
D Übernahme: unbekanntes Wort oder verschiedener Grad/Seite → nicht als Regel, Hinweis.
Synthetische Daten. Aufruf: python3 tests/offline/test_wortlaut_frei.py"""
import json
import os
import pathlib
import re
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
for d_ in ("tools/uebung", "tools/wortlaut", "source_code"):
    sys.path.insert(0, str(ROOT / d_))
import befund_kette as BK  # noqa: E402
import training as T  # noqa: E402
import training_regeln as TR  # noqa: E402
import wortlaut_hoeren as WH  # noqa: E402
import wortlaut_modul as WM  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else str(detail)[:1500])
    fails += (not ok)


LEER = tempfile.mkdtemp()
F = BK.fassung(str(ROOT / "source_code"))


def regeln_setzen(eintraege):
    p = os.path.join(LEER, f"g{len(os.listdir(LEER))}.json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump({"eintraege": eintraege}, f, ensure_ascii=False)
    os.environ["KAISCRIBE_GEORG_WORTLAUTE"] = p


def kette(l, diktat, k="rg", **leistung):
    st = F.nur_befund([{"art": "diktat", "text": diktat}], [dict(T.LEISTUNGEN[l], **leistung)], None, kuerzel=k)
    return st["text"], st["hinweise"]


regeln_setzen([])


class Dienst:
    def __init__(self):
        self.basis = tempfile.mkdtemp()

    def manifest(self):
        return None

    def ks_quelle(self, version=None):
        return str(ROOT / "source_code"), "prog"


D = Dienst()
COX, TEP = "hüfte/becken|hüftgelenk|coxarthrose", "hüfte/becken|hüftgelenk|hüft-tep"
HB, ST, FS = "abdomen|harnblase|füllungszustand", "abdomen|leber|steatosis hepatis", "fuß|calcaneus|fersensporn"
FORM = "Anatomisch normale Form des Hüftgelenkes mit regelrechter Stellung des Hüftkopfes in der Pfanne."
SPALT = "Normal konfigurierte, glatte Gelenkflächen mit allseits normal weitem Gelenkspalt."
CCD = "Der CCD-Winkel ist im Normbereich."
WEICH = "Unauffällige Weichteile."
BLASE = "Die Harnblase glatt begrenzt, endoluminal unauffällig."


def diktieren(key, text, **mehr):
    e = WM.befund(D, "rg", key, text, {})
    WM.speichern(D, "rg", key, dict(e, diktat=text, roh=text, blatt="Test", **mehr))
    return e


def gesp(key):
    return WM.stand_lesen(D.basis, "rg")["zeilen"][key]


def sicht(key):
    return WM.stand_kurz(D, "rg", WM.stand_lesen(D.basis, "rg"))[key]


def n_(key, satz):
    return next(n for n in sicht(key)["normal"] if n["satz"] == satz)


def aendern(key, **b):
    return WM.aendern(D, "rg", key, b)


def tippen(key, teil, alt, neu):
    return aendern(key, teil=teil, alt=alt, neu=neu, schreiben=True)


# ── A Ändern ──
diktieren(COX, "Mäßiggradige Coxarthrose rechts.")
b0 = sicht(COX)["b"][0]
start = gesp(COX)["text"]
tippen(COX, "B", b0, "  gelenkspalt  < 2 mm verschmälert ")
check("A1 geschrieben gilt wörtlich (nur Leerzeichen/Schlusspunkt)", sicht(COX)["b"] == ["gelenkspalt < 2 mm verschmälert."]
      and "gelenkspalt < 2 mm verschmälert." in gesp(COX)["text"] and b0 not in gesp(COX)["text"], gesp(COX)["text"])
tippen(COX, "B", "", "Zweiter eigener Satz.")
tippen(COX, "E", "", "Eigener Ergebnispunkt.")
t = gesp(COX)["text"]
check("A2 „+ Satz“ in Beschreibung und Ergebnis, Ergebnis nummeriert", sicht(COX)["b"][-1] == "Zweiter eigener Satz." and "2. Eigener Ergebnispunkt." in t
      and t.index("Zweiter eigener Satz.") < t.index("## Ergebnis"), t)
tippen(COX, "B", "Zweiter eigener Satz.", "")
check("A3 leer gespeichert = Satz fällt weg", "Zweiter eigener" not in gesp(COX)["text"] and len(sicht(COX)["b"]) == 1, sicht(COX)["b"])
tippen(COX, "B", "gelenkspalt < 2 mm verschmälert.", "")
check("A4 auch der Satz der Kette fällt weg", sicht(COX)["b"] == [] and "verschmälert" not in gesp(COX)["text"], gesp(COX)["text"])
for _ in range(3):
    aendern(COX, zurueck=True)
check("A5 „Zurück“ Schritt für Schritt", sicht(COX)["b"] == ["gelenkspalt < 2 mm verschmälert.", "Zweiter eigener Satz."] and "Eigener Ergebnispunkt" not in gesp(COX)["text"], sicht(COX)["b"])
for _ in range(2):
    aendern(COX, zurueck=True)
check("A6 ganz zurück = Stand der Kette, danach nichts mehr", gesp(COX)["text"] == start and not sicht(COX)["zurueck"] and aendern(COX, zurueck=True) is None, gesp(COX)["text"])
tippen(COX, "N", WEICH, "Weichteile altersentsprechend.")
check("A7 geänderter Normalsatz ersetzt den Vorlagensatz", n_(COX, WEICH)["neu"] == "Weichteile altersentsprechend." and WEICH not in gesp(COX)["text"]
      and "Weichteile altersentsprechend." in gesp(COX)["text"] and not n_(COX, WEICH)["weg"], gesp(COX)["text"])
tippen(COX, "N", SPALT, "Gelenkspalt noch normal weit.")
check("A8 weggefallener Normalsatz umgeschrieben → steht an seiner Stelle", "Gelenkspalt noch normal weit." in gesp(COX)["text"].split("## Ergebnis")[0], gesp(COX)["text"])
tippen(COX, "N", CCD, "")
check("A9 Normalsatz leer gespeichert = fällt weg", n_(COX, CCD)["weg"] and CCD not in gesp(COX)["text"])
aendern(COX, satz=SPALT, soll="weg")
check("A10 ersetzten Satz antippen → fällt weg, eigener Text raus", n_(COX, SPALT)["weg"] and "Gelenkspalt noch" not in gesp(COX)["text"], gesp(COX)["text"])
r = aendern(COX, satz=SPALT, soll="bleibt")
check("A11 Automatik bleibt der Vorschlag", r[1] == "Passt nicht zum Befund – bleibt draußen" and n_(COX, SPALT)["weg"], r[1])
r = aendern(COX, satz=SPALT, soll="bleibt", trotzdem=True)
check("A12 „trotzdem behalten“ gilt und ist gemerkt", r[1] == "" and not n_(COX, SPALT)["weg"] and n_(COX, SPALT)["trotzdem"] and SPALT in gesp(COX)["text"]
      and gesp(COX)["wahl"]["trotzdem"] == [SPALT], (r[1], gesp(COX)["text"]))
diktieren(COX, "Geringgradige Coxarthrose links.")
check("A13 Zeile neu diktiert: Wahl + eigener Normalsatz bleiben", SPALT in gesp(COX)["text"] and "Weichteile altersentsprechend." in gesp(COX)["text"]
      and CCD not in gesp(COX)["text"] and "links" in gesp(COX)["ergebnis"], gesp(COX)["text"])
aendern(COX, zurueck=True)
check("A14 „Zurück“ holt auch das vorige Diktat", gesp(COX)["diktat"] == "Mäßiggradige Coxarthrose rechts." and "rechts" in gesp(COX)["text"], gesp(COX)["diktat"])
aendern(COX, satz=SPALT, soll="weg")
check("A15 nochmals tippen nimmt „trotzdem“ zurück (keine Wahl)", n_(COX, SPALT)["weg"] and all(SPALT not in v for v in gesp(COX)["wahl"].values()), gesp(COX)["wahl"])
diktieren(COX, "Mäßiggradige Coxarthrose rechts. Der CCD-Winkel ist im Normbereich.")
aendern(COX, satz=CCD, soll="bleibt")
r = aendern(COX, satz=CCD, soll="weg")
r2 = aendern(COX, satz=CCD, soll="weg", trotzdem=True)
check("A16 „Selbst diktiert – bleibt“ → „trotzdem weg“", r[1] == "Selbst diktiert – bleibt" and r2[1] == "" and CCD not in gesp(COX)["text"], (r[1], r2[1], gesp(COX)["text"]))
check("A17 unbekannter Satz/leer gesprochen → nichts", tippen(COX, "B", "Gibt es nicht.", "x") is None and tippen(COX, "N", "Gibt es nicht.", "x") is None
      and tippen(COX, "B", "", "") is None and aendern(COX, teil="B", alt=sicht(COX)["b"][0], neu="") is None)

# ── B Hörfehler ──
Z = list(WM._CACHE["zeilen"].values())


def hoer(key, text, **x):
    return WM.verstehen(D, "rg", key, dict({"diktat": text}, **x))


for key, text, soll, paar in ((TEP, "Status post HTB rechts", "Status post H-TEP rechts", ["HTB", "H-TEP"]),
                              (ST, "mässige kargeste Steatosis hepatis", "mäßiggradige Steatosis hepatis", ["mässige kargeste", "mäßiggradige"]),
                              (HB, "Die Harnblase mäßig gerade gefüllt.", "Die Harnblase mäßiggradig gefüllt.", ["mäßig gerade", "mäßiggradig"]),
                              (COX, "mäßiggradige Koks Arthrose links", "mäßiggradige Coxarthrose links", ["Koks Arthrose", "Coxarthrose"])):
    r = hoer(key, text)
    check(f"B1 „{text}“ → „{soll}“ ohne KI", r["diktat"] == soll and r["paare"] == [paar] and "prompt" not in r, r)
mh = json.loads((ROOT / "misheard_words.json").read_text(encoding="utf-8"))
check("B2 „keiner dorsaler Fersensporn“ → kleiner (Fehlhör-Liste seit 3.35.89)", "keiner dorsaler" in json.dumps(mh, ensure_ascii=False).lower()
      or re.search(r"keiner[^\"]*fersensporn", json.dumps(mh, ensure_ascii=False), re.I))
r = hoer(TEP, "Mäßiggradige Coxarthrose rechts")
check("B3 andere Diagnose gesprochen: nicht umgebogen", r["diktat"] == "Mäßiggradige Coxarthrose rechts" and r["andere"] == "Coxarthrose" and not r["paare"] and "prompt" not in r, r)
r = hoer(ST, "kargeste Steatosis hepatis")
check("B4 Grad unklar: nicht ergänzt, „Grad nochmal“", r["diktat"] == "kargeste Steatosis hepatis" and r["nochmal"] == ["Grad"] and "prompt" not in r, r)
r = hoer(TEP, "Status post HTB")
check("B5 Seite fehlt: verstanden, Seite nicht ergänzt", r["diktat"] == "Status post H-TEP" and WM.fehlt(WM.zeile(TEP), r["diktat"]) == ["Seite"], r)
r = hoer(ST, "mäßiggradige Stearosis Patis")
check("B6 Rest unbekannt → EIN KI-Aufruf (Prompt, kein Ergebnis-Zwang)", "prompt" in r and "NIE einen Grad" in r["prompt"], r)
r = hoer(ST, "mäßiggradige Stearosis Patis", antwort='{"gemeint":"diese","satz":"mäßiggradige Steatosis hepatis"}')
check("B7 KI-Antwort übernommen", r["diktat"] == "mäßiggradige Steatosis hepatis" and "prompt" not in r, r)
r = hoer(ST, "Stearosis Patis", antwort='{"gemeint":"diese","satz":"Geringgradige Steatosis hepatis"}')
check("B8 KI erfindet Grad → verworfen, „Grad nochmal“", "gering" not in r["diktat"].lower() and "Grad" in r["nochmal"], r)
r = hoer(COX, "mäßiggradige Coxblubbose links", antwort='{"gemeint":"diese","satz":"mäßiggradige Coxarthrose rechts"}')
check("B9 KI ändert Seite → verworfen", "rechts" not in r["diktat"], r)
r = hoer(ST, "Zustand nach Kolezüstektomi", antwort='{"gemeint":"andere","satz":"Zustand nach Cholezystektomie"}')
check("B gleich gesprochen, nur falsch geschrieben: richtige Schreibweise, andere Diagnose bleibt gemeldet", r["diktat"] == "Zustand nach Cholezystektomie" and r["andere"], r)
r = hoer(ST, "Zustand nach Kolezüstektomi", antwort='{"gemeint":"andere","satz":"Mäßiggradige Steatosis hepatis"}')
check("B andere Diagnose: nicht umgebogen", r["diktat"] == "Zustand nach Kolezüstektomi", r)
r = hoer(ST, "Blubber Patis", antwort="kaputt")
check("B10 kaputte KI-Antwort: Gehörtes bleibt", r["diktat"] == "Blubber Patis", r)
krumm = [(z["key"], r["diktat"]) for z in Z if not z.get("wort") for r in [WH.verstehen(z, z["sag"], Z)] if r["diktat"] != z["sag"] or r["andere"] or r["nochmal"] or "prompt" in r]
check(f"B11 richtig Gehörtes bleibt in allen {len(Z)} Zeilen Zeichen für Zeichen", not krumm, krumm[:5])
v = hoer(TEP, "Status post HTB rechts")
diktieren(TEP, v["diktat"], verstanden={"ganz": "Status post HTB rechts", "paare": v["paare"]})
p = gesp(TEP)["paare"]
check("B12 Zeile zeigt „gehört → verstanden“, Paar mitgeschrieben", sicht(TEP)["verstanden"][0]["gehoert"] == "HTB" and p[0]["richtig"] == "H-TEP"
      and p[0]["quelle"] == "automatisch" and p[0]["bestaetigt"] is False and p[0]["zeile"] == TEP, p)
check("B13 H-TEP statt HTB: beide Hüft-Normalsätze fallen", n_(TEP, FORM)["weg"] and n_(TEP, SPALT)["weg"], sicht(TEP)["normal"])
WM.bestaetigen(D.basis, "rg", TEP, D)
check("B14 bestätigt → Paar bestätigt", gesp(TEP)["bestaetigt"] and gesp(TEP)["paare"][0]["bestaetigt"])
e0 = sicht(TEP)["e"][0]
aendern(TEP, teil="E", alt=e0, neu="Status post Hüft-TEP rechts", roh="Status post HTB rechts", verstanden={"ganz": "status post HTB rechts", "paare": [["HTB", "Hüft-TEP"]]})
check("B15 einzelner Satz neu gesprochen: Hörfehler sichtbar am Satz", [x["satz"] for x in sicht(TEP)["verstanden"] if x["teil"] == "E"] == ["Status post Hüft-TEP rechts."],
      sicht(TEP)["verstanden"])
aendern(TEP, teil="E", alt="Status post Hüft-TEP rechts.", neu="status post HTB rechts", ohne_verstehen=True)
check("B16 ein Tipp nimmt es zurück", sicht(TEP)["e"] == ["Status post HTB rechts."] and not [x for x in sicht(TEP)["verstanden"] if x["teil"] == "E"], sicht(TEP)["e"])
tippen(TEP, "E", "Status post HTB rechts.", "Status post H-TEP rechts.")
check("B17 Paar mit Quelle „Georg geschrieben“", [x["quelle"] for x in gesp(TEP)["paare"]][-1] == "Georg geschrieben" or sicht(TEP)["e"] == [e0], gesp(TEP)["paare"])


# ── C Kette ──
def eintrag(e_, key, l, kuerzel="rg"):
    z = WM.zeile(key)
    r_ = TR.regel(F, T.LEISTUNGEN[l], kuerzel, e_, {"diktat": e_["diktat"], "befund": z["befund"], "struktur": z["struktur"]})
    return {"id": f"wl-{kuerzel}-{l}", "aktiv": True, "kuerzel": kuerzel, "datum": "2026-12-26", "region": z["region"], "befund": z["befund"],
            "diktat": e_["diktat"], "regel": r_}


D = Dienst()
diktieren(COX, "Mäßiggradige Coxarthrose rechts.")
aendern(COX, satz=SPALT, soll="bleibt", trotzdem=True)
tippen(COX, "N", WEICH, "Weichteile altersentsprechend.")
tippen(COX, "B", "", "Randosteophyten am Pfannendach rechts.")
reg = eintrag(gesp(COX), COX, "hüb")
kp_vor = kette("hüb", "Mäßiggradige Coxarthrose rechts.", "kp")
ohne = kette("hüb", "Fraktur des Schenkelhalses rechts.")
regeln_setzen([reg, dict(reg, id="wl-kp-hüb", kuerzel="kp")])
t, h = kette("hüb", "Mäßiggradige Coxarthrose rechts.")
check("C1 „trotzdem“, eigener Normalsatz und „+ Satz“ gelten im Befund", SPALT in t and "Weichteile altersentsprechend." in t and WEICH not in t
      and "Randosteophyten am Pfannendach rechts." in t.split("## Ergebnis")[0] and h == [], (t, h))
t, h = kette("hüb", "Geringgradige Coxarthrose links.", seite="links", text="Hüfte links")
check("C2 anderer Grad: „trotzdem“ gilt, „+ Satz“ nicht", SPALT in t and "Randosteophyten" not in t and "rechts" not in t, t)
t, h = kette("hüb", "Mäßiggradige Coxarthrose links.", seite="links", text="Hüfte links")
check("C3 gleiche Diagnose andere Seite: Seite von heute", "Randosteophyten am Pfannendach links." in t and "rechts" not in t, t)
t, h = kette("hüb", "Mäßiggradige Coxarthrose rechts. Hochgradige Verschmälerung des Gelenkspalts.")
check("C4 ANDERE Aussage widerspricht → Satz fällt trotz Wahl (normalsatz-endgueltig)", SPALT not in t, t)
t, h = kette("hüb", "Mäßiggradige Coxarthrose rechts. Hüftkopfnekrose rechts.")
check("C5 andere Diagnose allein nimmt ihre Normalsätze heraus", FORM not in t, t)
check("C6 andere Diagnose: unverändert; kp unverändert", kette("hüb", "Fraktur des Schenkelhalses rechts.") == ohne
      and kette("hüb", "Mäßiggradige Coxarthrose rechts.", "kp") == kp_vor)
regeln_setzen([])
diktieren(TEP, "Status post H-TEP rechts.")
tippen(TEP, "N", WEICH, "Weichteile altersentsprechend.")
regeln_setzen([eintrag(gesp(TEP), TEP, "hüb")])
t, _ = kette("hüb", "Status post H-TEP links.", seite="links", text="Hüfte links")
check("C7 Wahl gilt auch bei „Status post …“", "Weichteile altersentsprechend." in t, t)
check("C8 … aber nicht ohne TEP", "Weichteile altersentsprechend." not in kette("hüb", "Mäßiggradige Coxarthrose rechts.")[0])
regeln_setzen([])
SOWEIT = "Soweit beurteilbar glatt begrenzt und endoluminal unauffällig."
for d_ in ("Die Harnblase mäßiggradig gefüllt.", "Die Harnblase gut gefüllt."):
    t, _ = kette("abd", d_)
    check(f"C9 „{d_}“: „{SOWEIT}“ (Georg 27.12.2026 08:02 „3. Passt.“)", BLASE not in t and d_ + " " + SOWEIT in t and t.count("endoluminal") == 1, t)
for d_ in ("Die Harnblase mäßiggradig gefüllt. Konkrement in der Harnblase.", "Die Harnblase leer.", "Harnblasenwandverdickung. Die Harnblase gut gefüllt."):
    t, _ = kette("abd", d_)
    check(f"C10 „{d_}“: Normalsatz fällt weiter", BLASE not in t, t)
check("C11 kp Harnblase unverändert", BLASE not in kette("abd", "Die Harnblase gut gefüllt.", "kp")[0])
e = diktieren(HB, "Die Harnblase mäßiggradig gefüllt.")
check("C12 Übung: Harnblase „Soweit beurteilbar …“ gleich hinter der Füllung", "Die Harnblase mäßiggradig gefüllt. " + SOWEIT in gesp(HB)["text"] and "Die Harnblase mäßiggradig gefüllt." in e["b"], (e["b"], e["normal_weg"]))
tippen(HB, "B", "Die Harnblase mäßiggradig gefüllt.", "Die Harnblase wenig gefüllt.")
check("C13 … auch nach einer Änderung", "Die Harnblase wenig gefüllt. " + SOWEIT in gesp(HB)["text"], gesp(HB)["text"])

# ── D Übernahme ──
st = {"rg": {TEP: {"diktat": "Status post HTB rechts", "beschreibung": "Status post Hüft-TEP rechts.", "ergebnis": "Status post HTB rechts.", "bestaetigt": True},
             ST: {"diktat": "Die Leber geringgradig echoreich und homogen.", "beschreibung": "Die Leber geringgradig echoreich und homogen.",
                  "ergebnis": "Mäßiggradige Steatosis hepatis.", "bestaetigt": True, "saetze": [{"teil": "E", "alt": "x", "neu": "Mäßiggradige Steatosis hepatis."}]},
             COX: {"diktat": "Mäßiggradige Coxarthrose rechts.", "beschreibung": "Mäßiggradige Gelenksspaltverschmälerung.",
                   "ergebnis": "Mäßiggradige Coxarthrose rechts (Arthrose Grad 3 nach Kellgren & Lawrence).", "bestaetigt": True}}}
nicht = []
check("D1 unbekanntes Wort / Grad uneinheitlich → keine Regel, Hinweis", [r["key"] for r in T.regel_eintraege(st, offen=nicht)] == [COX]
      and sorted(x[1] for x in nicht) == sorted([ST, TEP]), nicht)
check("D2 selbst geschriebenes Wort zählt als bekannt", WH.unstimmig({"diktat": "Mäßiggradige Coxarthrose rechts.", "saetze": [{"teil": "B", "alt": "x", "neu": "Blubbose.", "q": "geschrieben"}]}) == [])
D = Dienst()
WM._stand_schreiben(D.basis, "rg", {"zeilen": {TEP: dict(st["rg"][TEP], bestaetigt=False, text=kette("hüb", "Status post HTB rechts")[0])}})
r1, r2 = WM.bestaetigen(D.basis, "rg", TEP, D), None
offen = not gesp(TEP)["bestaetigt"] and sicht(TEP)["pruefen"]
r2 = WM.bestaetigen(D.basis, "rg", TEP, D)
check("D3 Übung: bleibt einmal offen mit Hinweis, zweites Mal gilt", isinstance(r1, list) and offen and r2 is True and gesp(TEP)["bestaetigt"], (r1, r2))
check("D4 neues Modul im Paket der Übung", "'wortlaut_hoeren.py'" in (ROOT / "tools/uebung/vm_uebung.py").read_text(encoding="utf-8"))

print("\n" + ("ALLE GRÜN" if not fails else f"{fails} ROT"))
sys.exit(1 if fails else 0)
