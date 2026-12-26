# VM-Abnahme 3.35.89: genau diese EXE, Gast, Nur-Befund/Kompakt, echte KI, Diktattext als Spracherkennungs-Ergebnis. Kein CAS, kein X:-Schreiben.
# Aufruf: py -3.12 gp.py <exe> <faelle.json> <ausdatei>
import json, os, pathlib, re, shutil, subprocess, sys, tempfile, time
exe, faelle_p, aus = sys.argv[1:4]
faelle = json.load(open(faelle_p, encoding="utf-8"))
KEY = r"X:\KaiScribe\Programm\kaiscribe-praxis-key.json"
AUSDIR = os.path.dirname(aus)


def wait_json(p, phase, t=40):
    t0 = time.time()
    while time.time() - t0 < t:
        try:
            d = json.loads(pathlib.Path(p).read_text(encoding="utf-8"))
            if phase in d:
                return d[phase]
        except Exception:
            pass
        time.sleep(0.4)
    return None


res = []
for i, f in enumerate(faelle):
    work = pathlib.Path(tempfile.mkdtemp(prefix="gp89_"))
    shutil.copy(exe, work / "KaiScribe.exe")
    app = work / "appdata" / "KaiScribe"; app.mkdir(parents=True)
    shutil.copy(KEY, app / "kaiscribe-praxis-key.json")
    la = work / "localappdata" / "RaKScribe"; la.mkdir(parents=True)
    senf = work / "senf"; senf.mkdir()
    state = work / "selftest.json"
    env = dict(os.environ, APPDATA=str(work / "appdata"), LOCALAPPDATA=str(work / "localappdata"), RAKSCRIBE_SELFTEST=str(state),
               RAKSCRIBE_SELFTEST_GEOMETRY=("" if f.get("kuerzel") == "kp" else "zoomed"), RAKSCRIBE_SELFTEST_DEMO="0", RAKSCRIBE_SELFTEST_FAKEAUDIO="1", KAISCRIBE_KOMPAKT=("kp" if f.get("kuerzel") == "kp" else "aus"),
               KAISCRIBE_SENF_ORDNER=str(senf), KAISCRIBE_NUR_BEFUND_DATEI=str(work / "nb.json"),
               KAISCRIBE_NUR_BEFUND_ZIEL_DATEI=str(work / "nbz.json"))

    def datei(n, d, o=la):
        t = o / (n + ".tmp"); t.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8"); os.replace(t, o / n)

    def ph(name, w=0.0, t=30):
        if w:
            time.sleep(w)
        pathlib.Path(str(state) + ".trigger").write_text(name, encoding="utf-8")
        return wait_json(state, name, t)

    r = {"i": i + 1, "id": f["id"], "leist": [l.get("kurz") for l in f.get("leistungen") or []], "fehler": []}
    subprocess.run(["taskkill", "/F", "/IM", "KaiScribe.exe"], capture_output=True); time.sleep(2)
    (work / "config.ini").write_text("[SETTINGS]\nLAUF_ORDNER=%s\n" % (work / "lauf"), encoding="utf-8")
    p = subprocess.Popen([str(work / "KaiScribe.exe")], cwd=work, env=env)
    try:
        st = wait_json(state, "ready", 240)
        if st is None:
            r["fehler"].append("kein ready"); raise SystemExit
        nr = "99991218%05d" % (int(time.time()) % 100000); aid = "gn_%d" % (i + 1)
        if f.get("nur_annahme"):
            lauf = work / "lauf"; lauf.mkdir(exist_ok=True)
            (lauf / ("%s_%s-080000.json" % (nr, time.strftime("%Y%m%d")))).write_text("{}", encoding="utf-8")
        if f.get("senf"):
            datei(nr + ".json", dict(f["senf"], nr=nr), senf)
        datei("cas_auftrag.json", {"protokoll": 1, "auftrag_id": aid, "nr": nr, "benutzer": f.get("kuerzel") or "rg", "bruecke_pid": os.getpid(),
                                   "zeit": time.time(), "zeit_text": "", "testbefund": False})
        if f.get("nur_annahme"):
            t0 = time.time(); a = {}
            while time.time() - t0 < 20 and not a.get("status"):
                try:
                    a = json.loads((la / ("cas_antwort_%s.json" % aid)).read_text(encoding="utf-8"))
                except Exception:
                    a = {}
                time.sleep(0.3)
            r["antwort"] = a.get("status"); r["annahme_sek"] = round(time.time() - t0, 1)
            if a.get("status") != "angenommen": r["fehler"].append("Auftrag nicht angenommen: %s" % a.get("status"))
            if r["annahme_sek"] > 10: r["fehler"].append("Annahme >10 s")
            raise SystemExit
        time.sleep(1.5)
        datei("cas_leistungen_%s.json" % aid, {"protokoll": 1, "auftrag_id": aid, "nr": nr, "leistungen": f.get("leistungen") or [],
                                               "zeit": time.time()})
        if f.get("ibl"):
            datei("cas_ibl_%s.json" % aid, {"protokoll": 1, "auftrag_id": aid, "nr": nr, "quelle": "ibl-abholer/1",
                                            "bausteine": f["ibl"], "zeit": time.time()})
        time.sleep(7.0 if f.get("senf") else 3.0)          # Senf wird alle 5 s nachgeladen
        o = ph("cas_status#%s_o" % aid, 1.0) or {}
        nb = o.get("nur_befund") or {}
        r["kompakt"] = o.get("kp_kompakt", o.get("kompakt"))
        r["kette_aktiv"] = bool(nb.get("aktiv"))
        r["vorschlag_laenge"] = len(str(o.get("result_voll") or ""))
        def lage(tag):
            return ph("cas_status#%s_%s" % (aid, tag), 1.0) or {}
        def ruhe(tag, mind=float(f.get("mind") or 12.0)):
            t0, alt, n, e = time.time(), None, 0, {}
            while time.time() - t0 < 120:
                e = ph("cas_status#%s_%s_%d" % (aid, tag, int((time.time() - t0) * 10)), 3.0) or {}
                st = str((e.get("nur_befund") or {}).get("status"))
                neu = (str(e.get("result_voll") or ""), st)
                laeuft = any(w in st for w in ("wird", "läuft", "⟳"))
                n = n + 1 if neu == alt and not laeuft else 0
                alt = neu
                if n >= 2 and time.time() - t0 >= mind:
                    break
            return e
        r["stufen"] = [{"was": "offen", "text": str(lage("o2").get("result_voll") or "")}]
        for k, ev in enumerate(f["ereignisse"], 1):
            if ev["art"] == "leiste":
                ph("nb_leiste#%s#%s_%d" % (ev["text"], aid, k), 1.0)
            else:
                ph("chirp#" + ev["text"]); ph("sm_RECORD#%s_a%d" % (aid, k)); ph("sm_RECORD#%s_b%d" % (aid, k), 2.0)
            e = ruhe("c%d" % k)
            r["stufen"].append({"was": ev["text"], "text": str(e.get("result_voll") or ""),
                                "status": str((e.get("nur_befund") or {}).get("status"))})
    except SystemExit:
        pass
    except Exception as ex:
        r["fehler"].append("Ausnahme %r" % ex)
    finally:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
        subprocess.run(["taskkill", "/F", "/IM", "KaiScribe.exe"], capture_output=True)
    time.sleep(1)
    tb = 0
    for lg in list(work.rglob("*.log")):
        try:
            if "Traceback" in lg.read_text(encoding="utf-8", errors="replace"):
                tb += 1; r["fehler"].append("Traceback in " + lg.name)
        except Exception:
            pass
    r["traceback"] = tb
    try:
        (app / "kaiscribe-praxis-key.json").unlink()
    except Exception:
        pass
    shutil.rmtree(work, ignore_errors=True)
    res.append(r); print(json.dumps({"id": r["id"], "fehler": r["fehler"], "stufen": len(r.get("stufen") or [])}, ensure_ascii=False), flush=True)
    open(aus, "w", encoding="utf-8").write(json.dumps(res, ensure_ascii=False, indent=1))
print("GP=fertig fehlerhafte=", sum(1 for r in res if r["fehler"]), "von", len(res))
