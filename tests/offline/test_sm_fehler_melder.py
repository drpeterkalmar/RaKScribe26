"""Gate sm-runtimeerror-rg-n1 Teil Melder: ≥ 3 Fehler in Folge am selben PC an einem Ordi-Tag → EINE Zeile in „RaK Senf“,
1× je Tag und PC, nie 23:00–06:30, nie an ordifreien Tagen/Wochenenden, keine Patientendaten. VM-Leseteil mit
Attrappen-Ordner (Kopf aus sm_einfuegen.FehlerProtokoll). Synthetische Daten.  Aufruf: python3 tests/offline/test_sm_fehler_melder.py"""
import datetime as dt
import importlib.util
import json
import os
import pathlib
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "source_code"))
import sm_einfuegen as M  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else detail)
    fails += (not ok)


def laden(name, pfad):
    spec = importlib.util.spec_from_file_location(name, ROOT / pfad)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


tmp = tempfile.mkdtemp()
os.environ["SMFEHLER_WORK"] = os.path.join(tmp, "work")
VM = laden("sm_fehler_melder_vm", "tools/vm/sm_fehler_melder_vm.py")
ME = laden("sm_fehler_melder", "tools/sm_fehler_melder.py")

# Fehler-Dateien wie der Wächter sie schreibt (echter Kopf aus FehlerProtokoll)
ordner = os.path.join(tmp, "fehler")
uhr = {"t": dt.datetime(2026, 12, 17, 13, 8, 18).timestamp()}
fp = M.FehlerProtokoll(ordner, "RAKCLIENT04", "RAKCLIENT04/plaza", "3.35.40", jetzt=lambda: uhr["t"], lage=lambda: "x")
fp2 = M.FehlerProtokoll(ordner, "CASWS08", "CASWS08/cas", "3.35.40", jetzt=lambda: uhr["t"], lage=lambda: "x")
try:
    raise RuntimeError("can't start new thread – Diktat 20261217124 „Gelenkerguss im oberen Recessus“")
except RuntimeError as e:
    fehler = e
for i, minuten in enumerate((0, 4, 6)):
    uhr["t"] = dt.datetime(2026, 12, 17, 13, 8 + minuten, 18).timestamp()
    fp(fehler, i + 1)
uhr["t"] = dt.datetime(2026, 12, 17, 9, 0, 0).timestamp()
fp2(fehler, 1)                                  # anderer PC: nur 1 Fehler
uhr["t"] = dt.datetime(2026, 12, 16, 15, 0, 0).timestamp()
fp2(fehler, 5)                                  # gestern – zählt heute nicht

aus = []
import contextlib, io  # noqa: E401,E402
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    VM.main(["--tag", "20261217", "--ordner", ordner])
vm_text = buf.getvalue()
d = ME.vm_json(vm_text)
check("VM-Teil: eine Zeile SMFEHLER_JSON, 4 Köpfe von heute", d is not None and len(d["koepfe"]) == 4, vm_text)
check("… nur PC/Benutzer/Version/Zeit/Folge/Typ – keine Nummer, kein Text, keine Meldung",
      "20261217124" not in vm_text and "Gelenkerguss" not in vm_text and "can't start" not in vm_text
      and set(d["koepfe"][0]) == {"host", "benutzer", "version", "zeit", "folge", "art"}, vm_text)
t = ME.auswerten(d["koepfe"])
check("auswerten: RAKCLIENT04 3 in Folge seit 13:08 (RuntimeError), CASWS08 nicht",
      t == {"RAKCLIENT04": {"folge": 3, "seit": "13:08", "zuletzt": "13:14", "art": "RuntimeError"}}, t)
check("Meldung: eine Zeile, ohne Patientendaten",
      ME.meldung("RAKCLIENT04", t["RAKCLIENT04"]) == "Senf-Wächter RAKCLIENT04: 3 Fehler in Folge seit 13:08 (RuntimeError) – "
      "Senf kommt dort gerade nicht ins Diktat")

gesendet = []
zp = os.path.join(tmp, "zustand.json")


def lauf(jetzt, **k):
    return ME.lauf(jetzt, senden=True, vm_text=vm_text, frei=set(), zustand_pfad=zp, ziel="telegram:-5421112142",
                   sender=lambda z, text: (gesendet.append((z, text)), True)[1], **k)


rc = lauf(dt.datetime(2026, 12, 17, 13, 20))
check("Ordi-Tag 13:20 → genau eine Zeile an RaK Senf", rc == 0 and gesendet == [
    ("telegram:-5421112142", "Senf-Wächter RAKCLIENT04: 3 Fehler in Folge seit 13:08 (RuntimeError) – Senf kommt dort "
                             "gerade nicht ins Diktat")], gesendet)
rc = lauf(dt.datetime(2026, 12, 17, 13, 40))
check("… zweiter Lauf am selben Tag → still (1× je Tag/PC)", rc == 0 and len(gesendet) == 1, gesendet)
check("… Zustand gemerkt", json.load(open(zp))["2026-12-17"]["gemeldet"] == ["RAKCLIENT04"])
for jetzt, name in [(dt.datetime(2026, 12, 17, 23, 5), "23:05"), (dt.datetime(2026, 12, 18, 6, 10), "06:10")]:
    if os.path.exists(zp):
        os.remove(zp)
    n = len(gesendet)
    rc = lauf(jetzt)
    check(f"Ruhezeit {name} → still", rc == 0 and len(gesendet) == n)
n = len(gesendet)
rc = lauf(dt.datetime(2026, 12, 19, 13, 20))
check("Samstag → still", rc == 0 and len(gesendet) == n)
rc = ME.lauf(dt.datetime(2026, 12, 17, 13, 20), senden=True, vm_text=vm_text, frei={dt.date(2026, 12, 17)}, zustand_pfad=zp,
             ziel="x", sender=lambda z, text: (gesendet.append((z, text)), True)[1])
check("ordifreier Tag laut Ordi-Kalender → still", rc == 0 and len(gesendet) == n)
rc = ME.lauf(dt.datetime(2026, 12, 17, 13, 20), senden=True, vm_text="kaputt", frei=set(), zustand_pfad=zp, ziel="x",
             sender=lambda z, text: (gesendet.append((z, text)), True)[1])
check("VM nicht lesbar → Exit 3, keine Meldung", rc == 3 and len(gesendet) == n)
rc = ME.lauf(dt.datetime(2026, 12, 17, 13, 20), senden=True, vm_text=vm_text, frei=set(), zustand_pfad=zp, ziel="x",
             sender=lambda z, text: False)
check("Zustellung gescheitert → Exit 4, nicht als gemeldet gemerkt", rc == 4 and not os.path.exists(zp))
leer = 'SMFEHLER_JSON {"tag": "2026-12-17", "ordner_da": false, "koepfe": []}'
rc = ME.lauf(dt.datetime(2026, 12, 17, 13, 20), senden=True, vm_text=leer, frei=set(), zustand_pfad=zp, ziel="x",
             sender=lambda z, text: (gesendet.append((z, text)), True)[1])
check("noch keine Fehler-Dateien (EXE vor 3.35.40) → still", rc == 0 and len(gesendet) == n)
# Folge bricht ab (Neustart: Folge wieder 1) → zählt die längste Folge, „seit“ = deren Beginn
k = [{"host": "X1", "zeit": z, "folge": f, "art": "RuntimeError"} for z, f in
     [("08:00:00", 1), ("08:05:00", 2), ("10:00:00", 1), ("10:01:00", 2), ("10:02:00", 3), ("10:03:00", 4)]]
check("längste Folge mit ihrem Beginn", ME.auswerten(k) == {"X1": {"folge": 4, "seit": "10:00", "zuletzt": "10:03",
                                                                 "art": "RuntimeError"}}, ME.auswerten(k))

print()
print("FEHLER:", fails)
sys.exit(1 if fails else 0)
