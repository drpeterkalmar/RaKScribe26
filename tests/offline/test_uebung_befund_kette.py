"""kaiscribe-uebung-cas-leistungen-n1 (Georg 11.12.2026, Übung Tag 04.12. RH9): Befund in der Übung = EXE-Kette.

Georg: „warum schreibst du bei der Überschrift nicht 2 Ebenen? Welchen Standardtext für die Schulter verwendest du?“ –
„das muss so funktionieren wie in echt“. Die Übung rechnete mit der Web-Kette (ohne CAS-Leistungen): EIN erfundener
Abschnitt „HWS mit Funktionsaufnahmen“, Schulter mit dem Oberarm-Normaltext, keine Prüfzeile für die Schulter-Sono.

Teil 1: befund_kette.Fassung = pipeline.befund_aus_diktat der Fassung (Ordner wie vm_uebung.ks_dateien), Modell-Antworten
        in Runden (Attrappe statt KI). RH9-ähnlicher Fall (eigener Text, anonym): HWS ap/seitl. incl. Funktion +
        Schultergelenk rechts + Sonographie der Schulter → Titel „Halswirbelsäule in 2 Ebenen“ + „Funktionsaufnahmen der
        Halswirbelsäule“ + „Schultergelenk rechts in 2 Ebenen“ mit Schulter-Normaltext, Prüfzeile „Schulter (Sono)
        bestellt, aber nicht diktiert – bitte prüfen“. Ergebnis = direkter Aufruf der EXE-Kette (bit-gleich).
Teil 2: zwei Fassungen nebeneinander in EINEM Prozess (jede rechnet mit ihrem eigenen Code), nichts bleibt in sys.modules.
Teil 3: Übungsdienst POST /api/befund über HTTP: Runden, Fassung je Version (versionen/<v>/_ks), Maske, Eingabe-
        Prüfung – mit abgefangenen Ausgängen (0 Verbindungen, 0 Unterprozesse).
Aufruf: python3 tests/offline/test_uebung_befund_kette.py
"""
import datetime as dt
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

ROOT = pathlib.Path(__file__).resolve().parents[2]
UE = ROOT / "tools" / "uebung"
sys.path.insert(0, str(UE))
import befund_kette as BK  # noqa: E402
import uebung_kern as K  # noqa: E402
import uebung_dienst as D  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else str(detail)[:600])
    fails += (not ok)


def ks_ordner(ziel):
    """source_code + Daten wie vm_uebung.ks_dateien (das, was auf der VM in versionen/<tag>/_ks bzw. prog/ks liegt)."""
    ziel.mkdir(parents=True)
    sc = ROOT / "source_code"
    for p in sc.iterdir():
        if p.suffix == ".py" and p.name != "RaKScribe.py":
            shutil.copy2(p, ziel / p.name)
    for p in ROOT.iterdir():
        if p.is_file() and (p.suffix == ".json" or p.name in ("config.ini", "radiology_prompt.txt")):
            shutil.copy2(p, ziel / p.name)
    return ziel


def L(kurz, text, mod, vorlage, seite=None):
    return {"kurz": kurz, "text": text, "appc": "", "modalitaet": mod, "seite": seite, "vorlage": vorlage,
            "ohne_vorlage": False, "bekannt": True, "ziffer": None}


# RH9-ähnlich (Kürzel/Texte wie die Brücke sie liefert, ohne Patientendaten; Brücke: hwsmf → Funktions-Vorlage)
RH9_LEIST = [L("x-hwsmf", "HWS ap u. seitl. incl.Funktion", "Röntgen", "funktionsaufnahmen_der_halswirbelsäule"),
             L("x-schultr", "Schultergelenk rechts", "Röntgen", "schultergelenk_in_2_ebenen", "rechts"),
             L("x-usschult", "Sonographie der Schulter", "Sono", "sonografie_schultergelenk")]
RH9_DIKTAT = ("HWS: Streckhaltung, beginnende Osteochondrose C5/6, Neuroforamina frei. Rechte Schulter: Humeruskopf "
              "zentriert, kleiner Akromionsporn, AC-Gelenk unauffällig.")
RH9_NORMAL = "HWS: Streckhaltung, sonst unauffällig. Schultergelenk rechts unauffällig."
OBERARM_NORMAL = "Kortikalis: glatte und scharfe Kontur"


def attrappe(prompt):
    """Modell-Attrappe: Titel aus <untersuchung>, Diktat-Abschnitt aus dem Prompt (deterministisch)."""
    titel = prompt.rsplit("<untersuchung>", 1)[1].split("</untersuchung>")[0]
    return f"## {titel}\n\n## Befund\nBeschreibung laut Diktat, ausreichend lang für den Test.\n\n## Ergebnis\nBefund."


def titel_von(report):
    return [z[3:] for z in report.splitlines() if z.startswith("## ") and z[3:] not in ("Befund", "Ergebnis")]


def runden(f, diktat, leist, modell=attrappe, ibl=None):
    """Wie der Browser (uebungKette.ts): fehlende Prompts beantworten, bis fertig → (Ergebnis, Prompts, Runden)."""
    antworten, alle = {}, []
    for n in range(1, 7):
        r = f.befund(diktat, leist, ibl, antworten)
        if r["fertig"]:
            return r, alle, n
        for p in r["prompts"]:
            alle.append(p["prompt"])
            if BK.schluessel(p["prompt"]) != p["id"]:
                raise AssertionError("Schlüssel")
            antworten[p["id"]] = modell(p["prompt"])
    raise AssertionError("zu viele Runden")


with tempfile.TemporaryDirectory() as td:
    td = pathlib.Path(td)
    qa = ks_ordner(td / "a" / "_ks")
    vor = set(sys.modules)
    fa = BK.fassung(str(qa))
    check("Fassung geladen: Kette, Vorlagen, Prompt (LF), Systemtext der Fassung",
          fa.pl.__file__.startswith(str(qa)) and "schultergelenk_in_2_ebenen" in fa.templates and "\r" not in fa.prompt
          and fa.system == fa.gem.SYS_MSG and "{template_body}" in fa.prompt)
    check("… KaiScribe-Module bleiben nicht in sys.modules (keine Vermischung mit dem Dienst)",
          not ({"pipeline", "cas_vorlagen", "befund_regeln", "detect"} & (set(sys.modules) - vor)),
          sorted({"pipeline", "cas_vorlagen", "befund_regeln", "detect"} & set(sys.modules)))

    # ── Teil 1: RH9-ähnlich ──
    r, prompts, n = runden(fa, RH9_DIKTAT, RH9_LEIST)
    check("RH9: Titel wie in der Ordi – HWS in 2 Ebenen + Funktionsaufnahmen der HWS + Schultergelenk rechts in 2 Ebenen",
          titel_von(r["report"]) == ["Halswirbelsäule in 2 Ebenen", "Funktionsaufnahmen der Halswirbelsäule",
                                     "Schultergelenk rechts in 2 Ebenen"], titel_von(r["report"]))
    check("RH9: Vorlagen je Abschnitt (Schulter = schultergelenk_in_2_ebenen, nicht oberarm)",
          r["vorlagen"] == ["halswirbelsäule_in_2_ebenen", "funktionsaufnahmen_der_halswirbelsäule",
                            "schultergelenk_in_2_ebenen"], r["vorlagen"])
    check("RH9: Prüfzeile für die nicht diktierte Schulter-Sono, sonst keine",
          r["hinweise"] == ["Schulter (Sono) bestellt, aber nicht diktiert – bitte prüfen"], r["hinweise"])
    check("RH9: eine Runde Modell (2 Prompts parallel), dann fertig; Funktions-Normaltext ohne KI",
          n == 2 and len(prompts) == 2 and "Regelrechte Stellung in maximaler Ante- und Retroflexion" in r["report"], (n, len(prompts)))
    schulter_prompt = next((p for p in prompts if "<untersuchung>Schultergelenk in 2 Ebenen" in p), "")
    check("RH9: Schulter-Prompt mit dem Schulter-Normaltext (nicht Oberarm), CAS-Block im Prompt",
          "Humeruskopf" in schulter_prompt and OBERARM_NORMAL not in schulter_prompt and "<cas_untersuchungen>" in schulter_prompt,
          schulter_prompt[-600:])
    # dieselbe Kette direkt (wie RaKScribe.py) → bit-gleich
    with fa._eingesetzt():
        direkt = fa.pl.befund_aus_diktat(RH9_DIKTAT, fa.kontext(RH9_LEIST, None, attrappe))
    check("RH9: Ergebnis = direkter Aufruf der EXE-Kette (bit-gleich, gleiche Prüfzeilen)",
          direkt.report == r["report"] and direkt.cas_hinweise == r["hinweise"])

    r, prompts, n = runden(fa, RH9_NORMAL, RH9_LEIST)
    sch = r["report"].split("## Schultergelenk rechts in 2 Ebenen", 1)[-1]
    check("RH9 normal: Schulter-Normaltext der Vorlage schultergelenk_in_2_ebenen, nicht Oberarm",
          "## Schultergelenk rechts in 2 Ebenen" in r["report"] and OBERARM_NORMAL not in r["report"]
          and fa.templates["schultergelenk_in_2_ebenen"]["body"].split("\n")[2][:40] in sch, sch[:300])

    r, prompts, n = runden(fa, RH9_DIKTAT, [])
    check("ohne Leistungen: „Rechte Schulter: Humeruskopf …“ → Schultergelenk (nicht Oberarm), keine CAS-Prüfzeile",
          any("<untersuchung>Schultergelenk in 2 Ebenen" in p for p in prompts)
          and not any(OBERARM_NORMAL in p for p in prompts) and r["hinweise"] == [], (titel_von(r["report"]), r["hinweise"]))

    # KI zweimal nicht verfügbar (Browser schickt ohne_ki) → Diktat unformatiert + Prüfzeile wie die EXE
    antw = {}
    r1 = fa.befund("Knie rechts: Gonarthrose Grad 2.", [], None, antw)
    for p in r1["prompts"]:
        antw[p["id"]] = {"ohne_ki": "zeit"}
    r2 = fa.befund("Knie rechts: Gonarthrose Grad 2.", [], None, antw)
    check("ohne KI: Diktat unformatiert, ohne_ki gesetzt, Prüfzeile der EXE",
          r2["fertig"] and r2["ohne_ki"] == "zeit" and r2["report"].startswith("Knie rechts") and r2["hinweise"]
          and "KI nicht verfügbar" in r2["hinweise"][0], r2)
    r = fa.befund("Kniegelenk rechts unauffällig.", [], None, {})
    check("Normalbefund ohne KI: sofort fertig (keine Runde)", r["fertig"] and r["report"].startswith("## Kniegelenk rechts"), r)

    # ── Teil 2: zweite Fassung im selben Prozess, mit anderem Code ──
    qb = ks_ordner(td / "b" / "_ks")
    cvb = (qb / "cas_vorlagen.py").read_text(encoding="utf-8")
    (qb / "cas_vorlagen.py").write_text(cvb.replace('"{namen} bestellt, aber nicht diktiert – bitte prüfen"',
                                                    '"{namen} FASSUNG-B nicht diktiert"'), encoding="utf-8")
    fb = BK.fassung(str(qb))
    rb, _p, _n = runden(fb, RH9_DIKTAT, RH9_LEIST)
    ra, _p, _n = runden(fa, RH9_DIKTAT, RH9_LEIST)
    check("zwei Fassungen nebeneinander: jede rechnet mit ihrem eigenen Code",
          rb["hinweise"] == ["Schulter (Sono) FASSUNG-B nicht diktiert"]
          and ra["hinweise"] == ["Schulter (Sono) bestellt, aber nicht diktiert – bitte prüfen"]
          and fa.cv is not fb.cv and fb.cv.__file__.startswith(str(qb)), (ra["hinweise"], rb["hinweise"]))
    check("… danach nichts davon in sys.modules", not ({"pipeline", "cas_vorlagen"} & set(sys.modules)))
    check("… Fassung wird gepuffert (gleicher Ordner = dasselbe Objekt)", BK.fassung(str(qa)) is fa)

    # ── Teil 3: Übungsdienst über HTTP, Ausgänge abgefangen ──
    ausgaenge = []
    _oc, _occ, _op = socket.socket.connect, socket.create_connection, subprocess.Popen

    def im_server():
        return threading.current_thread() is not threading.main_thread()

    def fang_c(self, adr):
        if im_server():
            ausgaenge.append(("connect", str(adr)))
            raise OSError("gesperrt")
        return _oc(self, adr)

    def fang_cc(*a, **k):
        if im_server():
            ausgaenge.append(("create_connection", str(a[:1])))
            raise OSError("gesperrt")
        return _occ(*a, **k)

    class FangP:
        def __init__(self, *a, **k):
            ausgaenge.append(("popen", str(a[:1])[:60]))
            raise OSError("gesperrt")

    socket.socket.connect, socket.create_connection, subprocess.Popen = fang_c, fang_cc, FangP
    try:
        basis = td / "basis"
        tag = "20261204"
        (basis / "daten" / tag).mkdir(parents=True)
        (basis / "web").mkdir()
        (basis / "web" / "index.html").write_text("<!doctype html>", encoding="utf-8")
        (basis / "konten.json").write_text(json.dumps({"rg": K.kennwort_hash("rg-pass-1")}), encoding="utf-8")
        fall = {"id": "RH9", "kuerzel": "rg", "zeit": "09:00", "alter": 55, "geschlecht": "w",
                "untersuchungen": [x["text"] for x in RH9_LEIST],
                "leistungen": [{"kurz": x["kurz"], "text": x["text"], "modalitaet": x["modalitaet"]} for x in RH9_LEIST]}
        (basis / "daten" / tag / "anonym.json").write_text(json.dumps({"tag": tag, "faelle": [fall]}), encoding="utf-8")
        (basis / "daten" / tag / "roh.json").write_text(json.dumps({"tag": tag, "faelle": [
            {"id": "RH9", "nr": "000000000000", "kuerzel": "rg", "alter": 55, "namen": ["Mustermann"], "geb": None,
             "leistungen": RH9_LEIST, "senf": None}]}), encoding="utf-8")
        # Versionen: 3.99.1 = Fassung B (eigener _ks), prog = Fassung A
        vo = basis / "versionen"
        shutil.copytree(qb, vo / "3.99.1" / "_ks")
        (vo / "3.99.1" / "index.html").write_text("<!doctype html>", encoding="utf-8")
        (vo / "versionen.json").write_text(json.dumps({"live": "3.99.1", "morgen": None, "aelter": [],
                                                       "gebaut": {"3.99.1": {"ks": True}}}), encoding="utf-8")
        dienst = D.Dienst(str(basis), ablage=str(td / "ablage"), uhr=lambda: dt.datetime(2026, 12, 11, 20, 0))
        dienst.ks_prog = str(qa)
        srv = D.server(dienst, "127.0.0.1", 0)
        port = srv.server_address[1]
        threading.Thread(target=srv.serve_forever, daemon=True).start()

        def req(meth, pfad, body=None, token=None, kopf=None):
            c = http.client.HTTPConnection("127.0.0.1", port, timeout=30)
            hd = dict(kopf or {})
            if token:
                hd["Authorization"] = "Bearer " + token
            b = json.dumps(body).encode() if body is not None else None
            if b is not None:
                hd["Content-Type"] = "application/json"
            c.request(meth, pfad, body=b, headers=hd)
            rr = c.getresponse()
            dd = rr.read()
            c.close()
            try:
                return rr.status, json.loads(dd.decode())
            except ValueError:
                return rr.status, dd

        st, j = req("POST", "/api/befund", {"tag": tag, "id": "RH9", "diktat": RH9_DIKTAT, "antworten": {}})
        check("Dienst /api/befund: ohne Anmeldung 401", st == 401, st)
        st, j = req("POST", "/api/anmelden", {"kuerzel": "rg", "kennwort": "rg-pass-1"})
        tk = j.get("token")

        def ueber_dienst(diktat, kopf=None, fid="RH9"):
            antworten, n = {}, 0
            for n in range(1, 7):
                st, j = req("POST", "/api/befund", {"tag": tag, "id": fid, "diktat": diktat, "antworten": antworten},
                            token=tk, kopf=kopf)
                if st != 200 or j.get("fertig"):
                    return st, j, n
                for p in j["prompts"]:
                    antworten[p["id"]] = attrappe(p["prompt"])
            return st, j, n

        st, j, n = ueber_dienst(RH9_DIKTAT + " Kontrolle bei Frau Mustermann.", {"X-Uebung-Version": "3.99.1"})
        check("Dienst: Version 3.99.1 rechnet mit ihrem _ks (Fassung B), Leistungen aus roh.json",
              st == 200 and j.get("fassung") == "3.99.1" and j.get("cas") == 3
              and j.get("hinweise") == ["Schulter (Sono) FASSUNG-B nicht diktiert"], j)
        check("Dienst: Titel wie in der Ordi (über HTTP, 2 Runden)",
              titel_von(j.get("report", "")) == ["Halswirbelsäule in 2 Ebenen", "Funktionsaufnahmen der Halswirbelsäule",
                                                 "Schultergelenk rechts in 2 Ebenen"] and n == 2, (titel_von(j.get("report", "")), n))
        check("Dienst: Befund wie Vorbefund/Senf maskiert (Name aus roh.json raus)",
              "Mustermann" not in json.dumps(j, ensure_ascii=False), j.get("report", "")[-300:])
        st, j, n = ueber_dienst(RH9_DIKTAT, {"X-Uebung-Version": "3.1.0"})
        check("Dienst: Version ohne eigenen Code → eingespielte Fassung (prog)",
              st == 200 and j.get("fassung") == "prog"
              and j.get("hinweise") == ["Schulter (Sono) bestellt, aber nicht diktiert – bitte prüfen"], j)
        st, j = req("POST", "/api/befund", {"tag": tag, "id": "RH9", "diktat": "x", "antworten": {"kein-hash": "x"}}, token=tk)
        check("Dienst: falscher Antwort-Schlüssel 400", st == 400, st)
        st, j = req("POST", "/api/befund", {"tag": tag, "id": "RH9", "diktat": "x",
                                            "antworten": {("%064x" % i): "x" for i in range(30)}}, token=tk)
        check("Dienst: zu viele Antworten 400", st == 400, st)
        st, j = req("POST", "/api/befund", {"tag": tag, "id": "RH99", "diktat": "x", "antworten": {}}, token=tk)
        check("Dienst: unbekannter Fall 404", st == 404, st)
        st, j = req("POST", "/api/befund", {"tag": "2026", "id": "RH9", "diktat": "x", "antworten": {}}, token=tk)
        check("Dienst: falscher Tag 400", st == 400, st)
        z = json.loads((basis / "zaehler.json").read_text(encoding="utf-8"))
        check("Dienst: zählt fertige Befunde (ohne Inhalte)", z["20261211"]["rg"].get("befund") == 2, z)
        srv.shutdown()
    finally:
        socket.socket.connect, socket.create_connection, subprocess.Popen = _oc, _occ, _op
    check("SPERRE: 0 ausgehende Verbindungen/Unterprozesse aus dem Dienst (Kette + Modell-Runden)", ausgaenge == [], ausgaenge)

print(f"\nFEHLER: {fails}")
sys.exit(1 if fails else 0)
