"""Gate kaiscribe-wortlaut-training-n1 (Georg Riegler 20.12.2026): Reiter „Wortlautliste“ der KaiScribe-Übung.

Teil 1: Liste aus dem Sheet (training.liste_bauen): Blätter wie im Sheet, ohne Erklärung/Mammo/DEXA, ohne Original-Varianten/
        Beispiele, Kurzliste/„Automatisch übernommen“ = derselbe Zeilen-Schlüssel wie das Regionsblatt, jede Zeile hat eine
        Untersuchung, die die Ordi-Kette kennt (Gerüst da).
Teil 2: Kette (wortlaut_modul.befund, nur_befund der Fassung): Beschreibung/Ergebnis/weggefallene Normalsätze.
Teil 3: Dienst über HTTP mit dem Modul: Anmeldung, Liste, Befund, Speichern (Versuche), Bestätigen, Reiter-Knopf in der
        Übungs-Seite; Schalter-Datei aus → sofort 404 + kein Knopf, Übung läuft weiter; Modul entfernt (WM = None) → Dienst
        wie vorher. HARTE SPERRE: 0 ausgehende Verbindungen/Unterprozesse; statisch nur erlaubte Importe.
Teil 4: Lernweg: bestätigter Wortlaut (georg_wortlaute.json) greift ohne KI für denselben Abschnitt + dasselbe Diktat,
        anderes Diktat → wie vorher Prompt; Datei leer/fehlt → KaiScribe wie vorher; training_regeln schreibt Eintrag +
        Soll-Fall + Register (in einer Kopie). Sheet-Spalten: nur neue Spalten, nie bestehende Zellen.
Synthetische Daten, keine Patientendaten. Aufruf: python3 tests/offline/test_wortlaut_modul.py"""
import ast
import http.client
import json
import os
import pathlib
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import datetime as dt

ROOT = pathlib.Path(__file__).resolve().parents[2]
UE = ROOT / "tools" / "uebung"
WL = ROOT / "tools" / "wortlaut"
sys.path.insert(0, str(UE))
sys.path.insert(0, str(WL))
sys.path.insert(0, str(ROOT / "source_code"))
import uebung_kern as K  # noqa: E402
import uebung_dienst as D  # noqa: E402
import wortlaut_modul as WM  # noqa: E402
import training as T  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else str(detail)[:900])
    fails += (not ok)


# ── Teil 1: Liste ──
werte = {
    "Erklärung": [["Text"]],
    "Kurzliste Georg": [T_KOPF := ["Nr", "Region", "Struktur", "Befund", "Grad/Seite", "Vorschlag Beschreibung",
                                    "Vorschlag Ergebnis", "Häufigkeit", "davon Vertreter (Kürzel)",
                                    "3 häufigste Original-Varianten (maskiert)", "Georg: ja/nein/ändern", "Kommentar",
                                    "Hinweis (KI)", "Warum vorgelegt"],
                        ["1", "Mammo", "Mamma", "Fibroadenom", "", "x", "y", "50", "", "GEHEIM-ORIGINAL", "", "", "", ""],
                        ["2", "Abdomen", "Leber", "Steatosis hepatis", "<Grad>", "Die Leber <Grad> echoreich.",
                         "<Grad> Steatosis hepatis.", "451", "", "GEHEIM-ORIGINAL", "", "", "⚠ uneinheitlich", ""]],
    "Abdomen": [T_KOPF[:13], ["1", "Abdomen", "Leber", "Steatosis hepatis", "<Grad>", "Die Leber <Grad> echoreich.",
                              "<Grad> Steatosis hepatis.", "451", "", "GEHEIM-ORIGINAL", "", "", ""]],
    "Mammo": [T_KOPF[:13], ["1", "Mammo", "Mamma", "Zyste", "", "a", "b", "9", "", "", "", "", ""]],
    "DEXA": [T_KOPF[:13], ["1", "DEXA", "LWS", "Osteopenie", "", "a", "b", "9", "", "", "", "", ""]],
    "Wörter": [["Nr", "Wort", "Art", "übliche Schreibweise", "Region", "in Befunden", "davon Vertreter", "Beispiel (maskiert)"],
               ["1", "hautparallel", "Fachbegriff", "", "Mammo", "25", "", "GEHEIM-BEISPIEL"],
               ["2", "Transparenzminderungen", "Fachbegriff", "", "Thorax", "25", "", "GEHEIM-BEISPIEL"]],
}
li = T.liste_bauen(werte)
namen = [b["name"] for b in li["blaetter"]]
check("Liste: Blätter in Sheet-Reihenfolge ohne Erklärung/Mammo/DEXA", namen == ["Kurzliste Georg", "Abdomen", "Wörter"], namen)
roh = json.dumps(li, ensure_ascii=False)
check("Liste: keine Original-Varianten/Beispiele (maskierte Originalsätze)", "GEHEIM" not in roh, roh[:300])
check("Liste: keine Mammo/DEXA-Zeile (auch nicht in Kurzliste/Wörtern)",
      not [z for b in li["blaetter"] for z in b["zeilen"] if z["region"] in ("Mammo", "DEXA")])
k1 = li["blaetter"][0]["zeilen"][0]["key"]
k2 = li["blaetter"][1]["zeilen"][0]["key"]
check("Liste: Kurzliste-Zeile = Regionsblatt-Zeile (ein Schlüssel, einmal grün)", k1 == k2 == "abdomen|leber|steatosis hepatis", (k1, k2))
check("Liste: ⚠ (Originale uneinheitlich) übernommen", li["blaetter"][0]["zeilen"][0]["schwierig"] is True)
check("Liste: Untersuchung je Zeile (Abdomen → Sono Abdomen)", li["blaetter"][1]["zeilen"][0]["l"] == "abd")
check("Liste: Struktur wählt Untersuchung (Hüfte/Becken ISG → ISG, Fuß Sprunggelenke → OSG, Schulter Sehne → Sono)",
      (T.leistung_fuer("Hüfte/Becken", "ISG"), T.leistung_fuer("Fuß", "Sprunggelenke"), T.leistung_fuer("Schulter", "Supraspinatussehne"),
       T.leistung_fuer("Hüfte/Becken", "Becken")) == ("sig", "osg", "soschr", "becken"))

echt = json.loads((UE / "wortlaut_liste.json").read_text(encoding="utf-8"))
z_alle = [z for b in echt["blaetter"] for z in b["zeilen"]]
check(f"Liste (Repo): {len(echt['blaetter'])} Blätter, {len(z_alle)} Zeilen, keine Mammo/DEXA",
      len(z_alle) > 900 and not [b for b in echt["blaetter"] if b["name"] in ("Mammo", "DEXA", "Erklärung")]
      and not [z for z in z_alle if z["region"] in ("Mammo", "DEXA")], [b["name"] for b in echt["blaetter"]])
check("Liste (Repo): ohne Varianten-/Beispiel-Spalten", not any(k in z for z in z_alle for k in ("varianten", "beispiel")))
check("Liste (Repo): jede Zeile hat eine bekannte Untersuchung", all(z["l"] in echt["leistungen"] for z in z_alle),
      sorted({z["l"] for z in z_alle} - set(echt["leistungen"])))

import befund_kette as BK  # noqa: E402
F = BK.fassung(str(ROOT / "source_code"))
ohne = []
for k, L in T.LEISTUNGEN.items():
    if k == "usnerv":           # Nerven-Sono: Vorlage erst aus dem Diktat (Nerv) – Prüfung in Teil 2
        continue
    st = F.nur_befund([], [dict(L)], None, kuerzel="rg") or {}
    if "## Befund" not in (st.get("text") or ""):
        ohne.append(k)
check("Kette: jede Untersuchung der Liste hat ein Ordi-Gerüst", not ohne, ohne)


# ── Teil 2: Kette ──
class _Dummy:
    def __init__(self, basis):
        self.basis = basis

    def manifest(self):
        return None

    def ks_quelle(self, version=None):
        return str(ROOT / "source_code"), "prog"


dd = _Dummy(tempfile.mkdtemp())
zk = {z["key"]: z for z in z_alle}
st = next(z for z in z_alle if z["befund"] == "Steatosis hepatis")
e = WM.befund(dd, "rg", st["key"], "Mäßiggradige Steatosis hepatis.", {})
check("Kette: Beschreibung = neue Befund-Sätze (Steatose)", "Mäßiggradig erhöhte Echogenität des Leberparenchyms." in e["beschreibung"], e)
check("Kette: Ergebnis wie die Ordi", e["ergebnis"] == "Mäßiggradige Steatosis hepatis.", e["ergebnis"])
check("Kette: weggefallener Normalsatz genannt", "Die Leber von normaler Form, Größe und Struktur." in e["normal_weg"], e["normal_weg"])
nerv = next(z for z in z_alle if z["region"] == "Nerven-Sono")
e2 = WM.befund(dd, "rg", nerv["key"], "Der Nervus medianus im Karpaltunnel aufgetrieben.", {})
check("Kette: Nerven-Sono ohne Gerüst → nur der diktierte Satz als Beschreibung",
      e2["beschreibung"] == "Der Nervus medianus im Karpaltunnel aufgetrieben.", e2["beschreibung"])
oma = next(z for z in z_alle if z["region"] == "Schulter" and "Omarthrose" in z["befund"])
e3 = WM.befund(dd, "rg", oma["key"], "Geringgradige Omarthrose.", {})
check("Kette: KI-Schritt meldet sich als Prompt (wie Übung/Ordi), Abschnitt-Schlüssel gemerkt",
      len(e3["prompts"]) == 1 and WM._abschnitte({e3["prompts"][0]["id"]: "{}"}), e3.get("prompts"))
check("Kette: Abschnitt-Schlüssel ≡ beschreibung.abschnitt_schluessel",
      WM.abschnitt_schluessel(e3["prompts"][0]["prompt"]) == __import__("beschreibung").abschnitt_schluessel(e3["prompts"][0]["prompt"]))

# ── Teil 3: Dienst über HTTP ──
ausgaenge = []
_oc, _occ, _op, _os = socket.socket.connect, socket.create_connection, subprocess.Popen, os.system


def _im_server():
    return threading.current_thread() is not threading.main_thread()


def _connect(self, adr):
    if _im_server():
        ausgaenge.append(("connect", str(adr)))
        raise OSError("gesperrt")
    return _oc(self, adr)


def _cc(*a, **k):
    if _im_server():
        ausgaenge.append(("cc", str(a[:1])))
        raise OSError("gesperrt")
    return _occ(*a, **k)


class _Popen:
    def __init__(self, *a, **k):
        ausgaenge.append(("popen", str(a[:1])[:60]))
        raise OSError("gesperrt")


socket.socket.connect, socket.create_connection, subprocess.Popen = _connect, _cc, _Popen
os.system = lambda *a: ausgaenge.append(("system", "")) or 1

with tempfile.TemporaryDirectory() as td:
    basis = pathlib.Path(td) / "basis"
    (basis / "daten" / "20261123").mkdir(parents=True)
    (basis / "web").mkdir()
    (basis / "web" / "index.html").write_text("<!doctype html><html><head><title>KaiScribe</title></head><body></body></html>",
                                              encoding="utf-8")
    (basis / "daten" / "20261123" / "anonym.json").write_text(json.dumps({"tag": "20261123", "faelle": []}), encoding="utf-8")
    (basis / "konten.json").write_text(json.dumps({"kp": K.kennwort_hash("kp-pass-1"), "rg": K.kennwort_hash("rg-pass-1")}),
                                       encoding="utf-8")
    wweb = pathlib.Path(td) / "wortlaut_web"
    (wweb / "assets").mkdir(parents=True)
    (wweb / "index.html").write_text("<!doctype html><title>Wortlautliste</title>", encoding="utf-8")
    (wweb / "assets" / "a.js").write_text("console.log(1)", encoding="utf-8")
    WM.WEB = str(wweb)
    dienst = D.Dienst(str(basis), uhr=lambda: dt.datetime(2026, 12, 21, 20, 0))
    dienst.ks_prog = str(ROOT / "source_code")
    srv = D.server(dienst, "127.0.0.1", 0)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()

    def req(meth, pfad, body=None, token=None):
        c = http.client.HTTPConnection("127.0.0.1", port, timeout=30)
        hd = {"Authorization": "Bearer " + token} if token else {}
        b = json.dumps(body).encode() if body is not None else None
        if b is not None:
            hd["Content-Type"] = "application/json"
        c.request(meth, pfad, body=b, headers=hd)
        r = c.getresponse()
        daten = r.read()
        c.close()
        try:
            return r.status, json.loads(daten.decode())
        except ValueError:
            return r.status, daten.decode("utf-8", "replace")

    s, j = req("GET", "/api/wortlaut/liste")
    check("HTTP: Liste ohne Anmeldung → 401", s == 401, s)
    s, j = req("POST", "/api/anmelden", {"kuerzel": "rg", "kennwort": "rg-pass-1"})
    tk = j["token"]
    s, j = req("GET", "/api/wortlaut/liste", token=tk)
    check("HTTP: Liste mit Anmeldung (Blätter + Stand leer)", s == 200 and j["liste"]["blaetter"] and j["stand"] == {}, s)
    s, html = req("GET", "/")
    check("HTTP: Übungs-Seite hat den Reiter-Knopf", s == 200 and "/wortlaut/reiter.js" in html, html[:300])
    s, js = req("GET", "/wortlaut/reiter.js")
    check("HTTP: Reiter-Skript", s == 200 and "Wortlautliste" in js and "/api/wortlaut/code" in js, s)
    s, html = req("GET", "/wortlaut/")
    check("HTTP: eigene Seite /wortlaut/", s == 200 and "Wortlautliste" in html, html[:200])
    s, x = req("GET", "/wortlaut/assets/a.js")
    check("HTTP: eigene Seite liefert ihre Dateien", s == 200 and "console.log" in x, s)
    s, x = req("GET", "/wortlaut/../../konten.json")
    check("HTTP: kein Pfad-Ausbruch aus wortlaut_web", "pass" not in str(x) and "pbkdf2" not in str(x).lower(), x)
    s, j = req("POST", "/api/wortlaut/befund", {"key": st["key"], "diktat": "Mäßiggradige Steatosis hepatis.", "antworten": {}}, token=tk)
    check("HTTP: Befund (live-Kette)", s == 200 and j["ergebnis"] == "Mäßiggradige Steatosis hepatis.", j)
    s, j2 = req("POST", "/api/wortlaut/befund", {"key": "gibt|es|nicht", "diktat": "x", "antworten": {}}, token=tk)
    check("HTTP: unbekannte Zeile → 400", s == 400, s)
    s, j2 = req("POST", "/api/wortlaut/befund", {"key": st["key"], "diktat": "x", "antworten": {"nicht-hex": "y"}}, token=tk)
    check("HTTP: Antwort-Schlüssel geprüft → 400", s == 400, s)
    for n in (1, 2):
        s, j2 = req("POST", "/api/wortlaut/speichern", {"key": st["key"], "blatt": "Abdomen", "roh": f"mäßiggradige steatosis hepatis {n}",
                                                         "diktat": "Mäßiggradige Steatosis hepatis.", "beschreibung": j["beschreibung"],
                                                         "ergebnis": j["ergebnis"], "text": j["text"], "normal_weg": j["normal_weg"],
                                                         "hinweise": [], "fassung": j["fassung"], "ms": 900}, token=tk)
    check("HTTP: Speichern – letzter Stand + Versuche (2)", s == 200 and j2["versuche"] == 2, j2)
    s, j2 = req("GET", "/api/wortlaut/liste", token=tk)
    check("HTTP: Stand: Ergebnis da, noch nicht bestätigt", j2["stand"][st["key"]]["diktat"] and not j2["stand"][st["key"]]["bestaetigt"],
          j2["stand"])
    s, j2 = req("POST", "/api/wortlaut/bestaetigen", {"key": oma["key"]}, token=tk)
    check("HTTP: Bestätigen ohne Diktat → 409", s == 409, s)
    s, j2 = req("POST", "/api/wortlaut/bestaetigen", {"key": st["key"]}, token=tk)
    s, j2 = req("GET", "/api/wortlaut/liste", token=tk)
    check("HTTP: nächste Zeile angetippt → bestätigt (grün)", j2["stand"][st["key"]]["bestaetigt"] is True, j2["stand"])
    gesp = json.loads((basis / "wortlaut" / "rg.json").read_text(encoding="utf-8"))["zeilen"][st["key"]]
    check("Ablage: <basis>/wortlaut/rg.json mit STT-Rohtext je Versuch, Diktat, Zeit",
          [v["roh"] for v in gesp["versuche"]] == ["mäßiggradige steatosis hepatis 1", "mäßiggradige steatosis hepatis 2"]
          and gesp["bestaetigt"] and gesp["zeit"], gesp)
    s, j2 = req("GET", "/api/wortlaut/liste", token=None)
    s, j3 = req("POST", "/api/anmelden", {"kuerzel": "kp", "kennwort": "kp-pass-1"})
    s, j3 = req("GET", "/api/wortlaut/liste", token=j3["token"])
    check("HTTP: Stand je Kürzel getrennt (kp sieht rg nicht)", j3["stand"] == {}, j3["stand"])
    s, j2 = req("POST", "/api/wortlaut/code", {}, token=tk)
    check("HTTP: Einmal-Code für den Seitenwechsel", s == 200 and j2.get("code"), j2)
    s, j3 = req("POST", "/api/anmelden", {"wechsel": j2["code"]})
    check("HTTP: Code meldet ohne Kennwort an (einmalig)", s == 200 and j3["kuerzel"] == "rg", j3)

    # Schalter-Datei: aus → sofort
    (basis / WM.SCHALTER).write_text("aus", encoding="utf-8")
    s, j2 = req("GET", "/api/wortlaut/liste", token=tk)
    check("AUS (Schalter-Datei): Liste → 404 „aus“, ohne Neustart", s == 404 and j2.get("fehler") == "aus", (s, j2))
    s, html = req("GET", "/")
    check("AUS: kein Reiter-Knopf in der Übung", "/wortlaut/reiter.js" not in html, html[:300])
    s, j2 = req("GET", "/api/tage", token=tk)
    check("AUS: Übung läuft weiter (/api/tage)", s == 200, s)
    (basis / WM.SCHALTER).unlink()
    s, j2 = req("GET", "/api/wortlaut/liste", token=tk)
    check("AN (Schalter-Datei gelöscht): sofort wieder da, Stand erhalten", s == 200 and j2["stand"][st["key"]]["bestaetigt"], s)

    # Modul entfernt (Datei fehlt → WM = None)
    wm = D.WM
    D.WM = None
    s, html = req("GET", "/")
    check("ENTFERNT: Übungs-Seite ohne Reiter", s == 200 and "wortlaut" not in html, html[:300])
    s, j2 = req("GET", "/api/wortlaut/liste", token=tk)
    check("ENTFERNT: /api/wortlaut/… unbekannt (kein Absturz)", s in (400, 404), s)
    s, j2 = req("GET", "/api/tage", token=tk)
    check("ENTFERNT: Übung läuft wie vorher", s == 200, s)
    D.WM = wm
    srv.shutdown()
    srv.server_close()

socket.socket.connect, socket.create_connection, subprocess.Popen, os.system = _oc, _occ, _op, _os
check("SPERRE: 0 ausgehende Verbindungen/Unterprozesse (Modul im Dienst)", ausgaenge == [], ausgaenge)

baum = ast.parse((UE / "wortlaut_modul.py").read_text(encoding="utf-8"))
imp = {a.name for n in ast.walk(baum) if isinstance(n, ast.Import) for a in n.names} | \
      {n.module for n in ast.walk(baum) if isinstance(n, ast.ImportFrom)}
check("SPERRE statisch: wortlaut_modul nur Stdlib + befund_kette",
      imp <= {"__future__", "datetime", "json", "mimetypes", "os", "re", "threading", "hashlib", "befund_kette", "wortlaut_hoeren", "wortlaut_texte"}, imp)
baum_h = ast.parse((UE / "wortlaut_hoeren.py").read_text(encoding="utf-8"))
imp_h = {a.name for n in ast.walk(baum_h) if isinstance(n, ast.Import) for a in n.names} | \
        {n.module for n in ast.walk(baum_h) if isinstance(n, ast.ImportFrom)}
check("SPERRE statisch: wortlaut_hoeren nur Stdlib ohne Netz", imp_h <= {"__future__", "difflib", "importlib.util", "json", "os", "re"}, imp_h)
roh_m = (UE / "wortlaut_modul.py").read_text(encoding="utf-8")
check("SPERRE statisch: kein exec/eval/os.system", not any(x in roh_m for x in ("os.system(", "startfile(", "eval(", "exec(", "__import__(")))
roh_d = (UE / "uebung_dienst.py").read_text(encoding="utf-8")
check("EIGENSTÄNDIG: Dienst kennt das Modul nur über die Haken (Import optional, zustaendig/get/post/index_einhaengen)",
      roh_d.count("WM.") == 6 and "except ImportError" in roh_d and "WM = None" in roh_d, roh_d.count("WM."))
for d_ in ("uebung.ts", "App.tsx", "nurBefund.ts", "uebungKette.ts"):
    check(f"EIGENSTÄNDIG: web_app/src/{d_} kennt den Reiter nicht", "wortlaut" not in (ROOT / "web_app" / "src" / d_).read_text(encoding="utf-8").lower())
vm = (UE / "vm_uebung.py").read_text(encoding="utf-8")
check("Paket: Modul kommt nur mit, wenn seine Dateien da sind", "WORTLAUT_PROG" in vm and "wortlaut_web_bauen" in vm)

# ── Teil 4: Lernweg ──
import beschreibung as BS  # noqa: E402
with tempfile.TemporaryDirectory() as td:
    gp = pathlib.Path(td) / "georg_wortlaute.json"
    p = e3["prompts"][0]["prompt"]
    antwort = json.dumps({"ersetzen": [], "ergaenzen": []})
    # bestätigte Antwort = die, die der Arzt im Reiter gesehen und bestätigt hat (hier: Normalsatz einschränken)
    saetze = [z for z in p.split("<abschnitt>", 1)[1].split("\n") if z.startswith("[")]
    nr_normal = next(int(z[1:z.index("]")]) for z in saetze if "(NORMAL)" in z and "Weichteile" in z)
    antwort = json.dumps({"ersetzen": [{"nr": nr_normal, "neu": "Unauffällige Weichteile, bestätigt."}], "ergaenzen": []})
    gp.write_text(json.dumps({"eintraege": [{"id": "wl-rg-test", "aktiv": True, "region": "Schulter", "befund": "Omarthrose",
                                             "diktat": "Geringgradige Omarthrose.", "beschreibung": "x", "ergebnis": "y",
                                             "abschnitte": [{"schluessel": BS.abschnitt_schluessel(p), "antwort": antwort}]}]}),
                  encoding="utf-8")
    os.environ["KAISCRIBE_GEORG_WORTLAUTE"] = str(gp)
    e4 = WM.befund(dd, "rg", oma["key"], "Geringgradige Omarthrose.", {})
    check("LERNEN: gleicher Abschnitt + gleiches Diktat → bestätigte Antwort ohne KI (kein Prompt)", e4["prompts"] == [], e4.get("prompts"))
    check("LERNEN: Hinweis „nach bestätigtem Wortlaut“", BS.HINWEIS_GEORG in " ".join(e4["hinweise"]), e4["hinweise"])
    check("LERNEN: Antwort wirkt (Normalsatz ersetzt)", "Unauffällige Weichteile, bestätigt." in e4["text"]
          and "Normale Weichteile." not in e4["text"], e4["text"])
    e5 = WM.befund(dd, "rg", oma["key"], "Mäßiggradige Omarthrose.", {})
    check("LERNEN: anderes Diktat → wie vorher KI-Prompt", len(e5["prompts"]) == 1, e5.get("prompts"))
    check("LERNEN: Wortlaut steht der KI als Ordi-Wortlaut zur Verfügung", "(bestätigt, Diktat „Geringgradige Omarthrose.“)"
          in e5["prompts"][0]["prompt"], e5["prompts"][0]["prompt"][-800:])
    gp.write_text(json.dumps({"eintraege": []}), encoding="utf-8")
    e6 = WM.befund(dd, "rg", oma["key"], "Geringgradige Omarthrose.", {})
    check("LERNEN: leere Datei → KaiScribe wie vorher (Prompt)", len(e6["prompts"]) == 1 and e6["prompts"][0]["id"] == e3["prompts"][0]["id"],
          e6.get("prompts"))
    os.environ.pop("KAISCRIBE_GEORG_WORTLAUTE")
check("LERNEN: Repo-Datei georg_wortlaute.json gültig + im EXE-Bündel",
      isinstance(json.loads((ROOT / "georg_wortlaute.json").read_text(encoding="utf-8"))["eintraege"], list)
      and '--add-data "../georg_wortlaute.json;."' in (ROOT / ".github" / "workflows" / "build-exe.yml").read_text(encoding="utf-8"))

# training_regeln in einer Kopie des Repos (Dateien), Kette = Repo
import training_regeln as TR  # noqa: E402
with tempfile.TemporaryDirectory() as td:
    kopie = {}
    for name, ziel in (("GEORG", "georg_wortlaute.json"), ("SOLL", "soll_faelle.json"), ("REGISTER", "regeln.json")):
        q = getattr(TR, name)
        z = os.path.join(td, ziel)
        shutil.copy(q, z)
        kopie[name] = (q, z)
        setattr(TR, name, z)
    # Kopie ohne die schon eingespielten Wortlaute, damit nur die zwei Test-Einträge zählen
    for name, feld, weg in (("GEORG", "eintraege", lambda x: True), ("SOLL", "faelle", lambda x: x["id"].startswith("WL-")),
                            ("REGISTER", "regeln", lambda x: x["id"] == "wortlaut-training-georg")):
        p = pathlib.Path(kopie[name][1])
        d = json.loads(p.read_text(encoding="utf-8"))
        d[feld] = [x for x in d[feld] if not weg(x)]
        p.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    os.environ["KAISCRIBE_GEORG_WORTLAUTE"] = kopie["GEORG"][1]
    bestaetigt = {"e": {"diktat": "Mäßiggradige Steatosis hepatis.", "beschreibung": e["beschreibung"], "ergebnis": e["ergebnis"],
                        "normal_weg": e["normal_weg"], "abschnitte": [], "bestaetigt": True, "zeit": "2026-12-21T19:00:00",
                        "bestaetigt_zeit": "2026-12-21T19:01:00", "blatt": "Abdomen"},
                  "zeile": st, "kuerzel": "rg", "key": st["key"]}
    falsch = {"e": dict(bestaetigt["e"], diktat="Kleine Leberzyste.", beschreibung="Etwas ganz anderes."), "zeile": dict(st, key="x|y|z"),
              "kuerzel": "rg", "key": "x|y|z"}
    zz = TR.uebernehmen([bestaetigt, falsch])
    g = json.loads(pathlib.Path(TR.GEORG).read_text(encoding="utf-8"))
    sf = json.loads(pathlib.Path(TR.SOLL).read_text(encoding="utf-8"))["faelle"]
    rg_ = json.loads(pathlib.Path(TR.REGISTER).read_text(encoding="utf-8"))["regeln"]
    wl = [f for f in sf if f["id"].startswith("WL-")]
    check("REGELN: 2 Einträge, 1 Soll-Fall, 1 ohne (Kette gibt Wortlaut nicht wieder → aus)",
          zz["neu"] == 2 and zz["soll"] == 1 and zz["ohne_soll"] == 1 and len(wl) == 1, zz)
    check("REGELN: Soll-Fall nurbefund rg, Regel wortlaut-training-georg, Soll = Befund mit bestätigtem Ergebnis",
          wl and wl[0]["art"] == "nurbefund" and wl[0]["regeln"] == ["wortlaut-training-georg"]
          and "Mäßiggradige Steatosis hepatis." in wl[0]["soll"], wl[:1])
    check("REGELN: Quelle „Georg Riegler 21.12.2026 Wortlaut-Training …“",
          all(x["quelle"].startswith("Georg Riegler 21.12.2026 Wortlaut-Training") for x in g["eintraege"]), [x["quelle"] for x in g["eintraege"]])
    check("REGELN: falscher Eintrag aus (aus_grund), nie gelöscht", [x["aktiv"] for x in g["eintraege"]].count(False) == 1
          and any(x.get("aus_grund") for x in g["eintraege"]), g["eintraege"])
    r = next((x for x in rg_ if x["id"] == "wortlaut-training-georg"), None)
    check("REGELN: Regel-Register-Eintrag mit Prüfwort je aktivem Eintrag",
          r and r["pruefwort"]["georg_wortlaute.json"] == [x["id"] for x in g["eintraege"] if x["aktiv"]], r)
    import soll_faelle as SF  # noqa: E402
    ist = SF.exe_ist(F, wl[0])
    check("REGELN: neuer Soll-Fall grün mit der Repo-Kette", SF.vergleichen(wl[0], ist)[0], SF.vergleichen(wl[0], ist))
    zz2 = TR.uebernehmen([bestaetigt])
    check("REGELN: zweiter Lauf ohne Änderung schreibt nichts", zz2["neu"] == 0 and zz2["geaendert"] == 0, zz2)
    for name, (q, _z) in kopie.items():
        setattr(TR, name, q)
    os.environ.pop("KAISCRIBE_GEORG_WORTLAUTE")

# Sheet: nur neue Spalten
stand = {"rg": {"abdomen|leber|steatosis hepatis": {"bestaetigt": True, "zeit": "2026-12-21T19:00:00", "diktat": "Mäßig…",
                                                    "beschreibung": "B", "ergebnis": "E"}}}
aend = T.blatt_aenderungen(werte, stand, "rg")
bereiche = [r for _b, r, _w in aend]
check("SHEET: Kopf + Werte nur in den zwei neuen Spalten rechts (Kurzliste N/O, Abdomen N/O)",
      sorted(bereiche) == sorted(["'Kurzliste Georg'!O1", "'Kurzliste Georg'!P1", "'Kurzliste Georg'!O3", "'Kurzliste Georg'!P3",
                                  "'Abdomen'!N1", "'Abdomen'!O1", "'Abdomen'!N2", "'Abdomen'!O2"]), bereiche)
check("SHEET: Werte „Georg bestätigt“ = Datum, „Georg-Wortlaut“ = Diktat/Beschreibung/Ergebnis",
      [w for _b, r, w in aend if r == "'Abdomen'!N2"] == [[["21.12.2026"]]]
      and "Beschreibung: B" in [w for _b, r, w in aend if r == "'Abdomen'!O2"][0][0][0], aend)
werte2 = json.loads(json.dumps(werte))
werte2["Abdomen"][0] += ["Georg bestätigt", "Georg-Wortlaut"]
werte2["Abdomen"][1] += ["21.12.2026", T.wortlaut_zelle(stand["rg"]["abdomen|leber|steatosis hepatis"])]
check("SHEET: schon eingetragen → keine Änderung", not [r for _b, r, _w in T.blatt_aenderungen(werte2, stand, "rg") if "Abdomen" in r])
k = T.stt_kandidaten({"rg": {"a": {"befund": "Steatosis hepatis", "vorschlag": "", "diktat": "Steatosis hepatis.",
                                   "versuche": [{"roh": "Stiatosis hepatis"}, {"roh": "Steatosis hepatis"}]}}})
check("STT: verhörtes Fachwort als Kandidat (gehört → richtig)", k == [("Stiatosis", "Steatosis", 1)], k)

print("\n" + ("ALLE GRÜN" if not fails else f"{fails} ROT"))
sys.exit(1 if fails else 0)
