r"""„Alle Befunde“ und Aussprache der Wortlautliste (kaiscribe-wortlaut-alle-befunde-n1, Georg Riegler 26.12.2026).

Georg: „als erster Reiter in der Wortlautliste alle befunde. und die wortlautliste auch erhalten aber nur zum Aussprache lernen“ –
„Das muss in beide Richtungen funktionieren.“ – „automatisch übernehmen oder?“
  Reiter „Alle Befunde“   je Befund Beschreibung + Ergebnis + wegfallende Normalsätze; „Passt“ oder ändern = gilt im Übungsdiktat
                          (befund_quelle → source_code/befund_texte.py, beide Richtungen). Unbestätigtes gilt nie.
  übrige Reiter           nur Aussprache: Zeile antippen, sprechen. Der Text ändert sich nie; ein Hörfehler ist sofort gelernt.
Nur Kürzel in KUERZEL (rg); für kp bleibt die Seite wie bisher. Vorausgefüllt aus wortlaut_texte.json (Bibliothek/Prompt →
Lehrbuch → bisheriger Wortlaut → „Vorschlag“), davor geht, was Georg in der Zeile schon bestätigt hat.
Grad, Seite, Höhe und Maß stehen im Text als Platzhalter – sie kommen immer aus dem Diktat.
Ablage im Stand des Arztes (<basis>\wortlaut\<k>.json) unter eigenen Schlüsseln, „zeilen“ bleibt unangetastet:
  texte {key: {b, e, wahl {bleibt, weg}, nsatz {alt: neu}, regel, bestaetigt, zeit, verlauf}} · hoerfehler [Regeln wie
  misheard_words.json → person] · woerter {Wort: Zeit} · aussprache {key: {ok, gehoert, gelernt, hinweis, zeit}}
Lernen: dieselbe Einordnung wie der Nachtlauf (tools/fehlhoer/person_lernen.einordnen + kern) – keine zweite Mechanik.
HARTE SPERRE wie das Modul: keine Verbindung, kein Unterprozess. Tests: tests/offline/test_wortlaut_texte.py
"""
from __future__ import annotations

import difflib
import json
import os
import re
import sys

import wortlaut_hoeren as WH

HIER = os.path.dirname(os.path.abspath(__file__))
_FEHL = os.path.join(os.path.dirname(HIER), "fehlhoer")
if not os.path.isfile(os.path.join(HIER, "person_lernen.py")) and os.path.isdir(_FEHL) and _FEHL not in sys.path:
    sys.path.append(_FEHL)                       # im Repo; auf der VM liegen kern.py/person_lernen.py daneben
import kern  # noqa: E402
import person_lernen as PL  # noqa: E402

DATEI = os.path.join(HIER, "wortlaut_texte.json")
KUERZEL = frozenset(("rg",))
MAX_VERLAUF = 8
_CACHE: dict = {}
_FELDER = ("b", "e", "wahl", "nsatz", "regel", "bestaetigt")

def an(k):
    return k in KUERZEL and daten() is not None


def daten():
    try:
        mt = os.path.getmtime(DATEI)
    except OSError:
        return None
    if _CACHE.get("mt") != mt:
        with open(DATEI, encoding="utf-8") as f:
            _CACHE.update(daten=json.load(f), mt=mt)
    return _CACHE["daten"]


def _bt():
    """befund_texte des eingespielten Programmstands bzw. des Repos (nur Text-Regeln, keine Quelle)."""
    if "bt" not in _CACHE:
        import importlib.util  # noqa: PLC0415
        p = next(p for p in (os.path.join(HIER, "ks", "befund_texte.py"),
                             os.path.join(os.path.dirname(os.path.dirname(HIER)), "source_code", "befund_texte.py")) if os.path.isfile(p))
        sp = importlib.util.spec_from_file_location("_wt_befund_texte", p)
        m = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(m)
        _CACHE["bt"] = m
    return _CACHE["bt"]


def befehl(t):
    """„Beschreibung (der …) übernehmen“ → (Rest, genannte Diagnose) oder None (eine Regel, auch im Übungsdiktat)."""
    return _bt().befehl(t)


# ───────────────────────────── Text je Zeile ─────────────────────────────
def _saetze(t):
    return [x.strip() for x in re.split(r"(?<=[a-zäöüß)>%]\.)\s+(?=[A-ZÄÖÜ<])", t or "") if x.strip()]


def _von_georg(e):
    """Bestätigte Zeile (bisherige Liste) → {b, e} als Vorlage; eingeschränkte Normalsätze und Befehle gehören nicht hinein."""
    if not e or not e.get("bestaetigt") or not (e.get("diktat") or "").strip():
        return None
    bt = _bt()
    if befehl(e.get("beschreibung")) or befehl(e.get("ergebnis")):
        return None
    b = [bt.vorlage_aus(s) for s in _saetze(e.get("beschreibung")) if not re.search(r"(?<!\w)(?:ansonst\w*|abgesehen|im übrigen)(?!\w)", s, re.I)]
    erg = [re.sub(r"siginifikant", "signifikant", re.sub(r"\s*\((?:Arthrose\s+)?Grad\s+\d\s+nach\s+Kellgren[^)]*\)", " (<K&L>)", s)) for s in str(e.get("ergebnis") or "").split("\n") if s.strip()]
    return {"b": b, "e": [bt.vorlage_aus(s) for s in erg]} if b or erg else None


def text(d, key, wort=False):
    """Gültiger Stand einer Zeile für „Alle Befunde“ → {q, b, e, n: [[Satz, weg, neu]], bestaetigt, zurueck} (None = Einzelwort)."""
    st = (daten()["zeilen"]).get(key)
    if st is None or wort:
        return None
    t = (d.get("texte") or {}).get(key) or {}
    g = _von_georg((d.get("zeilen") or {}).get(key))
    if "b" in t:
        b, e, q = t["b"], t["e"], "georg"
    elif g and not st.get("kl"):
        b, e, q = g["b"] or st["b"], g["e"], "georg"
    else:
        b, e, q = st["b"], st["e"], "georg" if g else st["q"]
    w, ns = t.get("wahl") or {}, t.get("nsatz") or {}
    weg = {daten()["normal"][key_l(key)][i] for i in st.get("w") or []} if st.get("w") else set()
    weg = (weg - set(w.get("bleibt") or [])) | set(w.get("weg") or [])
    return {"q": q, "b": b, "e": e, "n": [[s, s in weg and s not in ns, ns.get(s, "")] for s in normal(key)],
            "bestaetigt": bool(t.get("bestaetigt", bool(g))), "zurueck": bool(t.get("verlauf")), **({"kl": 1} if st.get("kl") else {}),
            **({"s": st["s"]} if st.get("s") and b == st["b"] else {})}


def key_l(key):
    return (_CACHE.get("leistung") or {}).get(key, "")


def normal(key):
    return daten()["normal"].get(key_l(key)) or []


def zeilen_setzen(zeilen):
    """Untersuchung je Zeile (aus wortlaut_liste.json) – vom Modul nach dem Laden der Liste."""
    if _CACHE.get("zeilen") is not zeilen:
        _CACHE.update(zeilen=zeilen, leistung={k: z.get("l") or "" for k, z in zeilen.items()},
                      grund={n: {_grundform(w) for z in zeilen.values() for f in ("befund", "sag", "ergebnis", "beschreibung", "struktur")
                                 for w in kern.woerter(re.sub(r"<[^>]*>", " ", str(z.get(f) or "")))} for n in ("alle",)})


def reihenfolge():
    """Alle Zeilen, häufigste zuerst (Zahl der Befunde), Einzelwörter am Ende."""
    def n(z):
        m = re.search(r"\d+", str(z.get("n") or "").replace(".", "").replace(" ", ""))
        return int(m.group(0)) if m else 0
    if _CACHE.get("reihe_von") is not _CACHE["zeilen"]:
        zz = list(_CACHE["zeilen"].items())
        pos = {k: i for i, (k, _z) in enumerate(zz)}
        _CACHE.update(reihe_von=_CACHE["zeilen"], reihe=[k for k, z in sorted(zz, key=lambda x: (bool(x[1].get("wort")), -n(x[1]), pos[x[0]]))])
    return _CACHE["reihe"]


def fuer_browser(d):
    """Alles für die Seite (rg): Reihenfolge, Text je Zeile, Aussprache-Stand, geübte Zeilen."""
    zz = _CACHE["zeilen"]
    return {"reihe": reihenfolge(), "texte": {k: t for k, z in zz.items() for t in [text(d, k, z.get("wort"))] if t},
            "aussprache": d.get("aussprache") or {}, "geuebt": geuebt(d)}


def _platzhalter(t):
    """Geschriebenes: nur bekannte Platzhalter dürfen spitze Klammern behalten."""
    return re.sub(r"<(?!(?:Grad|Seite|Höhe|Wert|Strahl|K&L|Ort)>)|(?<!Grad)(?<!Seite)(?<!Höhe)(?<!Wert)(?<!Strahl)(?<!K&L)(?<!Ort)>", " ", t)


def _form(neu):
    t = " ".join(re.sub(r"[⚠⟦⟧#]", " ", _platzhalter(str(neu or ""))).split())[:400].strip()
    if not t:
        return ""
    t = _bt().vorlage_aus(t)
    t = t[:1].upper() + t[1:]
    return t if t.endswith((".", "!", "?")) else t + "."


def aendern(d, key, body, regel=None):
    """„Alle Befunde“: EINE Änderung (was: passt | satz | normal | normalsatz | zurueck) → "" (gilt), Meldung oder None (Eingabe).
    Jede Änderung gilt sofort (kein zweites Bestätigen). regel(eintrag) baut die Regel für gewählte Normalsätze."""
    st = daten()["zeilen"].get(key)
    if st is None:
        return None
    tt = d.setdefault("texte", {})
    alt, jetzt, was = tt.get(key) or {}, text(d, key), body.get("was")
    e = {"b": list(alt.get("b", jetzt["b"])), "e": list(alt.get("e", jetzt["e"])), "wahl": {x: list(v) for x, v in (alt.get("wahl") or {}).items()},
         "nsatz": dict(alt.get("nsatz") or {}), "regel": alt.get("regel"), "bestaetigt": True}
    verlauf = (list(alt.get("verlauf") or []) + [{x: alt[x] for x in _FELDER if x in alt}])[-MAX_VERLAUF:]
    meldung = ""
    if was == "zurueck":
        if not alt.get("verlauf"):
            return None
        e, verlauf = dict(alt["verlauf"][-1]), alt["verlauf"][:-1]
    elif was == "passt":
        if not e["b"] and not e["e"]:
            return "Noch kein Text – bitte sprechen oder schreiben"
    elif was == "satz":
        teil, a = body.get("teil"), str(body.get("alt") or "")
        if teil not in ("B", "E"):
            return None
        liste = e["b" if teil == "B" else "e"]
        bf = befehl(str(body.get("neu") or ""))
        if bf is not None:                                                    # Befehl: hinterlegte Beschreibung, nie der Satz selbst
            b = hinterlegt(d, key, bf[1])
            if not b:
                return "Dazu ist keine Beschreibung hinterlegt"
            e["b"], meldung = list(b), "Beschreibung übernommen"
        else:
            neu = _form(body.get("neu"))
            if a and a not in liste or not neu and (not a or not body.get("schreiben")):
                return None
            i = liste.index(a) if a else len(liste)
            liste[i:i + 1] = [neu] if neu else []
    elif was in ("normal", "normalsatz"):
        s = str(body.get("satz") or "")
        if s not in normal(key):
            return None
        for v in e["wahl"].values():
            if s in v:
                v.remove(s)
        war = next(x[1] for x in jetzt["n"] if x[0] == s)
        e["nsatz"].pop(s, None)
        if was == "normalsatz" and _form(body.get("neu")):
            if _form(body.get("neu")) != s:
                e["nsatz"][s] = _form(body.get("neu"))
            else:
                e["wahl"].setdefault("bleibt", []).append(s)
        else:
            soll = "weg" if was == "normalsatz" else "bleibt" if war else "weg"
            stat = s in {normal(key)[i] for i in st.get("w") or []}
            if (soll == "weg") != stat:
                e["wahl"].setdefault(soll, []).append(s)
    else:
        return None
    if was in ("normal", "normalsatz", "passt"):
        e["regel"] = regel(e) if regel and (any(e["wahl"].values()) or e["nsatz"]) else None
    e = {x: v for x, v in e.items() if x in _FELDER and (v or x in ("b", "e", "bestaetigt"))}
    if was == "zurueck" and not e and not verlauf:
        tt.pop(key, None)
    else:
        tt[key] = dict(e, verlauf=verlauf, zeit=body.get("zeit") or "")
    return meldung


def hinterlegt(d, key, name=""):
    """Hinterlegte Beschreibung: der Zeile selbst oder der genannten Diagnose derselben Region."""
    if name:
        n, zz = _grundform_satz(name), _CACHE["zeilen"]
        treffer = [k for k, z in zz.items() if not z.get("wort") and z.get("region") == zz[key].get("region") and _grundform_satz(z.get("befund")) == n]
        key = key if key in treffer or not treffer else treffer[0]
    st = daten()["zeilen"].get(key) or {}
    return st.get("b") or []


# ───────────────────────────── ins Übungsdiktat ─────────────────────────────
# Geläufige zweite Beschreibung derselben Diagnose (Texte vor Georgs Wortlaut vom 26.12.2026) – führt weiter zur Diagnose
_RUECK = (("Spondylophyten an den Wirbelkörperkanten <Höhe>.", "<Grad> Spondylophytenbildung <Höhe>."),
          ("<Grad> Gelenkspaltverschmälerung der kleinen Wirbelgelenke <Höhe> mit subchondraler Sklerosierung.",
           "<Grad> Gelenksspaltverschmälerung der Facettengelenke <Höhe> mit subchondraler Sklerosierung und Hypertrophie der Gelenkfortsätze."))


def befund_quelle(pfad, k, lesen):
    """→ befund_texte.QUELLE des angemeldeten Arztes oder None. Gleicher Stand → dasselbe Objekt (die Kette merkt sich ihren Index)."""
    if not an(k) or not _CACHE.get("zeilen"):
        return None
    try:
        marke = (pfad, os.stat(pfad).st_mtime_ns, _CACHE.get("mt"))
    except OSError:
        marke = (pfad, 0, _CACHE.get("mt"))
    if (_CACHE.get("quelle") or (None,))[0] == marke:
        return _CACHE["quelle"][1]
    d, texte, regeln = lesen(), [], []
    for key in reihenfolge():                              # häufigste zuerst – entscheidet bei gleichem Diktatsatz
        z = _CACHE["zeilen"][key]
        t = text(d, key, z.get("wort"))
        if not t or t.get("kl") and "b" not in ((d.get("texte") or {}).get(key) or {}):
            continue                                       # Arthrosen: Beschreibung nach dem gesagten Kellgren-Grad macht die Kette
        x = (d.get("texte") or {}).get(key) or {}
        kl = t.get("kl") and t["b"] == daten()["zeilen"][key]["b"]
        if x.get("regel"):
            regeln.append({"id": "text:" + key, "kuerzel": k, "datum": x.get("zeit") or "", "regel": x["regel"]})
        if kl or not t["b"] or any("<K&L>" in s or "<Ort>" in s for s in t["b"]):
            continue
        texte.append({"key": key, "region": key.split("|")[0], "befund": z.get("befund") or "", "b": t["b"],
                      "e": [re.sub(r"\s*\((?:<Grad> nach )?<K&L>\)", "", s) for s in t["e"]], "namen": [z.get("befund") or "", z.get("sag") or ""],
                      "rueck": [r for a, r in _RUECK if t["b"] == [a]],
                      "weg": list((x.get("wahl") or {}).get("weg") or []), "aktiv": bool(x.get("bestaetigt")),
                      "eigen": "b" in x and (x["b"], x["e"]) != (daten()["zeilen"][key]["b"], daten()["zeilen"][key]["e"])})
    q = {"arzt": k, "texte": texte, "regeln": regeln, "hoerfehler": list(d.get("hoerfehler") or [])}
    _CACHE["quelle"] = (marke, q)
    return q


# ───────────────────────────── Aussprache ─────────────────────────────
_KLEIN = set("der die das des dem den ein eine einer eines einem einen und sowie mit bei im in am an auf von vom zur zum nach um ist sind zeigt "
             "zeigen sich als die ca punkt komma".split())
_FEST = re.compile(r"^(?:cm|mm|ml|grad|konvex\w*|rechtskonvex\w*|linkskonvex\w*)$|\d")


def _grundform(w):
    w = kern._norm_schreib(w.lower())  # noqa: SLF001 – dieselbe Schreibvarianten-Gleichung wie der Nachtlauf
    return re.sub(r"(?:en|er|es|em|e|n|s)$", "", w) if len(w) > 4 else w


def _grundform_satz(t):
    return tuple(_grundform(w) for w in kern.woerter(re.sub(r"\([^)]*\)|<[^>]*>", " ", str(t or ""))) if w.lower() not in _KLEIN)


def _geschuetzt(w):
    x = w.lower()
    return bool(_FEST.search(x) or kern.SEITE.match(x) or kern.ZAHLWORT.match(x) or kern.EINHEIT.match(x) or kern.VERNEINUNG.match(x)
                or (kern.GRAD.match(x) and x not in ("hws", "bws", "lws")) or WH._GRAD_W.fullmatch(x) or WH._GRADIG.search(x))  # noqa: SLF001


def _worte(t):
    """[(Wort, Nr im Satz)] ohne Füllwörter, Grad, Seite, Höhe, Zahl, Verneinung (die sind in der Zeile nur Beispiel)."""
    return [(w, i) for i, w in enumerate(kern.woerter(kern.bereinigen(t))) if not _geschuetzt(w) and w.lower() not in _KLEIN]


def ziel(z):
    return str(z.get("befund") if z.get("wort") else z.get("sag") or z.get("befund") or "")


def geuebt(d):
    """Zeilen, die richtig gesprochen sind oder nur aus schon geübten Wörtern bestehen (dazu: früher Bestätigtes)."""
    w, a = set(d.get("woerter") or {}), d.get("aussprache") or {}
    if _CACHE.get("zielworte_von") is not _CACHE["zeilen"]:
        _CACHE.update(zielworte_von=_CACHE["zeilen"], zielworte={k: {_grundform(x) for x, _i in _worte(ziel(z))} for k, z in _CACHE["zeilen"].items()})
    return [k for k, s in _CACHE["zielworte"].items() if (a.get(k) or {}).get("ok") or ((d.get("zeilen") or {}).get(k) or {}).get("bestaetigt")
            or (s and s <= w)]


def _echt(w, lex):
    """Sinnvolles deutsches Wort? (Vorlagen/Bibliothek/Wortlautliste, dazu wortlaut_worte.txt) – wird nie blind ersetzt."""
    if "worte" not in _CACHE:
        with open(os.path.join(HIER, "wortlaut_worte.txt"), encoding="utf-8") as f:
            _CACHE["worte"] = {z.strip() for z in f if z.strip() and not z.startswith("#")}
    return len(w) < 3 or w.lower() in _CACHE["worte"] or _grundform(w) in _CACHE["grund"]["alle"] or WH.bekannt(w, lex)


def _klingt(a, b):
    a, b = a.lower().replace(" ", ""), b.lower().replace(" ", "")
    return max(WH.aehnlich(WH.klang(a), WH.klang(b)) if min(len(WH.klang(a)), len(WH.klang(b))) >= 3 else 0, kern.aehnlich(a, b))


def _sofort(t, regeln):
    for r in regeln:
        if r.get("mode") == "auto":
            for h in r["hear"]:
                t = kern._rx(r, h).sub(lambda m, r=r: r["mean"], t)  # noqa: SLF001
    return t


def gelernt(t, d):
    return _sofort(t, d.get("hoerfehler") or [])


def lernen(d, key, gehoert, zeit, feste=(), lex=frozenset(), person=lambda t: t):
    """Gesprochene Zeile gegen ihren Beispielsatz → Eintrag für aussprache[key]. Ändert d (hoerfehler, woerter, aussprache)."""
    z = _CACHE["zeilen"][key]
    soll, roh = ziel(z), " ".join((gehoert or "").split())
    aus = {"ok": False, "gehoert": roh[:300], "gelernt": [], "hinweis": "", "zeit": zeit}

    def fertig(**x):
        aus.update(x)
        d.setdefault("aussprache", {})[key] = aus
        return aus
    if befehl(roh):
        return fertig(hinweis="Befehl – hier wird nur die Aussprache geübt")
    regeln = d.setdefault("hoerfehler", [])
    ist = _sofort(person(roh), regeln)
    sw, iw = _worte(soll), _worte(ist)
    sk, ik = [_grundform(w) for w, _i in sw], [_grundform(w) for w, _i in iw]
    richtig, offen, paare = [], [], []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, ik, sk, autojunk=False).get_opcodes():
        a, b = iw[i1:i2], sw[j1:j2]
        if op == "equal":
            richtig += sk[j1:j2]
        elif op == "replace":
            h, m = " ".join(w for w, _i in a), " ".join(w for w, _i in b)
            if kern._norm_schreib(h) == kern._norm_schreib(m):  # noqa: SLF001 – nur getrennt/anders geschrieben
                richtig += sk[j1:j2]
                continue
            offen += [w for w, _i in b]
            paare += _stuecke(a, b)
        elif op == "insert":
            offen += [w for w, _i in b]
    nah = [p for p in paare if _klingt(p[0], p[1]) >= 0.55]
    treffer = len(richtig) + sum(len(p[1].split()) for p in nah)
    if not sw or not iw or treffer * 2 < len(sw) or (not richtig and not nah):
        return fertig(hinweis="Anderer Satz gehört – nichts gelernt")
    if bool(WH._NEIN.search(ist)) != bool(WH._NEIN.search(soll)):  # noqa: SLF001
        return fertig(hinweis="Verneinung anders gehört – bitte nochmal, nichts gelernt")
    alle = _CACHE["grund"]["alle"]
    unsicher = []
    for h, m in nah:
        hw = h.split()
        # selbst ein Wort der Wortlautliste („Osteochondrose“ statt „Spondylose“) oder Gegenteil: anderer Befund, nie ein Hörfehler
        if len(hw) == 1 and _grundform(h) in alle or any((x in h.lower()) != (x in m.lower()) for x in ("hypo", "hyper")):
            continue
        fremd = not all(_echt(w, lex) for w in hw)
        getrennt = len(hw) > 1 and len(m.split()) == 1 and kern.aehnlich("".join(hw), m) >= 0.85      # „Strecke Haltung“ → „Streckhaltung“
        k = {"hear": h.lower(), "mean": m.lower(), "n": 1, "gegen": 0, "kuerzel": {"rg": 1}, "fremd": fremd, "ziel_fremd": False, "quelle": "wortlaut",
             "im_final": 0 if fremd else 1}
        rr = [r for r in regeln if r["mode"] == "auto" or r["hear"][0].lower() != h.lower()]
        mode, g = PL.einordnen(k, "fehlhoerer", list(feste) + rr)
        # klingt wie das Wort der angetippten Zeile: auch „…arthrose“ sofort (das Ziel steht fest, es ist nicht geraten)
        if mode == "hint" and (fremd and set(g) <= {"schaerfer", "kurz"} and _klingt(h, m) >= 0.6
                               or getrennt and set(g) <= {"schaerfer", "bekanntes_wort", "im_final"}):
            mode = "auto"
        if mode is None:
            continue
        regeln[:] = [r for r in regeln if r["hear"][0].lower() != h.lower()]
        regeln.append({"hear": [h], "mean": m, "mode": mode, "source": f"aussprache {zeit[:10]}", "zeile": key})
        if mode == "auto":
            aus["gelernt"].append([h, m])
        else:
            unsicher.append([h, m])
    jetzt = {_grundform(w) for w, _i in _worte(_sofort(ist, regeln))}
    da = [x for x in sk if x in jetzt or x in richtig]
    for x in da:
        d.setdefault("woerter", {}).setdefault(x, zeit)
    fehlt = [w for (w, _i), x in zip(sw, sk) if x not in da]
    if not fehlt:
        return fertig(ok=True)
    if unsicher:
        return fertig(hinweis="Gehört: " + ", ".join(f"„{h}“ statt „{m}“" for h, m in unsicher) + " – ist selbst ein Wort, kommt im Diktat als Prüfzeile")
    return fertig(hinweis="Nicht sicher gehört: " + ", ".join(fehlt[:4]) + " – bitte nochmal")


def _stuecke(a, b):
    """Ungleicher Block → [(gehört, gemeint)]: gleich viele Wörter einzeln, sonst das Ganze (höchstens 3 Wörter, zusammenhängend)."""
    if len(a) == len(b):
        return [(x[0], y[0]) for x, y in zip(a, b)] if all(_klingt(x[0], y[0]) >= 0.55 for x, y in zip(a, b)) or len(a) > 3 else _ganz(a, b)
    return _ganz(a, b)


def _ganz(a, b):
    zus = lambda x: all(q[1] - p[1] == 1 for p, q in zip(x, x[1:]))  # noqa: E731
    return [(" ".join(w for w, _i in a), " ".join(w for w, _i in b))] if len(a) <= 3 and len(b) <= 3 and zus(a) and zus(b) else []


def entlernen(d, key, gehoert):
    """„stimmt nicht? antippen“: eben Gelerntes wieder weg."""
    a = (d.get("aussprache") or {}).get(key)
    g = str(gehoert or "").lower()
    if not a or not any(h.lower() == g for h, _m in a.get("gelernt") or []):
        return None
    d["hoerfehler"] = [r for r in d.get("hoerfehler") or [] if r["hear"][0].lower() != g]
    weg = {_grundform(w) for h, m in a["gelernt"] if h.lower() == g for w in m.split()}
    d["woerter"] = {w: t for w, t in (d.get("woerter") or {}).items() if w not in weg}
    a.update(ok=False, gelernt=[x for x in a["gelernt"] if x[0].lower() != g], hinweis="Nicht gelernt")
    return a
