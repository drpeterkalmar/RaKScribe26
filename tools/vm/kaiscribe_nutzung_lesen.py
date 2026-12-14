"""KaiScribe-Nutzung lesen (kaiscribe-sonnet-n3-beleg, 17.11.2026) — läuft auf der Automaten-VM als rakauto (X: nur lesen).

  py -3.12 kaiscribe_nutzung_lesen.py [--tage JJJJ-MM-TT,…] [--ordner X:\\KaiScribe\\Daten]

Ordner (kaiscribe-umzug-n2, 21.11.2026): Standard X:\\KaiScribe\\Daten; fehlt der, Rückfall auf X:\\RaKScribe\\Daten
(wie source_code/umzug.x_pfad). Gelesen werden <Ordner>\\laeufe und <Ordner>\\nutzung.
Gibt nur Zähler aus, nie Befundtext, Nr oder Benutzer:
  LAUF <tag> rechner=<PC> modell=<…> kaiscribe=<Version> maske=<ja|nein> anzahl=<n> von=<HH:MM> bis=<HH:MM>
  NUTZUNG <monat> <PC> <tag> befunde=… anthropic=… gemini=… rueckfall=… usd=… chirp_s=… stream_s=… gruende=<Kat:n;…>
          ohne_ki=… zweitversuch=… verworfen=… tok_in=… tok_cache_lesen=… tok_cache_1h=… tok_cache_5m=… tok_out=…
          cache_treffer=… cache_neu=… cache_ohne=…   (kosten-je-befund-n1, 25.11.2026: Token aus usage, nur Zahlen)
  LEKTOR <monat> <PC> <tag> aufrufe=… usd=… uebernommen=… befunde_korrigiert=… pruefzeilen=… ausfall=… zu_spaet=…
          deckel=… normal=… tok_in=… tok_cache_lesen=… tok_cache_schreiben=… tok_out=…   (kaiscribe-lektor-einbau-n1,
          26.11.2026: Rolle lektor, Opus 5.5 über Konto A, getrennt von den KaiScribe-Befund-Aufrufen; nur wenn gezählt)
  TAGESBERICHT <tag> (danach die Datei wörtlich, je Zeile mit „| “ davor; sie enthält nur Zahlen/Kategorien)
  ORDNER <gelesener Ordner>
  WARNDATEI <monat> ja|nein
  NUTZUNG_LESEN=fertig
"""
import argparse
import datetime
import glob
import json
import os
import re
import sys

ORDNER_NEU = "X:\\KaiScribe\\Daten"
ORDNER_ALT = "X:\\RaKScribe\\Daten"

SICHER = re.compile(r"[^\w./() +-]")


def s(x, n=60):
    return SICHER.sub("_", str(x if x is not None else ""))[:n] or "-"


def _json(pfad):
    try:
        with open(pfad, encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return None


def laeufe(ordner, tage):
    """Lauf-Dateien <Nr>_<JJJJMMTT-HHMMSS>.json → Zähler je (tag, rechner, modell, kaiscribe, maske)."""
    z, kaputt = {}, 0
    muster = {t.replace("-", ""): t for t in tage}
    for pfad in glob.glob(os.path.join(ordner, "*.json")):
        m = re.search(r"_(\d{8})-(\d{2})(\d{2})\d{2}(?:-\d+)?\.json$", os.path.basename(pfad))
        if not m or m.group(1) not in muster:
            continue
        d = _json(pfad)
        if d is None:
            kaputt += 1
            continue
        k = (muster[m.group(1)], s(d.get("rechner")), s(d.get("modell")), s(d.get("kaiscribe"), 20),
             "ja" if d.get("maske") else "nein")
        e = z.setdefault(k, {"n": 0, "von": "99:99", "bis": "00:00"})
        hm = "%s:%s" % (m.group(2), m.group(3))
        e["n"] += 1
        e["von"], e["bis"] = min(e["von"], hm), max(e["bis"], hm)
    for k in sorted(z):
        e = z[k]
        print("LAUF %s rechner=%s modell=%s kaiscribe=%s maske=%s anzahl=%d von=%s bis=%s"
              % (k[0], k[1], k[2], k[3], k[4], e["n"], e["von"], e["bis"]))
    print("LAUF_KAPUTT %d" % kaputt)


def _n(d, k):
    try:
        return int(d.get(k, 0) or 0)
    except (TypeError, ValueError, AttributeError):
        return 0


def nutzung(ordner, tage):
    for monat in sorted({t[:7] for t in tage}):
        for pfad in sorted(glob.glob(os.path.join(ordner, "%s_*.json" % monat))):
            d = _json(pfad) or {}
            pc = s(d.get("pc") or os.path.basename(pfad)[8:-5])
            for tag, td in sorted((d.get("tage") or {}).items()):
                ki = td.get("ki") or {}
                gr = ";".join("%s:%s" % (s(g), int(n or 0)) for g, n in sorted((td.get("rueckfall_grund") or {}).items()))
                tk, ca = td.get("token") or {}, td.get("cache") or {}
                print("NUTZUNG %s %s %s befunde=%s anthropic=%s gemini=%s rueckfall=%s usd=%.4f chirp_s=%.1f stream_s=%.1f gruende=%s"
                      " ohne_ki=%d zweitversuch=%d verworfen=%d tok_in=%d tok_cache_lesen=%d tok_cache_1h=%d tok_cache_5m=%d"
                      " tok_out=%d cache_treffer=%d cache_neu=%d cache_ohne=%d"
                      % (monat, pc, s(tag, 10), int(td.get("befunde", 0) or 0), int(ki.get("anthropic", 0) or 0),
                         int(ki.get("gemini", 0) or 0), int(ki.get("rueckfall", 0) or 0),
                         float(td.get("anthropic_usd", 0) or 0), float((td.get("stt_s") or {}).get("chirp", 0) or 0),
                         float((td.get("stt_s") or {}).get("streaming", 0) or 0), gr or "-",
                         _n(ki, "ohne_ki"), _n(ki, "zweitversuch"), _n(ki, "verworfen"), _n(tk, "input"),
                         _n(tk, "cache_lesen"), _n(tk, "cache_schreiben_1h"), _n(tk, "cache_schreiben_5m"), _n(tk, "output"),
                         _n(ca, "treffer"), _n(ca, "neu"), _n(ca, "ohne")))
                for art, a in sorted((td.get("stt_aufrufe") or {}).items()):   # transcribe1-umstellung-n1
                    if isinstance(a, dict):
                        try:
                            print("ENDTEXT %s %s %s art=%s n=%d dauer_s=%.2f max_s=%.2f audio_s=%.1f fehl=%d"
                                  % (monat, pc, s(tag, 10), s(art, 12), _n(a, "n"), float(a.get("dauer_s", 0) or 0),
                                     float(a.get("max_s", 0) or 0), float(a.get("audio_s", 0) or 0), _n(a, "fehl")))
                        except (TypeError, ValueError):
                            pass
                lk = td.get("lektor") or {}
                if lk:
                    try:
                        lusd = float(lk.get("usd", 0) or 0)
                    except (TypeError, ValueError):
                        lusd = 0.0
                    print("LEKTOR %s %s %s aufrufe=%d usd=%.4f uebernommen=%d befunde_korrigiert=%d pruefzeilen=%d ausfall=%d"
                          " zu_spaet=%d deckel=%d normal=%d tok_in=%d tok_cache_lesen=%d tok_cache_schreiben=%d tok_out=%d"
                          % (monat, pc, s(tag, 10), _n(lk, "aufrufe"), lusd, _n(lk, "uebernommen"),
                             _n(lk, "befunde_korrigiert"), _n(lk, "pruefzeilen"), _n(lk, "ausfall"), _n(lk, "zu_spaet"),
                             _n(lk, "deckel"), _n(lk, "normal"), _n(lk, "token_in"), _n(lk, "token_cache_lesen"),
                             _n(lk, "token_cache_schreiben"), _n(lk, "token_out")))
        print("WARNDATEI %s %s" % (monat, "ja" if os.path.exists(os.path.join(ordner, "warnung_%s.txt" % monat)) else "nein"))
    for tag in tage:
        pfad = os.path.join(ordner, "tagesbericht_%s.txt" % tag)
        if not os.path.exists(pfad):
            print("TAGESBERICHT %s fehlt" % tag)
            continue
        print("TAGESBERICHT %s" % tag)
        with open(pfad, encoding="utf-8", errors="replace") as f:
            for zeile in f.read().splitlines()[:40]:
                print("| " + re.sub(r"\d{6,}", "<zahl>", zeile)[:300])


def standard_ordner(ist_ordner=os.path.isdir):
    """X:\\KaiScribe\\Daten, sonst X:\\RaKScribe\\Daten (Übergang), sonst der neue (→ „Ordner fehlt“)."""
    for o in (ORDNER_NEU, ORDNER_ALT):
        if ist_ordner(o):
            return o
    return ORDNER_NEU


def main(argv=None):
    ap = argparse.ArgumentParser()
    heute = datetime.date.today()
    ap.add_argument("--tage", default=",".join(str(heute - datetime.timedelta(days=i)) for i in (1, 0)))
    ap.add_argument("--ordner", default=None,
                    help="Datenordner (Standard %s, fehlt der: %s)" % (ORDNER_NEU, ORDNER_ALT))
    ap.add_argument("--ohne-laeufe", action="store_true")
    a = ap.parse_args(argv)
    tage = [t for t in a.tage.split(",") if re.match(r"^\d{4}-\d\d-\d\d$", t)]
    a.ordner = a.ordner or standard_ordner()
    if not os.path.isdir(a.ordner):
        print("NUTZUNG_LESEN=fehler GRUND=Ordner fehlt")
        return 1
    print("ORDNER %s" % re.sub(r"[\r\n]", "_", a.ordner)[:200])
    if not a.ohne_laeufe:
        laeufe(os.path.join(a.ordner, "laeufe"), tage)
    nutzung(os.path.join(a.ordner, "nutzung"), tage)
    print("NUTZUNG_LESEN=fertig")
    return 0


if __name__ == "__main__":
    sys.exit(main())
