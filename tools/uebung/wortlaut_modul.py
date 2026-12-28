r"""Reiter „Wortlautliste“ der KaiScribe-Übung (kaiscribe-wortlaut-training-n1, Georg Riegler 20.12.2026).

Georg: „ein kleines Übungsprogramm, wo man unsere Wortlautliste mittels Diktat übt, damit du dir diese merken kannst“ –
Nachtrag 1: „direkt aufs Wort tippen und dann diktieren … Keep it as simple as possible. Nur Klicks und Diktieren.“ –
Nachtrag 2: im Übungsdienst (gleiche Adresse/Anmeldung kp/rg), gleiche Spracherkennung + Befund-Kette wie die Ordi
(nur_befund der live-Fassung), nicht in die Ordi-EXE. – Nachtrag 3: eigenständiges Modul, abschaltbar per Schalter-Datei
(sofort, ohne neue Version), spurlos entfernbar; gelernte Regeln liegen im Regel-Register und bleiben.

EIGENSTÄNDIG: Diese Datei + wortlaut_liste.json + wortlaut_web\ (eigener Web-Bau, web_app/wortlaut.html). Der Dienst
(uebung_dienst.py) kennt das Modul nur über drei Haken (`WM = None`, wenn die Datei fehlt):
  zustaendig(pfad) → get()/post() übernehmen /wortlaut/… und /api/wortlaut/…; index_einhaengen() hängt /wortlaut/reiter.js
  (Knopf „Wortlautliste“) in die Übungs-Seite. Ohne Datei: kein Knopf, 404 – alles andere unverändert.
EIN/AUS (sofort, je Anfrage gelesen): Datei <basis>\wortlaut_aus.txt anlegen = AUS, löschen = AN.
ENTFERNEN: wortlaut_modul.py, wortlaut_liste.json, web_app/wortlaut.html, web_app/src/wortlaut/, die drei Haken (dürfen auch
bleiben) – Regeln/Soll-Fälle aus dem Training liegen in satz_bibliothek.json/tests/regel_register und bleiben.

Ablauf je Zeile: Arzt tippt eine Zeile an → Browser nimmt auf (eigene Seite, gleiche STT wie die Übung) → Rohtext +
Fehlhör-korrigierter Text → POST /api/wortlaut/befund: nur_befund der live-Fassung mit der Untersuchung der Zeile (wie
ein Fall in der Ordi, ohne Patient) → Beschreibung (neue Befund-Sätze), Ergebnis, weggefallene Normalsätze. Fehlende
KI-Antworten (Diagnose → Beschreibung) kommen als prompts zurück, der Browser holt sie wie in der Übung. Tippen auf die
nächste Zeile = bestätigt (POST /api/wortlaut/bestaetigen). Ablage je Kürzel <basis>\wortlaut\<kürzel>.json (nur Wortlaut,
keine Patientendaten): je Zeile letzter Stand + bis zu 10 Versuche (STT-Rohtext, Diktat, Zeit).
Ändern (kaiscribe-wortlaut-antippen-n1, Georg 25.12.2026 „fällt weg ändern“ … „kompliziert“): Normalsatz antippen = bleibt ↔ fällt
weg; Beschreibungs-/Ergebnissatz antippen und neu diktieren = nur dieser Satz (POST /api/wortlaut/aendern). Gerechnet mit
source_code/wortlaut_regeln.py (gleicher Code wie die Kette der Ordi), gespeichert sofort: „kette“ = Ergebnis der Kette
(unverändert), „wahl“/„saetze“ = was der Arzt geändert hat, beschreibung/ergebnis/normal_weg/text = gültiger Stand.
Frei ändern (kaiscribe-wortlaut-frei-n1, Georg 26.12.2026 „wenn ich jede Zeile ändern könnte“ … „reinschreiben“): jeder Satz –
Beschreibung, Ergebnis, Normalsatz – sprechen ODER schreiben, leer = fällt weg, „+ Satz“, „Zurück“ (verlauf). Die Automatik bleibt der
Vorschlag; „trotzdem“ stellt die Wahl des Arztes darüber. Hörfehler: POST /api/wortlaut/verstehen (wortlaut_hoeren.py). Eintrag:
  wahl {bleibt, weg, trotzdem} · saetze [{teil B|E|N, alt ("" = dazu), neu ("" = weg), q gesprochen|geschrieben}] ·
  verstanden [{gehoert, verstanden, ganz, teil, satz}] · paare [{gehoert, richtig, zeile, quelle, bestaetigt, zeit}] (liest
  der Auftrag „Hörfehler im echten Diktat“) · verlauf [Stand vor den letzten Änderungen].
HARTE SPERRE wie der Dienst: keine ausgehende Verbindung, kein Unterprozess (tests/offline/test_wortlaut_modul.py).
"""
from __future__ import annotations

import datetime as dt
import json
import mimetypes
import os
import re
import threading

import wortlaut_hoeren as WH
import wortlaut_texte as WT

HIER = os.path.dirname(os.path.abspath(__file__))
LISTE = os.path.join(HIER, "wortlaut_liste.json")
WEB = os.path.join(HIER, "wortlaut_web")
SCHALTER = "wortlaut_aus.txt"
MAX_VERSUCHE = 10
MAX_PAARE = 40
MAX_VERLAUF = 5
_STAND_FELDER = ("diktat", "roh", "kette", "hinweise", "abschnitte", "fassung", "wahl", "saetze", "verstanden", "bestaetigt")
_KEY_RE = re.compile(r"^[^\x00-\x1f]{1,300}$")
_SPERRE = threading.Lock()
_SPERRE_TEXT = threading.Lock()
_CACHE: dict = {}

REITER_JS = r"""/* Reiter „Wortlautliste“ (kaiscribe-wortlaut-training-n1) – vom Übungsdienst eingehängt, nur wenn das Modul an ist. */
(function () {
  var w = window, doc = document, token = '', echt = w.fetch;
  w.fetch = function (input, init) {
    var r = echt.apply(w, arguments);
    try {
      var url = typeof input === 'string' ? input : (input && input.url) || '';
      if (/\/api\/anmelden(\?|$)/.test(new URL(url, w.location.href).pathname)) {
        r.then(function (res) { if (res.ok) res.clone().json().then(function (j) { if (j && j.token) { token = j.token; zeigen(); } }, function () {}); }, function () {});
      }
    } catch (e) { /* nichts */ }
    return r;
  };
  var k = doc.createElement('button');
  k.id = 'wl-reiter'; k.type = 'button'; k.textContent = 'Wortlautliste';
  k.style.cssText = 'position:fixed;top:6px;right:110px;z-index:9000;background:#0b6e4f;color:#fff;border:0;border-radius:14px;' +
    'padding:6px 14px;font:600 13px system-ui,sans-serif;min-height:34px;box-shadow:0 2px 8px rgba(0,0,0,.35);cursor:pointer;display:none';
  k.onclick = function () {
    var ziel = '/wortlaut/';
    if (!token) { w.location.assign(ziel); return; }
    echt.call(w, '/api/wortlaut/code', { method: 'POST', headers: { 'Content-Type': 'application/json', Authorization: 'Bearer ' + token }, body: '{}' })
      .then(function (r) { return r.json(); }).then(function (j) { w.location.assign(ziel + (j && j.code ? '#c=' + encodeURIComponent(j.code) : '')); },
        function () { w.location.assign(ziel); });
  };
  function zeigen() { k.style.display = 'block'; }
  function an() { doc.body.appendChild(k); zeigen(); }
  if (doc.body) an(); else doc.addEventListener('DOMContentLoaded', an);
})();
"""


# ───────────────────────────── Ein/Aus ─────────────────────────────
def aktiv(basis):
    """An, solange <basis>\\wortlaut_aus.txt fehlt (je Anfrage geprüft → sofort wirksam, ohne Neustart/Version)."""
    return not os.path.exists(os.path.join(basis, SCHALTER))


def zustaendig(pfad):
    return pfad == "/wortlaut" or pfad.startswith("/wortlaut/") or pfad.startswith("/api/wortlaut/")


def index_einhaengen(dienst, html):
    """Übungs-Seite: Reiter-Knopf einhängen (nur wenn an)."""
    if not aktiv(dienst.basis):
        return html
    s = html.decode("utf-8", "replace") if isinstance(html, bytes) else str(html)
    zeile = '<script src="/wortlaut/reiter.js" defer></script>'
    if zeile in s:
        return html
    m = re.search(r"</head>", s, re.I)
    s = (s[:m.start()] + zeile + s[m.start():]) if m else s + zeile
    return s.encode("utf-8")


# ───────────────────────────── Liste + Stand ─────────────────────────────
def liste():
    try:
        mt = os.path.getmtime(LISTE)
    except OSError:
        return None
    if _CACHE.get("liste_mt") != mt:
        with open(LISTE, encoding="utf-8") as f:
            _CACHE["liste"] = json.load(f)
        _CACHE["liste_mt"] = mt
        _CACHE["zeilen"] = {z["key"]: z for b in _CACHE["liste"].get("blaetter") or [] for z in b.get("zeilen") or []}
        WT.zeilen_setzen(_CACHE["zeilen"])
    return _CACHE["liste"]


def zeile(key):
    return (_CACHE.get("zeilen") or {}).get(key) if liste() else None


def _stand_pfad(basis, k):
    return os.path.join(basis, "wortlaut", f"{k}.json")


def stand_lesen(basis, k):
    try:
        with open(_stand_pfad(basis, k), encoding="utf-8") as f:
            d = json.load(f)
        d = d if isinstance(d, dict) and isinstance(d.get("zeilen"), dict) else {"zeilen": {}}
    except (OSError, ValueError):
        d = {"zeilen": {}}
    if WT.an(k) and liste():
        WT.richtigstellen(d)                                         # einmalige Korrekturen vom 27.12.2026, mit dem nächsten Schreiben fest
    return d


def _stand_schreiben(basis, k, d):
    p = _stand_pfad(basis, k)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=0)
    os.replace(tmp, p)


# ── Grad/Seite im Diktat (Georg diktierte „Coxarthrose“ ohne Grad/Seite, weil die Zeile nur Platzhalter zeigte) ──
_GRAD = re.compile(r"(?<![\wäöüß])(?:gering|leicht|minimal|diskret|beginnend|inzipient|mäßig|mittel(?:gradig|schwer)|deutlich|höhergradig|"
                   r"hochgradig|ausgeprägt|fortgeschritten|schwer|massiv|stark|klein|groß|zart|kräftig|initial|"
                   r"g[1-3](?![\wäöüß])|grad\s+(?:[1-4]|i{1,3}v?|iv|eins|zwei|drei|vier)(?![\wäöüß]))", re.I)
_SEITE = re.compile(r"(?<![\wäöüß])(?:rechts|links|beidseit|beiderseit|beide|bds|rechte|linke|dextro|sinistro|dextra|sinistra)", re.I)


def fehlt(z, diktat):
    """Was die Zeile vorsieht (<Grad>/<Seite>), im Diktat aber fehlt → ["Grad", "Seite"]."""
    if z.get("wort") or not (diktat or "").strip():
        return []
    soll = " ".join(str(z.get(x) or "") for x in ("grad", "ergebnis", "beschreibung"))
    return [n for n, rx in (("Grad", _GRAD), ("Seite", _SEITE)) if f"<{n}>" in soll and not rx.search(diktat)]


def _wr(dienst, fn):
    """fn(wortlaut_regeln) mit dem eingespielten Programmstand (die live-Fassung kann älter sein); None = nicht vorhanden."""
    import befund_kette as BK  # noqa: PLC0415
    q, _f = dienst.ks_quelle(None)
    return BK.fassung(q).wortlaut_regeln(fn) if q else None


def _kette(e):
    """Ergebnis der Kette einer Zeile; ältere Einträge (vor dem 25.12.2026) aus ihren Feldern."""
    k = e.get("kette")
    if isinstance(k, dict):
        return k
    return {"text": e.get("text") or "", "b": [s for z in str(e.get("beschreibung") or "").split("\n") for s, _a, _e in _saetze_mit_pos(z, 0)],
            "e": [z for z in str(e.get("ergebnis") or "").split("\n") if z.strip()]}


def _rechnen(dienst, z, e, geruest):
    """Gültiger Stand aus Kette + Änderungen → (text, b, e, normal)."""
    k, w, ss = _kette(e), e.get("wahl") or {}, e.get("saetze") or []

    def fn(WR):
        text = k["text"]
        if w.get("bleibt") or w.get("weg") or w.get("trotzdem") or ss:
            text = WR.wahl_anwenden(text, geruest, e.get("diktat") or "", WR.kern_aus(e.get("diktat") or "", z.get("befund") or "",
                                                                                     z.get("struktur") or ""),
                                    w.get("bleibt") or [], w.get("weg") or [], ss, e.get("kuerzel"), w.get("trotzdem") or [])
        elif geruest:
            text = WR.fuellung_text(text, geruest, e.get("diktat") or "", e.get("kuerzel"))
        return text, WR.normalsaetze(text, geruest) if geruest else []
    r = _wr(dienst, fn)
    text, normal = r if r else (k["text"], [])
    als = {n["als"] for n in normal if n["als"]}
    neu = {(s["teil"], s["alt"]): s["neu"] for s in ss if s["alt"]}
    tz = set(w.get("trotzdem") or [])
    normal = [dict(n, **({"neu": neu[("N", n["satz"])], "weg": False, "als": ""} if ("N", n["satz"]) in neu else {}),
                   **({"trotzdem": True} if n["satz"] in tz else {})) for n in normal]
    return (text, *([s for s in [neu.get((t, s), s) for s in alt if s not in als] + [s["neu"] for s in ss if s["teil"] == t and not s["alt"]]
                     if s] for t, alt in (("B", k["b"]), ("E", k["e"]))), normal)


def _uebernehmen(e, r):
    text, b, erg, normal = r
    e.update(text=text, beschreibung=" ".join(b), ergebnis="\n".join(erg))
    if normal:
        e["normal_weg"] = [n["satz"] for n in normal if n["weg"]]
    return e


def ansicht(dienst, k, key, e):
    """Eine Zeile für den Browser: Ergebnis satzweise (b/e), Normalsätze einzeln, was im Diktat fehlt."""
    z = zeile(key) or {}
    aus = {x: e.get(x) for x in ("bestaetigt", "diktat", "beschreibung", "ergebnis", "normal_weg", "zeit", "hinweise")}
    aus["versuche"] = len(e.get("versuche") or [])
    if not z or z.get("wort"):
        return aus
    aus["fehlt"] = fehlt(z, e.get("diktat"))
    aus["zurueck"] = bool(e.get("verlauf"))
    aus["verstanden"] = e.get("verstanden") or []
    aus["pruefen"] = _unstimmig(dienst, e) if e.get("gefragt") and not e.get("bestaetigt") else []
    try:
        _t, aus["b"], aus["e"], aus["normal"] = _rechnen(dienst, z, dict(e, kuerzel=k), geruest_text(dienst, k, z))
    except Exception:   # noqa: BLE001 – ohne Satz-Ansicht bleibt die Zeile wie gespeichert lesbar
        pass
    return aus


def stand_kurz(dienst, k, d):
    """Für den Browser: je Zeile Ergebnis + bestätigt (ohne Versuchs-Liste)."""
    return {key: ansicht(dienst, k, key, e) for key, e in (d.get("zeilen") or {}).items()}


def _jetzt():
    return dt.datetime.now().replace(microsecond=0).isoformat()


def _liste_str(x, n=20, laenge=400):
    return [str(s)[:laenge] for s in x[:n] if str(s).strip()] if isinstance(x, list) else None


def _ks(dienst):
    q = dienst.ks_quelle(None)[0] if dienst is not None else None
    return q or None


def _unstimmig(dienst, e):
    try:
        return WH.unstimmig(e, _ks(dienst))
    except Exception:   # noqa: BLE001 – nur ein Hinweis, darf nie eine Zeile blockieren
        return []


def _merken(e):
    """Stand vor der Änderung für „Zurück“."""
    return (list(e.get("verlauf") or []) + [{x: e[x] for x in _STAND_FELDER if x in e}])[-MAX_VERLAUF:]


def _verstanden(body, satz="", teil=""):
    """Vom Browser zurückgegebene Paare aus /verstehen → [{gehoert, verstanden, ganz, teil, satz}]."""
    v = body.get("verstanden")
    if not isinstance(v, dict) or not isinstance(v.get("paare"), list):
        return []
    return [{"gehoert": str(p[0])[:200], "verstanden": str(p[1])[:200], "ganz": str(v.get("ganz") or "")[:2000], "teil": teil, "satz": satz}
            for p in v["paare"][:6] if isinstance(p, (list, tuple)) and len(p) == 2]


def _paar(e, key, gehoert, richtig, quelle):
    """Paar (gehört, richtig) mitschreiben – ein Paar je gehörtem Text, das jüngste gilt."""
    g, r = " ".join(gehoert.split()), " ".join(richtig.split())
    if not g or not r or g.rstrip(".").lower() == r.rstrip(".").lower():
        return
    e["paare"] = ([p for p in e.get("paare") or [] if p.get("gehoert") != g] +
                  [{"gehoert": g[:400], "richtig": r[:400], "zeile": key, "quelle": quelle, "bestaetigt": bool(e.get("bestaetigt")),
                    "zeit": _jetzt()}])[-MAX_PAARE:]


def _paare_weg(e, verstanden):
    """Automatik zurückgenommen → deren unbestätigte Paare zählen nicht."""
    g = {v.get("gehoert") for v in verstanden}
    e["paare"] = [p for p in e.get("paare") or [] if not (p.get("quelle") == "automatisch" and p.get("gehoert") in g)]


def speichern(dienst, k, key, body):
    basis, z = dienst.basis, zeile(key)
    if not z:
        return None
    ger = "" if z.get("wort") else geruest_text(dienst, k, z)
    s = lambda x, n=4000: str(body.get(x) or "")[:n]  # noqa: E731
    with _SPERRE:
        d = stand_lesen(basis, k)
        e = d["zeilen"].get(key) or {}
        versuche, alt_v = list(e.get("versuche") or []), e.get("verstanden") or []
        n_ = [x for x in e.get("saetze") or [] if x.get("teil") == "N"]            # eigener Satz statt der Vorlage bleibt
        versuche.append({"roh": s("roh"), "diktat": s("diktat"), "zeit": _jetzt(), "ms": _zahl(body.get("ms"))})
        e = {"blatt": s("blatt", 80), "befund": z.get("befund", ""), "vorschlag": " ".join(
                x for x in (z.get("beschreibung"), z.get("ergebnis")) if x),
             "region": z.get("region", ""), "leistung": z.get("l", ""),
             "diktat": s("diktat"), "roh": s("roh"), "beschreibung": s("beschreibung"), "ergebnis": s("ergebnis"),
             "text": s("text", 20000), "normal_weg": [str(x)[:400] for x in (body.get("normal_weg") or [])[:20]],
             "hinweise": [str(x)[:300] for x in (body.get("hinweise") or [])[:10]],
             "abschnitte": _abschnitte({str(a)[:64]: v[:60000] for a, v in list((body.get("antworten") or {}).items())[:8]
                                        if isinstance(v, str)} if isinstance(body.get("antworten"), dict) else {}),
             "fassung": s("fassung", 20), "zeit": _jetzt(), "bestaetigt": False,
             "versuche": versuche[-MAX_VERSUCHE:], **({"wahl": e["wahl"]} if e.get("wahl") else {}),   # Wahl bleibt
             **({"saetze": n_} if n_ else {}), **({"paare": e["paare"]} if e.get("paare") else {}),
             **({"verlauf": _merken(dict(e, kette=_kette(e)))} if (e.get("diktat") or "").strip() and not z.get("wort") else {})}
        e["verstanden"] = _verstanden(body)
        _paare_weg(e, alt_v)
        for v in e["verstanden"]:
            _paar(e, key, v["gehoert"], v["verstanden"], "automatisch")
        if not z.get("wort"):
            e["kette"] = dict(_kette(e), **{x: v for x, v in (("b", _liste_str(body.get("b"))), ("e", _liste_str(body.get("e"))))
                                            if v is not None})
            if e.get("wahl") or n_:
                _uebernehmen(e, _rechnen(dienst, z, dict(e, kuerzel=k), ger))
        d["zeilen"][key] = e
        _stand_schreiben(basis, k, d)
    return e


def _satz_form(t):
    t = " ".join(re.sub(r"[#⚠<>⟦⟧]", " ", str(t or "")).split())[:400]
    return (t[:1].upper() + t[1:] + ("" if t.endswith((".", "!", "?")) else ".")) if t else ""


def _geschrieben(t):
    """Getippt: gilt genau so, nur Leerzeichen und Schlusspunkt (ohne KI, ohne Fehlhör-Liste)."""
    t = " ".join(re.sub(r"[⚠⟦⟧]", " ", str(t or "")).split()).lstrip("# ")[:400].strip()
    return t + ("" if not t or t.endswith((".", "!", "?")) else ".")


def _normal_wahl(dienst, z, e, ger, satz, soll, trotzdem):
    """Normalsatz umschalten → Meldung ("" = gilt) oder None (Satz gibt es nicht). Ändert e["wahl"]/e["saetze"]."""
    rechne = lambda **x: _rechnen(dienst, z, dict(e, **x), ger)[3]  # noqa: E731
    ist = lambda n: next(x["weg"] for x in n if x["satz"] == satz)  # noqa: E731
    if satz not in [n["satz"] for n in rechne()]:
        return None
    w = {x: [s for s in (e.get("wahl") or {}).get(x) or [] if s != satz] for x in ("bleibt", "weg", "trotzdem")}
    ss = [s for s in e.get("saetze") or [] if not (s["teil"] == "N" and s["alt"] == satz)]
    if ist(rechne(wahl=w, saetze=ss)) != (soll == "weg"):     # zurück auf die Kette = keine Wahl
        w[soll].append(satz)
        if ist(rechne(wahl=w, saetze=ss)) != (soll == "weg"):
            if not trotzdem:
                return "Passt nicht zum Befund – bleibt draußen" if soll == "bleibt" else "Selbst diktiert – bleibt"
            w["trotzdem"].append(satz)
            if ist(rechne(wahl=w, saetze=ss)) != (soll == "weg"):
                return "Geht hier nicht"
    if not w["trotzdem"]:
        del w["trotzdem"]
    e["wahl"], e["saetze"] = w, ss
    return ""


def _satz_aendern(e, z, key, body):
    """Satz umschreiben/neu sprechen/dazu/weg → True bzw. None. Ändert e."""
    teil, alt, schreiben = body.get("teil"), str(body.get("alt") or ""), bool(body.get("schreiben"))
    neu = _geschrieben(body.get("neu")) if schreiben else _satz_form(body.get("neu"))
    if teil not in ("B", "E", "N") or (not neu and (not schreiben or not alt)):
        return None
    q = "geschrieben" if schreiben else "gesprochen"
    ss = [dict(s) for s in e.get("saetze") or []]
    if teil == "N":
        ss = [s for s in ss if not (s["teil"] == "N" and s["alt"] == alt)]
        w = {x: [s for s in v if s != alt] for x, v in (e.get("wahl") or {}).items()}
        if neu != alt:
            ss.append({"teil": "N", "alt": alt, "neu": neu, "q": q})
        e["wahl"] = w
    else:
        s = next((s for s in ss if s["teil"] == teil and s["neu"] and s["neu"] == alt), None)
        if s is None and alt and alt not in e["kette"].get({"B": "b", "E": "e"}[teil], []):
            return None
        if s is None:
            ss.append({"teil": teil, "alt": alt, "neu": neu, "q": q})
        else:
            s.update(neu=neu, q=q)
        ss = [s for s in ss if s["neu"] != s["alt"]]
        vorher = (s or {}).get("alt") or alt
        if vorher and neu and not body.get("ohne_verstehen"):
            _paar(e, key, vorher, neu, "Georg " + q if e["kuerzel"] == "rg" else e["kuerzel"] + " " + q)
    e["saetze"] = ss
    alt_v = [v for v in e.get("verstanden") or [] if v.get("satz") == alt and v.get("teil") == teil]
    if alt_v and body.get("ohne_verstehen"):
        _paare_weg(e, alt_v)
    neu_v = [] if schreiben or not neu else _verstanden(body, neu, teil)
    e["verstanden"] = [v for v in e.get("verstanden") or [] if v not in alt_v] + neu_v
    for v in neu_v:
        _paar(e, key, v["gehoert"], v["verstanden"], "automatisch")
    e["versuche"] = (list(e.get("versuche") or []) + [{"roh": str(body.get("roh") or "")[:4000], "diktat": neu, "teil": teil, "q": q,
                                                       "zeit": _jetzt()}])[-MAX_VERSUCHE:]
    return True


def aendern(dienst, k, key, body):
    """EINE Änderung an der Zeile → (Eintrag, Meldung) bzw. None. Bestätigt/offen bleibt, wie es war; der letzte Stand gilt.
    {satz, soll „bleibt“/„weg“, trotzdem?} · {teil B/E/N, alt ("" = + Satz), neu ("" = weg, nur geschrieben), schreiben?} · {zurueck}"""
    z = zeile(key)
    if not z or z.get("wort"):
        return None
    ger = geruest_text(dienst, k, z)
    with _SPERRE:
        d = stand_lesen(dienst.basis, k)
        e = d["zeilen"].get(key)
        if not e or not (e.get("diktat") or "").strip():
            return None
        e = dict(e, kette=_kette(e), kuerzel=k)
        verlauf = _merken(e)
        if body.get("zurueck"):
            v = list(e.get("verlauf") or [])
            if not v:
                return None
            _paare_weg(e, [x for x in e.get("verstanden") or [] if x not in (v[-1].get("verstanden") or [])])
            for x in _STAND_FELDER:
                e.pop(x, None)
            e.update(v[-1], verlauf=v[:-1])
        else:
            if body.get("soll") in ("bleibt", "weg"):
                m = _normal_wahl(dienst, z, e, ger, str(body.get("satz") or ""), body["soll"], bool(body.get("trotzdem")))
                if m is None:
                    return None
                if m:
                    e.pop("kuerzel")
                    return e, m
            else:
                if not body.get("schreiben") and WT.befehl(str(body.get("neu") or "")) is not None:   # gesprochene Anweisung ist kein Befundsatz
                    e.pop("kuerzel")
                    return e, "Das war eine Anweisung, kein Befundsatz – der Satz ist unverändert"
                if body.get("teil") == "N" and str(body.get("alt") or "") not in [n["satz"] for n in _rechnen(dienst, z, e, ger)[3]]:
                    return None
                if body.get("teil") == "N" and not str(body.get("neu") or "").strip() and body.get("schreiben"):     # leer = fällt weg
                    if _normal_wahl(dienst, z, e, ger, str(body["alt"]), "weg", True) is None:
                        return None
                elif not _satz_aendern(e, z, key, body):
                    return None
            e["verlauf"] = verlauf
        r = _rechnen(dienst, z, e, ger)
        e.pop("kuerzel")
        e["zeit"] = _jetzt()
        if e.get("bestaetigt"):
            e["bestaetigt_zeit"] = e["zeit"]
        d["zeilen"][key] = _uebernehmen(e, r)
        _stand_schreiben(dienst.basis, k, d)
    return e, ""


def bestaetigen(basis, k, key, dienst=None):
    """Zeile bestätigen → True, False (nichts da) oder Hinweise (Liste: noch offen gelassen; nochmals bestätigen gilt)."""
    with _SPERRE:
        d = stand_lesen(basis, k)
        e = d["zeilen"].get(key)
        if not e or not (e.get("diktat") or "").strip():
            return False
        if not e.get("bestaetigt"):
            h = _unstimmig(dienst, e) if dienst is not None else []
            if h and e.get("gefragt") != h:
                e["gefragt"] = h
                _stand_schreiben(basis, k, d)
                return h
            e["bestaetigt"] = True
            e["bestaetigt_zeit"] = _jetzt()
            for p in e.get("paare") or []:
                p["bestaetigt"] = True
            _stand_schreiben(basis, k, d)
    return True


def verstehen(dienst, k, key, body):
    """Erkanntes gegen die Zeile lesen (vor der Kette bzw. vor dem Ersetzen eines Satzes) → siehe wortlaut_hoeren.verstehen."""
    z = zeile(key)
    ant = body.get("antwort")
    return WH.verstehen(z, str(body.get("diktat") or "")[:2000], [x for x in (_CACHE.get("zeilen") or {}).values()], _ks(dienst),
                        str(body.get("satz") or "")[:400], str(ant)[:4000] if ant is not None else None, kuerzel=k)


def _zahl(x):
    try:
        return max(0, min(10 ** 7, int(float(x))))
    except (TypeError, ValueError):
        return 0


# ───────────────────────────── Befund-Kette ─────────────────────────────
_SATZ = re.compile(r"(?<=[.!?])\s+(?=[A-ZÄÖÜ0-9„(])")


def _saetze_mit_pos(zeile, start):
    """Sätze einer Zeile mit Zeichen-Offsets im Gesamttext."""
    aus, pos = [], 0
    for teil in _SATZ.split(zeile):
        i = zeile.find(teil, pos)
        if teil.strip():
            aus.append((teil.strip(), start + i, start + i + len(teil)))
        pos = i + len(teil)
    return aus


def teile(text):
    """Befundtext (## Titel / ## Befund / ## Ergebnis) → {titel, befund: [(Satz, a, e)], ergebnis: [Zeilen]}."""
    aus = {"titel": [], "befund": [], "ergebnis": []}
    akt, off = None, 0
    for z in str(text or "").split("\n"):
        beginn, off = off, off + len(z) + 1
        m = re.match(r"^#{1,6}\s*(.*)$", z)
        if m:
            t = m.group(1).replace("**", "").strip().rstrip(":").lower()
            if t in ("befund", "ergebnis"):
                akt = t
            else:
                akt = "befund"
                aus["titel"].append(m.group(1).replace("**", "").strip())
            continue
        if not z.strip() or akt is None:
            continue
        if akt == "ergebnis":
            aus["ergebnis"].append(re.sub(r"^\d+\.\s+", "", z.strip()))
        else:
            aus["befund"] += _saetze_mit_pos(z, beginn)
    return aus


def auswerten(text, geruest_text, bereiche=(), als=()):
    """Ergebnis der Kette gegen das Gerüst (gleiche Untersuchung, ohne Diktat): Beschreibung = Befund-Sätze, die diktiert/
    gekoppelt markiert sind oder im Gerüst nicht vorkommen; weggefallene/geänderte Normalsätze = Gerüst-Sätze, die fehlen;
    Ergebnis-Abschnitt. als = eingeschränkte Normalsätze („Ansonsten …“) – keine Beschreibung. Ohne Gerüst (z. B. Nerven-Sono: Vorlage erst aus dem Diktat) nur die markierten Sätze."""
    t, g = teile(text), teile(geruest_text)
    gs = {s for s, _a, _e in g["befund"]}
    ts = {s for s, _a, _e in t["befund"]}
    br = [(int(a), int(e)) for a, e in bereiche or () if isinstance(a, int) and isinstance(e, int)]
    neu = [s for s, a, e in t["befund"] if s not in als and (any(a < be and ba < e for ba, be in br) or (gs and s not in gs))]
    return {"beschreibung": " ".join(neu), "b": neu, "e": t["ergebnis"],
            "ergebnis": "\n".join(t["ergebnis"]),
            "normal_weg": [s for s, _a, _e in g["befund"] if s not in ts],
            "titel": " · ".join(t["titel"])}


def abschnitt_schluessel(prompt):
    """≡ source_code/beschreibung.abschnitt_schluessel (auch für ältere Fassungen ohne die Funktion): Schlüssel nur aus
    <abschnitt> + <diktierte_saetze> – damit die bestätigte Antwort später ohne KI wieder greift."""
    import hashlib  # noqa: PLC0415
    t = prompt or ""
    a, e = t.find("<abschnitt>"), t.find("</abschnitt>")
    d1, d2 = t.find("<diktierte_saetze>"), t.find("</diktierte_saetze>")
    if a < 0 or e < a or d1 < 0 or d2 < d1:
        return ""
    return hashlib.sha256((t[a:e] + "\n" + t[d1:d2]).encode("utf-8")).hexdigest()


def _abschnitt_merken(pid, prompt):
    with _SPERRE:
        m = _CACHE.setdefault("abschnitt", {})
        if len(m) > 2000:
            m.clear()
        m[pid] = abschnitt_schluessel(prompt)


def _abschnitte(antworten):
    m = _CACHE.get("abschnitt") or {}
    return [{"schluessel": m[pid], "antwort": a} for pid, a in (antworten or {}).items()
            if isinstance(a, str) and m.get(pid)]


def _live_quelle(dienst):
    """KaiScribe-Code der live-Fassung (= in der Ordi eingespielt): versionen/<live>/_ks, sonst prog/ks."""
    m = dienst.manifest()
    live = (m or {}).get("live")
    return dienst.ks_quelle(live)


def geruest_text(dienst, k, z):
    """Gerüst (Untersuchung der Zeile, ohne Diktat) der live-Fassung, je Untersuchung + Kürzel einmal gerechnet."""
    import befund_kette as BK  # noqa: PLC0415
    quelle, _f = _live_quelle(dienst)
    leist = dict(((liste() or {}).get("leistungen") or {}).get(z.get("l") or "") or {})
    if not quelle or not leist:
        return ""
    gk = (quelle, z.get("l"), k)
    with _SPERRE:
        g = _CACHE.setdefault("geruest", {}).get(gk)
    if g is None:
        g = (BK.fassung(quelle).nur_befund([], [leist], None, kuerzel=k) or {}).get("text") or ""
        with _SPERRE:
            _CACHE["geruest"][gk] = g
    return g


def befund(dienst, k, key, diktat, antworten):
    import befund_kette as BK  # noqa: PLC0415 – lädt den KaiScribe-Code der Fassung im eigenen Prozess, ohne Ausgang
    z = zeile(key)
    if not z:
        return None
    quelle, fassung = _live_quelle(dienst)
    if not quelle:
        return {"fehler": "keine Fassung"}
    li = liste() or {}
    leist = [dict((li.get("leistungen") or {}).get(z.get("l") or "") or {})]
    if not leist[0]:
        return {"fehler": "keine Untersuchung"}
    f = BK.fassung(quelle)
    g = geruest_text(dienst, k, z)
    st = f.nur_befund([{"art": "diktat", "text": diktat}], [dict(x) for x in leist], None, kuerzel=k,
                      antworten=antworten) or {}
    aus = {"fassung": fassung, "text": st.get("text") or "", "hinweise": list(st.get("hinweise") or []),
           "prompts": [{"id": str(p.get("id") or ""), "prompt": str(p.get("prompt") or "")}
                       for p in st.get("prompts") or [] if isinstance(p, dict)],
           "untersuchung": leist[0].get("text") or ""}
    for p in aus["prompts"]:
        _abschnitt_merken(p["id"], p["prompt"])
    if aus["prompts"]:
        aus["system_beschreibung"] = "Du bist ein radiologischer Schreibassistent. Antworte nur mit JSON."
    voll = (_wr(dienst, lambda WR: WR.fuellung_text(aus["text"], g, diktat, k)) if g else None) or aus["text"]
    bereiche = [tuple(x) for k2 in ("diktiert", "gekoppelt") for x in st.get(k2) or []
                if isinstance(x, (list, tuple)) and len(x) == 2]
    aus["normal"] = (_wr(dienst, lambda WR: WR.normalsaetze(voll, g)) if g else None) or []
    aus.update(auswerten(aus["text"], g, bereiche, [n["als"] for n in aus["normal"] if n["als"]]))
    if aus["normal"]:
        aus["normal_weg"] = [n["satz"] for n in aus["normal"] if n["weg"]]
    aus["text"] = voll
    aus["fehlt"] = fehlt(z, diktat)
    return aus


# ───────────────────────────── HTTP ─────────────────────────────
# ───────────────────────────── „Alle Befunde“ + Aussprache (rg, wortlaut_texte.py) ─────────────────────────────
def befund_quelle(basis, k):
    """Bestätigte Texte und sofort gelernte Hörfehler des angemeldeten Arztes für das Übungsdiktat (None = wie bisher)."""
    if not aktiv(basis) or not liste():
        return None
    return WT.befund_quelle(_stand_pfad(basis, k), k, lambda: stand_lesen(basis, k))


def _text_regel(dienst, k, key):
    """Gewählte/umformulierte Normalsätze einer Zeile → Regel wie in georg_wortlaute.json (Diagnose-Kern + Untersuchung)."""
    z = zeile(key)

    def bauen(e):
        g = geruest_text(dienst, k, z)
        titel = next((x[3:].strip() for x in g.split("\n") if x.startswith("## ")), "")
        kern = _wr(dienst, lambda WR: (WR.titel_schluessel(titel), WR.kern_aus(z.get("sag") or "", z.get("befund") or "", z.get("struktur") or "")))
        if not titel or not kern or not kern[1]:
            return None
        w = e.get("wahl") or {}
        return {"untersuchung": kern[0], "kern": kern[1], "bleibt": list(w.get("bleibt") or []), "weg": list(w.get("weg") or []),
                "saetze": [{"teil": "N", "alt": a, "neu": n} for a, n in (e.get("nsatz") or {}).items()]}
    return bauen


def _text(dienst, k, key, body):
    regel = lambda kk, e: _text_regel(dienst, k, kk)(e)  # noqa: E731
    if body.get("was") in ("normal", "normalsatz", "passt"):
        for kk in {key, str(body.get("fuer") or key)} & set(_CACHE["zeilen"]):
            geruest_text(dienst, k, zeile(kk))                      # rechnet außerhalb der Sperre vor
    with _SPERRE_TEXT:
        d = stand_lesen(dienst.basis, k)
        neu = str(body.get("neu") or "")
        if neu and not body.get("schreiben"):                       # gesprochen: schon gelernte Aussprache gilt auch hier
            neu = WT.gelernt(WH._person(neu, k, _ks(dienst)), d)    # noqa: SLF001
        komm = body.get("was") in ("kommentar", "kommentar_weg", "vorschlag")
        m = WT.kommentar(d, key, dict(body, zeit=_jetzt())) if komm else WT.aendern(d, key, dict(body, neu=neu, zeit=_jetzt()), regel)
        if m is None:
            return None
        with _SPERRE:
            neu = stand_lesen(dienst.basis, k)
            neu["texte"] = d["texte"]
            if komm:
                neu["kommentare"] = d["kommentare"]
            _stand_schreiben(dienst.basis, k, neu)
            d = neu
    return {"text": WT.text(d, key), "meldung": m}


def eingang(dienst, k):
    """Antworten der täglichen Kommentar-Auswertung: Dateien <basis>\\wortlaut\\eingang\\<k>-*.json. Nur der Dienst schreibt sie – unter seiner
    Sperre – in die Ablage; eine gleichzeitige Eingabe des Arztes kann so nie überschrieben werden."""
    ordner = os.path.join(dienst.basis, "wortlaut", "eingang")
    try:
        namen = sorted(n for n in os.listdir(ordner) if re.match(rf"^{re.escape(k)}-[\w.-]+\.json$", n))
    except OSError:
        return 0
    n = 0
    for name in namen:
        p = os.path.join(ordner, name)
        try:
            with open(p, encoding="utf-8-sig") as f:
                j = json.load(f)
        except (OSError, ValueError):
            continue
        with _SPERRE_TEXT, _SPERRE:
            d = stand_lesen(dienst.basis, k)
            x = WT.antworten_eintragen(d, j.get("antworten"))
            if x:
                _stand_schreiben(dienst.basis, k, d)
            n += x
        os.remove(p)
    return n


def _aussprache(dienst, k, key, body):
    if body.get("entlernen"):
        with _SPERRE:
            d = stand_lesen(dienst.basis, k)
            a = WT.entlernen(d, key, body["entlernen"])
            if a:
                _stand_schreiben(dienst.basis, k, d)
    else:
        t = str(body.get("diktat") or "").strip()[:600]
        if not t:
            return None
        ks = _ks(dienst)
        feste = ((WH.lexikon(ks) and _json(os.path.join(ks, "misheard_words.json"))) or {}) if ks else {}
        regeln = [r for r in list(feste.get("rules") or []) + list(((feste.get("person") or {}).get(k) or {}).get("rules") or []) if r.get("mode") == "auto"]
        with _SPERRE:
            d = stand_lesen(dienst.basis, k)
            a = WT.lernen(d, key, t, _jetzt(), regeln, WH.lexikon(ks) if ks else frozenset(), lambda x: WH._person(x, k, ks))  # noqa: SLF001
            _stand_schreiben(dienst.basis, k, d)
    return {"aussprache": a, "geuebt": WT.geuebt(d)} if a else None


def _json(p):
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def get(h, pfad, q):
    d = h.dienst
    if not aktiv(d.basis):
        return h._json(404, {"fehler": "aus"})
    if pfad == "/wortlaut/reiter.js":
        return h._bytes(200, REITER_JS.encode("utf-8"), "application/javascript; charset=utf-8")
    if pfad.startswith("/api/wortlaut/"):
        k = h._wer()
        if not k:
            return h._json(401, {"fehler": "anmelden"})
        if pfad == "/api/wortlaut/liste":
            li = liste()
            if li is None:
                return h._json(404, {"fehler": "keine Liste"})
            d.zaehler.zaehlen(k, "wortlaut_liste")
            if WT.an(k):
                eingang(d, k)
            st = stand_lesen(d.basis, k)
            return h._json(200, {"liste": li, "stand": stand_kurz(d, k, st), "kuerzel": k, "stt_rest_s": d.zaehler.stt_rest_s(k),
                                 **({"alle": WT.fuer_browser(st)} if WT.an(k) else {})})
        return h._json(404, {"fehler": "pfad"})
    return _statisch(h, pfad)


def _statisch(h, pfad):
    rel = pfad[len("/wortlaut"):].lstrip("/") or "index.html"
    wurzel = os.path.realpath(WEB)
    voll = os.path.realpath(os.path.join(wurzel, rel))
    if not voll.startswith(wurzel + os.sep) or not os.path.isfile(voll):
        voll = os.path.join(wurzel, "index.html")
    try:
        with open(voll, "rb") as f:
            b = f.read()
    except OSError:
        return h._json(404, {"fehler": "nicht da"})
    typ = mimetypes.guess_type(voll)[0] or "application/octet-stream"
    if typ.startswith("text/") or typ in ("application/javascript", "application/json"):
        typ += "; charset=utf-8"
    return h._bytes(200, b, typ)


def post(h, pfad, body):
    d = h.dienst
    if not aktiv(d.basis):
        return h._json(404, {"fehler": "aus"})
    k = h._wer()
    if not k:
        return h._json(401, {"fehler": "anmelden"})
    if pfad == "/api/wortlaut/code":
        a = h.headers.get("Authorization") or ""
        return h._json(200, {"code": d.sitzungen.wechsel_code(a[7:])})
    key = str(body.get("key") or "")
    if not _KEY_RE.match(key) or not zeile(key):
        return h._json(400, {"fehler": "eingabe"})
    if pfad == "/api/wortlaut/befund":
        diktat = str(body.get("diktat") or "").strip()[:2000]
        ant = body.get("antworten") or {}
        if not diktat or not isinstance(ant, dict) or len(ant) > 8:
            return h._json(400, {"fehler": "eingabe"})
        antworten = {}
        for kk, vv in ant.items():
            if not re.match(r"^[0-9a-f]{64}$", str(kk)):
                return h._json(400, {"fehler": "eingabe"})
            antworten[kk] = vv[:60000] if isinstance(vv, str) else {"ohne_ki": str((vv or {}).get("ohne_ki") or "ki_fehler")[:40]} \
                if isinstance(vv, dict) else None
            if antworten[kk] is None:
                return h._json(400, {"fehler": "eingabe"})
        try:
            erg = befund(d, k, key, diktat, antworten)
        except Exception as ex:   # noqa: BLE001 – nie Inhalte ins Protokoll, nur die Art
            d.zaehler.zaehlen(k, "wortlaut_fehler")
            return h._json(500, {"fehler": "kette", "art": type(ex).__name__})
        if erg is None or erg.get("fehler"):
            return h._json(409, erg or {"fehler": "zeile"})
        d.zaehler.zaehlen(k, "wortlaut_befund")
        return h._json(200, erg)
    if pfad == "/api/wortlaut/speichern":
        e = speichern(d, k, key, body)
        if e is None:
            return h._json(400, {"fehler": "eingabe"})
        d.zaehler.zaehlen(k, "wortlaut_diktat")
        return h._json(200, {"ok": True, "versuche": len(e["versuche"]), "zeile": ansicht(d, k, key, e)})
    if pfad == "/api/wortlaut/aendern":
        r = aendern(d, k, key, body)
        if r is None:
            return h._json(409, {"fehler": "satz"})
        d.zaehler.zaehlen(k, "wortlaut_aendern")
        return h._json(200, {"ok": not r[1], "meldung": r[1], "trotzdem": bool(r[1]) and not body.get("trotzdem"), "zeile": ansicht(d, k, key, r[0])})
    if pfad == "/api/wortlaut/vorschau":
        return h._json(200, WT.vorschau(stand_lesen(d.basis, k), key, str(body.get("grad") or ""), str(body.get("seite") or ""))) if WT.an(k) \
            and not zeile(key).get("wort") else h._json(409, {"fehler": "satz"})
    if pfad in ("/api/wortlaut/text", "/api/wortlaut/aussprache"):
        r = (_text if pfad.endswith("text") else _aussprache)(d, k, key, body) if WT.an(k) else None
        if r is None:
            return h._json(409, {"fehler": "satz"})
        d.zaehler.zaehlen(k, "wortlaut_text" if pfad.endswith("text") else "wortlaut_aussprache")
        return h._json(200, r)
    if pfad == "/api/wortlaut/verstehen":
        if not str(body.get("diktat") or "").strip():
            return h._json(400, {"fehler": "eingabe"})
        return h._json(200, verstehen(d, k, key, body))
    if pfad == "/api/wortlaut/bestaetigen":
        ok = bestaetigen(d.basis, k, key, d)
        if isinstance(ok, list):
            return h._json(200, {"ok": False, "pruefen": ok})
        if ok:
            d.zaehler.zaehlen(k, "wortlaut_bestaetigt")
        return h._json(200 if ok else 409, {"ok": ok})
    return h._json(404, {"fehler": "pfad"})
