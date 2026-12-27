"""Gate kaiscribe-wortlaut-zusammenfassen-n1 (Georg Riegler 27.12.2026 18:47–19:26): eine Zeile je Diagnose, Grad/Seite, weitere
Beschreibungen, Kommentar an Hermes, bestätigte Texte in jedem Weg, einmalige Richtigstellung. Nur rg, kp und Ordi unverändert.
Synthetische Eingaben. Aufruf: python3 tests/offline/test_wortlaut_zusammenfassen.py"""
import copy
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
import wortlaut_modul as WM  # noqa: E402
import wortlaut_texte as WT  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else str(detail)[:1200])
    fails += (not ok)


F = BK.fassung(str(ROOT / "source_code"))


class Dienst:
    def __init__(self):
        self.basis = tempfile.mkdtemp()

    def manifest(self):
        return None

    def ks_quelle(self, version=None):
        return str(ROOT / "source_code"), "prog"


D = Dienst()
WM.liste()
LF, LS, HF = "lws|facettengelenke|facettengelenksarthrose", "lws|facettengelenke|spondylarthrose", "hws|facettengelenke|arthrose"
OS, HU, PU, SD, SP = ("lws|bandscheibenfach|osteochondrose", "hws|uncovertebralgelenke|arthrose", "hüfte/becken|symphyse|osteochondrose",
                      "hüfte/becken|symphyse|degenerative veränderungen", "lws|wirbelkörper|spondylose")
ER, SB, IN, SK = "knie|kniegelenk|gelenkserguss", "lws|sacrum|spina bifida occulta", "thorax|lunge|infiltrat", "lws|wirbelsäule|skoliose"


def zeile(b, e, zeit, **mehr):
    return dict({"b": [b], "e": [e], "bestaetigt": True, "verlauf": [{}], "zeit": zeit}, **mehr)


# Stand, wie ihn die Fassung davor gespeichert hat (mit den Fehlern, die der Auftrag nennt)
KW = "<Grad> Gelenkspaltverschmälerung der <Grad> Wirbelgelenke <Höhe> mit {}subchondraler Sklerosierung und Hypertrophie der Gelenksfortsätze."
ALT = {"zeilen": {SK: {"bestaetigt": True, "diktat": "flachbogige linkskonvexe Skoliose", "beschreibung": "Flachbogige linkskonvexe Seitausbiegung.",
                       "ergebnis": "Flachbogige linkskonvexe Skoliose.", "zeit": "2026-12-26T10:00:00"}},
       "texte": {
    LS: zeile(KW.format(""), "<Grad> Spondylarthrosen <Höhe>.", "2026-12-27T18:34:25"),
    LF: zeile(KW.format(""), "<Grad> Facettengelenksarthrosen <Höhe>.", "2026-12-27T18:35:53"),
    HF: zeile(KW.format("vermehrter "), "<Grad> Spondylarthrose <Höhe>.", "2026-12-27T18:41:28"),
    OS: zeile("<Grad> Verschmälerung des Intervertebralraums <Höhe> mit vermehrter Sklerosierung und Unschärfe der Deck- und Grundplatten.",
              "<Grad> Osteochondrose und Discopathie <Höhe>.", "2026-12-27T18:33:00"),
    HU: zeile("<Grad> uncovertebrale Gelenksarthrose <Höhe>.", "<Grad> Unkovertebralgelenksarthrose <Höhe>.", "2026-12-27T18:44:01"),
    PU: zeile("<Grad> Vermehrte Sklerosierung der angrenzenden Knochenkonturen mit unregelmäßiger ossärer Berandung am Symphsenspalt.",
              "<Grad> Osteochondrosis pubis.", "2026-12-27T18:40:33"),
    SD: zeile("<Grad> degenerative Veränderungen des Symphysenspalts.", "<Grad> degenerative Veränderungen der Symphyse.", "2026-12-27T18:41:45",
              wahl={"bleibt": [WT._SYM]}, regel={"untersuchung": "beckenuebersicht stehend", "kern": ["degenerativ", "veraenderung", "symfys"], "bleibt": [WT._SYM], "weg": [], "saetze": []}),
    SP: zeile("Spondylophyten an den Wirbelkörperkanten <Höhe>.", "<Grad> Spondylose <Höhe>.", "2026-12-27T18:30:21"),
    ER: zeile("<Grad> Gelenkerguss im Recessus suprapatellaris.", "<Grad> Gelenkerguss im Kniegelenk <Seite>.", "2026-12-27T18:36:12")}}
P = os.path.join(D.basis, "wortlaut", "rg.json")


def ablegen(d):
    os.makedirs(os.path.dirname(P), exist_ok=True)
    with open(P, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False)
    os.utime(P, ns=(ablegen.n, ablegen.n))
    ablegen.n += 10 ** 9


ablegen.n = 10 ** 18
ablegen(ALT)


def stand():
    return WM.stand_lesen(D.basis, "rg")


def text(key, **b):
    r = WM._text(D, "rg", key, b)
    os.utime(P, ns=(ablegen.n, ablegen.n))
    ablegen.n += 10 ** 9
    return r


def einzel(t, l="lws", leist=None, k="rg", mit=True, **kw):
    return F.nur_befund([{"art": "diktat", "text": t}], [dict(leist or T.LEISTUNGEN[l])], None, kuerzel=k, texte=WM.befund_quelle(D.basis, "rg") if mit else None, **kw)["text"]


def ganz(t, sagt, leist):
    """Ganzes Diktat (Übung) mit einer KI, die nur die Diagnosen wiederholt: die bestätigten Texte setzt der Code ein."""
    ant, st = {}, {}
    for _ in range(4):
        st = F.nur_befund([{"art": "diktat", "text": t}], [dict(leist)], None, kuerzel="rg", texte=WM.befund_quelle(D.basis, "rg"), uebung="rg", antworten=ant)
        if not st.get("prompts"):
            break
        for p in st["prompts"]:
            ab = p["prompt"][p["prompt"].rindex("<abschnitt>"):p["prompt"].rindex("</abschnitt>")]
            aus = {}
            for m in re.finditer(r"\[([A-Z])\] [^\n]*\nBefund:\n(.*?)\nErgebnis:", ab, re.S):
                nr = [int(x) for x in re.findall(r"(?m)^(\d+) \(", m.group(2))]
                aus[m.group(1)] = {"befund": nr[:-1] + list(sagt) + nr[-1:], "ergebnis": list(sagt)}
            ant[p["id"]] = json.dumps({"abschnitte": aus, "gehoert": [], "pruefen": []}, ensure_ascii=False)
    return st["text"]


norm = lambda s: re.sub(r"\W+", " ", s).lower().strip()  # noqa: E731
befund = lambda t: norm(t.split("## Ergebnis")[0])  # noqa: E731
ergebnis = lambda t: t.split("## Ergebnis")[-1]  # noqa: E731

# ── Richtigstellung ──
s = stand()["texte"]
GUT = "<Grad> Gelenkspaltverschmälerung der kleinen Wirbelgelenke <Höhe> mit subchondraler Sklerosierung und Hypertrophie der Gelenksfortsätze."
check("A1/B2 „kleinen“ wieder da, ohne „vermehrter“", all(s[k]["b"] == [GUT] for k in (LS, LF, HF)), s[HF])
check("A2/A4 Osteochondrosis pubis: „vermehrte“, „Symphysenspalt“", s[PU]["b"][0].startswith("<Grad> vermehrte") and "Symphysenspalt" in s[PU]["b"][0])
check("A3 Unkovertebralarthrose", s[HU]["b"] == ["<Grad> Randosteophyten der Unkovertebralgelenke <Höhe>."] and s[HU]["e"] == ALT["texte"][HU]["e"])
check("A5 Symphyse: Normalsatz ersetzt", s[SD]["nsatz"] == {WT._SYM: WT._SYM_N} and "wahl" not in s[SD] and s[SD]["regel"]["saetze"][0]["neu"] == WT._SYM_N)
check("Gelenkerguss: neuer Satz, alter im Verlauf", s[ER]["b"] == [WT.ERGUSS_SATZ] and s[ER]["verlauf"][-1]["b"] == ALT["texte"][ER]["b"])
check("Spina bifida occulta und Infiltrat stehen als bestätigt da", s[SB]["b"] == [WT.SPINA] and s[IN]["bestaetigt"])
check("übrige Einträge unverändert", s[OS] == ALT["texte"][OS] and s[SP] == ALT["texte"][SP] and stand()["zeilen"] == ALT["zeilen"])
check("Datei wird beim Lesen nicht angefasst", json.load(open(P, encoding="utf-8")) == ALT)
d = stand()
d["texte"][HU]["b"] = ["<Grad> uncovertebrale Gelenksarthrose <Höhe>."]
check("nur einmal: was er danach selbst schreibt, bleibt", not WT.richtigstellen(d) and d["texte"][HU]["b"] == ["<Grad> uncovertebrale Gelenksarthrose <Höhe>."])
for t, soll in (("Mäßiggradige Arthrose der kleinen Wirbelgelenke.", "<Grad> Arthrose der kleinen Wirbelgelenke."), ("Kleine, spitze Knochenausziehungen.", "Kleine, spitze Knochenausziehungen."),
                ("Große, teils überbrückende Spondylophyten.", "Große, teils überbrückende Spondylophyten."), ("Kleiner Patellasporn.", "<Grad> Patellasporn."),
                ("Leber mit vereinzelten kleinen Zysten.", "Leber mit vereinzelten kleinen Zysten.")):
    check(f"A1 Grad oder fester Ausdruck: {t}", WT._bt().vorlage_aus(t) == soll, WT._bt().vorlage_aus(t))

# ── eine Zeile je Diagnose ──
a = WT.fuer_browser(stand())
t = a["texte"][LS]
check("B1 Facettengelenke stehen einmal, für alle vier Untersuchungen", LS in a["reihe"] and not {LF, HF} & set(a["reihe"]) and set(t["reg"]) == {"HWS", "BWS", "LWS", "Wirbelsäule gesamt"}, t.get("reg"))
check("B1 Normalsätze je Untersuchung", len(t["nn"]) == 4 and {x[1].split("|")[0] for x in t["nn"]} == {"lws", "hws", "bws", "wirbelsäule gesamt"})
check("B6 Häufigkeit = Summe der Zeilen", t["anzahl"] == sum(WT._zahl_n(WM.zeile(k)) for k in WT.gruppe(stand(), LS)["keys"]))
check("B6 Erledigtes bleibt erledigt", all(a["texte"][WT.gruppe(stand(), k)["key"]]["bestaetigt"] for k in list(ALT["texte"]) + [SK]))
check("B4 verschiedene Gelenke nie gemischt", all(len({WM.zeile(k)["befund"].lower() for k in g["keys"]}) <= 5 and not (
    {"Kniegelenk", "Hüftgelenk"} <= {WM.zeile(k)["struktur"] for k in g["keys"]}) for g in WT.haupt(stand())))
check("B5 kein Widerspruch in diesem Stand", WT.konflikte(stand()) == [])
d = stand()
d["texte"][HF]["b"] = ["Ganz andere Beschreibung der HWS <Höhe>."]
d["texte"][HF]["zeit"] = "2026-12-27T17:00:00"
check("B5 inhaltlich verschieden Bestätigtes bleibt getrennt", WT.konflikte(d) == [HF] and WT.text(d, LS)["b"] == [GUT] and WT.text(d, HF)["b"] == ["Ganz andere Beschreibung der HWS <Höhe>."])
for l, s_, soll in (("bws", "Spondylarthrosen Th7/Th8.", "Spondylarthrosen Th7/Th8."), ("hws", "Mäßiggradige Facettengelenksarthrose C5/C6.", "Mäßiggradige Facettengelenksarthrose C5/C6.")):
    r = einzel(s_, l)
    check(f"B2 {l}: Beschreibung gilt, im Ergebnis der diktierte Name", "kleinen wirbelgelenke" in befund(r) and "hypertrophie der gelenksfortsätze" in befund(r) and soll in ergebnis(r), r)
r = einzel("Unkovertebralarthrose und Spondylarthrose C5/C6.", "hws")
check("B3 Kombination aus Einzelsätzen, kein Normalsatz dagegen", "Randosteophyten der Unkovertebralgelenke C5/C6. Gelenkspaltverschmälerung der kleinen Wirbelgelenke C5/C6" in r
      and "Unkovertebralgelenke sind ohne" not in r, r)

# ── alle bestätigten Zeilen ──: einzeln und im ganzen Diktat
d, q = stand(), WM.befund_quelle(D.basis, "rg")
alle = sorted({k for k in WT.daten()["zeilen"] if (WT._eigen(d, k) or {}).get("ok")})
schlecht = []
for k in alle:
    z, tx = WM.zeile(k), WT.text(d, k)
    if tx.get("kl"):
        continue
    L, sag = WM.liste()["leistungen"][z["l"]], z["sag"].rstrip(".")
    titel = WM.geruest_text(D, "rg", z).split("\n")[0][3:]
    with F._eingesetzt():
        import befund_texte as bt  # noqa: E402
        import satz_bibliothek as sb  # noqa: E402
        bt.QUELLE.set(q)
        r = sb.klassifikation(sag, titel)
        bt.QUELLE.set(None)
    w1, w2 = einzel(sag + ".", leist=L), ganz(sag + ".", [sag + "."], L)
    if not r or any(norm(r["befund"]) not in befund(x) for x in (w1, w2)):
        schlecht.append((k, r and r["befund"], w1, w2))
check(f"alle bestätigten Zeilen ({len(alle)}) greifen einzeln und im ganzen Diktat", not schlecht and len(alle) >= 12, schlecht[:2])
RH1 = "Mäßiggradige Facettengelenksarthrose L3 L4, geringgradige Osteochondrose L5 S1, Spina bifida occulta S1."
for name, r in (("einzeln", einzel(RH1)), ("ganzes Diktat", ganz(RH1, ["Mäßiggradige Facettengelenksarthrose L3/L4.", "Geringgradige Osteochondrose L5/S1.", "Spina bifida occulta S1."], T.LEISTUNGEN["lws"]))):
    check(f"RH1 {name}: alle drei Beschreibungen", all(x in r for x in ("kleinen Wirbelgelenke L3/L4", "L5/S1 mit vermehrter Sklerosierung und Unschärfe", "Mediane Spaltbildung im Bereich des Processus spinosus S1"))
          and "3. Spina bifida occulta S1." in ergebnis(r), r)
check("Aufzählung ohne eigene Beschreibung bleibt ein Satz", einzel("Zarte Narbe, fragliche Verdichtung.", "thorax") == einzel("Zarte Narbe, fragliche Verdichtung.", "thorax", mit=False))
p = F.nur_befund([{"art": "diktat", "text": RH1}], [dict(T.LEISTUNGEN["lws"])], None, kuerzel="rg", texte=q, uebung="rg", antworten={})["prompts"][0]["prompt"]
check("KI-Auftrag: bestätigter Wortlaut statt des alten", "Osteochondrose (bestätigt): Befundtext „<Grad> Verschmälerung" in p and "Befundtext „<Grad> Osteochondrose und Discopathie <Höhe>.“" not in p)
check("kp: keine Quelle, Text gleich", WM.befund_quelle(D.basis, "kp") is None)

# ── Grad, Seite, weitere Beschreibungen, Zurück ──
vor = copy.deepcopy(WT.text(stand(), OS))
j = text(OS, was="satz", teil="B", grad="gering", alt=vor["b"][0], neu="Diskrete Verschmälerung des Intervertebralraums <Höhe>", schreiben=True)
check("C4 eigener Satz für „gering“, allgemeiner bleibt", j["text"]["stufen"] == {"gering": ["Diskrete Verschmälerung des Intervertebralraums <Höhe>."]} and j["text"]["b"] == vor["b"], j)
check("C4 gilt nur für diesen Grad", "Diskrete Verschmälerung des Intervertebralraums C5/C6." in einzel("Geringgradige Osteochondrose C5/C6.", "hws")
      and "Mäßiggradige Verschmälerung des Intervertebralraums L4/L5 mit vermehrter" in einzel("Mäßiggradige Osteochondrose L4/L5."), einzel("Geringgradige Osteochondrose C5/C6.", "hws"))
v = WT.vorschau(stand(), "hüfte/becken|isg|si-gelenksarthrose", "mäßig", "links")
check("C5 Vorschau mit Grad und Seite", "Mäßiggradige" in v["b"][0] and "links" in v["b"][0] and "<" not in v["b"][0] + v["e"][0], v)
r = einzel("Osteochondrose L4/L5.")
check("C6 Knöpfe wirken nie auf den Befund", "gradig" not in befund(r) and "Diskrete" not in r, r)
j = text(OS, was="beschreibung", saetze=["<Grad> Verschmälerung des Intervertebralraums <Höhe>."])
check("C2 weitere Beschreibung ersetzt, Ergebnis bleibt", j["text"]["b"] == ["<Grad> Verschmälerung des Intervertebralraums <Höhe>."] and j["text"]["e"] == vor["e"], j)
check("C2 unbekannter Text wird nicht angenommen", text(OS, was="beschreibung", saetze=["Erfundener Satz."]) is None)
for _ in range(2):
    j = text(OS, was="zurueck")
check("„Zurück“ stellt alles wieder her", j["text"]["b"] == vor["b"] and "stufen" not in j["text"], j["text"])
n1 = WT._DORN[0]
j = text(LS, was="normal", satz=n1, fuer=LS)
check("Normalsatz nur in dieser Untersuchung, unter jedem Namen", n1 not in einzel("Facettengelenksarthrose L4/L5.") and [x[1] for x in j["text"]["nn"][0][2] if x[0] == n1] == [True]
      and stand()["texte"][HF].get("wahl") is None, j["text"]["nn"][0])
text(LS, was="zurueck")
check("„Zurück“ auch über mehrere Zeilen der Gruppe", stand()["texte"][LF].get("wahl") is None and stand()["texte"][LS]["b"] == [GUT])

# ── Kommentar an Hermes ──
vq = json.dumps({x: WM.befund_quelle(D.basis, "rg")[x] for x in ("texte", "regeln", "hoerfehler")}, sort_keys=True)
j = text(LF, was="kommentar", text="Bitte  kürzer: Randosteophyten weglassen.")
k = j["text"]["kommentare"][0]
check("C1 Kommentar steht an der gemeinsamen Zeile", stand()["kommentare"] == {LS: [k]} and k["text"] == "Bitte kürzer: Randosteophyten weglassen.", stand()["kommentare"])
check("C1 nie im Befund, nie Regel, nie Aussprache", json.dumps({x: WM.befund_quelle(D.basis, "rg")[x] for x in ("texte", "regeln", "hoerfehler")}, sort_keys=True) == vq
      and not {"hoerfehler", "woerter", "aussprache"} & set(stand()))
os.makedirs(os.path.join(D.basis, "wortlaut", "eingang"), exist_ok=True)
with open(os.path.join(D.basis, "wortlaut", "eingang", "rg-1.json"), "w", encoding="utf-8") as f:
    json.dump({"antworten": [{"id": k["id"], "antwort": "Kürzer geht so:", "zeit": "2026-12-28T06:00:00", "vorschlag": ["Kurzer Satz <Höhe>"]}, {"id": "fremd", "antwort": "x"}]}, f)
check("D Antwort über den Dienst eingetragen, Datei weg", WM.eingang(D, "rg") == 1 and not os.listdir(os.path.join(D.basis, "wortlaut", "eingang")))
t = WT.text(stand(), LS)
check("D Vorschlag steht darunter, gilt aber noch nicht", t["kommentare"][0]["vorschlag"] == ["Kurzer Satz <Höhe>."] and t["b"] == [GUT])
j = text(LS, was="vorschlag", id=k["id"])
check("D erst „Passt“ übernimmt ihn", j["text"]["b"] == ["Kurzer Satz <Höhe>."] and j["text"]["kommentare"][0]["angenommen"])
check("D zweites „Passt“ tut nichts", text(LS, was="vorschlag", id=k["id"]) is None)
text(LS, was="zurueck")
j = text(LS, was="kommentar_weg", id=k["id"])
check("Kommentar löschen", "kommentare" not in j["text"] and stand()["kommentare"] == {} and j["text"]["b"] == [GUT], j["text"].get("kommentare"))
check("ungültige Eingaben abgelehnt", text(LS, was="kommentar", text=" ") is None and text(LS, was="vorschlag", id="x") is None and text(LS, was="satz", teil="B", grad="riesig", alt="", neu="A") is None)

# ── Infiltrat ──
bt = WT._bt()
for t, soll in (("Infiltrat", ("", [], False)), ("pneumonisches Infiltrat im rechten Mittellappen", ("im rechten Mittellappen", ["pneumonisches"], False)), ("Infiltrate beidseits basal", ("beidseits basal", [], True))):
    i = bt._inf_zerlegen(t)
    check(f"Infiltrat verstanden: {t}", i and (i["ort"], i["adj"], i["mehrzahl"]) == soll, i)
for t in ("Kein Infiltrat", "Infiltrat im linken Unterlappen rückgebildet", "Dystelektase links basal, DD kleines Infiltrat", "Infiltrat oder Narbe rechts", "Zustand nach Infiltrat rechts", "Infiltrat bei Herzschrittmacher"):
    check(f"Infiltrat bleibt wie diktiert: {t}", bt._inf_zerlegen(t) is None, bt._inf_zerlegen(t))
lk = {z["key"]: z for b in WM.liste()["blaetter"] for z in b["zeilen"] if z.get("zusatz")}
check("Neubau der Liste behält die bestellten Zeilen", set(lk) == {IN, "knie|kniegelenk|lipohämarthros"} and {z["key"] for v in T.zusatz_zeilen().values() for z in v} == set(lk))
# ── Nachträge 27.12.2026 19:44–19:51 (RH11, RH31): gleiche Namen, Deck-/Grundplatten, Symphyse, Meyerding aus mm ──
d = stand()
BA = "lws|dornfortsätze|nearthrosis interspinosa"
d["texte"][BA] = zeile("Vermehrte Sklerosierung der Processus spinosi mit teilweisem interspinalem Kontakt der Processus spinosi <Höhe>.", "Arthrosis interspinalis Baastrup <Höhe>.", "2026-12-27T18:31:55")
ablegen(d)
for n in ("Morbus Baastrup", "Baastrup", "Baastrup-Phänomen", "Baastrup-Syndrom", "Kissing spine", "Nearthrosis interspinosa", "Arthrosis interspinosa", "Arthrosis interspinalis"):
    for h in (" L1 bis S1", ""):
        r = einzel(n + h + ".")
        check(f"Baastrup: {n}{h}", f"teilweisem interspinalem Kontakt der Processus spinosi{h}. Ansonsten sind die Abgänge" in r and ergebnis(r).strip() == n + h + ".", r)
for t in ("Kein Morbus Baastrup.", "V.a. Morbus Baastrup L4/L5.", "Morbus Baastrup fraglich.", "Zustand nach Morbus Baastrup L4/L5."):
    r = einzel(t)
    check(f"bleibt wie diktiert: {t}", "Kontakt der Processus" not in r and ergebnis(r).strip() in (t, "Regelrechte Darstellung der LWS."), r)
REST = "Ansonsten die kortikalen Randkonturen einschließlich der Grund- und Deckplatten glatt und scharf abgrenzbar."
for l in ("hws", "bws", "lws"):
    for h in ({"hws": "C3 bis C5", "bws": "Th7/Th8", "lws": "L4/L5"}[l],):
        for name, r in (("einzeln", einzel(f"Geringe Osteochondrose {h}.", l)), ("ganzes Diktat", ganz(f"Geringe Osteochondrose {h}.", [f"Geringe Osteochondrose {h}."], T.LEISTUNGEN[l]))):
            check(f"Deck-/Grundplatten {l} {name}", f"Unschärfe der Deck- und Grundplatten. {REST}" in r and "Randkonturen sind einschließlich" not in r, r)
r = einzel("Kein Hinweis auf Osteochondrose.")
check("ohne auffällige Platte bleibt der Normalsatz", "Randkonturen sind einschließlich" in r and REST not in r, r)
r = einzel("Streck-Keilhaltung, geringe Osteochondrose und uncovertebrale Gelenksarthrose C3 bis C5.", "hws")
check("RH31 HWS", "1. Streck-Keilhaltung." in r and "Randosteophyten der Unkovertebralgelenke C3 bis C5." in r and "Normale Lordose" not in r, r)
check("Symphyse: neuer Satz, alter im Verlauf", s[SD]["b"] == [WT.SYM_SATZ] and s[SD]["verlauf"][-1]["b"] == ALT["texte"][SD]["b"], s[SD])
for t, g in (("Mäßiggradige degenerative Veränderungen des Symphysenspalts.", "Mäßiggradig vermehrte"), ("Degenerative Veränderungen der Symphyse.", "Vermehrte"), ("Symphysenspaltveränderungen.", "Vermehrte")):
    r = einzel(t, leist=WM.liste()["leistungen"][WM.zeile(SD)["l"]])
    check(f"Symphyse: {t}", f"Das Iliosakralgelenk regelrecht und normal weit. {g} Sklerosierung der angrenzenden Knochenkonturen" in r and "egenerative Veränderungen der Symphyse." in ergebnis(r) and "Symphysenspalt sind" not in r, r)
for t, g, soll in (("Anterolisthese L5 versus S1 mit 9 mm", "w", "Anterolisthese L5/S1 um 9 mm (Meyerding Grad II)."), ("Anterolisthese L4 gegenüber L5 um 9 mm.", "m", "Anterolisthese L4/L5 um 9 mm (Meyerding Grad I)."),
                   ("Retrolisthese L4/L5 um 9 mm.", "m", "Retrolisthese L4/L5 um 9 mm."), ("Anterolisthese L5/S1 um 9 mm, ohne Meyerding.", "w", "Anterolisthese L5/S1 um 9 mm.")):
    r = einzel(t, uebung="rg", alter=50, geschlecht=g)
    check(f"Meyerding aus mm: {t} ({g})", ergebnis(r).strip() == soll, r)

print("ALLES GRÜN" if not fails else f"{fails} FEHLER")
sys.exit(1 if fails else 0)
