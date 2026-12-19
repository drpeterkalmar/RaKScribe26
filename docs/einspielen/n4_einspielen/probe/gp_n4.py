# VM-Probe 3.35.61 (kaiscribe-diagnose-beschreibung-n4-einspielen): n4-Soll-Fälle (rg, Nur-Befund) als Gast.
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
    work = pathlib.Path(tempfile.mkdtemp(prefix="gpn4_"))
    shutil.copy(exe, work / "KaiScribe.exe")
    app = work / "appdata" / "KaiScribe"; app.mkdir(parents=True)
    shutil.copy(KEY, app / "kaiscribe-praxis-key.json")
    la = work / "localappdata" / "RaKScribe"; la.mkdir(parents=True)
    senf = work / "senf"; senf.mkdir()
    state = work / "selftest.json"
    env = dict(os.environ, APPDATA=str(work / "appdata"), LOCALAPPDATA=str(work / "localappdata"), RAKSCRIBE_SELFTEST=str(state),
               RAKSCRIBE_SELFTEST_GEOMETRY="zoomed", RAKSCRIBE_SELFTEST_DEMO="0", RAKSCRIBE_SELFTEST_FAKEAUDIO="1", KAISCRIBE_KOMPAKT="aus",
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
        nr = "99991218%05d" % (int(time.time()) % 100000); aid = "gn_%d" % (i + 1)
        if f.get("senf"):
            datei(nr + ".json", dict(f["senf"], nr=nr), senf)
        datei("cas_auftrag.json", {"protokoll": 1, "auftrag_id": aid, "nr": nr, "benutzer": "rg", "bruecke_pid": os.getpid(),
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
            while time.time() - t0 < 300:
                e = ph("cas_status#%s_c%d_%d" % (aid, k, int(time.time() - t0)), 3.0) or {}
                if "eingearbeitet" in str((e.get("nur_befund") or {}).get("status")):
                    break
            if "eingearbeitet" not in str((e.get("nur_befund") or {}).get("status")):
                r["fehler"].append("Diktat %d nicht eingearbeitet" % k)
                r.setdefault("diag", []).append({"keys": sorted(e.keys())[:30] if isinstance(e, dict) else str(type(e)),
                                                 "nb": {a: str(b)[:120] for a, b in (e.get("nur_befund") or {}).items() if a in ("status", "aktiv", "ereignisse", "rot")}})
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

        # n4-Prüfungen (strukturell; Befund-Sätze formuliert die echte KI, das Soll ist mit Attrappe gebaut)
        r["zweitens_im_text"] = bool(re.search(r"\bZweitens\b", final))
        ab, cur, teil = [], None, None
        for z in final.splitlines():
            m = re.match(r"^##\s*(.+?)\s*$", z)
            if m:
                k = m.group(1)
                if k.lower() == "befund": teil = "b"
                elif k.lower() == "ergebnis": teil = "e"
                else: cur = [k, "", ""]; ab.append(cur); teil = None
                continue
            if cur is not None and teil: cur[1 if teil == "b" else 2] += z + "\n"
        r["abschnitte_titel_liste"] = [x[0] for x in ab]
        fid = f["id"]
        if fid == "NB-GEORG1812-FRAKTUR-DISLOKATION":
            erg_ = ab[0][2] if ab else ""
            punkte = [z for z in erg_.splitlines() if z.strip()]
            r["ergebnis_punkte"] = len(punkte)
            r["fraktur_mit_dislokation"] = bool(re.search(r"Radiusfraktur mit geringer Dislokation", erg_))
            if len(punkte) != 1 or not r["fraktur_mit_dislokation"]: r["fehler"].append("Fraktur+Dislokation nicht EIN Punkt")
        elif fid == "NB-GEORG1812-TVT-ANSONSTEN":
            b_ = ab[0][1].strip() if ab else ""
            r["befund_beginnt_tvt"] = b_.startswith("TVT der Vena poplitea")
            r["ansonsten_femoralis"] = "Ansonsten die V. femoralis" in b_
            r["ergebnis_tvt"] = bool(ab and "TVT" in ab[0][2])
            if not (r["befund_beginnt_tvt"] and r["ansonsten_femoralis"] and r["ergebnis_tvt"]): r["fehler"].append("TVT-Ansonsten abweichend")
        elif fid == "NB-GEORG1812-VEREINBAR-WIE-DIKTIERT":
            r["vereinbar_woertlich"] = "vereinbar mit Tendinosis calcarea" in final
            if not r["vereinbar_woertlich"]: r["fehler"].append("vereinbar mit nicht wörtlich")
        elif fid == "NS-N4-ZWEITENS":
            r["sulcus_im_text"] = bool(re.search(r"Sulcus", final))
            if r["zweitens_im_text"]: r["fehler"].append("Zweitens im Text")
        elif fid == "NB-N4-HALSGEFAESSE-OHNE-KOPF":
            hals = [x for x in ab if re.search(r"Halsgef", x[0])]
            abd = [x for x in ab if re.search(r"Abdomen", x[0])]
            r["hals_abschnitt"] = bool(hals)
            r["imk_in_hals"] = bool(hals and re.search(r"Intima", hals[0][1]))
            r["imk_im_abdomen"] = bool(abd and re.search(r"Intima", abd[0][1] + abd[0][2]))
            if not (r["hals_abschnitt"] and r["imk_in_hals"]) or r["imk_im_abdomen"]: r["fehler"].append("Intima-Media nicht in Halsgefäß-Duplex")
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
print("GPN4=fertig fehlerhafte=", sum(1 for r in res if r["fehler"]), "von", len(res))
