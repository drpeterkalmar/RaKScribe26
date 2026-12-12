r"""Stiller KI-Mitlauf §13, VM-Teil (kaiscribe-grundgeruest-bau-c-mitlauf, 12.12.2026) – Automaten-VM, rakauto.

Gestartet vom Mac (tools/mithoeren/lauf.py, lädt diese Datei + kern.py + stt.py + phrases.json + tok.json hoch).
Je rg-Diktat mit vidierter Endfassung (kaiscribe_lernen lernen.db: status final, stt, eol, final) ab --ab:
  1. zweiter Hördurchgang chirp_3 EU (+ phrases.json chirp_sm) über die KaiScribe-WAV in M:\Diktate – Produktionsprojekt
     rakscribe (Praxisbetrieb), Token 1 h, Datei wird sofort gelöscht. Ergebnis bleibt im Zwischenspeicher auf der VM
     (%LOCALAPPDATA%\mithoeren\hyp2.jsonl), jedes Diktat wird nur EINMAL bezahlt.
  2. kern.unterschiede(Transkript 1, Transkript 2), kern.korrekturen(EOL, final), kern.zuordnen.
  3. Ausgabe je Fall EINE Zeile „MITLAUF_FALL {json}“: anonyme kern.kennung, Tag, Dauer, chirp-$, nur die ARTEN der
     Damen-Korrekturen + Zuordnung, die Abweichungen mit maskiertem Kontext (kern.maskieren mit CAS-Namen,
     „Dr./Prof. X“, danach Restprüfung uebung_kern.rest_unsicher – unsicher → Kontext leer, geht nicht zum Lektor).
     Keine Diktatnummer, kein Name, kein Befundtext, keine Korrekturwörter der Damen.
Ändert NICHTS: lernen.db nur lesend, CAS nur SELECT (READ ONLY + ROLLBACK über spiegel.py), Befunde unberührt.
Kein Ton an Anthropic, kein Gemini.

  py -3.12 lauf_vm.py --ab 20261212 [--max-min 30] [--bis 20261231]
"""
import argparse
import array
import collections
import json
import os
import re
import sqlite3
import struct
import sys
import time
import urllib.error
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
UEBUNG_PROG = r"C:\RaK\kaiscribe_uebung\prog"
import kern  # noqa: E402
import stt  # noqa: E402  (Kopie von source_code/stt.py, liest phrases.json daneben)

DB = r"C:\RaK\kaiscribe_lernen\daten\lernen.db"
DIKTATE = "M:\\Diktate" if os.path.isdir("M:\\Diktate") else r"\\casmed\speech$\Diktate"
AUS = os.path.expandvars(r"%LOCALAPPDATA%\mithoeren")
TESTPAT = "451898"
KUERZEL = "rg"
TITEL = re.compile(r"\b(?:Dr|Prof|Prim|Doz|Mag|OA|OÄ|Dir)\.?\s+([A-ZÄÖÜ][\wäöüß\-]+)")


def wav_lesen(p):
    b = open(p, "rb").read()
    if b[:4] != b"RIFF":
        return None, 0
    i, sr, ch, data = 12, 16000, 1, None
    while i + 8 <= len(b):
        cid, n = b[i:i + 4], struct.unpack("<I", b[i + 4:i + 8])[0]
        if cid == b"fmt ":
            tag, ch, sr = struct.unpack("<HHI", b[i + 8:i + 16])
            bits = struct.unpack("<H", b[i + 22:i + 24])[0]
            if tag != 1 or bits != 16:
                return None, 0
        elif cid == b"data":
            data = b[i + 8:i + 8 + n]
        i += 8 + n + (n & 1)
    if data is None:
        return None, 0
    a = array.array("h")
    a.frombytes(data[:len(data) // 2 * 2])
    if ch == 2:
        a = a[::2]
    return a, sr


def namen_je_nr(tage):
    """CAS (nur SELECT über spiegel.py): {nr: [Name, Vorname]} und Testpatient-Nummern; None, wenn CAS nicht geht."""
    try:
        if UEBUNG_PROG not in sys.path:
            sys.path.append(UEBUNG_PROG)
        import spiegel as S  # noqa: PLC0415
        v = S.verbinden()
        if not v:
            return None, set()
        casdb, _e, frage = v
        besuche = []
        for tag in sorted(tage):
            abs_, _f = frage(S.liste_sql(casdb, tag))
            besuche += [b for b in casdb._json_zeilen(abs_.get("liste")) if re.fullmatch(r"\d{11}", str(b.get("nr") or ""))]
        pats = {}
        pids = sorted({str(b.get("pid")) for b in besuche if str(b.get("pid") or "").isdigit()})
        for i in range(0, len(pids), 200):
            abs_, _f = frage(S.patient_sql(casdb, pids[i:i + 200], None))
            for z in casdb._json_zeilen(abs_.get("patient")):
                pats[str(z.get("pid"))] = z
        namen, test = {}, set()
        for b in besuche:
            p = pats.get(str(b.get("pid")), {})
            namen[b["nr"]] = [x for x in (p.get("name"), p.get("vorname")) if x and len(str(x).strip()) >= 2]
            if str(b.get("pid") or "").lstrip("0") == TESTPAT:
                test.add(b["nr"])
        return namen, test
    except Exception as e:
        print("MITLAUF CAS-FEHLER", type(e).__name__)
        return None, set()


def rest_pruefung():
    try:
        if UEBUNG_PROG not in sys.path:
            sys.path.append(UEBUNG_PROG)
        import uebung_kern as U  # noqa: PLC0415
        return U.rest_unsicher
    except Exception:
        return lambda t, namen=(), geburtsdatum=None: "pruefung-fehlt"


def maskiert(t, namen, rest):
    zusatz = [m.group(1) for m in TITEL.finditer(t or "")]
    m = kern.maskieren(t, list(namen) + zusatz)
    return "" if rest(m, namen) else m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ab", required=True)
    ap.add_argument("--bis", default="99999999")
    ap.add_argument("--max-min", type=float, default=30.0, help="höchstens so viele NEUE Audio-Minuten je Lauf")
    a = ap.parse_args()
    os.makedirs(AUS, exist_ok=True)
    tokf = os.path.join(HIER, "tok.json")
    try:
        tok = json.load(open(tokf, encoding="utf-8"))
    finally:
        try:
            os.remove(tokf)
        except OSError:
            pass

    db = sqlite3.connect("file:" + DB + "?mode=ro", uri=True)
    faelle = [dict(zip(("nr", "stt", "eol", "final"), r)) for r in db.execute(
        "SELECT nr, stt, eol, final FROM faelle WHERE benutzer=? AND status='final' AND LENGTH(final)>0 "
        "AND LENGTH(eol)>0 AND LENGTH(stt)>0 AND nr>=? AND nr<? ORDER BY nr", (KUERZEL, a.ab, a.bis + "999"))]
    faelle = [f for f in faelle if TESTPAT not in (f["final"] or "")]
    namen, test = namen_je_nr({f["nr"][:8] for f in faelle})
    faelle = [f for f in faelle if f["nr"] not in test]
    rest = rest_pruefung()

    cache_p = os.path.join(AUS, "hyp2.jsonl")
    cache = {}
    if os.path.exists(cache_p):
        for z in open(cache_p, encoding="utf-8"):
            try:
                d = json.loads(z)
                cache[d["nr"]] = d
            except ValueError:
                continue
    token = tok.get("token", "")

    def urlopen(req, timeout=60):
        for versuch in range(5):
            try:
                return urllib.request.urlopen(req, timeout=timeout)
            except urllib.error.HTTPError as e:
                if e.code in (429, 500, 503) and versuch < 4:
                    time.sleep(6 * (versuch + 1))
                    continue
                raise
    req = lambda t_, loc, b64, sm=False: stt.chirp3_request(t_, loc, b64, urlopen=urlopen, sm=sm)  # noqa: E731

    z = collections.Counter()
    neu_s = 0.0
    for f in faelle:
        c = cache.get(f["nr"])
        if c is None:
            p = os.path.join(DIKTATE, f["nr"] + ".wav")
            if not os.path.exists(p):
                z["ohne_wav"] += 1
                continue
            au, sr = wav_lesen(p)
            if au is None or len(au) < sr:
                z["wav_unlesbar"] += 1
                continue
            dauer = len(au) / float(sr)
            if (neu_s + dauer) / 60.0 > a.max_min:
                z["deckel_aufgeschoben"] += 1
                continue
            try:
                h2 = stt.chirp3_worker(au, sr, "eu", token, request=req, sm=True)
            except Exception as e:
                code = getattr(e, "code", "")
                z["chirp_fehler_" + type(e).__name__ + str(code)] += 1
                if code in (400, 401, 403, 404):      # Zugang/Anfrage falsch → nicht weiter probieren (kostet nichts)
                    break
                neu_s += dauer                      # Netz-/Serverfehler mitten im Diktat: Stücke evtl. schon bezahlt
                continue
            neu_s += dauer
            c = {"nr": f["nr"], "hyp2": h2 or "", "dauer_s": round(dauer, 1), "zeit": time.strftime("%Y-%m-%d %H:%M")}
            with open(cache_p, "a", encoding="utf-8") as fh:   # auch leer merken: nie zweimal bezahlen
                fh.write(json.dumps(c, ensure_ascii=False) + "\n")
            cache[f["nr"]] = c
            z["neu"] += 1
        else:
            z["aus_zwischenspeicher"] += 1
        if not c.get("hyp2"):
            z["chirp_leer"] += 1
            continue
        abw = kern.unterschiede(f["stt"], c["hyp2"])
        korr = kern.korrekturen(f["eol"], f["final"])
        zu = kern.zuordnen(korr, abw)
        nm = (namen or {}).get(f["nr"])
        ohne_maske = nm is None
        z["maske_ohne_cas"] += int(ohne_maske)
        aus_abw = []
        for x in abw:
            ka = "" if ohne_maske else maskiert(x["ka"], nm, rest)
            kb = "" if ohne_maske else maskiert(x["kb"], nm, rest)
            if not (ka and kb):
                ka = kb = ""
                z["kontext_ausgeblendet"] += 1
            aus_abw.append({"art": x["art"], "ka": ka, "kb": kb})
        zeile = {"k": kern.kennung(f["nr"]), "tag": f["nr"][:8], "dauer_s": c["dauer_s"],
                 "chirp_usd": round(c["dauer_s"] / 60.0 * kern.CHIRP_USD_JE_MIN, 5),
                 "korr": [{"art": k["art"]} for k in korr], "zu": zu, "abw": aus_abw}
        print("MITLAUF_FALL " + json.dumps(zeile, ensure_ascii=False))
    print("MITLAUF_ZAEHLER " + json.dumps(dict(z, faelle=len(faelle), cas=namen is not None), ensure_ascii=False))
    print("MINUTEN_GESENDET %.2f" % (neu_s / 60.0))


if __name__ == "__main__":
    main()
