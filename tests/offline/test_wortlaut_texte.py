"""Gate kaiscribe-wortlaut-alle-befunde-n1 (Georg Riegler 26.12.2026): „Alle Befunde“ (nur Text), Aussprache sofort lernen,
bestätigte Texte in beide Richtungen im Übungsdiktat, „Beschreibung übernehmen“ ist ein Befehl. Nur rg, kp unverändert.
Synthetische Daten. Aufruf: python3 tests/offline/test_wortlaut_texte.py"""
import ast
import json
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
SP, LO, HY = "lws|wirbelkörper|spondylose", "lws|wirbelsäule|streckhaltung", "lws|wirbelkörper|osteochondrose"
Z = {k: z for k, z in ((z["key"], z) for b in WM.liste()["blaetter"] for z in b["zeilen"])}


def stand():
    return WM.stand_lesen(D.basis, "rg")


def text(key, **b):
    return WM._text(D, "rg", key, b)


def sprechen(key, t):
    return WM._aussprache(D, "rg", key, {"diktat": t})


def diktat(t, l="lws", k="rg", mit=True, **kw):
    st = F.nur_befund([{"art": "diktat", "text": t}], [dict(T.LEISTUNGEN[l])], None, kuerzel=k,
                      texte=WM.befund_quelle(D.basis, "rg") if mit else None, **kw)
    return st["text"]


def ergebnis(t):
    return re.split(r"Ergebnis:?", t)[-1]


# ── A: Liste ──
a = WT.fuer_browser(stand())
n = [a["texte"][k].get("anzahl", int(re.sub(r"\D", "", str(Z[k].get("n") or "0").split("(")[0]) or 0)) for k in a["reihe"]]
gr = json.loads((ROOT / "tools/uebung/wortlaut_gruppen.json").read_text(encoding="utf-8"))
drin = [x for k in a["reihe"] for x in WT.gruppe(stand(), k)["keys"]]
check("A1 jede Zeile genau einmal (zusammengefasst), Kombinationen nicht mehr eigens", sorted(drin + gr["kombi"]) == sorted(k for k, z in Z.items() if not z.get("wort")), len(drin))
check("A1 absteigend nach Häufigkeit", n == sorted(n, reverse=True), n[:20])
check("A2 jede Zeile hat eine Quelle, Vorschlag markiert", {t["q"] for t in a["texte"].values()} <= {"vorschlag", "lehrbuch", "bibliothek", "bisher", "georg"}
      and any(t["q"] == "vorschlag" for t in a["texte"].values()), {t["q"] for t in a["texte"].values()})
check("A2 nichts ist ohne Georg bestätigt", {k for k in a["reihe"] if a["texte"][k]["bestaetigt"]} == {"lws|sacrum|spina bifida occulta", "knie|kniegelenk|gelenkserguss", "knie|kniegelenk|lipohämarthros", "thorax|lunge|infiltrat"})   # bestellt 27.12.2026 19:07–19:26
s = a["texte"][SP]
check("A4 Spondylose: Beschreibung + Ergebnis, Vorschlag", s["b"] == ["Spondylophyten an den Wirbelkörperkanten <Höhe>."] and s["e"] == ["<Grad> Spondylose <Höhe>."]
      and s["q"] == "vorschlag", s)
check("A5 kein Befehl im Bestand", not any(WT.befehl(x) for t in a["texte"].values() for x in t["b"] + t["e"]))

# ── C: vor „Passt“ gilt nichts, danach beide Richtungen ──
SATZ = "Mäßiggradige Spondylose L4/L5"
vor = diktat(SATZ)
check("C vor „Passt“ gilt der Wortlaut der Wirbelsäule (Georg 26.12.2026)", "Deutliche Spondylophyten an den Wirbelkörperkanten L4/L5." in vor
      and vor == diktat(SATZ, mit=False), vor)
j = text(SP, was="passt")
check("A3 Passt bestätigt", j["text"]["bestaetigt"] and j["meldung"] == "", j)
nach = diktat(SATZ)
check("C Diagnose → Beschreibung dazu", "Deutliche Spondylophyten an den Wirbelkörperkanten L4/L5." in nach and "Mäßiggradige Spondylose L4/L5." in ergebnis(nach), nach)
r = diktat("Mäßiggradige Spondylophytenbildung L4/L5")
check("C Beschreibung → Diagnose ins Ergebnis", "Mäßiggradige Spondylose L4/L5." in ergebnis(r), r)
r = diktat("Hochgradige Spondylophytenbildung L2/L3")
check("C Grad und Höhe nur aus dem Diktat", "Hochgradige Spondylose L2/L3." in ergebnis(r) and "L4" not in r, r)
r = diktat("Spondylose der LWS")
check("C ohne Grad wird keiner erfunden", "gradig" not in r and "<" not in r, r)
BEIDES = "Hochgradige Spondylophytenbildung L4/L5. Mäßiggradige Spondylose L4/L5"
b2 = diktat(BEIDES)
check("C beides diktiert → wie diktiert", b2 == diktat(BEIDES, mit=False) and "Mäßiggradige Spondylose L4/L5." in ergebnis(b2), b2)
r = diktat("Keine Spondylose")
check("C Gegenprobe: verneint → keine Beschreibung", "Spondylophytenbildung" not in r, r)
r = diktat(SATZ, uebung="rg")
check("C auch im ganzen Diktat", "Deutliche Spondylophyten an den Wirbelkörperkanten L4/L5." in r, r)
r = diktat(SATZ, k="kp", uebung="rg")
check("C kp-Fall, rg angemeldet: Georgs Texte gelten", "Deutliche Spondylophyten an den Wirbelkörperkanten L4/L5." in r, r)
ST = "abdomen|leber|steatosis hepatis"
text(ST, was="passt")
r = diktat("Mäßiggradige Steatosis hepatis", l="abd")
check("C bestätigter Text ist kein Normalsatz: Ergebnis = Diagnose, nie „Unauffälliger Befund“",
      "Steatosis hepatis" in ergebnis(r) and "Unauffälliger" not in ergebnis(r), r)
check("C kp unverändert", WM.befund_quelle(D.basis, "kp") is None and diktat(SATZ, k="kp", mit=False) == F.nur_befund(
    [{"art": "diktat", "text": SATZ}], [dict(T.LEISTUNGEN["lws"])], None, kuerzel="kp")["text"])

# ── A3: ändern, Normalsätze, Zurück ──
j = text(SP, was="satz", teil="B", grad="mäßig", alt="Deutliche Spondylophyten an den Wirbelkörperkanten <Höhe>.", neu="Mäßige ventrale Spondylophyten <Höhe>", schreiben=True)
check("A3 Satz je Grad schreiben", j["text"]["stufen"]["mäßig"] == ["Mäßige ventrale Spondylophyten <Höhe>."] and j["text"]["b"] == s["b"] and j["text"]["q"] == "georg", j)
r = diktat(SATZ)
check("C geänderter Text gilt im Diktat", "ventrale Spondylophyten L4/L5." in r, r)
nn = [x[0] for x in j["text"]["n"] if not x[1]]
j = text(SP, was="normal", satz=nn[0])
check("A3 Normalsatz fällt weg", [x[1] for x in j["text"]["n"] if x[0] == nn[0]] == [True], j["text"]["n"])
r = diktat(SATZ)
check("C weggetippter Normalsatz fehlt im Diktat", nn[0] not in r and nn[0] in diktat("Kalkaneusfraktur"), (nn[0], r))
for _ in range(3):
    j = text(SP, was="zurueck")
check("A3 Zurück bis zum Anfang", not j["text"]["bestaetigt"] and j["text"]["b"] == s["b"] and not j["text"]["zurueck"], j)
check("A3 danach gilt nichts mehr im Diktat", diktat(SATZ) == vor, diktat(SATZ))
check("Eingabe ungültig → abgelehnt", text(SP, was="satz", teil="X", neu="a") is None and text(SP, was="zurueck") is None and text(SP, was="quatsch") is None)

# ── A5: Befehl ──
for t in ("Beschreibung der Spondylose übernehmen", "Die Beschreibung übernehmen"):
    j = text(SP, was="satz", teil="B", alt=s["b"][0], neu=t)
    check(f"A5 „{t}“ setzt die hinterlegte Beschreibung", j["text"]["b"] == s["b"] and "übernehmen" not in json.dumps(stand(), ensure_ascii=False), j)
r = diktat("Mäßiggradige Spondylose L4/L5. Beschreibung der Spondylose übernehmen.")
check("A5 Befehl im Diktat: steht nie im Befund", "übernehmen" not in r and "Deutliche Spondylophyten an den Wirbelkörperkanten L4/L5." in r, r)
j = sprechen(SP, "Beschreibung der Spondylose übernehmen")
check("A5 Befehl wird nie gelernt", not j["aussprache"]["gelernt"] and not stand().get("hoerfehler"), j)

# ── B: Aussprache ──
texte0 = json.dumps(WT.fuer_browser(stand())["texte"], sort_keys=True)
sag = Z[SP]["sag"]
j = sprechen(SP, sag)
check("B2 richtig gesprochen → Haken", j["aussprache"]["ok"] and SP in j["geuebt"] and not j["aussprache"]["gelernt"], j)
BW = "bws|wirbelsäule|spondylose"
j = sprechen(BW, Z[BW]["sag"])
check("B5 geübte Wörter zählen in anderen Zeilen", "thorax|wirbelsäule|spondylose" in j["geuebt"], j["geuebt"][:5])
j = sprechen(SP, sag.replace("Spondylose", "Spondilohse"))
check("B2 Hörfehler sofort gelernt", ["Spondilohse", "Spondylose"] in j["aussprache"]["gelernt"] and j["aussprache"]["ok"], j)
r = diktat("Mäßiggradige Spondilohse L4/L5")
check("B2 gilt sofort im Übungsdiktat", "Mäßiggradige Spondylose L4/L5." in r and "ilohse" not in r, r)
r = diktat("Mäßiggradige Spondilohse L4/L5", mit=False)
check("B Gegenprobe: ohne Übung kein Lernen", "Spondilohse" in r, r)
j = WM._aussprache(D, "rg", SP, {"entlernen": "Spondilohse"})
check("B „stimmt nicht? antippen“ nimmt es zurück", not j["aussprache"]["gelernt"] and "Spondilohse" in diktat("Mäßiggradige Spondilohse L4/L5"), j)
for t, was in ((sag.replace("Spondylose", "Osteochondrose"), "echte andere Diagnose"), ("Die Leber ist unauffällig dargestellt", "anderer Satz"),
               ("Keine " + sag, "Verneinung"), (sag.replace("L4/L5", "L3/L4"), "andere Höhe")):
    j = sprechen(SP, t)
    check(f"B4 {was}: nichts gelernt", not j["aussprache"]["gelernt"] and not [x for x in stand().get("hoerfehler") or [] if x["mode"] == "auto"], j)
check("B1 Sprechen ändert den Text nie", json.dumps(WT.fuer_browser(stand())["texte"], sort_keys=True) == texte0)
check("B Zeilen-Stand (alte Eingaben) unberührt", stand().get("zeilen") in ({}, None), stand().get("zeilen"))

# ── Sperre ──
imp = {x.name for m in ast.walk(ast.parse((ROOT / "tools/uebung/wortlaut_texte.py").read_text(encoding="utf-8"))) if isinstance(m, ast.Import) for x in m.names}
check("SPERRE statisch: wortlaut_texte ohne Netz/Unterprozess", not imp & {"socket", "subprocess", "urllib", "urllib.request", "requests", "http"}, imp)
vm = (ROOT / "tools/uebung/vm_uebung.py").read_text(encoding="utf-8")
check("Paket: neue Dateien kommen mit", all(x in vm for x in ("wortlaut_texte.py", "wortlaut_texte.json", "wortlaut_worte.txt", "person_lernen.py")))
print("ALLES GRÜN" if not fails else f"{fails} FEHLER")
sys.exit(1 if fails else 0)
