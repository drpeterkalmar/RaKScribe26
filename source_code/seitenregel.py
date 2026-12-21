"""KaiScribe Seiten-Regel (kaiscribe-seitenregel-n1, Georg Riegler 21.12.2026).

Georg 21.12.2026 08:05: „Passt. Seite weglassen passt auch wenn die leistung eindeutig ist. Genau das wollen wir ja in Zukunft“
(Grundlage BERICHT-SEITE-LEISTUNG-FEHLERQUOTE-N3.md, „Vorschlag harte Regel“ 1–4).
Georg 21.12.2026 08:16 (Zwischenlösung): „Bis es nicht geregelt ist müssen wir die seite immer dazusagen! Nur das gilt. Wenn das
durch die leistung eingerichtet ist stellen wir um und machen bei diskrepanz einen Hinweis für den schreibraum“

EIN Schalter je Kürzel: nur_befund_regeln.json → „seitenregel“.modus = {"rg": …, "kp": …}, Werte
  aus     heutiges Verhalten, Zeichen für Zeichen (Titel-Seite aus der CAS-Leistung wie bis 3.35.73) – STANDARD für rg UND kp
  diktat  Zwischenlösung: nur die diktierte Seite zählt; die Leistung gibt NIE eine Seite (Titel ohne Diktat-Seite → ohne
          Seite + rote Zeile „Seite weder …“ wie bisher)
  voll    harte Regel 1–4: Diktat-Seite gilt in Titel/Text; ohne Diktat-Seite die eindeutige Leistungsseite; Beidseits-Zwang
          entfällt (Titel wie diktiert, Pathologie einer Seite bleibt beidseits); Diskrepanzen NUR als Prüfzeile im
          Schreibraum/bei der Vidierung (stt_risiko → schreibplatz.risiko), beim Diktieren keine Prüfzeile.
Eingeschaltet wird nur auf ausdrückliche Ansage (rg: Georg, kp: Peter), wenn die Leistungseingabe (MTD-Seitenkürzel) geregelt
ist. Rückweg ohne neue Version: modus wieder „aus“.
Ohne Tk/Windows importierbar (tests/offline/test_seitenregel.py). Mammo/DEXA unberührt (keine paarige Region).
"""
import re

import cas_vorlagen as cv
import normalgeruest as ng

AUS, DIKTAT, VOLL = "aus", "diktat", "voll"
MODI = (AUS, DIKTAT, VOLL)
TEST_MODUS = None          # nur Tests/Soll-Fälle (soll_faelle.py „seitenregel_modus“): {kürzel: modus} bzw. modus für alle

PZ_SEITE = "Seite Leistung {leistung} ≠ Diktat {diktat} – Leistung prüfen"
PZ_BDS_EINSEITIG = "Leistung beidseits, Diktat einseitig ({diktat}) – Leistung prüfen"
PZ_EINSEITIG_BDS = "Leistung einseitig ({leistung}), Diktat beidseits – Leistung prüfen"
PZ_OHNE = "Seite weder im Diktat noch eindeutig in der Leistung – Seite prüfen (wird nicht geraten)"
PZ_ZWEI = "Zwei Leistungen dieser Region ({seiten}), Diktat ohne Seite – Seite prüfen (wird nicht geraten)"

_GEGENSEITE = re.compile(r"gegenseit|seitenvergleich|vergleich|kontralateral|seitengleich|seitendifferen", re.I)
_SEITE_ADV = re.compile(r"(?<![\wäöüß])(rechts|links|beidseits)(?![\wäöüß])", re.I)
_SEITE_ANKER = {"rechte": "rechts", "rechtes": "rechts", "rechter": "rechts", "rechten": "rechts", "linke": "links",
                "linkes": "links", "linker": "links", "linken": "links", "beide": "beidseits", "beiden": "beidseits"}
_TITEL_SEITE = re.compile(r"(?<![\wäöüß])(?:rechts|links|beidseits|beiderseits|re\.|li\.|rechte[rsnm]?|linke[rsnm]?|bds\.?|"
                          r"beidseitig\w*)(?![\wäöüß])\s*", re.I)
_GANZBEIN = re.compile(r"ganzbein|ganzaufn|ganze?s?\s+bein|untere\s+extrem", re.I)
_BEIN = {"huefte", "oberschenkel", "knie", "unterschenkel", "sprunggelenk"}


def modus(kuerzel):
    """aus | diktat | voll für dieses Kürzel (fehlt/unklar → aus)."""
    k = str(kuerzel or "").strip().lower()
    t = TEST_MODUS
    if isinstance(t, dict) and k in t:
        return t[k] if t[k] in MODI else AUS
    if isinstance(t, str):
        return t if t in MODI else AUS
    try:
        import nur_befund as _nb   # noqa: PLC0415 (nur_befund importiert dieses Modul)
        m = ((_nb.regeln().get("seitenregel") or {}).get("modus") or {}).get(k)
    except Exception:              # noqa: BLE001 — ältere Regeldatei: aus
        return AUS
    return m if m in MODI else AUS


# ───────────────────────────── Diktat-Seite je Abschnitt ─────────────────────────────
def _falten(s):
    return " ".join(re.findall(r"[\wäöüß]+", (s or "").lower()))


def _gesprochen(satz, reg):
    """Seite eines gesprochenen Titels/Regionsankers: „Handgelenk links.“, „Röntgen Knie rechts in 2 Ebenen.“,
    „Rechtes Kniegelenk …“, „Knie links: …“ → Seite, sonst ""."""
    s = (satz or "").strip()
    if ng._nur_region(s) and (cv.regionen(s) & reg):
        x = ng._satz_seite(s)
        return "beidseits" if ("beidseits" in x or len(x) == 2) else (next(iter(x)) if x else "")
    worte = [w.strip(",.;:()").lower() for w in s.split()]
    if not worte:
        return ""
    if worte[0] in _SEITE_ANKER and len(worte) > 1 and cv.regionen(worte[1]) & reg:
        return _SEITE_ANKER[worte[0]]
    i = 1 if (len(worte) > 2 and ng._MODALITAET_VOR.match(worte[0])) else 0
    if i < len(worte) and cv.regionen(worte[i]) & reg and i + 1 < len(worte):
        return {"rechts": "rechts", "links": "links", "beidseits": "beidseits", "bds": "beidseits",
                "beidseitig": "beidseits"}.get(worte[i + 1], "")
    return ""


def diktat_seite(saetze, reg, titel_seite, mod):
    """Diktierte Seite eines Abschnitts der Region reg aus seinen Sätzen → rechts | links | beidseits | "" (keine/unklar).
    voll + beidseitiger Titel: nur ein gesprochener Titel/Regionsanker mit EINER Seite zählt (Punkt 3); eine Pathologie
    einer Seite („SL-Spalt links …“) lässt den Befund beidseits (Punkt 4)."""
    saetze = [s for s in saetze if s and not _GEGENSEITE.search(s)]
    alle, anker = set(), set()
    for s in saetze:
        alle |= ng._satz_seite(s)
        g = _gesprochen(s, reg)
        if g:
            anker.add(g)
    if "beidseits" in alle or {"rechts", "links"} <= alle:
        alle_s = "beidseits"
    else:
        alle_s = next(iter(alle)) if alle else ""
    if mod == VOLL and titel_seite == "beidseits":
        if len(anker) == 1 and anker <= {"rechts", "links"} and alle <= anker:
            return next(iter(anker))
        return ""
    if len(anker) == 1:
        return next(iter(anker))
    if anker:
        return "beidseits"
    if mod == VOLL and alle_s == "beidseits" and alle != {"beidseits"}:
        return ""                  # rechts UND links genannt bei einseitiger Leistung: nicht raten
    return alle_s


def _titel_auf(t, seite):
    """Titeltext t auf seite setzen ("" = Seite weg); Kombi Becken+Hüfte mit eigenem Wortlaut."""
    if ng._KOMBI_ALT.match(t):
        return ng.kombi_titel(seite)
    ohne = " ".join(_TITEL_SEITE.sub("", t).split())
    if not seite:
        return ohne
    if seite != "beidseits":
        ohne = re.sub(r"(gelenk)e(?![\wäöüß])", r"\1", ohne)      # „Hüftgelenke“ → „Hüftgelenk“
    return cv.br.titel_mit_seite(ohne, seite)


def _ist_paarig_titel(t):
    return bool(t) and t != cv.br.RHO_TITEL and not ng._SEITE_NIE_PRUEFEN.search(t) and bool(cv.regionen(t) & cv.PAARIG)


def titel_angleichen(intern, saetze, kuerzel, mod=None):
    """Nach dem Einarbeiten des Diktats (nur_befund, rg + kp-Kette): Titel-Seite je paarigem Abschnitt nach der Stufe.
    saetze = [(diktierter Satz, so wie er im Befund steht)]. aus → intern unverändert. → (intern, [Änderung …])."""
    mod = mod or modus(kuerzel)
    if mod == AUS or not intern:
        return intern, []
    teile = ng._abschnitte(intern)
    paarig = [i for i, t in enumerate(teile) if _ist_paarig_titel(t["titel"])]
    if not paarig:
        return intern, []
    texte = {i: _falten("\n".join(teile[i]["zeilen"][1:])) for i in paarig}
    je = {i: [] for i in paarig}
    for orig, um in saetze or []:
        n = _falten(um or orig)
        drin = [i for i in paarig if n and n in texte[i]]
        if not drin:              # gesprochener Titel o. ä. (steht nicht im Text): Region muss eindeutig sein
            r = cv.regionen(orig) & cv.PAARIG
            drin = [i for i in paarig if r & cv.regionen(teile[i]["titel"])] if r else (paarig if len(paarig) == 1 else [])
            if len(drin) > 1:
                drin = []
        for i in drin:
            je[i].append(orig)
    aend = []
    for i in paarig:
        t = teile[i]
        titel = t["titel"]
        ts = ng.titel_seite(titel)
        reg = cv.regionen(titel) & cv.PAARIG
        ds = diktat_seite(je[i], reg, ts, mod)
        neu = None
        if ds and ds != ts:
            andere = [j for j in paarig if j != i and ng.titel_seite(teile[j]["titel"]) == ds
                      and cv.regionen(teile[j]["titel"]) & reg]
            if not andere:
                neu = ds
        elif not ds and ts and mod == DIKTAT:
            neu = ""
        if neu is None:
            continue
        neu_titel = _titel_auf(titel, neu)
        zeilen = list(t["zeilen"])
        zeilen[0] = "## " + neu_titel
        if ts in ("rechts", "links"):
            # Standardsätze mit der alten Leistungsseite („Regelrechte Darstellung des Kniegelenkes rechts.“) folgen;
            # diktierte Sätze bleiben, wie sie diktiert sind
            dikt = [_falten(s) for s in je[i]]
            for k in range(1, len(zeilen)):
                z = zeilen[k]
                if not z.strip() or z.strip().startswith("#") or any(d and d in _falten(z) for d in dikt):
                    continue
                ersatz = neu if neu in ("rechts", "links") else ""
                z2 = _SEITE_ADV.sub(lambda m: (ersatz if m.group(1).lower() == ts else m.group(0)), z)
                zeilen[k] = re.sub(r"\s+([.,;])", r"\1", re.sub(r"  +", " ", z2))
        t["zeilen"] = zeilen
        aend.append(f"{titel} → {neu_titel}")
    if not aend:
        return intern, []
    return "\n\n\n".join("\n".join(t["zeilen"]).strip() for t in teile).strip(), aend


# ───────────────────────────── Prüfzeilen für den Schreibraum (nur voll) ─────────────────────────────
def _leistung(x):
    d = x if isinstance(x, dict) else vars(x)
    text = str(d.get("text") or "")
    s = str(d.get("seite") or "").strip().lower()
    if s not in ("rechts", "links", "beidseits"):
        s = cv.seite_aus_text(text) or ""
        if not s:
            m = cv._SEITE_KURZ.search(text)
            s = ("rechts" if m.group(1).lower().startswith("re") else "links") if m else ""
    mod = d.get("modalitaet") or cv.modalitaet_text(text)
    return {"text": text, "seite": s, "regionen": cv.regionen(text), "mod": mod, "ganzbein": bool(_GANZBEIN.search(text))}


def _mod_gleich(a, b):
    a = "Röntgen" if a in (None, "", "Rö", "Röntgen") else a
    b = "Röntgen" if b in (None, "", "Rö", "Röntgen") else b
    return a == b


def pruefzeilen(zeilen, leistungen):
    """Stellen (schreibplatz.zeilen) + Leistungen [{text, seite[, modalitaet]}] → [(stelle, grund)] je Untersuchungstitel
    (Punkte 1–3; Ausnahmen Punkt 4: andere Modalität derselben Region, Beckenübersicht mit Hüfte, Ganzbein mit Knie/Hüfte,
    Beidseits-Leistung mit Pathologie einer Seite – der Titel bleibt dort beidseits)."""
    L = [_leistung(x) for x in leistungen or []]
    if not L:
        return []
    abschnitte, akt = [], None
    for z in zeilen:
        if z.get("herkunft") == "titel":
            t = (z.get("text") or "").strip().lstrip("#").strip().rstrip(":")
            if t.lower() in ("befund", "ergebnis"):
                continue
            akt = {"z": z, "titel": t, "dikt": []}
            abschnitte.append(akt)
        elif akt is not None and z.get("herkunft") == "diktiert":
            akt["dikt"].append(z.get("vergleich") or z.get("original") or z.get("text") or "")
    out = []
    for a in abschnitte:
        t = a["titel"]
        if not _ist_paarig_titel(t):
            continue
        reg = cv.regionen(t) & cv.PAARIG
        tmod = cv.modalitaet_text(t)
        gleich = [x for x in L if x["regionen"] & reg and not x["ganzbein"]]
        if any(x["ganzbein"] for x in L) and reg & _BEIN:
            continue                             # Ganzbein mit Knie/Hüfte (Punkt 4)
        gleich_mod = [x for x in gleich if _mod_gleich(x["mod"], tmod)]
        if gleich and not gleich_mod:
            continue                             # andere Modalität derselben Region (Punkt 4)
        becken = "huefte" in reg and any("becken" in x["regionen"] for x in L)
        seiten = {x["seite"] for x in gleich_mod if x["seite"]}
        ts = ng.titel_seite(t)
        if not gleich_mod:
            continue                             # Region nicht in den Leistungen: eigener Hinweis („nicht in den CAS-Leistungen“)
        if not ts:
            if {"rechts", "links"} <= seiten:
                out.append((a["z"], PZ_ZWEI.format(seiten="rechts/links")))
            elif not seiten:
                out.append((a["z"], PZ_OHNE))
            continue
        if ts in seiten or (ts == "beidseits" and {"rechts", "links"} <= seiten):
            if ts in ("rechts", "links") and {"rechts", "links"} <= seiten and a["dikt"] \
                    and not any(ng._satz_seite(s) for s in a["dikt"]):
                out.append((a["z"], PZ_ZWEI.format(seiten="rechts/links")))
            continue
        if not seiten:
            continue                             # seitenlose Leistung, Seite diktiert: Diktat gilt (Punkt 2)
        if ts == "beidseits":
            if not becken:
                out.append((a["z"], PZ_EINSEITIG_BDS.format(leistung="/".join(sorted(seiten)))))
        elif seiten == {"beidseits"}:
            if not becken:
                out.append((a["z"], PZ_BDS_EINSEITIG.format(diktat=ts)))
        else:
            out.append((a["z"], PZ_SEITE.format(leistung="/".join(sorted(seiten - {"beidseits"})), diktat=ts)))
    return out
