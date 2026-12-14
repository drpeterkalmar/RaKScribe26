#!/usr/bin/env python3
r"""Spezialwortliste für Gemini Transcribe 1 bauen (kaiscribe-transcribe1-umstellung-n1, Peter 14.12.2026).

Transcribe 1 nimmt bis 1000 Begriffe (customVocabulary). EINE Quelle für KaiScribe, Kompakt und Mitlauf:
phrases.json → „transcribe1“ (die ersten 300 = gemessen beste Länge, 14.12.2026), „transcribe1_gross“ (alle 1000,
Reihenfolge = Rang), „transcribe1_fehlhoerer“ (nur Stufe 1, für die Messung „wie viele der
vorher falsch verstandenen Wörter kommen jetzt richtig“).

Stufe 1 – belegte Fehlhörer (jeweils das richtige Wort), Häufigkeit entscheidet:
  tools/transcribe1/fehlhoerer_belegt.json (Mitlauf-Wortpaare beider Erkenner, lernen.db, Lektor) + misheard_words.json
  (jede Regel ein Beleg; „auto“ vor „llm“, Jargon-Ziele wie „unauffällig“ nicht).
Stufe 2 – Fachbegriffe, bis 1000 voll sind: kuratierte chirp-Liste (85), Wirbelhöhen (C1–S1, Th statt „DH“),
  Klassifikationen, Produkt-/KI-Namen, Lokalanästhetika, Untersuchungstitel (Langform, templates.json), SpeechMagic-Liste
  (chirp_sm), dann Fachwörter aus Satz-Bibliothek (nach Häufigkeit), Standardbefunden und Regel-Register (Wörter, die
  nicht im Allerwelts-Wortschatz de_50k stehen).
Keine Patientennamen (Quellen sind Vorlagen/Regeln/namensgefilterte Paare). Dedupliziert ohne Groß/Klein.

  python3 tools/transcribe1/vokabel_bauen.py [--de50k PFAD] [--schreiben]
"""
import argparse
import collections
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[2]
MAX = 1000
MITTEL = 300
DE50K = "/mnt/daten/_cj_work/wortlaut-jahresauswertung-n1/daten/ref/de_50k.txt"

WIRBEL = ([f"C{i}" for i in range(1, 8)] + [f"Th{i}" for i in range(1, 13)] + [f"L{i}" for i in range(1, 6)]
          + ["S1", "C1/C2", "C5/C6", "C6/C7", "Th12/L1", "L3/L4", "L4/L5", "L5/S1", "HWK", "BWK", "LWK"])
KLASSEN = ["BI-RADS", "ACR", "Kellgren-Lawrence", "Kellgren und Lawrence", "Cobb-Winkel", "Garden", "Weber",
           "Weber A", "Weber B", "Weber C", "Tossy", "Rockwood", "Neer", "AO-Klassifikation", "Salter-Harris",
           "Meyerding", "Outerbridge", "Bosniak", "Graf", "Tönnis", "CE-Winkel", "LCE-Winkel",
           "Hallux valgus", "Pfannendachwinkel", "Insall-Salvati", "Hill-Sachs-Delle", "Bankart-Läsion",
           "Tendinosis calcarea", "Schmorlsche Impressionen", "Dunn-Aufnahme", "Rosenberg-Aufnahme"]
PRODUKTE = ["HIPPO", "KOALA", "LAMA", "FROG", "SQUIRREL", "PANDA", "RBfracture", "Rho", "Rho-Score", "Vara", "IB Lab"]
ANAESTHESIE = ["Xylonest", "Carbostesin", "Lidocain", "Triamcinolon", "Lederlon", "Diprophos", "Volon A"]
# Wörter aus Regel-/Code-Texten, die kein Diktat-Wortschatz sind, und Begriffe, die die Prüfung „unklarer Begriff“
# (befund_regeln.unklare_begriffe) nicht kennt (tests/offline/test_unklare_begriffe.py liest phrases.json mit)
NICHT = {"compile", "function", "templates", "geruest", "bausteine", "kuerzel", "befundtext", "segmente", "vorbefund",
         "ergebnispunkt", "gegenprobe", "patella-tilt-winkel", "rho-teil", "post-km", "opportunistisches"}
JARGON_ZIELE = {"unauffällig", "unauffälliger / unauffällig", "im übrigen unauffällig", "unauffällige"}


def _nk(p):
    return re.sub(r"\s+", " ", str(p or "")).strip()


class Liste:
    def __init__(self):
        self.aus, self.schon = [], set()

    def add(self, p):
        p = _nk(p).rstrip(":").strip()
        if len(p) < 2 or p.lower() in self.schon or p.lower() in NICHT or len(self.aus) >= MAX:
            return False
        self.schon.add(p.lower())
        self.aus.append(p)
        return True


def fehlhoerer(root=ROOT):
    """→ [(wort, zähler)] Stufe 1, sortiert nach Häufigkeit (gleich häufig: Reihenfolge der Quellen)."""
    zaehl, rang = collections.Counter(), {}
    beleg = json.loads((root / "tools" / "transcribe1" / "fehlhoerer_belegt.json").read_text(encoding="utf-8"))
    for quelle in ("mitlauf", "lernen", "lektor"):
        for w, n in (beleg.get(quelle) or {}).items():
            zaehl[_nk(w)] += int(n)
            rang.setdefault(_nk(w), len(rang))
    mh = json.loads((root / "misheard_words.json").read_text(encoding="utf-8"))
    for modus in ("auto", "llm"):
        for r in mh.get("rules", []):
            if r.get("mode") != modus or r.get("group") == "jargon":
                continue
            ziele = r.get("mean_show") if r.get("regex") else r.get("mean")
            for z in str(ziele or "").split(" / "):
                z = re.sub(r"\(.*?\)", "", z).strip()
                if not z or "$" in z or z.lower() in JARGON_ZIELE:
                    continue
                zaehl[z] += 1
                rang.setdefault(z, len(rang))
    # gleiche Wörter in anderer Schreibung zusammenzählen
    zusammen = {}
    for w, n in zaehl.items():
        k = w.lower()
        if k in zusammen:
            zusammen[k] = (zusammen[k][0], zusammen[k][1] + n)
        else:
            zusammen[k] = (w, n)
    return sorted(zusammen.values(), key=lambda x: (-x[1], rang[x[0]]))


def fachwoerter_korpus(root, de50k):
    """Fachwörter (nicht im Allerwelts-Wortschatz) aus Satz-Bibliothek (gewichtet mit „haeufigkeit“), Standardbefunden
    und Regel-Register → nach Gewicht sortiert."""
    gemein = set()
    if de50k and pathlib.Path(de50k).exists():
        for z in pathlib.Path(de50k).read_text(encoding="utf-8", errors="replace").splitlines():
            if z.strip():
                gemein.add(z.split()[0].lower())
    gew, form = collections.Counter(), {}

    def text(t, g):
        for w in re.findall(r"[A-Za-zÄÖÜäöüß][A-Za-zÄÖÜäöüß\-]{5,}", t or ""):
            w = w.strip("-")
            k = w.lower()
            if k in gemein or len(k) < 7 or w.isupper() or "kaiscribe" in k or k.startswith(("diktier", "sprachbefehl")) \
                    or re.match(r"^\w-", w):
                continue
            gew[k] += g
            form.setdefault(k, collections.Counter())[w] += 1
    sb = json.loads((root / "satz_bibliothek.json").read_text(encoding="utf-8"))
    for e in sb.get("eintraege", []):
        g = max(1, int(e.get("haeufigkeit") or 1))
        text(" ".join(str(e.get(x) or "") for x in ("befund", "beschreibung", "ergebnis", "struktur")), g)
    tp = json.loads((root / "templates.json").read_text(encoding="utf-8"))
    for v in tp.values():
        text(v.get("body", "") if isinstance(v, dict) else str(v), 20)
    rg = json.loads((root / "tests" / "regel_register" / "regeln.json").read_text(encoding="utf-8"))
    for r in rg.get("regeln", []):        # nur die Prüfwortlaute (Befundtext), nicht Titel/Quellen der Regeln
        for werte in (r.get("pruefwort") or {}).values():
            text(" ".join(werte) if isinstance(werte, list) else str(werte), 20)
    return [form[k].most_common(1)[0][0] for k, _ in gew.most_common()]


def titel(root):
    tp = json.loads((root / "templates.json").read_text(encoding="utf-8"))
    return [v.get("display_name") for v in tp.values() if isinstance(v, dict) and v.get("display_name")]


def bauen(root=ROOT, de50k=DE50K):
    ph = json.loads((root / "phrases.json").read_text(encoding="utf-8"))
    L = Liste()
    stufe1 = []
    for w, _n in fehlhoerer(root):
        if L.add(w):
            stufe1.append(w)
    for quelle in (ph["chirp"], WIRBEL, KLASSEN, PRODUKTE, ANAESTHESIE, titel(root), ph.get("chirp_sm", []),
                   fachwoerter_korpus(root, de50k)):
        for p in quelle:
            L.add(p)
    return L.aus, stufe1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--de50k", default=DE50K)
    ap.add_argument("--schreiben", action="store_true")
    a = ap.parse_args()
    liste, stufe1 = bauen(ROOT, a.de50k)
    print(f"Spezialwortliste: {len(liste)} Begriffe, davon {len(stufe1)} belegte Fehlhörer; mittel = erste {MITTEL}")
    if a.schreiben:
        p = ROOT / "phrases.json"
        ph = json.loads(p.read_text(encoding="utf-8"))
        # Messung 14.12.2026 (51 echte Diktate, Mitlauf-VM): mittel (300) WER 37,4 %, groß (1000) 37,5 %, 85er 38,5 %
        # → ins Paket (transcribe1) die ersten MITTEL; die ganze Liste bleibt für spätere Messungen (transcribe1_gross)
        ph["transcribe1"] = liste[:MITTEL]
        ph["transcribe1_gross"] = liste
        ph["transcribe1_fehlhoerer"] = stufe1
        p.write_text(json.dumps(ph, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("phrases.json geschrieben")
    return liste, stufe1


if __name__ == "__main__":
    main()
