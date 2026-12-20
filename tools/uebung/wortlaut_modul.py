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
HARTE SPERRE wie der Dienst: keine ausgehende Verbindung, kein Unterprozess (tests/offline/test_wortlaut_modul.py).
"""
from __future__ import annotations

import datetime as dt
import json
import mimetypes
import os
import re
import threading

HIER = os.path.dirname(os.path.abspath(__file__))
LISTE = os.path.join(HIER, "wortlaut_liste.json")
WEB = os.path.join(HIER, "wortlaut_web")
SCHALTER = "wortlaut_aus.txt"
MAX_VERSUCHE = 10
_KEY_RE = re.compile(r"^[^\x00-\x1f]{1,300}$")
_SPERRE = threading.Lock()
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
    return _CACHE["liste"]


def zeile(key):
    return (_CACHE.get("zeilen") or {}).get(key) if liste() else None


def _stand_pfad(basis, k):
    return os.path.join(basis, "wortlaut", f"{k}.json")


def stand_lesen(basis, k):
    try:
        with open(_stand_pfad(basis, k), encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) and isinstance(d.get("zeilen"), dict) else {"zeilen": {}}
    except (OSError, ValueError):
        return {"zeilen": {}}


def _stand_schreiben(basis, k, d):
    p = _stand_pfad(basis, k)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=0)
    os.replace(tmp, p)


def stand_kurz(d):
    """Für den Browser: je Zeile Ergebnis + bestätigt (ohne Versuchs-Liste)."""
    return {key: {x: e.get(x) for x in ("bestaetigt", "diktat", "beschreibung", "ergebnis", "normal_weg", "zeit", "hinweise")}
            | {"versuche": len(e.get("versuche") or [])} for key, e in (d.get("zeilen") or {}).items()}


def _jetzt():
    return dt.datetime.now().replace(microsecond=0).isoformat()


def speichern(basis, k, key, body):
    z = zeile(key)
    if not z:
        return None
    s = lambda x, n=4000: str(body.get(x) or "")[:n]  # noqa: E731
    with _SPERRE:
        d = stand_lesen(basis, k)
        e = d["zeilen"].get(key) or {}
        versuche = list(e.get("versuche") or [])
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
             "versuche": versuche[-MAX_VERSUCHE:]}
        d["zeilen"][key] = e
        _stand_schreiben(basis, k, d)
    return e


def bestaetigen(basis, k, key):
    with _SPERRE:
        d = stand_lesen(basis, k)
        e = d["zeilen"].get(key)
        if not e or not (e.get("diktat") or "").strip():
            return False
        if not e.get("bestaetigt"):
            e["bestaetigt"] = True
            e["bestaetigt_zeit"] = _jetzt()
            _stand_schreiben(basis, k, d)
    return True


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


def auswerten(text, geruest_text, bereiche=()):
    """Ergebnis der Kette gegen das Gerüst (gleiche Untersuchung, ohne Diktat): Beschreibung = Befund-Sätze, die diktiert/
    gekoppelt markiert sind oder im Gerüst nicht vorkommen; weggefallene/geänderte Normalsätze = Gerüst-Sätze, die fehlen;
    Ergebnis-Abschnitt. Ohne Gerüst (z. B. Nerven-Sono: Vorlage erst aus dem Diktat) nur die markierten Sätze."""
    t, g = teile(text), teile(geruest_text)
    gs = {s for s, _a, _e in g["befund"]}
    ts = {s for s, _a, _e in t["befund"]}
    br = [(int(a), int(e)) for a, e in bereiche or () if isinstance(a, int) and isinstance(e, int)]
    neu = [s for s, a, e in t["befund"] if any(a < be and ba < e for ba, be in br) or (gs and s not in gs)]
    return {"beschreibung": " ".join(neu),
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
    gk = (quelle, z.get("l"), k)
    with _SPERRE:
        g = _CACHE.setdefault("geruest", {}).get(gk)
    if g is None:
        g0 = f.nur_befund([], [dict(x) for x in leist], None, kuerzel=k) or {}
        g = g0.get("text") or ""
        with _SPERRE:
            _CACHE["geruest"][gk] = g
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
    bereiche = [tuple(x) for k2 in ("diktiert", "gekoppelt") for x in st.get(k2) or []
                if isinstance(x, (list, tuple)) and len(x) == 2]
    aus.update(auswerten(aus["text"], g, bereiche))
    return aus


# ───────────────────────────── HTTP ─────────────────────────────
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
            return h._json(200, {"liste": li, "stand": stand_kurz(stand_lesen(d.basis, k)), "kuerzel": k,
                                 "stt_rest_s": d.zaehler.stt_rest_s(k)})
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
        e = speichern(d.basis, k, key, body)
        if e is None:
            return h._json(400, {"fehler": "eingabe"})
        d.zaehler.zaehlen(k, "wortlaut_diktat")
        return h._json(200, {"ok": True, "versuche": len(e["versuche"])})
    if pfad == "/api/wortlaut/bestaetigen":
        ok = bestaetigen(d.basis, k, key)
        if ok:
            d.zaehler.zaehlen(k, "wortlaut_bestaetigt")
        return h._json(200 if ok else 409, {"ok": ok})
    return h._json(404, {"fehler": "pfad"})
