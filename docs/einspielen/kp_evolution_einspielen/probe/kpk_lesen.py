# kaiscribe-kp-evolution-kontrolle (21.12.2026): NUR LESEN, nur Zaehler. Lauf-Dateien + rakscribe.log ab Tausch.
import os, json, glob, re, collections, sys
L = r"X:\KaiScribe\Daten\laeufe"
RL = [r"X:\KaiScribe\Programm\rakscribe.log.1", r"X:\KaiScribe\Programm\rakscribe.log"]
AB = sys.argv[1] if len(sys.argv) > 1 else "2026-12-21 05:05:00"
TITEL = re.compile(r"^##\s+(?!befund\b|ergebnis\b|nebenbefund|beurteilung)", re.I)
ERG = re.compile(r"^\s*(?:##\s*)?(?:ergebnis|beurteilung)\b", re.I)
def abschnitt_erg(t):
    out, an = [], False
    for z in t.split("\n"):
        if ERG.match(z): an = True; continue
        if z.startswith("## "): an = False
        if an: out.append(z)
    return "\n".join(out)
z = collections.Counter(); kp = []; rg = collections.Counter(); vers = collections.Counter()
for p in sorted(glob.glob(os.path.join(L, "*.json"))):
    try:
        d = json.load(open(p, encoding="utf-8"))
    except Exception:
        z["kaputt"] += 1; continue
    if str(d.get("zeit", "")) < AB:
        continue
    ver = tuple(int(x) for x in re.findall(r"\d+", str(d.get("kaiscribe", "")))[:3] or [0])
    if ver < (3, 35, 61):
        continue
    b = str(d.get("benutzer", "")).lower()
    pc = str(d.get("rechner", "")).upper()
    z["laeufe_%s_%s_%s" % (b or "?", pc[:12] or "?", d.get("maske", "") or "-")] += 1
    if pc == "DEXA" and "--mit-dexa" not in sys.argv:
        continue
    vers[(b, d.get("kaiscribe", ""))] += 1
    e = str(d.get("ergebnis_vorschlag") or ""); s = str(d.get("stt_roh") or "")
    titel = [x for x in e.split("\n") if TITEL.match(x.strip())]
    nerg = sum(1 for x in e.split("\n") if ERG.match(x))
    if b == "kp":
        kp.append({"zeit": d.get("zeit", "")[5:16], "ver": d.get("kaiscribe", ""), "pc": str(d.get("rechner", ""))[:12], "stt_art": d.get("stt_art", ""), "maske": d.get("maske", ""), "modell": str(d.get("modell", ""))[:20],
                   "diktat": bool(s and not s.startswith("(")), "titel": len(titel), "ergebnis_abschnitte": nerg,
                   "vb": "vorbefund" in e.lower()[:3000]})
    if b == "rg" and ver >= (3, 35, 62):
        rg["laeufe_ab_3.35.62"] += 1
        el = e.lower(); sl = s.lower(); er = abschnitt_erg(e).lower(); tl = " ".join(titel).lower()
        if re.search(r"phlebo|venen|varik", tl) and "rechts" in el and "links" in el and re.search(r"beid|bds|rechts.*links", tl + " " + sl[:300]):
            rg["phlebo_bds_faelle"] += 1
            rg["phlebo_bds_seite_je_bein_im_ergebnis"] += ("rechts" in er and "links" in er)
        if re.search(r"nerv|n\.\s*(medianus|ulnaris|tibialis|peroneus|radialis|suralis)", tl):
            nerven_d = set(re.findall(r"n(?:ervus|\.)\s*([a-zäöü]{4,})", sl))
            if len(nerven_d) >= 2 or len(set(re.findall(r"n\.\s*([a-zäöü]{4,})", el))) >= 2:
                rg["nervensono_2nerven_faelle"] += 1
                rg["nervensono_2nerven_im_ergebnis"] += len(set(re.findall(r"n\.\s*([a-zäöü]{4,})", er))) >= 2
        if re.search(r"mammo|mamma", tl) and "vorbefund" not in el and re.search(r"zyste|fibroadenom|gutartig|benign|birads\s*2|bi-rads\s*2", sl + el):
            rg["mammo_gutartig_ohne_vb_faelle"] += 1
            pkt = [x for x in abschnitt_erg(e).split("\n") if x.strip()]
            rg["mammo_gutartig_ohne_vb_ergebnispunkte_ge2"] += len(pkt) >= 2
        if re.search(r"schilddr", tl) and re.search(r"knoten|\d+\s*(mm|ml|cm)", sl):
            rg["schilddruese_knoten_groesse_faelle"] += 1
            widerspruch = ("keine fokalen läsionen" in el and "knoten" in sl) or ("normal groß" in el and re.search(r"\d+\s*ml", sl))
            rg["schilddruese_normalsatz_ersetzt"] += not widerspruch
print("ZAEHLER", json.dumps(dict(z)))
print("VERSIONEN", sorted(vers.items()))
print("KP", json.dumps(kp, ensure_ascii=False))
print("RG_N5", json.dumps(dict(rg)))
lz = collections.Counter(); tb = collections.Counter(); kpz = collections.Counter()
for p in RL:
    try:
        zs = open(p, encoding="utf-8", errors="replace").read().split("\n")
    except Exception as ex:
        print("LOG", p, type(ex).__name__); continue
    zeit = ""; vorher = ""
    for x in zs:
        m = re.match(r"^\[(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)", x)
        if m: zeit = m.group(1)
        if zeit < AB: continue
        if "Traceback" in x: tb["traceback_" + zeit[5:10]] += 1; tb["tb_vorher_" + vorher[:60]] += 1
        if x.startswith("["): vorher = re.sub(r"^\[[^\]]*\]\s*", "", x); vorher = re.sub(r"\d{6,}", "#", vorher)
        if re.search(r"\]\s*\[[A-Z]+\].*(Error|Exception)\b", x): tb["fehlerzeile"] += 1
        for k, r in (("ansicht_kompakt", r"\[KOMPAKT\] Ansicht: Kompakt"), ("vorschlag", r"\[KOMPAKT\] Vorschlag \d"),
                     ("kette_an", r"\[KOMPAKT\] .*gemeinsame Kette an"), ("kette_nicht", r"gemeinsame Kette nicht gestartet"),
                     ("vorschlag_nicht", r"\[KOMPAKT\] Vorschlag nicht gebaut"), ("uebernehmen_angehalten", r"Übernehmen angehalten"),
                     ("lampe", r"\[KOMPAKT\] Lämpchen"), ("kp_kennung", r"/kp[,)]"), ("rg_kennung", r"/rg[,)]")):
            if re.search(r, x): kpz[k + "_" + zeit[5:10]] += 1
print("LOG_KOMPAKT", json.dumps(dict(kpz)))
print("LOG_FEHLER", json.dumps(dict(tb)))
