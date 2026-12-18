# VM-Probe 3.35.60 (kaiscribe-rh43-tausch-3-35-60): RH43 nachgestellt + rg-Fälle des Tages. Gast, kein CAS, kein X:-Schreiben.
# Aufruf: py -3.12 gp_rh43.py <exe> <soll_fall.json> <anonym.json> <ids,komma> <ausdatei>
# Ausgabe nur Zähler/Prüfwerte; Texte nur für den Soll-Fall (kein Patiententext).
import json, os, pathlib, re, shutil, subprocess, sys, tempfile, time
exe, soll_p, anon_p, ids, aus = sys.argv[1:6]
SATZ = "Mäßige degenerative Veränderungen. Rest unauffällig."
soll = json.load(open(soll_p, encoding="utf-8"))
anon = json.load(open(anon_p, encoding="utf-8"))
tag = {f.get("id"): f for f in (anon["faelle"] if isinstance(anon, dict) else anon) if f.get("kuerzel") == "rg"}
faelle = [dict(soll, _diktat=soll["ereignisse"][0]["text"], _soll=True)]
faelle += [dict(tag[i], _diktat=SATZ, _soll=False) for i in ids.split(",") if i in tag]
KEY = r"X:\KaiScribe\Programm\kaiscribe-praxis-key.json"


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


def abschnitte(text):
    """→ [(Titel, Befund, Ergebnis)] aus '## Titel / ## Befund / ## Ergebnis'."""
    out, cur, teil = [], None, None
    for z in text.splitlines():
        m = re.match(r"^##\s*(.+?)\s*$", z)
        if m:
            k = m.group(1)
            if k.lower() == "befund":
                teil = "b"
            elif k.lower() == "ergebnis":
                teil = "e"
            else:
                cur = [k, "", ""]; out.append(cur); teil = None
            continue
        if cur is not None and teil:
            cur[1 if teil == "b" else 2] += z + "\n"
    return out


res = []
for i, f in enumerate(faelle):
    work = pathlib.Path(tempfile.mkdtemp(prefix="gp43_"))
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
        if w:
            time.sleep(w)
        pathlib.Path(str(state) + ".trigger").write_text(name, encoding="utf-8")
        return wait_json(state, name, t)

    r = {"i": i + 1, "id": ("SOLL:" if f["_soll"] else "") + str(f.get("id")), "leist": [l.get("kurz") for l in f.get("leistungen") or []],
         "fehler": []}
    p = subprocess.Popen([str(work / "KaiScribe.exe")], cwd=work, env=env)
    try:
        st = wait_json(state, "ready", 90)
        if st is None:
            r["fehler"].append("kein ready"); raise SystemExit
        r["version"] = str((st or {}).get("title", ""))[:40] if isinstance(st, dict) else ""
        nr = "99991218%05d" % (int(time.time()) % 100000); aid = "g43_%d" % (i + 1)
        datei("cas_auftrag.json", {"protokoll": 1, "auftrag_id": aid, "nr": nr, "benutzer": "rg", "bruecke_pid": os.getpid(),
                                   "zeit": time.time(), "zeit_text": "", "testbefund": False})
        time.sleep(1.5)
        ls = [{"kurz": l.get("kurz"), "text": l.get("text"), "appc": l.get("appc") or "", "modalitaet": l.get("modalitaet"),
               "seite": l.get("seite"), "vorlage": l.get("vorlage"), "ohne_vorlage": not l.get("vorlage"), "bekannt": True}
              for l in f.get("leistungen") or []]
        datei("cas_leistungen_%s.json" % aid, {"protokoll": 1, "auftrag_id": aid, "nr": nr, "leistungen": ls, "zeit": time.time()})
        time.sleep(2.0)
        o = ph("cas_status#%s_o" % aid, 1.0) or {}
        nb = o.get("nur_befund") or {}
        if not nb.get("aktiv"):
            o = ph("cas_status#%s_o2" % aid, 4.0) or {}; nb = o.get("nur_befund") or {}
        r["titel"] = o.get("title", "")[:30] if isinstance(o.get("title"), str) else ""
        r["aktiv"] = nb.get("aktiv")
        if nb.get("aktiv"):
            ph("chirp#" + f["_diktat"]); ph("sm_RECORD#%s_a" % aid)
            ph("sm_RECORD#%s_b" % aid, 2.0)
            e, t0 = {}, time.time()
            while time.time() - t0 < 120:
                e = ph("cas_status#%s_c%d" % (aid, int(time.time() - t0)), 3.0) or {}
                s = str((e.get("nur_befund") or {}).get("status"))
                if "eingearbeitet" in s:
                    break
            enb = e.get("nur_befund") or {}
            r["status_ok"] = "eingearbeitet" in str(enb.get("status")); r["ereignisse"] = enb.get("ereignisse")
            notizen = list(enb.get("notizen") or [])
            text = str(e.get("result_voll") or "")
            ph("cas_eol#%s" % aid, 1.0)
            ph("cas_status#%s_d" % aid, 3.0)
            try:
                a = json.loads((la / ("cas_antwort_%s.json" % aid)).read_text(encoding="utf-8"))
            except Exception:
                a = {}
            r["antwort"] = a.get("status"); r["ziel"] = a.get("ziel")
            ep = la / ("cas_ergebnis_%s.txt" % nr)
            erg = ep.read_text(encoding="utf-8") if ep.exists() else ""
            r["erg_len"] = len(erg)
            if a.get("status") != "fertig": r["fehler"].append("EOL nicht fertig: %s" % a.get("status"))
            if len(erg) < 100: r["fehler"].append("Ablage leer/kurz")
            if not r["status_ok"]: r["fehler"].append("Diktat nicht eingearbeitet")
            ab = abschnitte(erg or text)
            r["abschnitte"] = len(ab)
            r["ergebnis_je_abschnitt"] = [bool(x[2].strip()) for x in ab]
            koerper = "\n".join(x[1] + x[2] for x in ab)
            r["bds_regionswort_im_text"] = bool(re.search(r"\b(Schulter|Schultergelenke?|Knie|Kniegelenke?)\s+(beidseits|bds\.?)(?=\s|$)",
                                                          koerper, re.I))
            r["notizen_n"] = len(notizen)
            if f["_soll"]:
                r["titel_liste"] = [x[0] for x in ab]
                sch = [x for x in ab if x[0].lower().startswith("schulter")]
                kn = [x for x in ab if x[0].lower().startswith("knie")]
                r["ac_satz_schulter_befund"] = bool(sch and "AC-Gelenk" in sch[0][1])
                r["ac_arthrose_schulter_ergebnis"] = bool(sch and "AC-Gelenksarthrose" in sch[0][2])
                r["ac_nicht_im_knie"] = bool(kn and "AC-" not in kn[0][1] + kn[0][2])
                r["knie_ergebnis_fibroostosen"] = bool(kn and "Fibroostosen" in kn[0][2])
                r["schulter_ergebnis_tendinose"] = bool(sch and "Tendinose" in sch[0][2])
                r["notizen"] = notizen; r["rot"] = enb.get("rot"); r["nb_keys"] = sorted(enb.keys())
                open(os.path.join(os.path.dirname(aus), "soll_text.txt"), "w", encoding="utf-8").write(erg or text)
                r["kopf"] = {k: str(v)[:200] for k, v in e.items() if "hinweis" in k.lower() or "warn" in k.lower() or "fuss" in k.lower() or "leiste" in k.lower()}
                r["gleich_soll"] = (erg or text).strip() == soll["soll"].strip()
                if len(ab) != 2 or not all(r["ergebnis_je_abschnitt"]): r["fehler"].append("nicht je Untersuchung ein Ergebnis")
                if r["bds_regionswort_im_text"]: r["fehler"].append("bds-Regionswort im Text")
                if not (r["ac_satz_schulter_befund"] and r["ac_arthrose_schulter_ergebnis"]): r["fehler"].append("AC-Satz fehlt")
                titel = [x[0] for x in ab]
                je = {t: sum(1 for n in notizen if n.startswith(t + ":")) for t in titel}
                r["hinweise_je_abschnitt"] = je
                if any(v > 1 for v in je.values()): r["fehler"].append("Hinweisleiste: >1 Zeile je Abschnitt")
        else:
            r["fehler"].append("Nur-Befund nicht aktiv")
            ph("cas_abbrechen#%s" % aid)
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
print("GP43=fertig fehlerhafte=", sum(1 for r in res if r["fehler"]), "von", len(res))
