r"""KaiScribe-Übung: Korrekturen einsammeln (kaiscribe-uebung-n2, 30.11.2026) – NUR LESEN, läuft auf der VM.

Je abgegebenem Fall: abgegeben (KaiScribe) → korrigiert (Arzt), aus der Browser-Korrektur (<RH>_<kürzel>.korrektur.json)
und aus einer nachträglich in Word geänderten <RH>_<kürzel>.docx der Ablage. Anonym: Tag, RH, Kürzel, KaiScribe-Version der Abgabe, Quelle,
Wort-Diff. „Korrektur speichern“ ohne Textänderung erscheint als Quelle „markiert“ (kaiscribe-rh76-n1: Georg
markiert den Fall, der Hinweis kommt per Sprachnachricht über Hermes).
Diese Liste ist die Quelle für Regel-Vorschläge – Wortlaute gehen nur über das Regel-Register mit Test live, nie
automatisch. Probe-Einträge (Live-Proben des Jobs) zählen nicht (außer --mit-probe).

  py -3.12 -X utf8 korrekturen.py [--basis C:\RaK\kaiscribe_uebung] [--seit JJJJMMTT] [--json] [--mit-probe]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import uebung_kern as K  # noqa: E402


def abgaben_lesen(basis):
    try:
        with open(os.path.join(basis, "abgaben.json"), encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, list) else []
    except (OSError, ValueError):
        return []


def als_text(liste):
    zeilen = [f"KORREKTUREN {len(liste)}"]
    for x in liste:
        z = x["zahlen"]
        zeilen.append(f"KORREKTUR {x['tag']} {x['rh']} {x['kuerzel']} v{x.get('version', '?')} {x['quelle']} Fassungen={x['fassungen']} "
                      f"entfernt={z['fehlt']} neu={z['neu']} gleich={z['gleich']}")
        if x["quelle"] == "markiert":
            zeilen.append("  (Text unverändert gespeichert – Fall markiert, Hinweis kommt per Sprachnachricht)")
        alt = []
        for op, t in x["diff"]:
            if op == "=":
                if alt:
                    zeilen.append("  " + " | ".join(alt))
                    alt = []
                continue
            alt.append(("- " if op == "-" else "+ ") + t.replace("\n", " ⏎ ")[:300])
        if alt:
            zeilen.append("  " + " | ".join(alt))
    return "\n".join(zeilen)


# ── kaiscribe-normalsatz-raus-allgemein-n1 (Georg 19.12.2026, Regel 4 „Lernen“) ─────────────────────────────────────────
# Löscht der Arzt in einer gespeicherten Übungs-Korrektur einen Normalsatz, ist das ein Kandidat „Diagnose ↔ gelöschter
# Normalsatz“ für die Widerspruchsregeln (nur_befund_regeln.json → normalsatz_widerspruch). Gesammelt und abends mit der
# Tagesliste gemeldet (tagesliste_vorbefund.py); ins Regel-Register erst nach Bestätigung (nie automatisch).
_NS_NORMAL = re.compile(r"(?<![\wäöüß])(?:unauffällig\w*|regelrecht\w*|normal\w*|ordnungsgemäß\w*|altersentsprechend\w*|"
                        r"o\.\s?b\.|glatt\w*|scharf\w*|intakt\w*|kein\w*|ohne|frei|normweit|konkrementfrei)(?![\wäöüß])", re.I)
_NS_PATHO = re.compile(r"arthros|fraktur|zyste|knoten|erguss|osteophyt|sklerose|steatos|konkrement|verkalk|tendin|stenos|"
                       r"plaque|thromb|lipom|hämangiom|erosi|fibroost|sporn|skolio|osteochondr|spondyl|vergrößert|verbreitert|"
                       r"verschmälert|hypertroph|aneurysma|insuffizien", re.I)
_NS_SATZ = re.compile(r"(?<=[.!?])\s+(?=[A-ZÄÖÜ])")


def _ns_saetze(text):
    """Befund-/Ergebnissätze eines Übungstexts (ohne Überschriften/Prüfzeilen/Nummern)."""
    bef, erg, teil = [], [], None
    for z in (text or "").split("\n"):
        zs = z.strip()
        if zs.lower().startswith("## ergebnis"):
            teil = "e"
            continue
        if zs.startswith("##"):
            teil = "b" if zs.lower().startswith("## befund") else teil
            continue
        if not zs or zs.startswith("⚠"):
            continue
        zs = re.sub(r"^\d+\.\s+", "", zs)
        (erg if teil == "e" else bef).extend(x.strip() for x in _NS_SATZ.split(zs) if x.strip())
    return bef, erg


def ist_normalsatz(satz):
    s = re.sub(r"^[A-ZÄÖÜ][\wäöüß -]{1,30}:\s*", "", satz or "")
    if not _NS_NORMAL.search(s):
        return False
    rest = re.sub(r"(?<![\wäöüß])(?:kein\w*|ohne)\s+[^.,;]*|[\wäöüß]+frei\b", "", s, flags=re.I)   # „konkrementfrei“
    return not _NS_PATHO.search(rest)


def normalsatz_kandidaten(liste):
    """liste = korrekturen_sammeln(…, mit_text=True) → [{tag, rh, kuerzel, geloescht, diagnosen}] je gelöschtem
    Normalsatz (Satz im abgegebenen Befundteil, im korrigierten Text nicht mehr da, Normalaussage ohne Pathologie)."""
    def n(x):
        return re.sub(r"\W+", " ", (x or "").lower()).strip()
    aus = []
    for x in liste:
        if "abgegeben" not in x or x.get("quelle") == "markiert":
            continue
        ab_b, _ab_e = _ns_saetze(x["abgegeben"])
        ko_b, ko_e = _ns_saetze(x["korrigiert"])
        ko_alle = " | ".join(n(s) for s in ko_b + ko_e)
        diagnosen = [s for s in ko_e if not ist_normalsatz(s)] or [s for s in ko_b if _NS_PATHO.search(s)][:3]
        for s in ab_b:
            if ist_normalsatz(s) and n(s) and n(s) not in ko_alle and diagnosen:
                aus.append({"tag": x["tag"], "rh": x["rh"], "kuerzel": x["kuerzel"], "geloescht": s,
                            "diagnosen": diagnosen[:3]})
    return aus


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--basis", default=r"C:\RaK\kaiscribe_uebung")
    ap.add_argument("--seit", default=None)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--mit-probe", action="store_true")
    ap.add_argument("--normalsatz", action="store_true", help="nur Kandidaten „Diagnose ↔ gelöschter Normalsatz“")
    a = ap.parse_args(argv)
    if a.seit and not K.TAG_RE.match(a.seit):
        sys.exit("--seit JJJJMMTT")
    if a.normalsatz:
        k = normalsatz_kandidaten(K.korrekturen_sammeln(abgaben_lesen(a.basis), seit=a.seit, mit_probe=a.mit_probe,
                                                        mit_text=True))
        print(json.dumps(k, ensure_ascii=False) if a.json else "\n".join(
            f"NORMALSATZ {x['tag']} {x['rh']} {x['kuerzel']}: „{x['geloescht']}“ ↔ {' / '.join(x['diagnosen'])}" for x in k)
            or "NORMALSATZ keine", flush=True)
        return 0
    liste = K.korrekturen_sammeln(abgaben_lesen(a.basis), seit=a.seit, mit_probe=a.mit_probe)
    print(json.dumps(liste, ensure_ascii=False) if a.json else als_text(liste), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
