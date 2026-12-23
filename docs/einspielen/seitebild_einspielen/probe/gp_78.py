# VM-Probe Stufe „bild“ (kaiscribe-seite-aus-plaza-bild-n1-einspielen): EXE als Gast, Testnummer 9999…, erfundene Senf-Ablage im
# Temp-Ordner, nichts auf X: geschrieben. Aufruf: py -3.12 gp_78.py <exe> <faelle.json> <ausdatei>
import json, os, pathlib, re, shutil, subprocess, sys, tempfile, time
exe, faelle_p, aus = sys.argv[1:4]
CFG = sys.argv[4] if len(sys.argv) > 4 else r"X:\KaiScribe\Programm\config.ini"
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


def alle_erg_zeilen(t):
    teil, aus_ = None, []
    for z in t.splitlines():
        m = re.match(r"^##\s*(.+?)\s*$", z)
        if m:
            teil = "e" if m.group(1).lower() == "ergebnis" else None
            continue
        if teil == "e" and z.strip():
            aus_.append(z.strip())
    return aus_


res = []
for i, f in enumerate(faelle):
    work = pathlib.Path(tempfile.mkdtemp(prefix="gp78_"))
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
    (work / "lauf").mkdir(exist_ok=True)
    (work / "lektor_test.json").write_text(json.dumps({"befunder": {"kp": False, "rg": bool(f.get("lektor"))}, "monatsdeckel_usd": 40}), encoding="utf-8")
    roh = pathlib.Path(f.get("config") or CFG).read_bytes().split(b"\n")
    weg = (b"LAUF_ORDNER", b"LEKTOR_DATEI", b"WAECHTER_ORDNER", b"IBL_ABLAGE", b"PLAZA_MITLAUF")
    zeilen, modellzeilen = [], 0
    for z in roh:
        k = z.strip().upper()
        if k.startswith(weg):
            continue
        if k.startswith(b"ANTHROPIC_MODELL"):
            modellzeilen += 1
            z = (b"ANTHROPIC_MODELL = " + f["modell"].encode() + b"\r") if f.get("modell") else b"# " + z
        zeilen.append(z)
        if z.strip().lstrip(b"\xef\xbb\xbf") == b"[SETTINGS]":
            for n, v in (("LAUF_ORDNER", work / "lauf"), ("LEKTOR_DATEI", work / "lektor_test.json"), ("WAECHTER_ORDNER", "aus"),
                         ("IBL_ABLAGE", work / "ibl"), ("PLAZA_MITLAUF", "aus")):
                zeilen.append(("%s = %s\r" % (n, v)).encode("cp1252"))
    (work / "config.ini").write_bytes(b"\n".join(zeilen))
    r["modellzeilen"] = modellzeilen
    if f.get("lektor"):   # Lektor läuft nur im klassischen Weg → Nur Befund in der Kopie aus
        (work / "nb.json").write_text(json.dumps({"rg": "aus"}), encoding="utf-8")
    p = subprocess.Popen([str(work / "KaiScribe.exe")], cwd=work, env=env)
    try:
        st = wait_json(state, "ready", 240)
        if st is None:
            r["fehler"].append("kein ready"); raise SystemExit
        nr = "99991222%05d" % (int(time.time()) % 100000); aid = "gn_%d" % (i + 1)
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
        k = 0
        for ev in f.get("ereignisse") or []:
            if ev.get("art") != "diktat":
                continue
            k += 1
            if f.get("lektor"):
                ph("text_ins#lektor|" + ev["text"], 1.0, 90)
            else:
                ph("chirp#" + ev["text"]); ph("sm_RECORD#%s_a%d" % (aid, k)); ph("sm_RECORD#%s_b%d" % (aid, k), 2.0)
            e, t0 = {}, time.time()
            kpm = f.get("kuerzel") == "kp"          # Kompakt zeigt den Status nicht im selben Feld: Zähler + feste Frist
            while time.time() - t0 < (90 if kpm else 300):
                e = ph("cas_status#%s_c%d_%d" % (aid, k, int(time.time() - t0)), 3.0) or {}
                if kpm and int((e.get("nur_befund") or {}).get("ereignisse") or 0) >= k and time.time() - t0 > 40:
                    break
                if "eingearbeitet" in str((e.get("nur_befund") or {}).get("status")):
                    break
                lg0 = work / "rakscribe.log"
                if f.get("lektor") and lg0.exists() and re.search(r"\[LEKTOR\] (fertig|ausgefallen|reiner)", lg0.read_text(encoding="utf-8", errors="replace")):
                    break
            if not kpm and not f.get("lektor") and "eingearbeitet" not in str((e.get("nur_befund") or {}).get("status")):
                r["fehler"].append("Diktat %d nicht eingearbeitet" % k)
                r.setdefault("diag", []).append({"keys": sorted(e.keys())[:30] if isinstance(e, dict) else str(type(e)),
                                                 "nb": {a: str(b)[:120] for a, b in (e.get("nur_befund") or {}).items() if a in ("status", "aktiv", "ereignisse", "rot")}})
        if f.get("lektor"):
            time.sleep(8)
        e = ph("cas_status#%s_x" % aid, 1.0) or {}
        text = str(e.get("result_voll") or "")
        r["senf_sichtbar"] = bool(re.search(r"senf", text, re.I))
        ph("cas_eol#%s" % aid, 1.0)
        if f.get("kuerzel") == "kp" and "⚠" in text:      # kp-Schutz: bei offener Prüfzeile zweites „Übernehmen“ binnen 15 s
            r["eol_angehalten_bei_pruefzeile"] = True
            ph("cas_eol#%s_zwei" % aid, 3.0)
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
        r["rote_pruefzeile"] = bool(re.search(r"bitte prüfen|prüfen", final, re.I)); r["warnzeichen_im_brief"] = "⚠" in final
        if r["warnzeichen_im_brief"] and f.get("kuerzel") != "kp": r["fehler"].append("⚠ im Befundtext (Brief)")
        r["status_kette"] = str((e.get("nur_befund") or {}).get("status"))
        r["gruppe"], r["kuerzel"] = f.get("gruppe"), f.get("kuerzel")
        r["titel"] = re.findall(r"^## (?!Befund|Ergebnis)(.*)$", final, re.M)
        r["rot_feld"] = [z.strip() for z in text.splitlines() if z.strip().startswith("⚠")]
        r["rot_brief"] = [z.strip() for z in final.splitlines() if z.strip().startswith("⚠")]
        r["ziel"] = a.get("ziel"); r["notizen_cas"] = a.get("notizen"); r["pruefzeilen_cas"] = a.get("pruefzeilen")
        lg1 = work / "rakscribe.log"
        r["seite_log"] = [z[-160:] for z in (lg1.read_text(encoding="utf-8", errors="replace").splitlines() if lg1.exists() else []) if "[SEITE]" in z]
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
        ergz = [z for z in alle_erg_zeilen(final)]
        r["ergebnis_punkte"] = len(ergz)
        r["ergebnis_nummeriert"] = [bool(re.match(r"^\d+\.\s", z)) for z in ergz]
        soll_punkte = alle_erg_zeilen(f.get("soll") or "")
        r["soll_punkte"] = len(soll_punkte)
        if ergz and len(soll_punkte) >= 2 and not all(r["ergebnis_nummeriert"]):
            r["fehler"].append("Ergebnis nicht nummeriert")
        if len(ergz) != len(soll_punkte):
            r.setdefault("hinweis", []).append("Ergebnis-Punkte %d statt Soll %d" % (len(ergz), len(soll_punkte)))
        if r["senf_sichtbar"]: r["fehler"].append("Wort Senf sichtbar")
        # 3.35.73: Einheiten-Regel rh9-einheit-mm – mm und cm gemischt → alles mm; nur cm bleibt cm; cm/s bleibt
        ge = re.sub(r"\d+(?:[.,]\d+)?\s*(?:cm/s|m/s|cm²|cm2|cm³|ml|mmHg)", "", final)
        r["einheit_mm_n"] = len(re.findall(r"\bmm\b", ge)); r["einheit_cm_n"] = len(re.findall(r"\bcm\b", ge))
        r["einheit_gemischt"] = bool(r["einheit_mm_n"] and r["einheit_cm_n"])
        if r["einheit_gemischt"]: r["fehler"].append("mm und cm gemischt im Befund")
        for w in f.get("muss") or []:
            if w not in final: r["fehler"].append("fehlt: " + w)
        for w in f.get("darf_nicht") or []:
            if w in final: r["fehler"].append("steht noch: " + w.strip())
        r["einheit_ergebnis_zeilen"] = [z[:160] for z in alle_erg_zeilen(final)]
    except SystemExit:
        pass
    except Exception as ex:
        r["fehler"].append("Ausnahme %r" % ex)
    finally:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
        subprocess.run(["taskkill", "/F", "/IM", "KaiScribe.exe"], capture_output=True)
    time.sleep(1)
    lg_ = work / "rakscribe.log"
    zl = lg_.read_text(encoding="utf-8", errors="replace").splitlines() if lg_.exists() else []
    r["ki_log"] = [z[-220:] for z in zl if "[KI]" in z or "[LEKTOR]" in z or "HTTP 4" in z]
    if any("HTTP 400" in z or "ohne KI" in z for z in r["ki_log"]):
        r["fehler"].append("HTTP 400 / ohne KI")
    r["ablauf"] = [z.split("] ", 1)[-1][-150:] for z in zl if any(k in z for k in ("[KOMPAKT]", "[SENF]", "[SEITE]", "[CAS]"))][:40]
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
print("GP78=fertig fehlerhafte=", sum(1 for r in res if r["fehler"]), "von", len(res))
