"""kaiscribe-normalsatz-raus-allgemein-n1 (Georg 19.12.2026, Nachtrag 1: „Du könntest das ja auch aus der KaiScribe-
Wortlautliste lernen“): Normalsatz-Widerspruchsregeln datengetrieben aus der Wortlaut-Jahresauswertung (35.213 echte
Befunde, maskiert, ~/cj/work/wortlaut-jahresauswertung-n1/daten).

Co-Occurrence je Blatt: Befunde, die Vorlagen-Normalsätze benutzen (≥ 1 Normalsatz-Schablone im selben Blatt) = Basis.
Für jede Pathologie-Gruppe G (gruppen.json, art patho, nicht verneint) und jeden Normalsatz N (Schablone aus templates.json
bzw. von der KI als „normal“ etikettiert):
    p0 = Anteil der Basis-Befunde mit N,  p1 = Anteil der Basis-Befunde MIT G, die N trotzdem enthalten.
Regel „N widerspricht G“, wenn N in ≥ 90 % der G-Befunde fehlt (p1 ≤ 0,10), N sonst üblich ist (p0 ≥ 0,25) und der Abfall
deutlich ist (p1 ≤ p0/3), mit genug Fällen (≥ 8 G-Befunde in der Basis). Struktur-Prüfung: N nennt die Struktur von G (oder
gar keine bestimmte Struktur) – sonst ist es wahrscheinlich nur Begleit-Statistik (Liste für Georg, nicht automatisch).

Ausgabe:
  nur_befund_regeln.json → „normalsatz_widerspruch“ (Repo-Wurzel, im EXE-Bündel und in der Übung): gruppen, regeln,
     pruefen (unsicher → „bitte prüfen“), etiketten (Diktat-Schablone → Gruppe), Schalter kuerzel
  ~/cj/work/kaiscribe-normalsatz-raus-allgemein-n1/georg_liste.md: „schwierig“-Gruppen, uneinheitliche Originale,
     Struktur passt nicht – zur Entscheidung (nicht automatisch).
Mammo: nur die Widerspruchsregel (keine Wortlaut-Übernahme); DEXA: gar nicht (Regel „Wortlaut-Auto nie Mammo/DEXA“).

Aufruf:  python3 tools/wortlaut/normalsatz_widerspruch.py      (~1 min, ~1 GB RAM)
"""
import collections
import json
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HIER))
sys.path.insert(0, HIER)
import zerlegen as zl   # noqa: E402

DATEN = os.environ.get("WL_DATEN", os.path.expanduser("~/cj/work/wortlaut-jahresauswertung-n1/daten"))
AUS = os.environ.get("WL_NS_AUS", os.path.expanduser("~/cj/work/kaiscribe-normalsatz-raus-allgemein-n1"))
P1_MAX, P0_MIN, LIFT, N_MIN, N_NORMAL_MIN = 0.10, 0.25, 1 / 3, 10, 15
OHNE_BLATT = {"DEXA", "Knochenalter", "Sonstige"}

# Struktur-Wörter (Gruppe → Stämme, die ein zugehöriger Normalsatz nennt). Fehlt die Struktur hier, gilt ihr eigener Name.
STRUKTUR_STAMM = {
    "leber": r"leber|hepat", "gallenblase": r"gallenblase|galle", "niere": r"niere|nieren|nbks|parenchym",
    "milz": r"milz", "pankreas": r"pankrea|pancrea", "harnblase": r"harnblase|blase", "prostata": r"prostat",
    "uterus": r"uterus|endometri", "aorta abdominalis": r"aorta", "schilddrüse": r"schilddrüs|lappen|isthmus|parenchym",
    "lymphknoten": r"lymphknoten", "mamma": r"mamma|brust|drüsen|parenchym|läsion|herd|zyst|solid|mamille",
    "wirbelsäule": r"wirbel|bandscheib|spatien|zwischenwirbel|hwk|bwk|lwk|stellung|lordose|kyphose|skelett",
    "lws": r"wirbel|bandscheib|spatien|zwischenwirbel|lwk|stellung|lordose|skelett|gelenkfortsätze|wirbelgelenk",
    "hws": r"wirbel|bandscheib|spatien|zwischenwirbel|hwk|stellung|lordose|skelett|gelenkfortsätze|wirbelgelenk|dens|atlanto",
    "bws": r"wirbel|bandscheib|spatien|zwischenwirbel|bwk|stellung|kyphose|skelett",
}
SKELETT_ALLG = r"gelenk|kortikalis|corticalis|kontur|knochen|skelett|mineral|struktur|weichteil|stellung|achse|form|spongiosa"
ORGAN_WORT = (r"leber|gallenblase|milz|pankrea|niere|harnblase|prostat|uterus|ovar|aorta|schilddrüs|lymphknoten|"
              r"hüft|knie|schulter|ellbogen|hand|fuß|sprunggelenk|wirbel|becken|isg|symphyse|lunge|herz|zwerchfell|mamma")


def laden(n):
    with open(os.path.join(DATEN, n), encoding="utf-8") as f:
        return json.load(f)


def _gruppe_key(v):
    return "|".join(map(str, (v["blatt"], v["struktur"].lower(), v["befund"].lower(), v["verneint"])))


SKELETT_BLATT = {"Fuß", "Hand", "Knie", "Schulter", "HWS", "BWS", "LWS", "Wirbelsäule gesamt", "Hüfte/Becken", "Ganzbein",
                 "Ellbogen/Unterarm", "Schädel/Gesicht"}
# Skelett: welche Normalsätze eine Pathologie-Art überhaupt betreffen kann (medizinische Plausibilität; die Statistik allein
# zeigt sonst auch „ganzer Normalblock fehlt, weil frei diktiert“ – z. B. Plattfuß ↔ „Gelenkspalten normal weit“)
SKELETT_SINN = [
    (r"arthros|randausz|osteophyt|spondylos|osteochondros|randzusch|discopath|diskopath|unkovertebral|degenerat",
     r"gelenk|abschlussplatt|corticalis|kortikalis|bandscheib|spatien"),
    (r"sporn|enthes|fibroost|kalk|tendin|bursitis",
     r"gelenkr(?:ä|a)nder|kortikalis|corticalis|kontur|weichteil|ans(?:ä|a)tz"),
    (r"erguss|schwellung|(?:ö|oe)dem|bursitis|hämatom", r"weichteil"),
    (r"osteopen|osteopor|kalksalz|demineral", r"mineral|kalksalz|knochenstruktur|knochendichte"),
]


def struktur_passt(struktur, normal_sch, blatt="", befund=""):
    """Gehört der Normalsatz zur Struktur der Pathologie? Organ-/Sono-Blätter: der Normalsatz nennt die Struktur.
    Skelett-Blätter: Pathologie-Art ↔ Normalsatz-Art (SKELETT_SINN)."""
    if blatt in SKELETT_BLATT:
        b = (befund or "").lower()
        return any(re.search(p, b) and re.search(n, normal_sch) for p, n in SKELETT_SINN)
    st = (struktur or "").lower()
    if st in ("allgemein", ""):
        return False
    rx = STRUKTUR_STAMM.get(st)
    if rx is None:
        stamm = [w[:6] for w in re.findall(r"[a-zäöüß]{4,}", st) if w not in ("nervus", "arteria", "vena", "musculus")]
        rx = "|".join(map(re.escape, stamm)) or "^$"
    return bool(re.search(rx, normal_sch))


def muster_aus_gruppe(g, vs):
    """Diktat-Erkennung der Gruppe: Befund-Name (Wortstämme) – nur wenn er nicht verneint im Satz steht (Laufzeit)."""
    befund = g["befund"]
    w = [x for x in re.findall(r"[a-zäöüß]{4,}", befund.lower())
         if x not in {"zustand", "nach", "einer", "eines", "beidseits", "rechts", "links", "geringe", "geringer"}]
    if not w:
        return []
    return [r"\b" + re.escape(w[0][:max(5, len(w[0]) - 2)])] if len(w) == 1 else \
        [r"\b" + re.escape(w[0][:max(5, len(w[0]) - 2)]) + r"\w*\s+(?:\w+\s+){0,2}" + re.escape(w[1][:max(4, len(w[1]) - 2)])]


def main():
    sch = laden("schablonen.json")
    et = laden("etiketten.json")
    gr = laden("gruppen.json")
    vs = laden("vorschlaege.json")
    normal_vorlage = zl.normalsaetze()

    ist_normal = {}
    befund_normal = collections.defaultdict(set)     # (blatt, id) → {normal-sch}
    befund_patho = collections.defaultdict(set)      # (blatt, id) → {gruppe}
    blatt_ids = collections.defaultdict(set)
    for k, v in sch.items():
        b = v["blatt"]
        e = et.get(k)
        nrm = v["normal"] or (e is not None and e["art"] == "normal")
        for i in v["ids"]:
            blatt_ids[b].add(i)
            if nrm:
                befund_normal[(b, i)].add(v["sch"])
            elif e is not None and e["art"] == "patho" and not e["verneint"]:
                gk = _gruppe_key(e)
                if gk in gr:
                    befund_patho[(b, i)].add(gk)
        if nrm:
            ist_normal[k] = v["normal"]
    del sch

    regeln, georg, etik, rauschen = [], [], {}, []
    vorlage_von = {n: v[0] for n, v in normal_vorlage.items()}
    for b, ids in sorted(blatt_ids.items()):
        if b in OHNE_BLATT:
            continue
        # Basis je Vorlage: Befunde, die mindestens einen Normalsatz DIESER Vorlage benutzen
        basis_v = collections.defaultdict(list)
        for i in ids:
            for vl in {vorlage_von[n] for n in befund_normal.get((b, i), ()) if n in vorlage_von}:
                basis_v[vl].append(i)
            if any(n in vorlage_von for n in befund_normal.get((b, i), ())):
                basis_v["*" + b].append(i)          # zusätzlich: Blatt gesamt (Vorlagen-Normalsätze geteilt)
        for vl, basis in basis_v.items():
            if len(basis) < 30:
                continue
            nz = collections.Counter(n for i in basis for n in befund_normal[(b, i)] if vorlage_von.get(n) == vl
                             or (vl.startswith("*") and n in vorlage_von))
            gz = collections.defaultdict(list)
            for i in basis:
                for g in befund_patho.get((b, i), ()):
                    gz[g].append(i)
            for g, gids in gz.items():
                gv = gr[g]
                if gv["art"] != "patho" or len(gids) < N_MIN:
                    continue
                for n, c0 in nz.items():
                    if c0 < N_NORMAL_MIN or len(n) < 12:
                        continue
                    p0 = c0 / len(basis)
                    c1 = sum(1 for i in gids if n in befund_normal[(b, i)])
                    p1 = c1 / len(gids)
                    if p0 < P0_MIN or p1 > P1_MAX or p1 > p0 * LIFT:
                        continue
                    v = vs.get(g, {})
                    eintrag = {"gruppe": g, "blatt": b, "struktur": gv["struktur"], "befund": gv["befund"],
                               "normal_sch": n, "vorlage": vl,
                               "p0": round(p0, 3), "p1": round(p1, 3), "n_g": len(gids), "n_basis": len(basis),
                               "quelle": f"Wortlaut-Jahresauswertung 12/2025–12/2026: {b}, Vorlage „{vl}“, {len(gids)} "
                                         f"Befunde mit „{gv['befund']}“, Normalsatz fehlt in {100 - round(p1 * 100)} % "
                                         f"(sonst in {round(p0 * 100)} % vorhanden)"}
                    grund = []
                    if v.get("schwierig"):
                        grund.append("schwierig: " + (v.get("hinweis") or ""))
                    if not struktur_passt(gv["struktur"], n, b, gv["befund"]):
                        grund.append("Struktur passt nicht (nur Statistik?)")
                    if grund:
                        eintrag["grund"] = "; ".join(grund)
                        if n != "unauffälliger befund":     # Ergebnis-Normalsatz regelt die Ergebnis-Logik
                            (georg if v.get("schwierig") and len(grund) == 1 else rauschen).append(eintrag)
                        continue
                    regeln.append(eintrag)
    # gleiche (Gruppe, Normalsatz) aus mehreren Vorlagen nur einmal (größte Basis)
    def _einmal(lst):
        best = {}
        for r in lst:
            k = (r["gruppe"], r["normal_sch"])
            if k not in best or r["n_g"] > best[k]["n_g"]:
                best[k] = r
        return list(best.values())
    regeln, georg = _einmal(regeln), _einmal(georg)
    georg = [r for r in georg if (r["gruppe"], r["normal_sch"]) not in {(x["gruppe"], x["normal_sch"]) for x in regeln}]
    # Diktat-Zuordnung: Etiketten-Schablonen der Gruppen mit Regel bzw. „bitte prüfen“ (exakte Schablone → Gruppe)
    mit_regel = {r["gruppe"] for r in regeln} | {r["gruppe"] for r in georg}
    for k, e in et.items():
        if e["art"] == "patho" and not e["verneint"] and _gruppe_key(e) in mit_regel and len(k.split("|", 1)[1]) >= 6:
            etik[k.split("|", 1)[1]] = _gruppe_key(e)
    gruppen = {}
    for g in sorted(mit_regel):
        gv = gr[g]
        gruppen[g] = {"befund": gv["befund"], "haeufigkeit": gv["haeufigkeit"], "muster": muster_aus_gruppe(gv, vs)}

    def _kurz(r):
        return {"gruppe": r["gruppe"], "normal_sch": r["normal_sch"], "quelle": r["quelle"]}
    out = {"_doc": "kaiscribe-normalsatz-raus-allgemein-n1 (Georg 19.12.2026 „Wenn eine Läsion beschrieben wird, kommt der "
                   "Normalsatz raus. In jedem Befund.“ + Nachtrag „aus der Wortlautliste lernen“): Normalsatz ↔ Pathologie "
                   "aus der Wortlaut-Jahresauswertung (35.213 echte Befunde 12/2025–12/2026, maskiert). regeln = Vorlagen-"
                   "Normalsatz (Schablone wie tools/wortlaut/zerlegen.schablone) fehlt in ≥ 90 % der echten Befunde mit dieser "
                   "Pathologie (sonst ≥ 25 % vorhanden) und gehört zur selben Struktur → fällt weg, wenn die Pathologie "
                   "diktiert ist. pruefen = dasselbe, aber Gruppe „schwierig“/Originale uneinheitlich → nicht automatisch, "
                   "eine „bitte prüfen“-Zeile (Georg entscheidet, Liste im Bericht). etiketten = Diktat-Schablone → Gruppe. "
                   "kuerzel = Schalter (EINE Befund-Kette: rg Nur Befund + kp Kompakt). Erzeugt von "
                   "tools/wortlaut/normalsatz_widerspruch.py – nicht von Hand ändern (außer kuerzel).",
           "kuerzel": ["rg", "kp"],
           "schwellen": {"p1_max": P1_MAX, "p0_min": P0_MIN, "lift": round(LIFT, 3), "n_min": N_MIN},
           "gruppen": gruppen,
           "regeln": [_kurz(r) for r in sorted(regeln, key=lambda r: (r["gruppe"], r["normal_sch"]))],
           "pruefen": [_kurz(r) for r in sorted(georg, key=lambda r: (r["gruppe"], r["normal_sch"]))],
           "etiketten": dict(sorted(etik.items()))}
    pf = os.path.join(REPO, "nur_befund_regeln.json")
    with open(pf, encoding="utf-8") as f:
        nb = json.load(f)
    alt = nb.get("normalsatz_widerspruch") or {}
    out["kuerzel"] = alt.get("kuerzel", out["kuerzel"])        # Schalter bleibt, wie er in der Datei steht
    nb["normalsatz_widerspruch"] = out
    with open(pf, "w", encoding="utf-8") as f:
        f.write(json.dumps(nb, ensure_ascii=False, indent=1) + "\n")
    os.makedirs(AUS, exist_ok=True)
    with open(os.path.join(AUS, "nur_statistik.json"), "w", encoding="utf-8") as f:
        json.dump(_einmal(rauschen), f, ensure_ascii=False, indent=1)
    with open(os.path.join(AUS, "georg_liste.json"), "w", encoding="utf-8") as f:
        json.dump(georg, f, ensure_ascii=False, indent=1)
    print(f"Regeln automatisch: {len(regeln)} ({len(mit_regel)} Pathologie-Gruppen, {len(etik)} Diktat-Schablonen); "
          f"für Georg: {len(georg)}; nur Statistik (Struktur passt nicht, verworfen): {len(_einmal(rauschen))}")
    c = collections.Counter(r["blatt"] for r in regeln)
    print("je Blatt:", c.most_common())


if __name__ == "__main__":
    main()
