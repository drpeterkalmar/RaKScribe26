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
GRUPPEN = os.path.join(HIER, "wortlaut_gruppen.json")
KUERZEL = frozenset(("rg",))
MAX_VERLAUF = 8
_CACHE: dict = {}
_FELDER = ("b", "e", "stufen", "wahl", "nsatz", "regel", "bestaetigt", "gruppe", "e_neu")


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


# ───────────────────────────── eine Diagnose = eine Zeile (kaiscribe-wortlaut-zusammenfassen-n1, Georg 27.12.2026) ─────────────────────────────
_STUFE = {"geringe": "gering", "mäßige": "mäßig", "hochgradige": "hoch"}
STUFEN = ("gering", "mäßig", "hoch")


def _gr():
    """{key: Gruppe} und die Kombinationen (wortlaut_gruppen.json) – Zeilen ohne Gruppe stehen für sich."""
    try:
        mt = os.path.getmtime(GRUPPEN)
    except OSError:
        return {"von": {}, "kombi": frozenset()}
    if (_CACHE.get("gr") or {}).get("mt") != mt:
        with open(GRUPPEN, encoding="utf-8") as f:
            j = json.load(f)
        _CACHE["gr"] = {"mt": mt, "von": {k: g for g in j["gruppen"] for k in g["keys"]}, "kombi": frozenset(j["kombi"])}
    return _CACHE["gr"]


def _eigen(d, key):
    """Was der Arzt in genau dieser Zeile bestätigt hat → {b, e, stufen, zeit} oder None."""
    st = daten()["zeilen"][key]
    t = (d.get("texte") or {}).get(key) or {}
    if "b" in t:
        return {"b": t["b"], "e": t["e"], "stufen": t.get("stufen") or {}, "zeit": t.get("zeit") or "", "ok": bool(t.get("bestaetigt"))}
    z = (d.get("zeilen") or {}).get(key)
    g = _von_georg(z)
    if not g:
        return None
    return {"b": st["b"] if st.get("kl") or not g["b"] else g["b"], "e": st["e"] if st.get("kl") else g["e"], "stufen": {},
            "zeit": z.get("bestaetigt_zeit") or z.get("zeit") or "", "ok": True, "alt": True}


def _inhalt(e):
    return _bt().zerlegen(" ".join(e["b"]))["kern"]


def gruppe(d, key):
    """Zeilen, die zu key gehören: {key: Hauptzeile, keys, name, ws, auch}. Verschieden Bestätigtes derselben Diagnose bleibt
    getrennt (nie selbst entschieden) – außer der Arzt hat die gemeinsame Zeile inzwischen selbst bearbeitet."""
    g = _gr()["von"].get(key)
    if not g:
        return {"key": key, "keys": [key], "name": ""}
    keys = [k for k in g["keys"] if k in daten()["zeilen"]]
    if not ((d.get("texte") or {}).get(keys[0]) or {}).get("gruppe"):
        ok = [(e["zeit"], k, _inhalt(e)) for k in keys for e in [_eigen(d, k)] if e and e["ok"] and e["b"]]
        if len({x[2] for x in ok}) > 1:
            jung = max(ok, key=lambda x: x[0])[2]
            anders = [k for _z, k, i in ok if i != jung]
            if key in anders:
                return {"key": key, "keys": [key], "name": "", "getrennt": True}
            keys = [k for k in keys if k not in anders]
    return {"key": keys[0], "keys": keys, "name": g["name"], "ws": g.get("ws") or "", "auch": g.get("auch") or [], "titel_nicht": g.get("titel_nicht") or ""}


def haupt(d):
    """Alle Zeilen von „Alle Befunde“: je Diagnose eine, Kombinationen nur, wenn der Arzt sie schon bestätigt hat."""
    kombi, aus, da = _gr()["kombi"], [], set()
    for k, z in _CACHE["zeilen"].items():
        if z.get("wort") or k not in daten()["zeilen"] or k in da:
            continue
        if k in kombi and not (_eigen(d, k) or {}).get("ok"):
            continue
        g = gruppe(d, k)
        da.update(g["keys"])
        aus.append(g)
    return sorted(aus, key=lambda g: -sum(_zahl_n(_CACHE["zeilen"][k]) for k in g["keys"]))


def konflikte(d):
    """Hauptzeilen, die nur deshalb getrennt stehen, weil Verschiedenes bestätigt ist."""
    return [g["key"] for g in haupt(d) if g.get("getrennt")]


def _stufen_vor(st):
    """Vorbelegte Sätze je Grad (Spondylose, Georg 26.12.2026)."""
    return {_STUFE[a]: [b] for a, b in st.get("s") or [] if a in _STUFE}


def stand_von(d, g):
    """Gültiger Text der Diagnose → {q, b, e, stufen, bestaetigt, eigen, kl}. Der jüngste bestätigte gilt."""
    tt, st = d.get("texte") or {}, daten()["zeilen"][g["key"]]
    alle = {k: e for k in g["keys"] for e in [_eigen(d, k)] if e}
    h = alle.get(g["key"])
    if h and (tt.get(g["key"]) or {}).get("gruppe"):
        jung = h
    else:
        ok = [e for e in alle.values() if e["ok"]] or list(alle.values())
        jung = max(ok, key=lambda e: e["zeit"]) if ok else None
    vor = _stufen_vor(st)
    b = jung["b"] if jung else st["b"]
    stufen = {k: v for k, v in dict(vor, **(jung or {}).get("stufen", {})).items() if v}
    return {"q": "georg" if jung else st["q"], "b": b, "e": h["e"] if h else st["e"], "stufen": stufen,
            "bestaetigt": any(e["ok"] for e in alle.values()) or any((tt.get(k) or {}).get("bestaetigt") for k in g["keys"]), "eigen": bool(jung and not jung.get("alt")),
            **({"kl": 1} if st.get("kl") else {})}


def ergebnis_von(d, g, key, stand):
    """Ergebnis einer Zeile der Gruppe: der Name dieser Zeile – außer der Arzt hat das Ergebnis der gemeinsamen Zeile geändert."""
    if key != g["key"] and ((d.get("texte") or {}).get(g["key"]) or {}).get("e_neu"):
        return [_bt().ohne_region(x) for x in stand["e"]]
    e = _eigen(d, key)
    return e["e"] if e else daten()["zeilen"][key]["e"]


def _normal_stand(d, key):
    """Normalsätze der Untersuchung einer Zeile → [[Satz, fällt weg, eigener Satz]]."""
    st, t = daten()["zeilen"][key], (d.get("texte") or {}).get(key) or {}
    w, ns = t.get("wahl") or {}, t.get("nsatz") or {}
    weg = {normal(key)[i] for i in st.get("w") or []} if normal(key) else set()
    weg = (weg - set(w.get("bleibt") or [])) | set(w.get("weg") or [])
    return [[s, s in weg and s not in ns, ns.get(s, "")] for s in normal(key)]


def _untersuchungen(g):
    """Je Untersuchung der Gruppe eine Zeile (die häufigste) → [key]."""
    aus = {}
    for k in g["keys"]:
        aus.setdefault(key_l(k) or k, k)
    return list(aus.values())


_NORMWERT_NEU = (re.compile(r"(Sulcus nervi ulnaris.*?Normwert )<\s?8 bis 9 mm²"), r"\1<10 mm²")


def _anzeige(saetze):
    """Normwert am Sulcus nervi ulnaris seit 01.01.2027 „< 10 mm²“ (Georg): nur die Anzeige. Gespeicherter Stand und befund_quelle bleiben, weil
    der Auszug auf X: auch in die Ordi geht; im Befund der Übung setzt nervensono den Wert."""
    return [_NORMWERT_NEU[0].sub(_NORMWERT_NEU[1], x) for x in saetze]


def text(d, key, wort=False, kurz=False):
    """Gültiger Stand für „Alle Befunde“ → {q, b, e, n: [[Satz, weg, neu]], nn je Untersuchung, stufen, …} (None = Einzelwort)."""
    if daten()["zeilen"].get(key) is None or wort:
        return None
    g = gruppe(d, key)
    s = stand_von(d, g)
    aus = {"q": s["q"], "b": _anzeige(s["b"]), "e": ergebnis_von(d, g, key, s), "n": [], "bestaetigt": s["bestaetigt"], "zurueck": False, **({"kl": 1} if s.get("kl") else {})}
    if kurz:
        return aus
    tt, zz = d.get("texte") or {}, _CACHE["zeilen"]
    aus.update(n=_normal_stand(d, key), zurueck=any((tt.get(k) or {}).get("verlauf") for k in g["keys"]))
    if s["stufen"]:
        aus["stufen"] = s["stufen"]
    u = _untersuchungen(g)
    if len(u) > 1:
        aus["nn"] = [[zz[k]["region"], k, _normal_stand(d, k)] for k in u if normal(k)]
    if len(g["keys"]) > 1:
        aus.update(name=g["name"], reg=list(dict.fromkeys(zz[k]["region"] for k in g["keys"])), anzahl=sum(_zahl_n(zz[k]) for k in g["keys"]),
                   str=list(dict.fromkeys(zz[k].get("struktur") or "" for k in g["keys"])))
    m = _varianten(g, s["b"])
    if m:
        aus["mehr"] = m
    k = [x for y in g["keys"] for x in (d.get("kommentare") or {}).get(y) or []]
    if k:
        aus["kommentare"] = k
    return aus


_HERKUNFT = {"georg": "von dir bestätigt", "lehrbuch": "Lehrbuch", "bibliothek": "Satzbibliothek", "bisher": "aus bisherigen Befunden", "vorschlag": "Vorschlag"}


def _varianten(g, jetzt):
    """Andere Beschreibungen derselben Diagnose → [[Diagnose, Herkunft, [Sätze]]]."""
    aus, da = [], {" ".join(_anzeige(jetzt))}
    for k in g["keys"]:
        z, st = _CACHE["zeilen"][k], daten()["zeilen"][k]
        alt = z.get("beschreibung") or ""
        for q, b in ((st["q"], [] if st.get("kl") else st["b"]), ("bisher", _saetze(alt) if alt and not re.search(r"[⟨⟦„\[]|(?<!\w)(?:nach|ersetzt)\s[^.]*:", alt) else [])):
            b = _anzeige(b)
            t = " ".join(b)
            if b and t not in da:
                da.add(t)
                aus.append([f"{z['befund']} ({z['region']})", _HERKUNFT[q], b])
    return aus


def _bekannte_saetze(d):
    if _CACHE.get("bekannt_von") is not _CACHE["zeilen"]:
        _CACHE.update(bekannt_von=_CACHE["zeilen"], bekannt={s for k in daten()["zeilen"] for s in daten()["zeilen"][k]["b"]}
                      | {s for k, z in _CACHE["zeilen"].items() for s in _saetze(z.get("beschreibung") or "")})
    return _CACHE["bekannt"] | {s for t in (d.get("texte") or {}).values() for x in [t] + list(t.get("verlauf") or []) for s in x.get("b") or []} | {
        s for k in (d.get("zeilen") or {}) if k in daten()["zeilen"] for s in (_eigen(d, k) or {"b": []})["b"]}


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


def _zahl_n(z):
    m = re.search(r"\d+", str(z.get("n") or "").replace(".", "").replace(" ", ""))
    return int(m.group(0)) if m else 0


def reihenfolge():
    """Alle Zeilen, häufigste zuerst (Zahl der Befunde), Einzelwörter am Ende."""
    if _CACHE.get("reihe_von") is not _CACHE["zeilen"]:
        zz = list(_CACHE["zeilen"].items())
        pos = {k: i for i, (k, _z) in enumerate(zz)}
        _CACHE.update(reihe_von=_CACHE["zeilen"], reihe=[k for k, z in sorted(zz, key=lambda x: (bool(x[1].get("wort")), -_zahl_n(x[1]), pos[x[0]]))])
    return _CACHE["reihe"]


def fuer_browser(d):
    """Alles für die Seite (rg): je Diagnose eine Zeile (reihe), Text je Zeile (auch der Aussprache-Reiter), Aussprache-Stand."""
    zz, reihe = _CACHE["zeilen"], [g["key"] for g in haupt(d)]
    voll = set(reihe)
    return {"reihe": reihe, "texte": {k: t for k, z in zz.items() for t in [text(d, k, z.get("wort"), k not in voll)] if t},
            "aussprache": d.get("aussprache") or {}, "geuebt": geuebt(d)}


def _platzhalter(t):
    """Geschriebenes: nur bekannte Platzhalter dürfen spitze Klammern behalten."""
    t = re.sub(r"[\[⟦⟨](Grad|Seite|Höhe|Wert|Strahl|Datum)[\]⟧⟩]", r"<\1>", t)
    t = re.sub(r"(?<!\w)vom Datum(?!\w)", "vom <Datum>", t)
    return re.sub(r"<(?!(?:Grad|Seite|Höhe|Wert|Strahl|K&L|Ort|Datum|Typ|Sehne)>)|(?<!Grad)(?<!Seite)(?<!Höhe)(?<!Wert)(?<!Strahl)(?<!K&L)(?<!Ort)(?<!Datum)(?<!Typ)(?<!Sehne)>", " ", t)


def _form(neu, grad=True):
    t = " ".join(re.sub(r"[⚠⟦⟧#]", " ", _platzhalter(str(neu or ""))).split())[:400].strip()
    if not t:
        return ""
    t = _bt().vorlage_aus(t, grad)
    t = t[:1].upper() + t[1:]
    t = re.sub(r"^<Grad> (Vermehrt|Verstärkt|Erhöht|Vermindert|Verschmälert)", lambda m: "<Grad> " + m.group(1).lower(), t)
    return t if t.endswith((".", "!", "?")) else t + "."


def _kopie(e):
    return json.loads(json.dumps({x: e[x] for x in _FELDER if x in e}, ensure_ascii=False))


def aendern(d, key, body, regel=None, frei=False):
    """„Alle Befunde“: EINE Änderung (was: passt | satz | beschreibung | normal | normalsatz | zurueck) → "" (gilt), Meldung oder None
    (Eingabe). Jede Änderung gilt sofort (kein zweites Bestätigen) und für die ganze Diagnose; Normalsätze je Untersuchung (fuer).
    grad (gering|mäßig|hoch): eigener Satz nur für diesen Grad. regel(key, eintrag) baut die Regel für gewählte Normalsätze."""
    if daten()["zeilen"].get(key) is None:
        return None
    tt, g, was = d.setdefault("texte", {}), gruppe(d, key), body.get("was")
    if was == "zurueck":
        return _zurueck(tt, g, body)
    key, jetzt = g["key"], stand_von(d, g)
    vorher = {k: _kopie(tt[k]) for k in g["keys"] if k in tt}
    alt, grad = tt.get(key) or {}, body.get("grad") or ""
    if grad and grad not in STUFEN:
        return None
    e = {"b": list(jetzt["b"]), "e": list(jetzt["e"]), "stufen": {k: list(v) for k, v in jetzt["stufen"].items()}, "bestaetigt": True,
         **{x: json.loads(json.dumps(alt[x])) for x in ("wahl", "nsatz", "regel", "e_neu") if x in alt}, **({"gruppe": True} if len(g["keys"]) > 1 else {})}
    if (alt.get("stufen") or {}).items():
        e["stufen"].update({k: v for k, v in alt["stufen"].items() if not v})
    ziel, meldung, dazu = "b", "", {}

    def liste_von(teil):
        if teil == "E":
            return e["e"]
        return e["stufen"].get(grad) or list(e["b"]) if grad else e["b"]

    def setzen(teil, liste):
        if teil == "E":
            e.update(e=liste, e_neu=True)
        elif grad:
            e["stufen"][grad] = liste
        else:
            e["b"] = liste
    if was == "passt":
        if not e["b"] and not e["e"]:
            return "Noch kein Text – bitte sprechen oder schreiben"
    elif was == "beschreibung":
        b = [str(x) for x in body.get("saetze") or [] if str(x).strip()][:6]
        if not b or not frei and not set(b) <= _bekannte_saetze(d):
            return None
        setzen("B", b)
        meldung = "Beschreibung übernommen"
    elif was == "satz":
        teil, a = body.get("teil"), str(body.get("alt") or "")
        if teil not in ("B", "E"):
            return None
        liste = list(liste_von(teil))
        bf = befehl(str(body.get("neu") or ""))
        if bf is not None:                                                    # Befehl: hinterlegte Beschreibung, nie der Satz selbst
            b = hinterlegt(d, key, bf[1])
            if not b:
                return "Dazu ist keine Beschreibung hinterlegt"
            setzen("B", list(b))
            meldung = "Beschreibung übernommen"
        else:
            neu = _form(body.get("neu"), not (grad and teil == "B"))
            if a and a not in liste or not neu and (not a or not body.get("schreiben")):
                return None
            i = liste.index(a) if a else len(liste)
            liste[i:i + 1] = [neu] if neu else []
            setzen(teil, liste)
    elif was in ("normal", "normalsatz"):
        ziel, fuer = "n", body.get("fuer") or key
        s = str(body.get("satz") or "")
        if fuer not in g["keys"] or s not in normal(fuer):
            return None
        if was == "normalsatz" and not body.get("schreiben") and befehl(str(body.get("neu") or "")) is not None:
            return "Das war eine Anweisung, kein Befundsatz – der Satz ist unverändert"
        for k in [k for k in g["keys"] if key_l(k) == key_l(fuer)]:           # dieselbe Untersuchung unter jedem Namen der Diagnose
            x = e if k == key else dict(_kopie(tt.get(k) or {}), bestaetigt=True)
            _normal_aendern(d, k, x, s, body, next(n[1] for n in _normal_stand(d, fuer) if n[0] == s), fuer)
            x["regel"] = regel(k, x) if regel and (any((x.get("wahl") or {}).values()) or x.get("nsatz")) else None
            dazu[k] = x
    else:
        return None
    if was == "passt":
        e["regel"] = regel(key, e) if regel and (any((e.get("wahl") or {}).values()) or e.get("nsatz")) else None
    verlauf = (list(alt.get("verlauf") or []) + [{"alle": vorher} if len(g["keys"]) > 1 else vorher.get(key, {})])[-MAX_VERLAUF:]
    zeit = body.get("zeit") or ""
    for k, x in dazu.items():
        if k != key:                                                          # Text der Nebenzeile bleibt, ihre Zeit auch
            tt[k] = dict(_sauber(x), **{y: tt[k][y] for y in ("verlauf", "zeit") if y in (tt.get(k) or {})})
    tt[key] = dict(_sauber(e), verlauf=verlauf, zeit=zeit)
    return meldung if ziel == "b" else ""


def _sauber(e):
    return {x: v for x, v in e.items() if x in _FELDER and (v or x in ("b", "e", "bestaetigt"))}


def _normal_aendern(d, k, x, s, body, war, fuer):
    w, ns = x.setdefault("wahl", {}), x.setdefault("nsatz", {})
    for v in w.values():
        if s in v:
            v.remove(s)
    ns.pop(s, None)
    was, neu = body.get("was"), _form(body.get("neu")) if body.get("was") == "normalsatz" else ""
    if neu and neu != s:
        ns[s] = neu
        return
    soll = "bleibt" if neu else "weg" if was == "normalsatz" else "bleibt" if war else "weg"
    stat = s in {normal(k)[i] for i in daten()["zeilen"][k].get("w") or []}
    if (soll == "weg") != stat or neu:
        w.setdefault(soll, []).append(s)


def _zurueck(tt, g, body):
    key = g["key"]
    if not (tt.get(key) or {}).get("verlauf"):                                # Eingaben von vor dem Zusammenfassen: jüngste Zeile zuerst
        mit = [k for k in g["keys"] if (tt.get(k) or {}).get("verlauf")]
        if not mit:
            return None
        key = max(mit, key=lambda k: tt[k].get("zeit") or "")
    verlauf, stand = tt[key]["verlauf"][:-1], tt[key]["verlauf"][-1]
    if "alle" in stand:
        for k in g["keys"]:
            if k != key:
                if k in stand["alle"]:
                    tt[k] = dict(stand["alle"][k], **{y: tt[k][y] for y in ("verlauf", "zeit") if y in (tt.get(k) or {})})
                else:
                    tt.pop(k, None)
        stand = stand["alle"].get(key) or {}
    if stand or verlauf:
        tt[key] = dict(stand, verlauf=verlauf, zeit=body.get("zeit") or "")
    else:
        tt.pop(key, None)
    return ""


# ───────────────────────────── Kommentar an Hermes ─────────────────────────────
# Eigener Bereich „kommentare“ {Hauptzeile: [{id, text, zeit, antwort, antwort_zeit, vorschlag: [Sätze], angenommen}]} – nie Befund, nie
# Regel, nie Aussprache: befund_quelle, lernen und der Nachtlauf lesen ihn nicht.
MAX_KOMMENTARE = 30


def kommentar(d, key, body):
    """was: kommentar (neu) | kommentar_weg (id) | vorschlag (id, „Passt“ zum Vorschlag) → "" | Meldung | None."""
    if daten()["zeilen"].get(key) is None:
        return None
    g, kk = gruppe(d, key), d.setdefault("kommentare", {})
    if body.get("was") == "kommentar":
        t = " ".join(str(body.get("text") or "").split())[:600]
        if not t:
            return None
        liste = kk.setdefault(g["key"], [])
        zeit = body.get("zeit") or ""
        liste.append({"id": f"{re.sub(r'[^0-9]', '', zeit)}-{len(liste) + 1}", "text": t, "zeit": zeit})
        del liste[:-MAX_KOMMENTARE]
        return ""
    ort, x = next(((k, x) for k in g["keys"] for x in kk.get(k) or [] if x["id"] == str(body.get("id") or "")), (None, None))
    if x is None:
        return None
    if body["was"] == "kommentar_weg":
        kk[ort].remove(x)
        if not kk[ort]:
            del kk[ort]
        return ""
    if not x.get("vorschlag") or x.get("angenommen"):
        return None
    m = aendern(d, g["key"], {"was": "beschreibung", "saetze": x["vorschlag"], "zeit": body.get("zeit"), "grad": x.get("grad") or ""}, frei=True)
    if m is not None:                                                         # neuer Wortlaut gilt erst hier, mit dem „Passt“ des Arztes
        x["angenommen"] = body.get("zeit") or ""
    return m


def antworten_eintragen(d, antworten):
    """Antworten der täglichen Auswertung unter ihren Kommentar → Zahl. Ändert nie einen Text; nur ein Vorschlag kommt dazu."""
    n = 0
    for a in antworten or []:
        x = next((x for l in (d.get("kommentare") or {}).values() for x in l if x["id"] == a.get("id")), None)
        if x is None or x.get("antwort") or not str(a.get("antwort") or "").strip():
            continue
        grad = a.get("grad") if a.get("grad") in STUFEN else ""
        v = [_form(s, not grad) for s in a.get("vorschlag") or [] if str(s).strip()][:6]
        x.update(antwort=str(a["antwort"])[:900], antwort_zeit=a.get("zeit") or "", **({"vorschlag": v} if v else {}), **({"grad": grad} if grad and v else {}))
        n += 1
    return n


def vorschau(d, key, grad, seite):
    """Fertiger Satz mit Beispiel-Grad/-Seite (nur Anzeige; im Befund kommt beides aus dem Diktat) → {b, e}."""
    g = gruppe(d, key)
    s = stand_von(d, g)
    bt, w = _bt(), {"gering": "geringgradig", "mäßig": "mäßiggradig", "hoch": "hochgradig"}.get(grad, "")
    seiten = [seite] if seite in ("rechts", "links", "beidseits") else []

    def fertig(t, eigen, befund):
        x = {"grade": [] if eigen and "<Grad>" not in t or not w else [w], "seiten": seiten, "konvex": seite if seite in ("rechts", "links") else "", "hoehen": [], "werte": [],
             "strahl": [], "satz": "", "endung": None}
        if "<Seite>konvex" not in t:
            x["konvex"] = ""
        if "<Grad>" not in t:
            x["grade"] = []
        return bt._fuellen(re.sub(r"\s*\((?:Arthrose )?(?:Grad )?<K&L>[^)]*\)", "", t), x, "", befund) or t  # noqa: SLF001
    eigen = s["stufen"].get(grad)
    return {"b": [] if s.get("kl") else [fertig(t, bool(eigen), True) for t in (eigen or _anzeige(s["b"]))], "e": [fertig(t, False, False) for t in s["e"]]}


# ───────────────────────────── Richtigstellung bestehender Eingaben (einmal) ─────────────────────────────
_KW = ("der <Grad> Wirbelgelenke", "der kleinen Wirbelgelenke")
_TIPP = (("teilweilsem", "teilweisem"), ("Inkogruenz", "Inkongruenz"), ("Symphsenspalt", "Symphysenspalt"), ("mit Osteophytären", "mit osteophytären"),
         ("Trochanter major<Seite>", "Trochanter major <Seite>"), ("<Grad> Vermehrte", "<Grad> vermehrte"), _KW)
_FACETTEN = ("mit vermehrter subchondraler Sklerosierung und Hypertrophie der Gelenksfortsätze", "mit subchondraler Sklerosierung und Hypertrophie der Gelenksfortsätze")
_SYM, _SYM_N = "Das Iliosakralgelenk und der Symphysenspalt sind normal weit, glatt und scharf begrenzt.", "Das Iliosakralgelenk regelrecht und normal weit."
_DORN = ("Die Abgänge der Bogenwurzeln, die Dorn-, Quer- und Gelenkfortsätze sind ordnungsgemäß konfiguriert.",
         "Ansonsten sind die Abgänge der Bogenwurzeln, die Dorn-, Quer- und Gelenkfortsätze ordnungsgemäß konfiguriert.")
SYM_SATZ = "<Grad> vermehrte Sklerosierung der angrenzenden Knochenkonturen mit unregelmäßiger ossärer Berandung am Symphysenspalt."
SPINA = "Mediane Spaltbildung im Bereich des Processus spinosus <Höhe> (fehlende Fusion der Wirbelbögen) ohne relevante Aufweitung des Interpedikularabstandes."
ERGUSS_SATZ = "Vermehrte weichteildichte Verschattung des Recessus suprapatellaris mit Verlagerung des suprapatellaren Fettstreifens."
_SPINA_KEY = "lws|sacrum|spina bifida occulta"
STAND_NR = 1


def _regel_n(alt, untersuchung, kern_, von, nach):
    return dict(alt or {"untersuchung": untersuchung, "kern": kern_}, bleibt=[], weg=[], saetze=[{"teil": "N", "alt": von, "neu": nach}])


def richtigstellen(d):
    """Georgs Aufträge vom 27.12.2026 (18:56–19:26) an schon gespeicherten Zeilen: Tippfehler, „kleinen“, Unkovertebral- und
    Symphysensatz; Spina bifida occulta, Gelenkerguss, Lipohämarthros und Infiltrat als bestätigt. Einmal je Ablage (richtig = STAND_NR), sonst wird nichts angefasst. → geändert?"""
    if (d.get("richtig") or 0) >= STAND_NR:
        return False
    tt = d.setdefault("texte", {})

    def neu(t, key):
        for a, b in _TIPP + ((_FACETTEN,) if "facettengelenk" in key else ()):
            t = t.replace(a, b)
        return t
    for key, t in tt.items():
        for x in [t] + list(t.get("verlauf") or []):
            for f in ("b", "e"):
                if f in x:
                    x[f] = [neu(s, key) for s in x[f]]
    u = tt.get("hws|uncovertebralgelenke|arthrose")
    if u and u.get("b") == ["<Grad> uncovertebrale Gelenksarthrose <Höhe>."]:
        u["b"] = ["<Grad> Randosteophyten der Unkovertebralgelenke <Höhe>."]
    s = tt.get("hüfte/becken|symphyse|degenerative veränderungen")
    if s and s.get("b") == ["<Grad> degenerative Veränderungen des Symphysenspalts."]:                     # Georg 27.12.2026 19:49 („1. ja.“)
        alt = _kopie(s)
        s.update(b=[SYM_SATZ], gruppe=True, verlauf=(list(s.get("verlauf") or []) + [alt])[-MAX_VERLAUF:], zeit="2026-12-27T19:49:00")
    if s and not s.get("nsatz"):
        w = {x: [y for y in v if y != _SYM] for x, v in (s.get("wahl") or {}).items()}
        s["wahl"] = {x: v for x, v in w.items() if v}
        s["nsatz"] = {_SYM: _SYM_N}
        s["regel"] = _regel_n(s.get("regel"), "beckenuebersicht stehend", ["degenerativ", "veraenderung", "symfys"], _SYM, _SYM_N)
        if not s["wahl"]:
            del s["wahl"]
    if _SPINA_KEY not in tt and _SPINA_KEY in daten()["zeilen"]:
        tt[_SPINA_KEY] = {"b": [SPINA], "e": ["Spina bifida occulta <Höhe>."], "nsatz": {_DORN[0]: _DORN[1]}, "bestaetigt": True, "gruppe": True, "verlauf": [],
                          "regel": _regel_n(None, "lendenwirbelsaeule in 2 ebenen", ["spina", "bifida", "occulta"], *_DORN), "zeit": "2026-12-27T19:07:00"}
    k = tt.get(_bt().ERGUSS)
    if k and k.get("b") in (["<Grad> Gelenkerguss im Recessus suprapatellaris."], ["<Grad> Gelenkerguss im Kniegelenk."]):
        alt = _kopie(k)
        k.update(b=[ERGUSS_SATZ], gruppe=True, verlauf=(list(k.get("verlauf") or []) + [alt])[-MAX_VERLAUF:], zeit="2026-12-27T19:22:00")
    elif not k and _bt().ERGUSS in daten()["zeilen"]:
        tt[_bt().ERGUSS] = {"b": [ERGUSS_SATZ], "e": ["<Grad> Gelenkerguss im Kniegelenk <Seite>."], "bestaetigt": True, "gruppe": True, "verlauf": [], "zeit": "2026-12-27T19:22:00"}
    for key, zeit in ((_bt().LIPO, "2026-12-27T19:22:00"), (_bt().INFILTRAT, "2026-12-27T19:26:00")):
        st = daten()["zeilen"].get(key)
        if st and key not in tt:
            tt[key] = {"b": list(st["b"]), "e": list(st["e"]), "bestaetigt": True, "verlauf": [], "zeit": zeit}
    d["richtig"] = STAND_NR
    return True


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
_RUECK = ((ERGUSS_SATZ, "<Grad> Gelenkerguss im Recessus suprapatellaris."), (SPINA, "Mediane Spaltbildung im Bereich des Processus spinosus <Höhe>."), ("Spondylophyten an den Wirbelkörperkanten <Höhe>.", "<Grad> Spondylophytenbildung <Höhe>."),
          ("<Grad> Gelenkspaltverschmälerung der kleinen Wirbelgelenke <Höhe> mit subchondraler Sklerosierung.",
           "<Grad> Gelenksspaltverschmälerung der Facettengelenke <Höhe> mit subchondraler Sklerosierung und Hypertrophie der Gelenkfortsätze."),
          ("<Grad> Gelenkspaltverschmälerung der kleinen Wirbelgelenke <Höhe> mit subchondraler Sklerosierung und Hypertrophie der Gelenksfortsätze.",
           "<Grad> Gelenkspaltverschmälerung der kleinen Wirbelgelenke <Höhe> mit subchondraler Sklerosierung."))


def befund_quelle(pfad, k_, lesen):
    """→ befund_texte.QUELLE des angemeldeten Arztes oder None. Gleicher Stand → dasselbe Objekt (die Kette merkt sich ihren Index)."""
    if not an(k_) or not _CACHE.get("zeilen"):
        return None
    try:
        marke = (pfad, os.stat(pfad).st_mtime_ns, _CACHE.get("mt"))
    except OSError:
        marke = (pfad, 0, _CACHE.get("mt"))
    if (_CACHE.get("quelle") or (None,))[0] == marke:
        return _CACHE["quelle"][1]
    d, texte, regeln, da = lesen(), [], [], set()
    tt, auch = d.get("texte") or {}, []

    def dazu(key, region, g, s, e, eigen=False):
        z, da_ = _CACHE["zeilen"][key], (g["key"], region, tuple(_bt().ohne_region(x) for x in e))
        if da_ in da and not eigen:
            return
        da.add(da_)
        w = (tt.get(key) or {}).get("wahl") or {}
        std, hs = daten()["zeilen"][key], daten()["zeilen"][g["key"]]
        texte.append({"key": key, "region": region, "befund": z.get("befund") or "", "b": s["b"], "e": [re.sub(r"\s*\((?:<Grad> nach )?<K&L>\)", "", x) for x in e],
                      "namen": [_bt().ohne_region(z.get("befund") or ""), z.get("sag") or ""] if eigen else [_bt().ohne_region(z.get("sag") or z.get("befund") or "")],
                      "rueck": [r for a, r in _RUECK if s["b"] == [a]], "weg": list(w.get("weg") or []) if eigen else [], "aktiv": s["aktiv"],
                      "eigen": s["eigen"] and (s["b"] != hs["b"] or e not in (std["e"], [_bt().ohne_region(x) for x in std["e"]]) or s["stufen"] != _stufen_vor(hs)), "gruppe": g["key"],
                      **({"stufen": s["stufen"]} if s["stufen"] else {}), **({} if (_eigen(d, key) or {}).get("ok") or (tt.get(g["key"]) or {}).get("e_neu") else {"wie_diktiert": True}), **({"ws": g["ws"]} if g.get("ws") else {}), **({"titel_nicht": g["titel_nicht"], "seite_titel": True} if g.get("titel_nicht") else {}),
                      **({"zeit": tt[key]["zeit"]} if str((tt.get(key) or {}).get("zeit") or "") > "2026-12-28T17:08" else {}),      # jünger als diagnose_form.STICHTAG: geht der Tabelle vor
                      **({"grad_ergebnis": True} if s["eigen"] and "<Grad>" in " ".join(e) and "<Grad>" not in " ".join(s["b"]) else {})})
    for g in haupt(d) + [dict(gruppe(d, k), kombi=True) for k in _gr()["kombi"] if k in _CACHE["zeilen"]]:
        s = stand_von(d, g)
        for k in g["keys"]:                                                   # Normalsatz-Wahl gilt auch bei Kellgren-Zeilen
            if (tt.get(k) or {}).get("regel"):
                regeln.append({"id": "text:" + k, "kuerzel": k_, "datum": tt[k].get("zeit") or "", "regel": tt[k]["regel"]})
        if not s["b"] or s.get("kl") and s["b"] == daten()["zeilen"][g["key"]]["b"] or any("<K&L>" in x or "<Ort>" in x for x in s["b"]) and g["key"] != _bt().INFILTRAT:
            continue                                                          # Arthrosen: Beschreibung nach dem gesagten Kellgren-Grad macht die Kette
        # Früher in den einzelnen Reitern Bestätigtes ohne eigenes Ergebnis („Unauffällig.“) regeln die Hausbefunde
        s["aktiv"] = s["bestaetigt"] and (s["eigen"] or bool(s["e"]) and not re.match(r"unauffällig", " ".join(s["e"]), re.I))
        if g.get("kombi") and s["bestaetigt"]:
            continue                                                          # steht schon als eigene Zeile oben
        for k in g["keys"]:
            dazu(k, k.split("|")[0], g, s, ergebnis_von(d, g, k, s), True)
        auch.append((g, s))
    for g, s in auch:                                                         # gilt für die ganze Wirbelsäule: auch wo es keine eigene Zeile gibt
        for r in g.get("auch") or []:
            for k in g["keys"]:
                dazu(k, r, g, s, [_bt().ohne_region(x) for x in ergebnis_von(d, g, k, s)])
    q = {"arzt": k_, "texte": texte, "regeln": regeln, "hoerfehler": list(d.get("hoerfehler") or [])}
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
