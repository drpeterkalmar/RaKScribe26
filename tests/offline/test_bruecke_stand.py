"""Gate kaiscribe-arzt-pc-selbstupdate-n1 (Georg 12.12.2026: „warum muss ich KaiScribe immer neu einrichten?“): der
Morgen-Check liest den Brücken-Stand je Arzt-PC (RaK-Start 1.9 zieht die Brücke beim CAS-Start selbst nach) und handelt
nur, wenn ein PC nachhinkt: Technik → Kanban-Karte (Hermes behebt still), Handgriff vor Ort → EINE Senf-Meldung.
VM-Leseteil mit Attrappen-X:. Synthetische Daten, keine Patientendaten.  Aufruf: python3 tests/offline/test_bruecke_stand.py"""
import datetime as dt
import importlib.util
import json
import os
import pathlib
import sys
import tempfile
import time
import types

ROOT = pathlib.Path(__file__).resolve().parents[2]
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


TMP = tempfile.mkdtemp(prefix="rks_bruecke_stand_")
MC = laden("morgencheck", "tools/waechter_morgencheck.py")
MC.WORK = os.path.join(TMP, "mc")
MC.LOG = os.path.join(MC.WORK, "lauf.log")
V = laden("mc_vm", "tools/vm/waechter_morgencheck_vm.py")

# ───────────────────────────── VM-Leseteil ─────────────────────────────
heute = dt.date.today()
tag = heute.isoformat()
gestern = (heute - dt.timedelta(days=1)).isoformat()
X = os.path.join(TMP, "X")
py = os.path.join(X, "Py", "bruecke.py")
rak = os.path.join(X, "RaK-Start", "protokoll")
prot = os.path.join(X, "protokolle")
for o in (os.path.dirname(py), rak, prot):
    os.makedirs(o)
open(py, "w", encoding="utf-8").write('"""Brücke"""\nVERSION = "2.5.42"\n')
open(os.path.join(rak, "CASWS08.txt"), "w").write(
    f"{gestern} 07:27:00 CASWS08 cas RaK-Start 1.8 kaimail=nicht vorgesehen myportal=fehlt anrufer=nicht vorgesehen formatierer=nicht vorgesehen dauer_ms=156\r\n"
    f"{tag} 07:26:10 CASWS08 cas RaK-Start 1.9 kaimail=nicht vorgesehen myportal=fehlt anrufer=nicht vorgesehen formatierer=nicht vorgesehen "
    f"kaiscribe=aktualisiert 2.5.27->2.5.42 (diktat) diktat:1 lokal kaiscribe_einrichten=ok dauer_ms=21000\r\n")
open(os.path.join(rak, "CASWS15.txt"), "w").write(
    f"{tag} 07:32:40 CASWS15 cas formatierer_diag=zeiger:2.5.43 x:ja\r\n"
    f"{tag} 07:32:40 CASWS15 cas RaK-Start 1.9 kaimail desktop=da formatierer=schon 2.5.43 kaiscribe=nicht eingerichtet dauer_ms=755\r\n")
open(os.path.join(prot, "bruecke_CASWS08.log"), "w", encoding="utf-8").write(
    f"{gestern} 10:07:21 [start] v2.5.27 aufruf=vbview schluessel=- benutzer=kp nr=20261124053 wrid=- args=['-n', '53']\n"
    f"{tag} 07:26:20 [start] v2.5.42 aufruf=sonst schluessel=- benutzer=- nr=- wrid=- args=['--version', '--still']\n")
open(os.path.join(prot, "bruecke_CASWS10.log"), "w", encoding="utf-8").write(
    f"{tag} 08:01:15 [start] v2.5.40 aufruf=vbview schluessel=- benutzer=kp nr=20261209166 wrid=- args=['-n', '166']\n")
ks = V.kaiscribe_stand(tag, time.time(), py_x=py, rak_prot=rak, protokolle=[prot])
check("VM: Version der Ablage aus bruecke.py", ks["x_version"] == "2.5.42", ks)
c8 = ks["pcs"].get("CASWS08", {})
check("VM: letzte RaK-Start-Zeile mit kaiscribe=… (Zustand, einrichten, RaK-Start-Version, CAS-Start heute)",
      c8.get("ks") == "aktualisiert 2.5.27->2.5.42 (diktat) diktat:1 lokal" and c8.get("ke") == "ok"
      and c8.get("rak_version") == "1.9" and c8.get("cas_heute"), c8)
check("VM: letzte [start]-Version aus bruecke_<PC>.log", c8.get("bruecke_version") == "2.5.42"
      and ks["pcs"]["CASWS10"].get("bruecke_version") == "2.5.40" and not ks["pcs"]["CASWS10"].get("cas_heute"), ks["pcs"])
check("VM: nie Diktatnummern im Ergebnis", "20261124053" not in json.dumps(ks) and "20261209166" not in json.dumps(ks))
check("VM: fehlt X: → x_version None, kein Absturz",
      V.kaiscribe_stand(tag, time.time(), py_x=os.path.join(TMP, "weg.py"), rak_prot=rak, protokolle=[prot])["x_version"] is None)

# ───────────────────────────── Bewertung ─────────────────────────────
J = dt.datetime.combine(heute, dt.time(7, 45))


def pc(ks_text=None, bv=None, bzeit=None, cas=None):
    d = {}
    if ks_text is not None:
        d["ks"] = ks_text
    if bv:
        d["bruecke_version"] = bv
        d["bruecke_zeit"] = (bzeit or J).timestamp()
    if cas:
        d["cas_heute"] = cas.timestamp()
    return d


b = MC.bruecke_bewerten(ks, tag)
check("bewerten: CASWS08 ok, CASWS10 (nur Brücken-Log, alt, CAS heute nicht gestartet, heute benutzt) → vor Ort, "
      "CASWS15 nicht eingerichtet → nicht gezählt", b["live"] and b["pcs"]["CASWS08"][0] == "ok"
      and b["pcs"]["CASWS10"][0] == "vorort" and "CASWS15" not in b["pcs"], b)
y = J - dt.timedelta(days=1)
fall = {"x_version": "2.5.42", "pcs": {
    "CASWS08": pc("schon 2.5.42", "2.5.27", y, J),                                   # Brücke schon da, Log von gestern
    "CASWS10": pc("wartet 2.5.40->2.5.42 (diktat) (Bruecke laeuft: ja 1)", "2.5.40", J, J),
    "RAKCLIENT04": pc("gesperrt 2.5.35->2.5.42 (diktat) gescheitert-0123456789ab.txt, bleibt 2.5.35", "2.5.35", y, J),
    "CASWS11": pc("zurueck 2.5.40 (2.5.42 startet nicht: Exit 1)", "2.5.40", y, J),
    "CASWS12": pc("fehler 2.5.40->2.5.42 (diktat) Probestart: Exit 1, bleibt 2.5.40", "2.5.40", y, J),
    "CASWS13": pc("x fehlt (bleibt 2.5.40)", "2.5.40", y, J),
    "CASWS14": pc("fehler irgendwas", "2.5.40", y, J),                                 # Büro-PC: nie
    "CASWS16": pc(None, "2.5.40", y),                                                  # vor 1.9 nur Log, gestern → unterwegs
    "CASWS17": pc("aktualisiert 2.5.40->2.5.42 (diktat)", None),
}}
b = MC.bruecke_bewerten(fall, tag)
st = {h: v[0] for h, v in b["pcs"].items()}
check("bewerten: schon/aktualisiert = ok, wartet = unterwegs, gesperrt/zurueck/fehler/x fehlt = Technik, Büro-PC nie",
      st == {"CASWS08": "ok", "CASWS10": "unterwegs", "RAKCLIENT04": "technik", "CASWS11": "technik", "CASWS12": "technik",
             "CASWS13": "technik", "CASWS16": "unterwegs", "CASWS17": "ok"}, st)
check("bewerten: vor RaK-Start 1.9 (keine kaiscribe=-Zeile) → nicht live",
      not MC.bruecke_bewerten({"x_version": "2.5.42", "pcs": {"CASWS08": pc(None, "2.5.27", J)}}, tag)["live"])

# ───────────────────────────── Lauf (Aktionen einmal je PC und Tag) ─────────────────────────────
zp = os.path.join(TMP, "mc", "zustand.json")
gesendet, karten = [], []


def lauf(daten, jetzt, senden=True):
    a = types.SimpleNamespace(jetzt=jetzt, vm_datei=None, senden=senden, ignorieren=None, ohne_titel=True)
    return MC.lauf(a, vm=lambda t: (daten, 0), sender=lambda z, t: (gesendet.append((z, t)), True)[1], frei=set(),
                   zustand_pfad=zp, ziel="telegram:-100999", karte=lambda t, n: (karten.append((t, n)), True)[1])


werktag = heute
while werktag.weekday() >= 5:
    werktag += dt.timedelta(days=1)
wt = werktag.isoformat()
W = dt.datetime.combine(werktag, dt.time(7, 45))
daten = {"jetzt": W.timestamp(), "lebenszeichen": [], "aktiv": {}, "starts": [], "fehler": [], "kaiscribe": {
    "x_version": "2.5.42", "pcs": {"CASWS08": {"ks": "schon 2.5.42", "bruecke_version": "2.5.42"},
                                  "RAKCLIENT04": {"ks": "gesperrt 2.5.35->2.5.42 (diktat) gescheitert-x.txt, bleibt 2.5.35",
                                                  "bruecke_version": "2.5.35", "cas_heute": W.timestamp()},
                                  "CASWS10": {"ks": "schon 2.5.40", "bruecke_version": "2.5.40",
                                              "bruecke_zeit": W.timestamp() - 60}}}}
lauf(daten, wt + "T07:45", senden=False)
check("Probe (ohne --senden): nichts gesendet, keine Karte", not gesendet and not karten)
lauf(daten, wt + "T07:45")
check("Technik → EINE Kanban-Karte mit PC und Zustand, kein Text an Peter/Georg",
      len(karten) == 1 and "RAKCLIENT04 2.5.35 [gesperrt" in karten[0][0] and "Kein Handgriff von Peter/Georg" in karten[0][1],
      karten)
check("Vor Ort (heute alt benutzt, CAS seit gestern offen) → EINE Senf-Meldung mit Bitte",
      gesendet == [("telegram:-100999", "KaiScribe-Brücke veraltet an CASWS10 (2.5.40 statt 2.5.42) – bitte dort CAS "
                    "einmal schließen und neu öffnen, dann holt sie sich die neue Fassung selbst")], gesendet)
lauf(daten, wt + "T08:15")
check("08:15 derselbe Stand → keine zweite Karte, keine zweite Meldung", len(karten) == 1 and len(gesendet) == 1)
daten["kaiscribe"]["pcs"]["CASWS10"].update({"ks": "aktualisiert 2.5.40->2.5.42 (diktat)", "bruecke_version": "2.5.42",
                                              "cas_heute": W.timestamp()})
daten["kaiscribe"]["pcs"]["RAKCLIENT04"].update({"ks": "schon 2.5.42", "bruecke_version": "2.5.42"})
lauf(daten, wt + "T08:20")
log = open(MC.LOG, encoding="utf-8").read()
check("alles nachgezogen → still, Log nennt Version je PC",
      len(karten) == 1 and len(gesendet) == 1 and "bruecke X 2.5.42: CASWS08 2.5.42 [schon 2.5.42] ok" in log.splitlines()[-2]
      and "CASWS10 2.5.42 [aktualisiert 2.5.40->2.5.42 (diktat)] ok" in log, log[-600:])
kaputt = dict(daten, kaiscribe={"x_version": "2.5.42", "pcs": "kein dict"})
check("kaputte VM-Daten stören den Wächter-Check nie", lauf(kaputt, wt + "T08:25") == 0
      and "bruecke-check Fehler" in open(MC.LOG, encoding="utf-8").read())

print()
print("ALLE GRÜN" if not fails else f"{fails} FEHLER")
sys.exit(1 if fails else 0)
