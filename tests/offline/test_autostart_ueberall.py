"""Gate kaiscribe-autostart-ueberall-n1 (Georg 02.12.2026: „es soll immer überall alles laufen, wenn wir in der Früh
starten“). Befund: RAKCLIENT04/plaza bis 08:17 ohne SM-Wächter; die einzige Start-Zeile des Morgens war keinem PC
zuzuordnen. Teil 1: Lebenszeichen + PC/Benutzer. Teil 2: Wächter-Starter 2 (prüft nach, startet neu, meldet Anmeldung).
Teil 3: geplante Aufgabe „bei Anmeldung“. Teil 4: Wächter-Prozess (Start-Zeile, Lebenszeichen, Ende). Teil 5: Morgen-Check
(Auswertung, Ordi-Kalender, einmal je PC und Tag, still wenn grün) + VM-Leseteil mit Attrappen-X:.
Synthetische Daten, keine Patientendaten.  Aufruf: python3 tests/offline/test_autostart_ueberall.py"""
import datetime as dt
import importlib.util
import json
import os
import pathlib
import re
import sys
import tempfile
import time
import types
import xml.etree.ElementTree as ET

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "source_code"))
import bereitschaft as B  # noqa: E402
import config as C  # noqa: E402
import lebenszeichen as L  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else detail)
    fails += (not ok)


TMP = tempfile.mkdtemp(prefix="rks_autostart_")
ENV = {"COMPUTERNAME": "RAKCLIENT04", "USERNAME": "plaza", "USERDOMAIN": "RAK"}

# ───────────────────────────── Teil 1: Lebenszeichen + Kennung ─────────────────────────────
check("Kennung HOST/benutzer aus COMPUTERNAME/USERNAME", L.kennung(ENV) == "RAKCLIENT04/plaza", L.kennung(ENV))
check("… Sonderzeichen → _ (Dateiname auf X:), leer → pc/benutzer",
      L.kennung({"COMPUTERNAME": "PC 1", "USERNAME": "dr.ö"}) == "PC_1/dr__" and L.kennung({}) == "pc/benutzer",
      L.kennung({"COMPUTERNAME": "PC 1", "USERNAME": "dr.ö"}))
check("Datei X:\\KaiScribe\\Daten\\waechter\\<HOST>-<benutzer>.json",
      L.ORDNER_STANDARD == "X:\\KaiScribe\\Daten\\waechter" and L.pfad("O", ENV) == os.path.join("O", "RAKCLIENT04-plaza.json"))
d = L.daten("3.33.13", 4711, 1000.0, nachfolger=True, jetzt=1060.0, environ=ENV)
check("Inhalt: nur Technik (Version, Zeit, pid, PC, Benutzer, Start, Nachfolger, Zustand)",
      set(d) == {"format", "host", "benutzer", "version", "pid", "zeit", "zeit_text", "start", "nachfolger", "zustand"}
      and d["version"] == "3.33.13" and d["pid"] == 4711 and d["zeit"] == 1060.0 and d["zustand"] == "laeuft", d)
ordner = os.path.join(TMP, "waechter")
ok = L.schreiben(ordner, d, ENV)
gelesen = json.load(open(L.pfad(ordner, ENV), encoding="utf-8"))
check("schreiben: atomar, Ordner wird angelegt, kein .tmp bleibt liegen",
      ok and gelesen == d and not [n for n in os.listdir(ordner) if n.endswith(".tmp")], os.listdir(ordner))
sperre = os.path.join(TMP, "datei_statt_ordner.txt")
open(sperre, "w").close()
check("… X: fehlt (Ordner nicht anlegbar) → False, keine Ausnahme", L.schreiben(os.path.join(sperre, "x"), d, ENV) is False)
check("… WAECHTER_ORDNER = aus → nichts geschrieben", L.schreiben("aus", d, ENV) is False and L.aus("aus") and L.aus(""))
LOGS = []
uhr = {"t": 5000.0}
erfolg = {"v": True}
geschrieben = []


def schreiber(o, inhalt, env):
    geschrieben.append(inhalt)
    return erfolg["v"]


tk = L.Takt("O", "3.33.13", pid=9, log=LOGS.append, uhr=lambda: uhr["t"], environ=ENV, schreiber=schreiber)
for v in (True, True, False, False, True):
    erfolg["v"] = v
    uhr["t"] += 60
    tk.einmal()
check("Takt: ins Protokoll nur Wechsel (geschrieben / nicht schreibbar / wieder da), nicht jede Minute",
      len(LOGS) == 3 and "geschrieben" in LOGS[0] and "nicht schreibbar" in LOGS[1] and "wieder geschrieben" in LOGS[2],
      LOGS)
tk.beenden("Windows-Abmeldung")
check("… beenden schreibt Zustand „beendet“ mit Grund (Morgen-Check zählt das nicht als laufend)",
      geschrieben[-1]["zustand"] == "beendet" and geschrieben[-1]["grund"] == "Windows-Abmeldung", geschrieben[-1])
echt = L.Takt(os.path.join(TMP, "w2"), "3.33.13", log=lambda *a: None, takt_s=0.05, environ=ENV).starten()
time.sleep(0.3)
echt.beenden("Test")
check("… echter Thread: schreibt sofort und dann im Takt", echt.anzahl >= 3, echt.anzahl)

# ───────────────────────────── Teil 2: Wächter-Starter 2 ─────────────────────────────
EXE = r"X:\KaiScribe\Programm\KaiScribe.exe"
vbs = B.waechter_starter_vbs(EXE)
check("Starter 2: Kennung geändert → bestehende Starter werden beim nächsten Wächter-Start nachgezogen",
      B.WAECHTER_KENNUNG == "KaiScribe-SM-Waechter-Starter 2" and vbs.startswith("' KaiScribe-SM-Waechter-Starter 2"))
check("… wartet auf die EXE (X:) je Runde mit Frist, startet unsichtbar mit --sm-waechter",
      "If fso.FileExists(EXE) Then Exit Sub" in vbs and 'sh.Run """" & EXE & """ " & ARG, 0, False' in vbs
      and 'Const ARG = "--sm-waechter"' in vbs)
check("… prüft nach PRUEF_S, ob ein Wächter dieses Benutzers läuft, und startet bis NACHSTARTS-mal neu",
      f"Const PRUEF_S = {B.PRUEF_S}" in vbs and f"Const NACHSTARTS = {B.NACHSTARTS}" in vbs
      and "WScript.Sleep PRUEF_S * 1000" in vbs and "If versuch > NACHSTARTS Then" in vbs
      and vbs.count("If WaechterLaeuft() Then") == 3)
i = vbs.index("Function WaechterLaeuft()")
fn = vbs[i:vbs.index("End Function", i)]
check("… „läuft“ = Prozess mit --sm-waechter in der Befehlszeile UND eigener Benutzer (nicht das Fenster, nicht fremde)",
      "InStr(zeile, LCase(ARG)) > 0" in fn and "p.GetOwner(benutzer, domaene)" in fn and "LCase(benutzer) = ich" in fn, fn)
check("… wartet eine laufende CAS-Anmeldung ab, dann Ruhe (CasmedNeu.bat verbindet X: neu)",
      vbs.index("  WarteAufCas") < vbs.index("  WScript.Sleep RUHE_S * 1000") < vbs.index('sh.Run """"'))
check("… meldet die Anmeldung einmal auf X: (<HOST>-<benutzer>.anmeldung.txt) – Inhalt nur PC/Benutzer/Zeit",
      'Const ORDNER = "X:\\KaiScribe\\Daten\\waechter"' in vbs and '".anmeldung.txt"' in vbs
      and 'f.WriteLine "anmeldung " & Iso(beginn) & " " & wer & " starter 2"' in vbs
      and vbs.index("  Anmeldung") < vbs.index("  If WaechterLaeuft() Then"))
check("… Kennung im VBS wie lebenszeichen._sauber (gleiches Muster, 40 Zeichen) und ohne Selbstaufruf",
      're.Pattern = "[^A-Za-z0-9_-]"' in vbs and "Left(re.Replace(Trim(text & \"\"), \"_\"), 40)" in vbs
      and "If Sauber" not in vbs and "& Sauber" not in vbs.split("Function Sauber")[1].split("End Function")[0])
check("… WAECHTER_ORDNER = aus → keine Anmeldung auf X:", 'Const ORDNER = ""' in B.waechter_starter_vbs(EXE, ordner="aus"))


def bloecke(text):
    z = [l.strip() for l in text.splitlines() if not l.strip().startswith("'")]
    n = {k: 0 for k in ("sub", "endsub", "fn", "endfn", "do", "loop")}
    ifs = endifs = 0
    for l in z:
        n["sub"] += bool(re.match(r"^Sub \w+", l))
        n["endsub"] += l == "End Sub"
        n["fn"] += bool(re.match(r"^Function \w+", l))
        n["endfn"] += l == "End Function"
        n["do"] += bool(re.match(r"^Do(\s|$)", l))
        n["loop"] += l == "Loop"
        if re.match(r"^If .* Then$", l):
            ifs += 1
        endifs += l == "End If"
    return n, ifs, endifs


def namen_doppelt(text):
    """VBScript unterscheidet keine Groß-/Kleinschreibung: globale Dim-Namen dürfen keine Sub/Function heißen."""
    dims = set()
    for l in text.splitlines():
        if l.startswith("Dim "):
            dims |= {x.strip().lower() for x in l[4:].split(",")}
    procs = {m.group(1).lower() for m in re.finditer(r"^(?:Sub|Function) (\w+)", text, re.M)}
    consts = {m.group(1).lower() for m in re.finditer(r"^Const (\w+)", text, re.M)}
    return (dims & procs) | (consts & procs) | (dims & consts)


check("… keine Namensgleichheit Variable/Konstante/Sub (VBScript: „Name redefined“)",
      not namen_doppelt(vbs) and not namen_doppelt(B.starter_vbs(EXE)), namen_doppelt(vbs))
n, ifs, endifs = bloecke(vbs)
check("… VBS-Blöcke vollständig (Sub/Function/Do/If geschlossen)",
      n["sub"] == n["endsub"] and n["fn"] == n["endfn"] and n["do"] == n["loop"] and ifs == endifs, (n, ifs, endifs))

# ───────────────────────────── Teil 3: geplante Aufgabe „bei Anmeldung“ ─────────────────────────────
xml = B.aufgabe_xml("RAK\\plaza", r"C:\Windows\System32\wscript.exe", r"C:\Users\plaza\AppData\Roaming\KaiScribe\sm_waechter_start.vbs",
                    r"C:\Users\plaza\AppData\Roaming\KaiScribe")
ns = {"t": "http://schemas.microsoft.com/windows/2004/02/mit/task"}
baum = ET.fromstring(xml.split("?>", 1)[1])
check("Aufgabe: gültiges XML, LogonTrigger NUR für diesen Benutzer (geht ohne Admin), 20 s Verzögerung",
      baum.find("t:Triggers/t:LogonTrigger/t:UserId", ns).text == "RAK\\plaza"
      and baum.find("t:Triggers/t:LogonTrigger/t:Delay", ns).text == "PT20S")
check("… läuft interaktiv mit Benutzerrechten, keine zweite Instanz, auch im Akkubetrieb",
      baum.find("t:Principals/t:Principal/t:LogonType", ns).text == "InteractiveToken"
      and baum.find("t:Principals/t:Principal/t:RunLevel", ns).text == "LeastPrivilege"
      and baum.find("t:Settings/t:MultipleInstancesPolicy", ns).text == "IgnoreNew"
      and baum.find("t:Settings/t:DisallowStartIfOnBatteries", ns).text == "false")
check("… startet denselben Starter wie die Verknüpfung (wscript //B //Nologo \"…vbs\")",
      baum.find("t:Actions/t:Exec/t:Command", ns).text.endswith("wscript.exe")
      and baum.find("t:Actions/t:Exec/t:Arguments", ns).text
      == '//B //Nologo "C:\\Users\\plaza\\AppData\\Roaming\\KaiScribe\\sm_waechter_start.vbs"')
check("… Name je Benutzer (Aufgaben sind PC-weit)", B.aufgabe_name(ENV) == "KaiScribe SM-Waechter (plaza)"
      and B.windows_konto(ENV) == "RAK\\plaza" and B.windows_konto({}) is None)

daten, start = os.path.join(TMP, "appdata"), os.path.join(TMP, "Startup")
os.makedirs(start)
aufrufe, aufgaben = [], {}


def schtasks(args):
    aufrufe.append(list(args))
    if args[0] == "/Query":
        x = aufgaben.get(args[2])
        return (0, x) if x is not None else (1, "FEHLER: Das System kann die angegebene Datei nicht finden.")
    if args[0] == "/Create":
        roh = open(args[4], "rb").read()
        check("… XML als UTF-16 mit BOM an schtasks /Create … /XML … /F", roh[:2] == b"\xff\xfe" and args[-1] == "/F")
        aufgaben[args[2]] = roh[2:].decode("utf-16-le")
        return 0, "ERFOLGREICH"
    if args[0] == "/Delete":
        aufgaben.pop(args[2], None)
        return 0, ""
    return 1, ""


def wsh(skript):
    open(os.path.join(start, B.WAECHTER_LNK), "w").write("lnk")
    return 0


a = B.WaechterAutostart(daten, startup_ordner=start, ausfuehren=wsh, wscript="wscript.exe", schtasks=schtasks,
                        umgebung=ENV, ordner=ordner, abgeschaltet=lambda n: False)
m1 = a.sichern(EXE)
check("sichern: Starter + Verknüpfung + geplante Aufgabe angelegt (eine Protokollzeile)",
      "Starter neu" in m1 and "Verknüpfung angelegt" in m1 and "geplante Aufgabe „KaiScribe SM-Waechter (plaza)“ angelegt" in m1
      and "KaiScribe SM-Waechter (plaza)" in aufgaben, m1)
check("… Hilfs-XML danach gelöscht", not os.path.exists(os.path.join(daten, "sm_waechter_aufgabe.xml")))
check("… Starter schreibt die Anmeldung in den konfigurierten Ordner", f'Const ORDNER = "{ordner}"' in B.vbs_lesen(a.starter))
n_vor = len(aufrufe)
check("… zweiter Start: alles da → nichts zu tun (nur eine Abfrage)", a.sichern(EXE) is None and len(aufrufe) == n_vor + 1
      and aufrufe[-1][0] == "/Query", aufrufe[n_vor:])
aufgaben["KaiScribe SM-Waechter (plaza)"] = aufgaben["KaiScribe SM-Waechter (plaza)"].replace("sm_waechter_start.vbs", "alt.vbs")
m3 = a.sichern(EXE)
check("… Aufgabe zeigt auf einen anderen Starter → erneuert", m3 and "erneuert" in m3, m3)
aufgaben["KaiScribe SM-Waechter (plaza)"] = aufgaben["KaiScribe SM-Waechter (plaza)"].replace(
    "<Enabled>true</Enabled>", "<Enabled>false</Enabled>")
m3b = a.sichern(EXE)
check("… Aufgabe von Hand deaktiviert → wieder angelegt (Regel: es soll immer laufen)", m3b and "erneuert" in m3b, m3b)
b2 = B.WaechterAutostart(os.path.join(TMP, "appdata2"), startup_ordner=start, ausfuehren=wsh, wscript="wscript.exe",
                         schtasks=lambda args: (0, "") if args[0] != "/Create" else (1, "FEHLER: Zugriff verweigert"),
                         umgebung=ENV, abgeschaltet=lambda n: False)
m4 = b2.sichern(EXE)
check("… /Create scheitert (z. B. Rechte) → Grund im Protokoll, Verknüpfung bleibt der Weg",
      "NICHT angelegt (Rückgabe 1: FEHLER: Zugriff verweigert)" in m4, m4)
m5 = B.WaechterAutostart(daten, startup_ordner=start, ausfuehren=wsh, wscript="wscript.exe", schtasks=schtasks,
                         umgebung={}, abgeschaltet=lambda n: True).sichern(EXE)
check("… Verknüpfung im Task-Manager deaktiviert → Hinweis; ohne Windows-Benutzer keine Aufgabe",
      "deaktiviert" in m5 and "kein Windows-Benutzer" in m5, m5)
check("lnk_abgeschaltet: 02… an, 03… aus, kein Eintrag/kein Windows → None",
      B.lnk_abgeschaltet(lesen=lambda n: b"\x02" + bytes(11)) is False
      and B.lnk_abgeschaltet(lesen=lambda n: b"\x03" + bytes(11)) is True and B.lnk_abgeschaltet(lesen=lambda n: None) is None)
check("… außerhalb von Windows kein schtasks-Aufruf (Tests am Mac/Linux)",
      sys.platform == "win32" or B.WaechterAutostart(daten, startup_ordner=start).schtasks is None)
a.entfernen()
check("entfernen: Verknüpfung, Starter und Aufgabe weg", not os.path.exists(a.lnk) and not os.path.exists(a.starter)
      and "KaiScribe SM-Waechter (plaza)" not in aufgaben)

# ───────────────────────────── Teil 4: Wächter-Prozess + Fenster (Quelltext) ─────────────────────────────
src = (ROOT / "source_code/RaKScribe.py").read_text(encoding="utf-8")
wm = src[src.index("def sm_waechter_main("):src.index("def main():")]
check("Start-Zeile: „Wächter-Prozess <ver> gestartet (<HOST>/<user>, pid …)“",
      'log(f"[SM] Wächter-Prozess {app_version()} gestartet ({wer}, pid {os.getpid()}' in wm and "wer = _lz.kennung()" in wm)
check("… End-Zeile und Abbruch-Zeilen ebenfalls mit PC/Benutzer",
      'log(f"[SM] Wächter-Prozess endet ({wer}): {grund}")' in wm and wm.count("({wer})") >= 4)
check("… Lebenszeichen-Takt startet direkt nach der Start-Zeile, Ende schreibt „beendet“",
      wm.index("gestartet ({wer}") < wm.index("_lz.Takt(waechter_ordner") < wm.index("def autostart():")
      and "lebenszeichen.beenden(grund)" in wm)
check("… Autostart (Verknüpfung + Aufgabe) mit demselben Ordner für die Anmeldung",
      "_bs.WaechterAutostart(USER_KEY_DIR, log=log, ordner=waechter_ordner).sichern(exe)" in wm)
check("Fenster: Start des Wächter-Prozesses mit PC/Benutzer im Protokoll",
      'vom Fenster, "\n                    f"{_lz.kennung()})")' in src)
check("EXE-Bau: Modul lebenszeichen dabei", "--hidden-import=lebenszeichen" in (ROOT / ".github/workflows/build-exe.yml").read_text())
cfg = C.load_config(os.path.join(TMP, "config_neu.ini"))
p = os.path.join(TMP, "config_w.ini")
open(p, "w", encoding="utf-8").write("[SETTINGS]\nWAECHTER_ORDNER = aus\n")
check("config.ini: WAECHTER_ORDNER Standard X:\\KaiScribe\\Daten\\waechter, „aus“ möglich",
      cfg.waechter_ordner == L.ORDNER_STANDARD == B.WAECHTER_ORDNER and C.load_config(p).waechter_ordner == "aus")

# ───────────────────────────── Teil 5: Morgen-Check ─────────────────────────────
spec = importlib.util.spec_from_file_location("morgencheck", ROOT / "tools/waechter_morgencheck.py")
MC = importlib.util.module_from_spec(spec)
spec.loader.exec_module(MC)
MC.WORK = os.path.join(TMP, "mc")
MC.LOG = os.path.join(MC.WORK, "lauf.log")
JETZT = dt.datetime(2026, 12, 3, 7, 45)
J = JETZT.timestamp()


def vm_daten(lz=(), aktiv=None, starts=()):
    return {"jetzt": J, "lebenszeichen": list(lz), "aktiv": aktiv or {}, "starts": list(starts), "fehler": []}


def lz(host, alter, zustand="laeuft", benutzer="u"):
    return {"host": host, "benutzer": benutzer, "version": "3.33.13", "zeit": J - alter, "alter_s": alter,
            "zustand": zustand}


e = MC.auswerten(vm_daten([lz("CASWS14", 30), lz("CASWS10", 50), lz("RAKCLIENT04", 3600)],
                          {"CASWS10": {"bruecke": J}, "RAKCLIENT04": {"anmeldung": J}, "CASWS08": {"kaiscribe_befund": J},
                           "casws14": {"anmeldung": J}}), J)
check("auswerten: PC aktiv seit 06:00 ohne frisches Lebenszeichen → fehlt (veraltet oder gar keins)",
      e["live"] and e["fehlt"] == ["CASWS08", "RAKCLIENT04"] and e["gruen"] == ["CASWS10", "CASWS14"], e)
e2 = MC.auswerten(vm_daten([lz("CASWS10", 20, zustand="beendet"), lz("CASWS10", 40, benutzer="cas")],
                           {"CASWS10": {"bruecke": J}}), J)
check("… irgendein Benutzer am PC mit frischem „laeuft“ genügt; „beendet“ zählt nicht", e2["fehlt"] == [], e2)
e3 = MC.auswerten(vm_daten([lz("CASWS10", 20, zustand="beendet")], {"CASWS10": {"bruecke": J}}), J)
check("… nur „beendet“ → fehlt", e3["fehlt"] == ["CASWS10"], e3)
check("… PC ohne Anmeldung/Nutzung seit 06:00 → nicht gemeldet (niemand da)",
      MC.auswerten(vm_daten([lz("CASWS14", 30)], {}), J)["fehlt"] == [])
check("… noch kein einziges Lebenszeichen in 7 Tagen → nicht live (still bis zum Einspielen)",
      not MC.auswerten(vm_daten([], {"CASWS10": {"bruecke": J}}), J)["live"]
      and not MC.auswerten(vm_daten([lz("CASWS10", 8 * 86400)], {"CASWS10": {"bruecke": J}}), J)["live"])
check("… ignorierte PCs (z. B. Test-VM) nie gemeldet",
      MC.auswerten(vm_daten([lz("CASWS14", 30)], {"DEXA-VM": {"rakscribe_log": J}}), J, ignorieren=["dexa-vm"])["fehlt"] == [])
check("Meldung: kurz, PC + Bitte, keine Namen/Nummern",
      MC.meldung(["RAKCLIENT04"]) == "Senf-Programm läuft nicht auf RAKCLIENT04 – bitte KaiScribe.exe einmal starten")
kal = os.path.join(TMP, "ordifrei", "2026-11")
os.makedirs(kal)
open(os.path.join(kal, "ergebnis.md"), "w", encoding="utf-8").write(
    "…\nORDIFREI=teilweise ZU=2026-12-07,2026-12-08,2026-12-24 TEILWEISE=2026-12-28 08:00-12:00 GRUND=x\n")
frei = MC.ordifreie_tage(os.path.join(TMP, "ordifrei", "*", "ergebnis.md"))
check("Ordi-Kalender: ZU=-Tage aus ergebnis.md; Teil-Tage (Vormittag offen) zählen als Ordi-Tag",
      frei == {dt.date(2026, 12, 7), dt.date(2026, 12, 8), dt.date(2026, 12, 24)}
      and MC.ordi_tag(dt.date(2026, 12, 28), frei)[0], frei)
check("… Wochenende und ZU-Tag → kein Check", not MC.ordi_tag(dt.date(2026, 12, 5), frei)[0]
      and not MC.ordi_tag(dt.date(2026, 12, 7), frei)[0] and MC.ordi_tag(dt.date(2026, 12, 3), frei)[0])
check("SENF_GRUPPE aus den Opus-Senf-Einstellungen (gleiches Ziel wie die übrigen Senf-Meldungen)",
      MC.senf_ziel(os.path.join(TMP, "fehlt.conf")) == "" and (
          open(os.path.join(TMP, "e.conf"), "w").write("# x\nSENF_GRUPPE=-1001234567890\n") > 0
          and MC.senf_ziel(os.path.join(TMP, "e.conf")) == "telegram:-1001234567890"))

gesendet = []
zp = os.path.join(TMP, "mc", "zustand.json")


def lauf(daten, jetzt="2026-12-03T07:45", senden=True, frei_tage=frozenset(), sender_ok=True):
    args = types.SimpleNamespace(jetzt=jetzt, vm_datei=None, senden=senden, ignorieren=None, ohne_titel=True)
    return MC.lauf(args, vm=lambda tag: (daten, 0), sender=lambda z, t: (gesendet.append((z, t)), sender_ok)[1],
                   frei=set(frei_tage), zustand_pfad=zp, ziel="telegram:-100999")


rot = vm_daten([lz("CASWS14", 30)], {"RAKCLIENT04": {"anmeldung": J}, "CASWS08": {"bruecke": J}})
rc1 = lauf(rot)
check("lauf 07:45: EINE Meldung für alle fehlenden PCs, Exit 0",
      rc1 == 0 and gesendet == [("telegram:-100999", "Senf-Programm läuft nicht auf CASWS08, RAKCLIENT04 – bitte "
                                 "KaiScribe.exe einmal starten")], gesendet)
rc2 = lauf(rot, jetzt="2026-12-03T08:15")
check("… 08:15 dieselben PCs → keine zweite Meldung (je PC und Tag einmal)", rc2 == 0 and len(gesendet) == 1, gesendet)
rot2 = vm_daten([lz("CASWS14", 30)], {"RAKCLIENT04": {"anmeldung": J}, "CASWS10": {"bruecke": J}})
lauf(rot2, jetzt="2026-12-03T08:15")
check("… 08:15 ein neuer PC → nur dieser", gesendet[-1][1].startswith("Senf-Programm läuft nicht auf CASWS10 –"), gesendet)
n = len(gesendet)
check("… alles grün → still", lauf(vm_daten([lz("CASWS10", 30)], {"CASWS10": {"bruecke": J}}),
                                  jetzt="2026-12-04T07:45") == 0 and len(gesendet) == n)
check("… ordifreier Tag / Wochenende → still, VM wird gar nicht gelesen",
      MC.lauf(types.SimpleNamespace(jetzt="2026-12-07T07:45", vm_datei=None, senden=True, ignorieren=None, ohne_titel=True),
              vm=lambda tag: (_ for _ in ()).throw(AssertionError("VM gelesen")), frei={dt.date(2026, 12, 7)},
              zustand_pfad=zp) == 0
      and MC.lauf(types.SimpleNamespace(jetzt="2026-12-05T07:45", vm_datei=None, senden=True, ignorieren=None, ohne_titel=True),
                  vm=lambda tag: (_ for _ in ()).throw(AssertionError("VM gelesen")), frei=set(), zustand_pfad=zp) == 0)
check("… VM nicht lesbar → Exit 3, keine Meldung", MC.lauf(
    types.SimpleNamespace(jetzt="2026-12-09T07:45", vm_datei=None, senden=True, ignorieren=None, ohne_titel=True),
    vm=lambda tag: (None, 255), frei=set(), zustand_pfad=zp) == 3 and len(gesendet) == n)
check("… Zustellung scheitert → Exit 4, PC bleibt ungemeldet (nächster Lauf versucht es wieder)",
      lauf(vm_daten([lz("CASWS14", 30)], {"CASWS09": {"bruecke": J}}), jetzt="2026-12-09T07:45", sender_ok=False) == 4
      and "CASWS09" not in json.load(open(zp)).get("2026-12-09", {}).get("gemeldet", []))
check("… ohne --senden nur Probe (nichts gesendet)",
      lauf(vm_daten([lz("CASWS14", 30)], {"CASWS11": {"bruecke": J}}), jetzt="2026-12-10T07:45", senden=False) == 0
      and not any("CASWS11" in t for _, t in gesendet))
logtext = open(MC.LOG, encoding="utf-8").read()
check("Log: nur PC-Namen, Quellen, Zähler, Uhrzeiten", "GEMELDET" in logtext and "still: alles grün" in logtext
      and not re.search(r"\d{8,}", logtext.replace("-100999", "")), logtext[-400:])

# VM-Leseteil mit Attrappen-X: (Pfade auf TMP umgebogen)
spec = importlib.util.spec_from_file_location("mc_vm", ROOT / "tools/vm/waechter_morgencheck_vm.py")
V = importlib.util.module_from_spec(spec)
spec.loader.exec_module(V)
X = os.path.join(TMP, "X")
w = os.path.join(X, "waechter")
prot = os.path.join(X, "protokolle")
lae = os.path.join(X, "laeufe")
for o in (w, prot, lae):
    os.makedirs(o)
heute = dt.date.today()
ab = dt.datetime(heute.year, heute.month, heute.day, 0, 0).timestamp()
jetzt = time.time()
L.schreiben(w, L.daten("3.33.13", 11, jetzt - 100, jetzt=jetzt - 30, environ=ENV), ENV)
open(os.path.join(w, "RAKCLIENT04-plaza.anmeldung.txt"), "w").write("anmeldung 2026-12-03 07:20:01 RAKCLIENT04/plaza starter 2\r\n")
open(os.path.join(w, "CAS-WS-9-dr-x.anmeldung.txt"), "w").write("anmeldung 2026-12-03 07:21:00 CAS-WS-9/dr-x starter 2\r\n")
open(os.path.join(prot, "bruecke_CASWS10.log"), "w", encoding="utf-8").write(
    f"{heute - dt.timedelta(days=1)} 17:00:00 alt\n{heute} 00:00:05 [rakscribe] gestartet: X:\\…\n")
json.dump({"rechner": "CASWS08", "nr": "20261203001", "stt": "geheim"}, open(os.path.join(lae, "a.json"), "w"))
rl = os.path.join(X, "rakscribe.log")
z = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(max(ab + 1, jetzt - 60)))
open(rl, "w", encoding="utf-8").write(
    f"[{z}] [SM] Wächter-Prozess 3.33.13 gestartet (CASWS08/kp, pid 7; Senf kp; IB Lab kp)\n"
    f"[{z}] [SM] Wächter-Prozess 3.33.12 gestartet (pid 9; Senf kp; IB Lab kp)\n")
V.WAECHTER, V.PROTOKOLLE, V.LAEUFE, V.RL = w, [prot], [lae], [rl]
alt_argv = sys.argv
sys.argv = ["x", "--ab", "00:00"]
import contextlib, io  # noqa: E401,E402
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    V.main()
sys.argv = alt_argv
aus = buf.getvalue()
vd = MC.vm_json(aus)
check("VM-Leseteil: genau eine Zeile MORGENCHECK_JSON", aus.count("\n") == 1 and vd is not None, aus[:300])
check("… Lebenszeichen mit Alter (von der VM gerechnet) und Zustand",
      [(x["host"], x["benutzer"], x["zustand"]) for x in vd["lebenszeichen"]] == [("RAKCLIENT04", "plaza", "laeuft")]
      and 0 <= vd["lebenszeichen"][0]["alter_s"] < 120, vd["lebenszeichen"])
check("… Anmeldungen aus dem Inhalt (PC/Benutzer mit „-“ richtig getrennt)",
      sorted((x["host"], x["benutzer"]) for x in vd["anmeldungen"]) == [("CAS-WS-9", "dr-x"), ("RAKCLIENT04", "plaza")],
      vd["anmeldungen"])
check("… Nutzung: Brücke (nur Zeilen von heute ab --ab), KaiScribe-Befund (nur „rechner“), rakscribe.log mit PC",
      set(vd["aktiv"]) == {"CASWS10", "CASWS08", "RAKCLIENT04", "CAS-WS-9"} and "bruecke" in vd["aktiv"]["CASWS10"]
      and set(vd["aktiv"]["CASWS08"]) == {"kaiscribe_befund", "rakscribe_log"}, vd["aktiv"])
check("… Start-Zeilen mit PC (alte Zeilen ohne PC werden nicht geraten)",
      [(s["host"], s["benutzer"], s["version"]) for s in vd["starts"]] == [("CASWS08", "kp", "3.33.13")], vd["starts"])
check("… nie Diktatnummer oder Text aus den Lauf-Dateien", "20261203001" not in aus and "geheim" not in aus)
e = MC.auswerten(vd, vd["jetzt"])
check("… zusammen: RAKCLIENT04 grün, CASWS08/CASWS10/CAS-WS-9 ohne Lebenszeichen → fehlt",
      e["gruen"] == ["RAKCLIENT04"] and e["fehlt"] == ["CAS-WS-9", "CASWS08", "CASWS10"], e)

print()
print("ALLE GRÜN" if not fails else f"{fails} FEHLER")
sys.exit(1 if fails else 0)
