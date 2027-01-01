"""Gate kaiscribe-nerven-normwerte-n1 (Georg Riegler 01.01.2027, nur Übung): Ulnaris im Sulcus < 10 mm², Tibialis am Tarsaltunnel < 16 mm²,
Tibialis in der Kniekehle und N. cutaneus femoris lateralis ohne Normwert. Erfundene Diktate knapp unter, auf und über der Grenze; Diktat geht vor;
übrige Nerven, kp und Ordi unverändert; Vorlage, Nervenkarte und Nervenblatt nennen dieselben Werte. Kein Modell.
Aufruf: python3 tests/offline/test_nerven_normwerte.py"""
import json
import os
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools/uebung"), str(ROOT / "tools/nerven")]
import befund_kette as BK  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else str(detail)[:1500])
    fails += (not ok)


F = BK.fassung(str(ROOT / "source_code"))
LEER = {"arzt": "rg", "texte": [], "regeln": [], "hoerfehler": []}
REGELRECHT = "Am posterioren Tarsaltunnel stellt sich der N. tibialis regelrecht dar."
WERTEND = re.compile(r"regelrecht|normbreit|normal|unauffällig|verdickt|verbreitert|erhöht|aufgetrieben", re.I)


def lauf(t, v, q=LEER, k="rg", uebung="rg"):
    vl = v if v.startswith("sono") else "sonografie_nerv_" + v
    sd = re.search(r"rechts|links|beidseits", t.split(". ")[1] if t.startswith("N.") else t)
    return F.nur_befund([{"art": "diktat", "text": t}], [{"kurz": "x", "text": vl.replace("_", " "), "appc": "", "modalitaet": "Sono", "seite": sd.group(0) if sd else None,
                                                          "vorlage": vl, "ohne_vorlage": False, "bekannt": True}], None, kuerzel=k, texte=q, uebung=uebung)["text"]


def erg(x):
    return x.split("## Ergebnis")[1].strip() if "## Ergebnis" in x else ""


# 1 Ulnaris im Sulcus: unter, auf, über der Grenze
for n in ("8", "9", "9,9", "10", "10,1", "14"):
    x = lauf(f"N. ulnaris rechts. Querschnittsfläche im Sulcus {n} mm².", "ulnaris")
    check(f"1 Sulcus {n}: Normwert < 10, kein Urteil, keine Diagnose", f"Querschnittsfläche im Sulcus {n} mm² (Normwert < 10 mm²)." in x and x.count("Normwert") == 1 and not erg(x), x)
for w, n in (("Verdickung", "9"), ("Verdickung", "10"), ("Verdickung", "12")):
    x = lauf(f"N. ulnaris rechts. {w} des Nervs am Sulcus mit einer Querschnittsfläche von {n} mm².", "ulnaris")
    check(f"1 Sulcus diktierte {w} {n}: bleibt, auch im Ergebnis", f"von {n} mm² (Normwert < 10 mm²)" in x and w in erg(x) and "8 bis 9" not in x, x)

# 2 Tibialis am Tarsaltunnel: ab 16 mm² kein „regelrecht“ mehr daneben
for n, ok in (("13", 1), ("14", 1), ("15", 1), ("15,9", 1), ("16", 0), ("16,1", 0), ("17", 0), ("24", 0)):
    for t in (f"Querschnittsfläche am Tarsaltunnel {n} mm².", f"Am posterioren Tarsaltunnel misst der Nerv {n} mm²."):
        x = lauf("N. tibialis rechts. " + t, "tibialis")
        check(f"2 {t} „regelrecht“ {'bleibt' if ok else 'weg'}", (REGELRECHT in x) == bool(ok) and f"{n} mm²" in x and "< 14" not in x and not erg(x)
              and ("misst" in t or f"{n} mm² (Normwert < 16 mm²)" in x), x)
x = lauf("N. tibialis beidseits. Querschnittsfläche am Tarsaltunnel rechts 15 mm², links 16 mm².", "tibialis")
r, l = x.split("N. tibialis links\n")
check("2 je Seite das eigene Maß", REGELRECHT in r and "15 mm² (Normwert < 16 mm²)" in r and REGELRECHT not in l and "16 mm² (Normwert < 16 mm²)" in l, x)

# 3 Kniekehle: Maß ohne Normwert, aus der Zahl kein Urteil
for n in ("5", "15", "23", "24", "25", "40"):
    for ort in ("in der Fossa poplitea", "in der Kniekehle"):
        x = lauf(f"N. tibialis rechts. Querschnittsfläche {ort} {n} mm².", "tibialis")
        s = re.search(rf"[^.]*{n} mm²[^.]*\.", x).group(0)
        check(f"3 {ort} {n}: nur das Maß", "ormwert" not in x and "(" not in s and not WERTEND.search(s) and not erg(x), x)
x = lauf("N. tibialis rechts. Verdickung in der Fossa poplitea mit einer Querschnittsfläche von 30 mm².", "tibialis")
check("3 diktierte Verdickung bleibt, ohne Normwert", "Verdickung" in erg(x) and "30 mm²" in x and "ormwert" not in x, x)

# 4 N. cutaneus femoris lateralis: nie ein Normwert
for t in ("Querschnittsfläche am Leistenband 3 mm².", "Querschnittsfläche am Leistenband 9 mm².", "Verdickung am Leistenband mit einer Querschnittsfläche von 8 mm²."):
    x = lauf("N. cutaneus femoris lateralis rechts. " + t, "cutaneus_femoris_lateralis")
    check("4 Cutaneus femoris lateralis: " + t, re.search(r"\d mm²", t).group(0) in x and "ormwert" not in x, x)

# 5 nicht diktiert: kein Normwert, kein Platzhalter, keine leere Klammer
for t, v in (("N. ulnaris rechts unauffällig.", "ulnaris"), ("N. tibialis rechts unauffällig.", "tibialis"), ("N. tibialis beidseits unauffällig.", "tibialis"), ("N. tibialis rechts. Verdickung in der Fossa poplitea.", "tibialis"),
             ("N. cutaneus femoris lateralis rechts unauffällig.", "cutaneus_femoris_lateralis")):
    x = lauf(t, v)
    check("5 nicht diktiert: " + t, not re.search(r"ormwert|mm²|\(\s*\)|\[|_{2,}|CSA", x), x)

# 6 Diktat geht vor
for t, v, soll, weg in (("Querschnittsfläche im Sulcus 9 mm² (Normwert < 8 mm²).", "ulnaris", "9 mm² (Normwert < 8 mm²)", "< 10"), ("Querschnittsfläche am Tarsaltunnel 17 mm² (Normwert < 18 mm²).", "tibialis", REGELRECHT, "< 16"),
                        ("Querschnittsfläche am Tarsaltunnel 15 mm² (Normwert < 14 mm²).", "tibialis", "15 mm² (Normwert < 14 mm²)", REGELRECHT), ("Querschnittsfläche in der Fossa poplitea 20 mm² (Normwert < 24 mm²).", "tibialis", "20 mm² (Normwert < 24 mm²)", "< 16"),
                        ("Querschnittsfläche im Sulcus 9 mm², verdickt.", "ulnaris", "9 mm² (Normwert < 10 mm²), verdickt", "8 bis 9"), ("Querschnittsfläche am Tarsaltunnel 15 mm², verdickt.", "tibialis", "15 mm² (Normwert < 16 mm²), verdickt", REGELRECHT)):
    x = lauf(f"N. {v} rechts. {t}", v)
    check("6 Diktat geht vor: " + t, soll in x and weg not in x, x)

# 7 Gegenprobe: übrige Normwerte unverändert
for v, t, n in (("ulnaris", "in der Loge de Guyon", "< 6 mm²"), ("medianus", "am Karpaltunnel", "< 12 mm²"), ("radialis", "im Sulcus nervi radialis", "< 6 mm²"), ("peroneus", "am Fibulaköpfchen", "< 13 mm²")):
    for z in ("5", "6", "12", "13"):
        x = lauf(f"N. {v} rechts. Querschnittsfläche {t} {z} mm².", v)
        check(f"7 {v} {t} {z}: {n}", f"{z} mm² (Normwert {n})" in x and x.count("Normwert") == 1, x)

# 8 kp, rg ohne Übung und Ordi-Weg: alte Werte, Normalsatz wie bisher
gd = F.module["ganzes_diktat"]
FAELLE = (("N. ulnaris rechts. Querschnittsfläche im Sulcus 10 mm².", "ulnaris", "(Normwert < 8 bis 9 mm²)"), ("N. tibialis rechts. Querschnittsfläche am Tarsaltunnel 16 mm².", "tibialis", "(Normwert < 14 mm²)"),
          ("N. tibialis rechts. Querschnittsfläche in der Fossa poplitea 20 mm².", "tibialis", "Normwert < 24 mm²"))
for name, kw in (("kp in der Übung", {"k": "kp", "uebung": "kp", "q": None}), ("rg ohne Übung", {"uebung": "", "q": None}), ("Ordi", {})):
    m = gd.ORDI.set("rg") if name == "Ordi" else None
    try:
        for t, v, soll in FAELLE:
            x = lauf(t, v, **kw)
            check(f"8 {name}: {t}", soll in x and "< 10 mm²" not in x and "< 16 mm²" not in x and ("Tarsaltunnel" not in t or REGELRECHT in x), x)
    finally:
        if m is not None:
            gd.ORDI.reset(m)

# 9 Nervenkarte (Quelle und Datei), Nervenblatt und Wortlautliste nennen dieselben Werte
import karte_quelle as KQ  # noqa: E402
SOLL = {("ulnaris", 1): "< 10 mm²", ("ulnaris", 3): "< 6 mm²", ("tibialis", 1): "", ("tibialis", 3): "< 16 mm²", ("medianus", 3): "< 12 mm²", ("radialis", 1): "< 6 mm²", ("peroneus", 1): "< 13 mm²"}
DATEI = json.load(open(ROOT / "tools/nerven/nervenkarte.json", encoding="utf-8"))["nerven"]
for quelle, k in (("Quelle", KQ.KARTE), ("nervenkarte.json", {n: v["stationen"] for n, v in DATEI.items()})):
    ist = {(n, s["nr"]): s["normwert"] for n, sts in k.items() for s in sts}
    check(f"9 {quelle}: Normwerte", all(ist[x] == w for x, w in SOLL.items()) and {x for x, w in ist.items() if w} == {x for x, w in SOLL.items() if w}, ist)
blatt = (ROOT / "docs/nerven/nervenkarte_georg.html").read_text(encoding="utf-8")
check("9 Nervenblatt: neue Werte, keine alten, keine Frage zur Kniekehle", "Sulcus (&lt; 10 mm²)" in blatt and "Tarsaltunnel (&lt; 16 mm²)" in blatt and not re.search(r"8 bis 9 mm|&lt; 24|&lt; 14|Soll das so bleiben", blatt))
import wortlaut_modul as WM  # noqa: E402
import wortlaut_texte as WT  # noqa: E402
import tempfile  # noqa: E402
with tempfile.TemporaryDirectory() as b:
    os.makedirs(os.path.dirname(WM._stand_pfad(b, "rg")), exist_ok=True)  # noqa: SLF001
    WM.befund_quelle(b, "rg")
ZEILE = "nerven-sono|n. ulnaris sulcus nervi ulnaris|nervenverdickung"
ALT = {"texte": {ZEILE: {"b": ["Verdickung des Nervs am Sulcus nervi ulnaris mit einer Querschnittsfläche von <Wert> mm² (Normwert <8 bis 9 mm²)."], "e": [], "bestaetigt": True, "zeit": "2026-12-28T13:17:03"}}}
for name, d in (("Vorschlag", {}), ("bestätigt", ALT)):
    z = json.dumps([WT.text(d, ZEILE), WT.vorschau(d, ZEILE, "", "rechts")], ensure_ascii=False)
    check(f"9 Wortlautliste zeigt < 10 mm² ({name}), gespeicherter Stand bleibt", z.count("Normwert <10 mm²") == 2 and "8 bis 9" not in z and "8 bis 9" in json.dumps(ALT, ensure_ascii=False), z)
alt_q = {**LEER, "texte": [{"key": ZEILE, "region": "nerven-sono", "befund": "Nervenverdickung", "b": ALT["texte"][ZEILE]["b"], "e": [], "namen": ["Nervenverdickung"], "rueck": [], "weg": [], "aktiv": True, "eigen": False, "gruppe": ZEILE}]}
for t in ("Nervenverdickung am Sulcus nervi ulnaris mit 11 mm².", "Verdickung des Nervs am Sulcus nervi ulnaris mit einer Querschnittsfläche von 11 mm².", "Nervenverdickung."):
    x = lauf("N. ulnaris rechts. " + t, "ulnaris", q=alt_q)
    check("9 bestätigter alter Wortlaut bringt den alten Wert nicht zurück: " + t, "8 bis 9" not in x, x)

print("FEHLER:" if fails else "alles grün", fails or "")
sys.exit(1 if fails else 0)
