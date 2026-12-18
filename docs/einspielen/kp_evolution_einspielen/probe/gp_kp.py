# VM-Probe 3.35.61 (kaiscribe-kp-evolution-kompakt-n1-einspielen): Kompakt (kp) mit Befund-Kette, Soll-Fälle als Gast.
# Gast, kein CAS, kein X:-Schreiben (Schlüssel nur lesen). Aufruf: py -3.12 gp_kp.py <exe> <faelle.json> <ausdatei>
# Ausgabe: nur Zähler/Prüfwerte; Texte nur in soll_text_<id>.txt neben der Ausdatei (Soll-Fälle sind erfundene Texte).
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
    work = pathlib.Path(tempfile.mkdtemp(prefix="gpkp_"))
    shutil.copy(exe, work / "KaiScribe.exe")
    app = work / "appdata" / "KaiScribe"; app.mkdir(parents=True)
    shutil.copy(KEY, app / "kaiscribe-praxis-key.json")
    la = work / "localappdata" / "RaKScribe"; la.mkdir(parents=True)
    senf = work / "senf"; senf.mkdir()
    state = work / "selftest.json"
    env = dict(os.environ, APPDATA=str(work / "appdata"), LOCALAPPDATA=str(work / "localappdata"), RAKSCRIBE_SELFTEST=str(state),
               RAKSCRIBE_SELFTEST_GEOMETRY="", RAKSCRIBE_SELFTEST_DEMO="0", RAKSCRIBE_SELFTEST_FAKEAUDIO="1", KAISCRIBE_KOMPAKT="kp",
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
    p = subprocess.Popen([str(work / "KaiScribe.exe")], cwd=work, env=env)
    try:
        st = wait_json(state, "ready", 90)
        if st is None:
            r["fehler"].append("kein ready"); raise SystemExit
        nr = "99991218%05d" % (int(time.time()) % 100000); aid = "gk_%d" % (i + 1)
        if f.get("senf"):
            datei(nr + ".json", dict(f["senf"], nr=nr), senf)
        datei("cas_auftrag.json", {"protokoll": 1, "auftrag_id": aid, "nr": nr, "benutzer": "kp", "bruecke_pid": os.getpid(),
                                   "zeit": time.time(), "zeit_text": "", "testbefund": False})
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
        k = 0
        for ev in f.get("ereignisse") or []:
            if ev.get("art") != "diktat":
                continue
            k += 1
            ph("chirp#" + ev["text"]); ph("sm_RECORD#%s_a%d" % (aid, k)); ph("sm_RECORD#%s_b%d" % (aid, k), 2.0)
            e, t0 = {}, time.time()
            while time.time() - t0 < 120:
                e = ph("cas_status#%s_c%d_%d" % (aid, k, int(time.time() - t0)), 3.0) or {}
                if "eingearbeitet" in str((e.get("nur_befund") or {}).get("status")):
                    break
            if "eingearbeitet" not in str((e.get("nur_befund") or {}).get("status")):
                r["fehler"].append("Diktat %d nicht eingearbeitet" % k)
        e = ph("cas_status#%s_x" % aid, 1.0) or {}
        text = str(e.get("result_voll") or "")
        r["senf_sichtbar"] = bool(re.search(r"senf", text, re.I))
        ph("cas_eol#%s" % aid, 1.0)
        ph("cas_status#%s_d" % aid, 3.0)
        try:
            a = json.loads((la / ("cas_antwort_%s.json" % aid)).read_text(encoding="utf-8"))
        except Exception:
            a = {}
        ep = la / ("cas_ergebnis_%s.txt" % nr)
        erg = ep.read_text(encoding="utf-8") if ep.exists() else ""
        r["antwort"] = a.get("status"); r["erg_len"] = len(erg)
        if a.get("status") != "fertig": r["fehler"].append("EOL nicht fertig: %s" % a.get("status"))
        if len(erg) < 100: r["fehler"].append("Ablage leer/kurz")
        final = erg or text
        r["gleich_soll"] = final.strip() == f["soll"].strip()
        r["text_gleich_feldtext"] = text.strip() == final.strip()
        r["leerzeile_je_untersuchung"] = len(re.findall(r"\n\n## (?!Befund|Ergebnis)", final))
        r["abschnitte_titel"] = len(re.findall(r"^## (?!Befund|Ergebnis)", final, re.M))
        r["ergebnis_n"] = len(re.findall(r"^## Ergebnis", final, re.M))
        r["rote_pruefzeile"] = bool(re.search(r"bitte prüfen|prüfen", final, re.I))
        r["status_kette"] = str((e.get("nur_befund") or {}).get("status"))
        r["notizen"] = list((e.get("nur_befund") or {}).get("notizen") or [])[:6]
        (pathlib.Path(AUSDIR) / ("soll_text_%s.txt" % f["id"])).write_text(final, encoding="utf-8")
        if r["senf_sichtbar"]: r["fehler"].append("Wort Senf sichtbar")
    except SystemExit:
        pass
    except Exception as ex:
        r["fehler"].append("Ausnahme %r" % ex)
    finally:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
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
    res.append(r); print(json.dumps(r, ensure_ascii=False), flush=True)
    open(aus, "w", encoding="utf-8").write(json.dumps(res, ensure_ascii=False, indent=1))
print("GPKP=fertig fehlerhafte=", sum(1 for r in res if r["fehler"]), "von", len(res))
