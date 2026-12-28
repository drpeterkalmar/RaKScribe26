"""Gate tägliche Auswertung der Kommentare an Hermes (kaiscribe-wortlaut-zusammenfassen-n1, Georg 27.12.2026). Synthetisch, ohne Netz/KI.
Aufruf: python3 tests/offline/test_wortlaut_kommentare.py"""
import base64
import contextlib
import io
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "wortlaut"))
import ki  # noqa: E402
import kommentare as K  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print("✅" if ok else "❌", name, "" if ok else str(detail)[:600])
    fails += not ok


T = {"b": ["<Grad> Randosteophyten <Höhe>."], "e": ["<Grad> Testarthrose <Höhe>."]}
D = {"kommentare": {"k1": [{"id": "20261227214343-1", "text": "kürzer bitte"}, {"id": "20261227214343-2", "text": "alt", "antwort": "erledigt"}], "k2": [{"id": "20261227214343-3", "text": "auch bei allen anderen Gelenken"}],
                    "k3": [{"id": "20261227214343-4", "text": "Herr Mustermann, geboren 01.02.1950"}, {"id": "20261227214343-5", "text": "mit Zusatz"}]}}
gesehen = []


def llm(_s, t):
    gesehen.append(t)
    return "Hier: " + json.dumps([{"id": "k1", "antwort": "Kürzer geht so:", "vorschlag": ["Randosteophyten <Höhe>."], "grad": "", "frage": ""},
                                  {"id": "k2", "antwort": "Das geht über diese Zeile hinaus, ich frage nach.", "vorschlag": [], "frage": "Soll das für alle Gelenke gelten?"},
                                  {"id": "k3", "antwort": "So:", "vorschlag": ["Osteophyten <Erfunden>."]}, {"id": "k9", "antwort": "fremd"}])


a, f = K.auswerten(D, lambda _k: T, lambda k: k.upper(), llm, ki.sauber, "2026-12-28T06:00:00")
j = {x["id"].replace("20261227214343-", ""): x for x in a}
check("was hinausgeht, kommt durch die Patientendaten-Sperre", ki.sauber(gesehen[0]), gesehen[0])
check("nur Kommentare ohne Antwort, fremde IDs verworfen", set(j) == {"1", "3", "4", "5"}, j)
check("Personendaten gehen nie hinaus", "Mustermann" not in gesehen[0] and j["4"]["antwort"] == K.DATENSCHUTZ)
check("Vorschlag bleibt Vorschlag, erfundener Platzhalter fällt weg", j["1"]["vorschlag"] == ["Randosteophyten <Höhe>."] and j["5"]["vorschlag"] == [], j)
check("Frage gesammelt, eine Nachricht", f == ["K2: Soll das für alle Gelenke gelten?"] and K.nachricht(f).count("\n") == 1 and K.nachricht([]) == "", f)
befehle = []
K.vm = lambda ps: befehle.append(ps) or ("LEER" if "Test-Path" in ps else "ABGELEGT")
aus = io.StringIO()
with contextlib.redirect_stdout(aus):
    rc = K.main(["lauf"])
check("ohne neue Kommentare: kein KI-Aufruf, keine Ausgabe, nichts geschrieben", rc == 0 and aus.getvalue() == "" and len(befehle) == 1 and len(gesehen) == 1)
K.ablegen("rg", a, "2026-12-28T06:00:00")
check("geschrieben wird nur in den Eingang, nie in die Ablage", "\\eingang\\rg-20261228060000.json" in befehle[-1] and "rg.json" not in befehle[-1] and ".tmp" in befehle[-1])
gross = [{"id": f"k{n}", "antwort": "Ärztliche Antwort " * 20, "vorschlag": ["Satz zur Probe. " * 8]} for n in range(20)]
befehle.clear()
K.ablegen("rg", gross, "2026-12-28T06:00:00")
teile = "".join(re.search(r"AllText\('[^']+\.b64','([^']*)'", x).group(1) for x in befehle)
check("große Antwort in Stücken, jeder Befehl passt durch die Windows-Zeile, nichts geht verloren",
      len(befehle) > 3 and max(map(len, befehle)) < 2800 and json.loads(base64.b64decode(teile))["antworten"] == gross
      and "Move-Item" in befehle[-1] and not any("Move-Item" in x for x in befehle[:-1]), [len(x) for x in befehle][:5])
print("ALLES GRÜN" if not fails else f"{fails} FEHLER")
sys.exit(1 if fails else 0)
