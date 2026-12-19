"""Diagnose (nur lesen, kaiscribe-geruest-n3): Plaza-Mitlauf-Woche auswerten. Gibt NUR Zähler und Regionen/Serientexte
aus – keine Auftrags-/Patientennummern. Aufruf: python plaza_woche.py 20261214 20261215 …"""
import glob, json, os, re, statistics, sys
from collections import Counter

P = r"X:\KaiScribe\Daten\plaza"
tage = sys.argv[1:]
print("DATEIEN " + " ".join(sorted(os.path.basename(x) for x in glob.glob(os.path.join(P, "*")))[-40:]))

# CAS-Leistungen aus dem Log (Text je Nr, nur intern zum Verbinden)
log = []
for lp in sorted(glob.glob(r"X:\KaiScribe\Programm\rakscribe.log*"), reverse=True):
    try:
        log += open(lp, encoding="utf-8", errors="replace").read().split("\n")
    except Exception:
        pass
leist = {}
for z in log:
    m = re.search(r"\[CAS\] Leistungen (\d{6,}): (.*)$", z)
    if m:
        leist[m.group(1)] = re.sub(r"\d{6,}", "#", m.group(2))[:200]
tage_iso = {t[:4] + "-" + t[4:6] + "-" + t[6:] for t in tage}
fehl = Counter()
for z in log:
    if "[PLAZA]" in z and z[1:11] in tage_iso:
        fehl["plaza_zeilen"] += 1
        if "Fehler" in z or "nicht gestartet" in z:
            fehl["fehler"] += 1
            fehl["F " + re.sub(r"\d", "#", z.split("[PLAZA]", 1)[1])[:90]] += 1
print("LOG " + json.dumps(dict(fehl), ensure_ascii=False))

def med(x):
    x = [v for v in x if isinstance(v, (int, float))]
    return round(statistics.median(x), 1) if x else None

serien_texte = Counter()
for t in tage:
    try:
        aw = open(os.path.join(P, "auswertung_%s.txt" % t), encoding="utf-8", errors="replace").read()
        print("AUSW %s\n%s" % (t, re.sub(r"\d{9,}", "#", aw)[:3000]))
    except Exception as ex:
        print("AUSW %s fehlt (%s)" % (t, type(ex).__name__))
    sd = None
    try:
        sd = json.load(open(os.path.join(P, "serien_%s.json" % t), encoding="utf-8"))
        acc = sd.get("auftraege") or {}
        lens = Counter(len(a) for a in acc)
        ns = sum(len(v or []) for v in acc.values())
        print("SERIEN %s auftraege=%d serien=%d acc_laengen=%s find_s=%s fehler=%s stand=%s" % (
            t, len(acc), ns, dict(lens), sd.get("find_s"), str(sd.get("fehler"))[:120], str(sd.get("stand"))[11:19]))
        for v in acc.values():
            for s in v or []:
                serien_texte[(s.get("mod"), s.get("teil"), s.get("seite"), re.sub(r"\d{6,}", "#", str(s.get("text"))))] += 1
    except Exception as ex:
        print("SERIEN %s fehlt (%s)" % (t, type(ex).__name__))
    zeilen = []
    try:
        for l in open(os.path.join(P, "mitlauf_%s.jsonl" % t), encoding="utf-8", errors="replace"):
            try:
                zeilen.append(json.loads(l))
            except Exception:
                pass
    except Exception as ex:
        print("MITLAUF %s fehlt (%s)" % (t, type(ex).__name__))
        continue
    rz = Counter()
    for z in zeilen:
        h = str(z.get("zeit"))[11:16]
        rz["%s|%s|%s|liste=%s|serien=%s" % (z.get("rechner"), "tag" if "06:45" <= h <= "20:15" else "abend",
                                           z.get("ereignis"), bool(z.get("liste")), bool(z.get("serien")))] += 1
    print("RECHNER %s %s" % (t, json.dumps(dict(rz), ensure_ascii=False)))
    tz = [z for z in zeilen if "06:45" <= str(z.get("zeit"))[11:16] <= "20:15"]
    print("TAGSUEBER %s zeilen=%d nrs=%d mit_serien=%d keine_liste=%d med_bild_s=%s med_alter_s=%s med_lesen_ms=%s" % (
        t, len(tz), len({z.get("nr") for z in tz}), len({z.get("nr") for z in tz if z.get("serien")}),
        sum(1 for z in tz if not z.get("liste")), med([z.get("bild_bis_export_s") for z in tz if z.get("serien")]),
        med([z.get("alter_s") for z in tz]), med([z.get("lese_ms") for z in tz])))
    letzte = {}
    for z in zeilen:
        if z.get("nr"):
            alt = letzte.get(z["nr"])
            if alt is None or z.get("ereignis") == "befund" or alt.get("ereignis") != "befund":
                letzte[z["nr"]] = z
    c = Counter()
    for z in letzte.values():
        g = ",".join(z.get("geraete") or []) if z.get("serien") else ("ohne_serien" if z.get("liste") else "keine_liste")
        c["auftraege"] += 1
        c["g:" + g] += 1
        c["befund"] += z.get("ereignis") == "befund"
        for k in ("stimmt", "nur_cas", "nur_plaza", "seite_anders", "nicht_diktiert"):
            if z.get(k):
                c[k] += 1
                c["%s@%s" % (k, g)] += 1
        c["kuerzel:" + str(z.get("kuerzel"))] += 1
    print("MITLAUF %s zeilen=%d %s keine_liste_anteil=%s med_bild_s=%s med_lesen_ms=%s med_alter_s=%s med_find_s=%s" % (
        t, len(zeilen), json.dumps(dict(c), ensure_ascii=False),
        round(sum(1 for z in zeilen if not z.get("liste")) / max(1, len(zeilen)), 3),
        med([z.get("bild_bis_export_s") for z in zeilen]), med([z.get("lese_ms") for z in zeilen]),
        med([z.get("alter_s") for z in zeilen]), med([z.get("find_s") for z in zeilen])))
    # Stichprobe Abweichungen (ohne Nr): CAS-Regionen, Plaza-Regionen, Diktat, Leistungstext, Serientexte dieses Auftrags
    acc = (sd or {}).get("auftraege") or {}
    for z in letzte.values():
        if not (z.get("nur_cas") or z.get("nur_plaza") or z.get("seite_anders") or z.get("nicht_diktiert")
                or (z.get("liste") and not z.get("serien"))):
            continue
        if not ("06:45" <= str(z.get("zeit"))[11:16] <= "20:15"):
            continue
        nr = z["nr"]
        st = [(s.get("mod"), s.get("teil"), s.get("seite"), s.get("text"), s.get("zeit"))
              for a, v in acc.items() if a.startswith(nr) for s in v or []]
        # Nachbar-AccNo (gleiche ersten 9 Ziffern, andere Nr) mit Serien: Hinweis „Serie unter anderer AccNo“
        nachbar = sum(1 for a in acc if a[:9] == nr[:9] and not a.startswith(nr))
        print("ABW %s %s ev=%s cas=%s plaza=%s diktat=%s nur_cas=%s nur_plaza=%s seite=%s zeit=%s leist=%s serien=%s nicht_dikt=%s nachbar=%d" % (
            t, z.get("kuerzel"), z.get("ereignis"), z.get("cas"), z.get("plaza"), z.get("diktat"), z.get("nur_cas"),
            z.get("nur_plaza"), z.get("seite_anders"), str(z.get("zeit"))[11:16], leist.get(nr, "?"),
            json.dumps(st, ensure_ascii=False)[:400], z.get("nicht_diktiert"), nachbar))
for k, n in serien_texte.most_common(250):
    print("STXT %d %s" % (n, json.dumps(k, ensure_ascii=False)))
print("ENDE")
