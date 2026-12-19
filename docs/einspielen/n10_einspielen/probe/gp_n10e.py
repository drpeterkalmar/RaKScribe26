# VM-Probe 3.35.62 (kaiscribe-diagnose-beschreibung-n5-einspielen): n5-Fälle (rg, Nur-Befund) als Gast.
# Gast, kein CAS, kein X:-Schreiben (Schlüssel nur lesen). Aufruf: py -3.12 gp_n10e.py <exe> <faelle.json> <ausdatei>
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
    work = pathlib.Path(tempfile.mkdtemp(prefix="gpn10e_"))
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
    p = subprocess.Popen([str(work / "KaiScribe.exe")], cwd=work, env=env)
    try:
        st = wait_json(state, "ready", 240)
        if st is None:
            r["fehler"].append("kein ready"); raise SystemExit
        nr = "99991218%05d" % (int(time.time()) % 100000); aid = "gn_%d" % (i + 1)
        if f.get("senf"):
            datei(nr + ".json", dict(f["senf"], nr=nr), senf)
        datei("cas_auftrag.json", {"protokoll": 1, "auftrag_id": aid, "nr": nr, "benutzer": f.get("kuerzel") or "rg", "bruecke_pid": os.getpid(),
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
            kpm = f.get("kuerzel") == "kp"          # Kompakt zeigt den Status nicht im selben Feld: Zähler + feste Frist
            while time.time() - t0 < (90 if kpm else 300):
                e = ph("cas_status#%s_c%d_%d" % (aid, k, int(time.time() - t0)), 3.0) or {}
                if kpm and int((e.get("nur_befund") or {}).get("ereignisse") or 0) >= k and time.time() - t0 > 40:
                    break
                if "eingearbeitet" in str((e.get("nur_befund") or {}).get("status")):
                    break
            if not kpm and "eingearbeitet" not in str((e.get("nur_befund") or {}).get("status")):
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
        r["gleich_soll"] = (final.strip() == f["soll"].strip()) if f.get("soll") else None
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
        alle_erg = "\n".join(x[2] for x in ab)
        b_ = "\n".join(x[1] for x in ab)
        ergz = [z for z in alle_erg.splitlines() if z.strip()]
        r["ergebnis_punkte"] = len(ergz)
        t0t = ab[0] if ab else ["", "", ""]
        if fid == "NB-N10-SCHULTER-VORLAGE":
            r["titel_schulter"] = any(x[0] == "Sonographie des Schultergelenkes rechts" for x in ab)
            r["supra_im_intakt"] = bool(re.search(r"Supraspinatussehne[^.]*\bintakt", b_))
            if not r["titel_schulter"] or r["supra_im_intakt"]: r["fehler"].append("Schulter-Vorlage/Supraspinatus im intakt-Satz")
        elif fid == "NB-N10-HANDGELENK-PROTHESE-KP":
            r["normalsatz_hand"] = bool(re.search(r"Handwurzel|[Ss]capholun|Ulna", b_))
            if r["normalsatz_hand"]: r["fehler"].append("Handwurzel/Scapholunaer/Ulna-Normalsatz neben Prothese")
        elif fid == "NB-N10-PHLEBO-ZN-FRAGMENT-KP":
            kz = [z for z in ergz if "Krossektomie" in z]
            r["krossektomie_punkte"] = len(kz)
            r["krossektomie_mit_rezidiv"] = any("Leistenrezidiv" in z for z in kz)
            if len(kz) != 1 or not r["krossektomie_mit_rezidiv"]: r["fehler"].append("Z.n.-Fragment ist kein EIN Punkt")
        elif fid == "NB-N10-HEMITHORAX-KNOECHERN-KP":
            r["knoechern_im_thorax"] = "Keine knöchernen Auffälligkeiten" in (t0t[1] + t0t[2])
            if r["knoechern_im_thorax"]: r["fehler"].append("knöchern im Thorax-Abschnitt")
        elif fid in ("NB-N11-RHO-BECKEN-KP", "VM-N11-RHO-BECKEN-RG"):
            r["rho_text"] = bool(re.search(r"Rho\)|CE-zertifizierte|Knochendichtescreening mittels", final))
            r["rho_titel"] = any("Knochendichtescreening" in x[0] for x in ab)
            r["cas_hinweise"] = [str(h)[:160] for h in (e.get("cas_hinweise") or [])][:6]; r["rho_hinweis"] = any("Rho-Region nicht LWS" in str(n) for n in r["notizen"] + r["cas_hinweise"] + [str(e.get("cas_hinweis_label"))])
            if r["rho_text"] or r["rho_titel"]: r["fehler"].append("Rho-Satz im Becken-Befund")
            if not r["rho_hinweis"]: r["fehler"].append("Hinweis Rho-Region nicht LWS fehlt")
        elif fid == "NB-N11-RHO-LWS-KP":
            r["rho_titel"] = any(x[0] == "Opportunistisches Knochendichtescreening (KI)" for x in ab)
            r["osteopenisch"] = "Osteopenischer Knochenaspekt" in final
            if not (r["rho_titel"] and r["osteopenisch"]): r["fehler"].append("LWS Rho-Teil/Osteopenischer Knochenaspekt fehlt")
        elif fid == "NB-N11-COX-BETONT-KP":
            r["betonung"] = "mit Betonung der superolateralen Gelenksfacette" in b_
            if not r["betonung"]: r["fehler"].append("Betonung superolateral fehlt im Befund")
        elif fid == "NB-N11-LK-ZWEI-REGIONEN-KP":
            r["inguinal_teil"] = any(x[0] == "Sonographie der Inguinalregion" for x in ab)
            r["inguinal_satz"] = bool(re.search(r"inguinal\.", final))
            if not (r["inguinal_teil"] and r["inguinal_satz"]): r["fehler"].append("Inguinal-Teil fehlt")
        if r["senf_sichtbar"]: r["fehler"].append("Wort Senf sichtbar")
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
    res.append(r); print(json.dumps(r, ensure_ascii=False), flush=True)
    open(aus, "w", encoding="utf-8").write(json.dumps(res, ensure_ascii=False, indent=1))
print("GPN10E=fertig fehlerhafte=", sum(1 for r in res if r["fehler"]), "von", len(res))
