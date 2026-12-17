r"""Übungsdienst-Ablagen → Fälle für die Qualitäts-Referenz (kaiscribe-diagnose-beschreibung-n2-uebung, 17.12.2026) – NUR LESEN,
läuft auf der VM (vm_uebung.py ablage-referenz).

Je abgegebenem Übungsfall (abgaben.json des Dienstes, ohne Live-Proben) eines Übungstags im Zeitraum: Diktat (Spracherkennung,
aus <RH>_<kürzel>.html), abgegebener Text, korrigierter Text (Browser-Korrektur bzw. nachträglich in Word geändert) und die
CAS-Leistungen im Brücken-Format (daten\<tag>\roh.json, nur kurz/text/modalitaet/seite/vorlage – keine Nummern).
Diktat und Texte gehen NUR maskiert hinaus (uebung_kern.anzeige_maske mit Namen/Geburtsdatum des Falls; bleibt danach ein
Name/Geburtsdatum/lange Nummer/E-Mail erkennbar → Fall weggelassen). Ausgabe je Fall eine Zeile „ABLAGE {json}“, am Ende
„ABLAGE_ZAEHLER {json}“.

  py -3.12 -X utf8 ablage_referenz.py --basis C:\RaK\kaiscribe_uebung [--von 20261001] [--bis 20261130] [--ohne-dateien]
Quelle: abgaben.json UND die Ablage-Ordner X:\KaiScribe-Übung\<tag>\<kürzel>\<RH>_<kürzel>[_n].html (abgaben.json kennt nicht
alle Abgaben; „_Probe“ und Probe-Korrekturen zählen nicht).
"""
from __future__ import annotations

import argparse
import html
import json
import os
import re
import sys

LEIST_FELDER = ("kurz", "text", "appc", "modalitaet", "seite", "vorlage", "ohne_vorlage", "bekannt")
_DIKTAT = re.compile(r"<h2>Diktat \(Spracherkennung\)</h2><pre>(.*?)</pre>", re.S)
_ABGEGEBEN = re.compile(r"<h2>Übung \(abgegeben\)</h2><pre>(.*?)</pre>", re.S)
_DATEI = re.compile(r"^(RH\d{1,4})_(kp|rg)(_\d+)?\.html$")
X_ABLAGE = "X:\\KaiScribe-Übung"


def abgaben_aus_ablage(wurzeln, bekannt):
    """Abgaben, die nur als Datei in der Ablage liegen (abgaben.json kennt nicht alle) → wie abgaben.json-Einträge.
    Ordner „_Probe“ und Dateien, die abgaben.json als Probe führt, zählen nicht."""
    aus = []
    for w in wurzeln:
        if not os.path.isdir(w):
            continue
        for tag in sorted(os.listdir(w)):
            if not re.fullmatch(r"\d{8}", tag):
                continue
            for k in ("kp", "rg"):
                d = os.path.join(w, tag, k)
                if not os.path.isdir(d):
                    continue
                for n in sorted(os.listdir(d)):
                    m = _DATEI.match(n)
                    if not m or m.group(2) != k:
                        continue
                    docx = os.path.join(d, n[:-5] + ".docx")
                    if os.path.normcase(docx) in bekannt:
                        continue
                    try:
                        with open(os.path.join(d, n), encoding="utf-8") as f:
                            mm = _ABGEGEBEN.search(f.read())
                    except OSError:
                        mm = None
                    aus.append({"k": k, "tag": tag, "id": m.group(1), "datei": docx, "quelle_datei": True,
                                "befund": html.unescape(mm.group(1)).strip() if mm else ""})
    return aus


def diktat_aus_html(roh):
    m = _DIKTAT.search(roh or "")
    return html.unescape(m.group(1)).strip() if m else ""


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--basis", default=r"C:\RaK\kaiscribe_uebung")
    ap.add_argument("--von", default="20261001")
    ap.add_argument("--bis", default="20261130")
    ap.add_argument("--ohne-dateien", action="store_true", help="nur abgaben.json (ohne Ablage-Ordner)")
    a = ap.parse_args(argv)
    sys.path.insert(0, os.path.join(a.basis, "prog"))
    import uebung_kern as K  # noqa: PLC0415
    if not (K.TAG_RE.match(a.von) and K.TAG_RE.match(a.bis)):
        sys.exit("--von/--bis JJJJMMTT")
    try:
        with open(os.path.join(a.basis, "abgaben.json"), encoding="utf-8") as f:
            abgaben = json.load(f)
    except (OSError, ValueError):
        abgaben = []
    liste = abgaben if isinstance(abgaben, list) else []
    bekannt = {os.path.normcase(str(x.get("datei") or "")) for x in liste if isinstance(x, dict)}
    nur_datei = [] if a.ohne_dateien else abgaben_aus_ablage([X_ABLAGE, os.path.join(a.basis, "ablage")], bekannt)
    abgaben = liste + nur_datei
    z = {"nur_in_ablage": len(nur_datei), "abgaben": 0, "im_zeitraum": 0, "probe": 0, "ohne_diktat": 0, "ohne_roh": 0,
         "maske_unsicher": 0, "faelle": 0, "korrigiert": 0, "tage": {}}
    roh_cache = {}
    for ab in abgaben:
        z["abgaben"] += 1
        try:
            k, tag, rh, befund, datei = ab["k"], str(ab["tag"]), str(ab["id"]), ab.get("befund") or "", ab["datei"]
        except (KeyError, TypeError):
            continue
        if not (K.TAG_RE.match(tag) and a.von <= tag <= a.bis) or k not in K.KUERZEL or not K.FALL_RE.match(rh):
            continue
        z["im_zeitraum"] += 1
        if ab.get("probe"):
            z["probe"] += 1
            continue
        stamm = datei[:-5] if datei.endswith(".docx") else datei
        try:
            with open(stamm + ".html", encoding="utf-8") as f:
                diktat = diktat_aus_html(f.read())
        except OSError:
            diktat = ""
        if not diktat:
            z["ohne_diktat"] += 1
            continue
        if tag not in roh_cache:
            try:
                with open(os.path.join(a.basis, "daten", tag, "roh.json"), encoding="utf-8") as f:
                    roh_cache[tag] = {str(r.get("id")): r for r in json.load(f).get("faelle") or [] if isinstance(r, dict)}
            except (OSError, ValueError):
                roh_cache[tag] = None
        r = (roh_cache[tag] or {}).get(rh)
        if not r or not r.get("leistungen"):
            z["ohne_roh"] += 1
            continue
        namen, geb = [x for x in r.get("namen") or [] if x], r.get("geb")
        korr, quelle = None, ""
        kj = K.korrektur_lesen(stamm + ".korrektur.json")
        if kj and kj.get("probe"):                     # Live-Probe eines Jobs (nur als Datei bekannt) zählt nicht
            z["probe"] += 1
            continue
        if kj and kj.get("korrigiert") is not None and not kj.get("probe"):
            korr, quelle = kj["korrigiert"], "browser"
        else:
            try:
                with open(datei, "rb") as f:
                    w = K.docx_befund(f.read())
                if w.strip() and not K.text_gleich(w, befund):
                    korr, quelle = w, "word"
            except Exception:  # noqa: BLE001
                pass
        texte = {"diktat": diktat, "abgegeben": befund, "korrigiert": korr}
        anon, unsicher = {}, False
        for n, t in texte.items():
            if t is None:
                anon[n] = None
                continue
            m = K.anzeige_maske(t, namen, geb)
            if K.rest_unsicher(m, namen, geb):
                unsicher = True
                break
            anon[n] = m
        if unsicher:
            z["maske_unsicher"] += 1
            continue
        leist = [{f: l.get(f) for f in LEIST_FELDER} for l in r["leistungen"] if isinstance(l, dict)]
        stamm_name = os.path.basename(stamm)
        fall = {"id": f"{tag}-{stamm_name}", "tag": tag, "rh": rh, "kuerzel": k, "version": ab.get("version") or "",
                "leistungen": leist, "diktat": anon["diktat"], "abgegeben": anon["abgegeben"],
                "korrigiert": anon["korrigiert"], "korrektur_quelle": quelle}
        print("ABLAGE " + json.dumps(fall, ensure_ascii=True))   # \u-Escapes: die VM-Konsole verliert Umlaute
        z["faelle"] += 1
        z["korrigiert"] += korr is not None
        z["tage"][tag] = z["tage"].get(tag, 0) + 1
    print("ABLAGE_ZAEHLER " + json.dumps(z, ensure_ascii=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
