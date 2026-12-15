# Generalprobe Nur-Befund auf der Automaten-VM (Gast, kein CAS, kein X:-Schreiben). Aufruf: py -3.12 gp.py <exe> <anonym.json> <ausdatei> [max]
import json, os, pathlib, shutil, subprocess, sys, tempfile, time
exe, anon, aus = sys.argv[1], sys.argv[2], sys.argv[3]
mx = int(sys.argv[4]) if len(sys.argv) > 4 else 99
SATZ = "Mäßige degenerative Veränderungen. Rest unauffällig."
fälle = [f for f in json.load(open(anon, encoding="utf-8"))["faelle"] if f.get("kuerzel") == "rg"] if isinstance(json.load(open(anon, encoding="utf-8"))
        , dict) and "faelle" in json.load(open(anon, encoding="utf-8")) else [f for f in json.load(open(anon, encoding="utf-8")) if f.get("kuerzel") == "rg"]
fälle = fälle[:mx]
if len(sys.argv) > 5: fälle = [f for f in fälle if f.get('id') in sys.argv[5].split(',')]
KEY = r"X:\KaiScribe\Programm\kaiscribe-praxis-key.json"

def wait_json(p, phase, t=40):
    t0 = time.time()
    while time.time() - t0 < t:
        try:
            d = json.loads(pathlib.Path(p).read_text(encoding="utf-8"))
            if phase in d: return d[phase]
        except Exception: pass
        time.sleep(0.4)
    return None

res = []
for i, f in enumerate(fälle):
    work = pathlib.Path(tempfile.mkdtemp(prefix="gp_"))
    shutil.copy(exe, work / "KaiScribe.exe")
    app = work / "appdata" / "KaiScribe"; app.mkdir(parents=True)
    shutil.copy(KEY, app / "kaiscribe-praxis-key.json")
    la = work / "localappdata" / "RaKScribe"; la.mkdir(parents=True)
    state = work / "selftest.json"
    env = dict(os.environ, APPDATA=str(work / "appdata"), LOCALAPPDATA=str(work / "localappdata"), RAKSCRIBE_SELFTEST=str(state),
               RAKSCRIBE_SELFTEST_GEOMETRY="zoomed", RAKSCRIBE_SELFTEST_DEMO="0", RAKSCRIBE_SELFTEST_FAKEAUDIO="1", KAISCRIBE_KOMPAKT="aus",
               KAISCRIBE_SENF_ORDNER=str(work / "senf"), KAISCRIBE_NUR_BEFUND_DATEI=str(work / "nb.json"),
               KAISCRIBE_NUR_BEFUND_ZIEL_DATEI=str(work / "nbz.json"))
    def datei(n, d):
        t = la / (n + ".tmp"); t.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8"); os.replace(t, la / n)
    def ph(name, w=0.0, t=30):
        if w: time.sleep(w)
        pathlib.Path(str(state) + ".trigger").write_text(name, encoding="utf-8")
        return wait_json(state, name, t)
    r = {"i": i + 1, "id": f.get("id"), "leist": [l.get("kurz") for l in f.get("leistungen") or []], "fehler": []}
    p = subprocess.Popen([str(work / "KaiScribe.exe")], cwd=work, env=env)
    try:
        if wait_json(state, "ready", 90) is None: r["fehler"].append("kein ready"); raise SystemExit
        nr = "99991215%05d" % (int(time.time()) % 100000); aid = "gp%d" % (i + 1)
        datei("cas_auftrag.json", {"protokoll": 1, "auftrag_id": aid, "nr": nr, "benutzer": "rg", "bruecke_pid": os.getpid(), "zeit": time.time(), "zeit_text": "", "testbefund": False})
        time.sleep(1.5)
        ls = [{"kurz": l.get("kurz"), "text": l.get("text"), "appc": "", "modalitaet": l.get("modalitaet"), "seite": l.get("seite"),
               "vorlage": l.get("vorlage"), "ohne_vorlage": not l.get("vorlage"), "bekannt": True} for l in f.get("leistungen") or []]
        datei("cas_leistungen_%s.json" % aid, {"protokoll": 1, "auftrag_id": aid, "nr": nr, "leistungen": ls, "zeit": time.time()})
        time.sleep(2.0)
        o = ph("cas_status#%s_o" % aid, 1.0) or {}
        nb = o.get("nur_befund") or {}
        if not nb.get('aktiv'):
            o = ph('cas_status#%s_o2' % aid, 4.0) or {}; nb = o.get('nur_befund') or {}
        if not nb.get('aktiv'):
            r['dbg'] = {k: (str(v)[:80]) for k, v in o.items() if k in ('cas','cas_status','status','auftrag','fehler','nur_befund','title','bridge')} or list(o.keys())[:40]
            try: r['antw'] = (la / ('cas_antwort_%s.json' % aid)).read_text(encoding='utf-8')[:200]
            except Exception as e: r['antw'] = 'keine'
            r['dateien'] = os.listdir(la)
            try: r['log'] = [l[:160] for l in open(work / 'rakscribe.log', encoding='utf-8', errors='replace').read().splitlines() if 'CAS' in l or 'Auftrag' in l][-6:]
            except Exception as e: r['log'] = [repr(e), os.listdir(work)]
        r["aktiv"] = nb.get("aktiv"); r["ansicht"] = nb.get("ansicht")
        r["geruest"] = str(o.get("result_voll") or "")[:60].replace("\n", " ")
        if nb.get("aktiv"):
            ph("chirp#" + SATZ); ph("sm_RECORD#%s_a" % aid); 
            e = ph("sm_RECORD#%s_b" % aid, 2.0) or {}
            e = ph("cas_status#%s_c" % aid, 2.0) or {}
            r["ereignisse"] = (e.get("nur_befund") or {}).get("ereignisse"); r["status"] = str((e.get("nur_befund") or {}).get("status"))
            r["eingearbeitet"] = "Mäßige degenerative" in str(e.get("result_voll") or "") or r["ereignisse"] not in (None, 0)
            tvor = str(e.get("result_voll") or "")
            for ph_n in ("seite_wechseln", "rueckgaengig", "unauffaellig"):
                z = ph("nb_leiste#%s#1" % ph_n) or {}
                if ph_n == "rueckgaengig" and str(z.get("result_voll") or "") != tvor:
                    r["fehler"].append("↶ stellt nicht zurück (evtl. Seite ohne Wirkung)")
            ph("cas_eol#%s" % aid, 1.0)
            ph("cas_status#%s_d" % aid, 3.0)
            try: a = json.loads((la / ("cas_antwort_%s.json" % aid)).read_text(encoding="utf-8"))
            except Exception: a = {}
            r["antwort"] = a.get("status"); r["ziel"] = a.get("ziel")
            ep = la / ("cas_ergebnis_%s.txt" % nr)
            erg = ep.read_text(encoding="utf-8") if ep.exists() else ""
            r["erg_len"] = len(erg)
            if a.get("status") != "fertig": r["fehler"].append("EOL nicht fertig: %s" % a.get("status"))
            if len(erg) < 100: r["fehler"].append("Ablage leer/kurz")
            if r["ereignisse"] in (None, 0): r["fehler"].append("Diktat nicht eingearbeitet")
        else:
            ph("cas_abbrechen#%s" % aid)
    except SystemExit:
        pass
    except Exception as ex:
        r["fehler"].append("Ausnahme %r" % ex)
    finally:
        subprocess.run(['taskkill','/F','/T','/PID',str(p.pid)],capture_output=True)
    time.sleep(1)
    for lg in list(work.rglob("*.log")):
        try:
            if "Traceback" in lg.read_text(encoding="utf-8", errors="replace"): r["fehler"].append("Traceback in " + lg.name)
        except Exception: pass
    shutil.copy(app / "kaiscribe-praxis-key.json", work / "x.tmp") if False else None
    try: (app / "kaiscribe-praxis-key.json").unlink()
    except Exception: pass
    res.append(r); print(json.dumps(r, ensure_ascii=False), flush=True)
    open(aus, "w", encoding="utf-8").write(json.dumps(res, ensure_ascii=False, indent=1))
print("GP=fertig fehlerhafte=", sum(1 for r in res if r["fehler"]), "von", len(res))
