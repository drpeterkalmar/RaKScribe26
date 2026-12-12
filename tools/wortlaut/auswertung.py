"""Wortlaut-Jahresauswertung (wortlaut-jahresauswertung-n1, Go Georg 12.12.2026 „Liste starten“) – Stufen 2–5.

  python3 tools/wortlaut/auswertung.py lokal               # Zerlegen + Schablonen zählen (ohne KI)
  python3 tools/wortlaut/auswertung.py etiketten [--blatt X] # KI: Struktur/Befund/Art je häufiger Schablone
  python3 tools/wortlaut/auswertung.py gruppen               # lokal: Gruppen je Blatt
  python3 tools/wortlaut/auswertung.py vorschlag [--blatt X] # KI: Standard-Beschreibung + Ergebnis je Gruppe
  python3 tools/wortlaut/auswertung.py woerter               # Wörter-Liste (lokal + KI-Auswahl)

Daten (nur maskiert) unter ~/cj/work/wortlaut-jahresauswertung-n1/daten. Nichts davon wirkt auf KaiScribe.
"""
from __future__ import annotations

import collections
import glob
import json
import os
import re
import sys
import threading
from concurrent.futures import ThreadPoolExecutor

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import ki  # noqa: E402
import zerlegen as Z  # noqa: E402

DATEN = os.environ.get("WL_DATEN", os.path.expanduser("~/cj/work/wortlaut-jahresauswertung-n1/daten"))
MIN_ETIKETT = int(os.environ.get("WL_MIN_ETIKETT", "2"))   # Schablone in ≥ 2 Befunden → KI-Etikett
MIN_ZEILE = int(os.environ.get("WL_MIN_ZEILE", "5"))       # Gruppe in ≥ 5 Befunden → Zeile in der Liste
A = sys.argv[1:]
NUR_BLATT = A[A.index("--blatt") + 1] if "--blatt" in A else None


def pfad(n):
    return os.path.join(DATEN, n)


def laden(n, leer=None):
    try:
        return json.load(open(pfad(n), encoding="utf-8"))
    except (OSError, ValueError):
        return leer


LOCK = threading.RLock()


def speichern(n, d):
    with LOCK:
        tmp = pfad(n) + ".tmp"
        json.dump(d, open(tmp, "w", encoding="utf-8"), ensure_ascii=False)
        os.replace(tmp, pfad(n))


# ── Stufe lokal ────────────────────────────────────────────────────────────────────────────────────────────────────
def lokal():
    dateien = sorted(glob.glob(pfad("aus/*.jsonl")))
    S, st = Z.zerlegen(dateien)
    sch = {}
    briefe_blatt = collections.defaultdict(set)
    for s in S:
        k = s["blatt"] + "|" + s["sch"]
        e = sch.get(k)
        if e is None:
            e = sch[k] = {"blatt": s["blatt"], "sch": s["sch"], "normal": s["normal"], "n": 0, "ids": set(),
                          "teil": collections.Counter(), "var": collections.Counter(), "var_v": collections.Counter(),
                          "vertr": collections.Counter(), "titel": collections.Counter()}
        e["n"] += 1
        e["ids"].add(s["id"])
        e["teil"][s["teil"]] += 1
        e["titel"][s["titel"]] += 1
        if s["vertreter"]:
            e["vertr"][s["kz"]] += 1
            e["var_v"][s["satz"]] += 1
        else:
            e["var"][s["satz"]] += 1
        briefe_blatt[s["blatt"]].add(s["id"])
    out = {}
    for k, e in sch.items():
        out[k] = {"blatt": e["blatt"], "sch": e["sch"], "normal": e["normal"], "n": e["n"], "ids": sorted(e["ids"]),
                  "teil": dict(e["teil"]), "var": e["var"].most_common(8), "var_v": e["var_v"].most_common(4),
                  "vertr": dict(e["vertr"]), "titel": e["titel"].most_common(3)}
    speichern("schablonen.json", out)
    stat = {"befunde": st["befunde"], "stamm": st["stamm"], "vertreter": st["vertreter"], "saetze": len(S),
            "blatt": {}}
    for b, ids in briefe_blatt.items():
        ss = [s for s in S if s["blatt"] == b]
        stat["blatt"][b] = {"befunde": len(ids), "saetze": len(ss), "normal": sum(x["normal"] for x in ss),
                            "schablonen": sum(1 for e in out.values() if e["blatt"] == b)}
    speichern("statistik.json", stat)
    print(json.dumps({k: v for k, v in stat.items() if k != "blatt"}, ensure_ascii=False))
    for b, v in sorted(stat["blatt"].items(), key=lambda x: -x[1]["befunde"]):
        print(f"  {b:22s} Befunde {v['befunde']:6d}  Sätze {v['saetze']:7d}  normal {v['normal']:6d}  Schablonen {v['schablonen']}")


# ── Stufe etiketten (KI) ───────────────────────────────────────────────────────────────────────────────────────────
ETIKETT_SYSTEM = """Du ordnest Sätze aus radiologischen Befunden (Deutsch, Österreich, Praxis „Röntgen am Kai“) für eine
Wortlaut-Bibliothek. Patientendaten sind maskiert (⟦…⟧). Je Satz bestimmst du:
- "struktur": anatomische Struktur, kurz und kanonisch (z. B. "Kniegelenk femorotibial", "Bandscheibenfach",
  "Facettengelenke", "AC-Gelenk", "Supraspinatussehne", "Calcaneus", "Lunge", "Leber"). Bei Allgemeinem: "allgemein".
- "befund": der Befund als kurzer kanonischer Fachbegriff (Substantiv), z. B. "Gonarthrose", "Osteochondrose",
  "Fersensporn", "Enthesiopathie", "Tendinosis calcarea", "Fraktur", "Steatosis hepatis", "Pleuraerguss",
  "Normalbefund", "Gefäßverkalkung", "Voruntersuchungsvergleich", "Empfehlung", "Technik". Grad, Seite, Höhe und
  Messwerte gehören NICHT in Struktur/Befund (die sind Platzhalter). Gleiches Krankheitsbild = gleiche Bezeichnung.
- "art": "patho" (krankhafter oder ergebnisrelevanter Befund, auch Zustand nach OP/Implantat), "neben" (physiologische
  Variante, Nebensächliches, Technik/Aufnahmehinweis, Vergleich, Empfehlung, Messwert ohne Wertung),
  "normal" (beschreibt Normalbefund/Ausschluss, z. B. "Keine Fraktur.", "Regelrechte Stellung.").
- "verneint": true, wenn der Befund ausdrücklich verneint/ausgeschlossen wird.
Benutze vorhandene Bezeichnungen aus der Liste VORHANDEN, wenn sie passen (gleiche Schreibweise).
Antworte NUR mit JSON: [{"id": 1, "struktur": "...", "befund": "...", "art": "patho|neben|normal", "verneint": false}]"""


def etiketten():
    sch = laden("schablonen.json")
    et = laden("etiketten.json", {})
    blaetter = collections.defaultdict(list)
    for k, e in sch.items():
        if e["normal"] or len(e["ids"]) < MIN_ETIKETT or k in et:
            continue
        if NUR_BLATT and e["blatt"] != NUR_BLATT:
            continue
        if e["blatt"] in ("Phlebo", "Schluckakt"):
            continue           # Einzel-Jobs #769/#767 haben die Bibliothek schon – nicht doppelt
        blaetter[e["blatt"]].append(k)

    def blatt_lauf(b):
        ks = sorted(blaetter[b], key=lambda k: -len(sch[k]["ids"]))
        n_neu = 0
        for i in range(0, len(ks), 60):
            teil = ks[i:i + 60]
            vorh = collections.Counter()
            with LOCK:
                et_kopie = list(et.items())
            for k2, v in et_kopie:
                if v.get("blatt") == b and v.get("art") != "normal":
                    vorh[f"{v['struktur']} | {v['befund']}"] += len(sch.get(k2, {}).get("ids", []))
            liste = "\n".join(x for x, _ in vorh.most_common(250)) or "(noch keine)"
            zeilen, ids = [], {}
            for j, k in enumerate(teil, 1):
                e = sch[k]
                satz = (e["var"] or e["var_v"])[0][0]
                if not ki.satz_ok(satz):
                    continue
                ids[j] = k
                teil_be = "Ergebnis" if e["teil"].get("E", 0) > e["teil"].get("B", 0) else "Beschreibung"
                zeilen.append(f"{j}. [{teil_be}] {satz}")
            if not zeilen:
                continue
            prompt = (f"Region/Blatt: {b}\n\nVORHANDEN (Struktur | Befund):\n{liste}\n\nSÄTZE:\n" + "\n".join(zeilen))
            try:
                res = ki.json_aus(ki.llm(ETIKETT_SYSTEM, prompt, stufe="etiketten", max_tokens=12000))
            except Exception as ex:  # noqa: BLE001
                print(f"  {b} Stapel {i}: Fehler {type(ex).__name__} {str(ex)[:120]}", flush=True)
                continue
            for x in res:
                try:
                    k = ids[int(x["id"])]
                except (KeyError, ValueError, TypeError):
                    continue
                et[k] = {"blatt": b, "struktur": str(x.get("struktur") or "allgemein").strip(),
                         "befund": str(x.get("befund") or "?").strip(), "art": str(x.get("art") or "patho"),
                         "verneint": bool(x.get("verneint"))}
                n_neu += 1
            speichern("etiketten.json", et)
            print(f"  {b}: {min(i + 60, len(ks))}/{len(ks)} (≈{ki.kosten_summe()} $)", flush=True)
        return b, n_neu

    with ThreadPoolExecutor(max_workers=3) as ex:
        for b, n in ex.map(blatt_lauf, sorted(blaetter, key=lambda b: -len(blaetter[b]))):
            print(f"FERTIG {b}: {n} Etiketten", flush=True)


# ── Stufe gruppen (lokal) ──────────────────────────────────────────────────────────────────────────────────────────
def _schluessel(v):
    return (v["blatt"], v["struktur"].lower(), v["befund"].lower(), v["verneint"])


def gruppen():
    sch = laden("schablonen.json")
    et = laden("etiketten.json", {})
    g = {}
    for k, v in et.items():
        if v["art"] == "normal" or k not in sch:
            continue
        key = "|".join(map(str, _schluessel(v)))
        e = g.setdefault(key, {"blatt": v["blatt"], "struktur": v["struktur"], "befund": v["befund"],
                               "verneint": v["verneint"], "art": collections.Counter(), "ids": set(),
                               "var": collections.Counter(), "var_e": collections.Counter(),
                               "var_v": collections.Counter(), "vertr": collections.Counter(), "seite": 0, "grad": 0,
                               "n_b": 0, "n_e": 0, "schablonen": 0})
        s = sch[k]
        e["art"][v["art"]] += len(s["ids"])
        e["ids"].update(s["ids"])
        e["schablonen"] += 1
        ist_e = s["teil"].get("E", 0) > s["teil"].get("B", 0)
        e["n_e" if ist_e else "n_b"] += s["n"]
        for satz, n in s["var"]:
            (e["var_e"] if ist_e else e["var"])[satz] += n
        for satz, n in s["var_v"]:
            e["var_v"][satz] += n
        for kz, n in s["vertr"].items():
            e["vertr"][kz] += n
        e["seite"] += s["n"] if "<seite>" in s["sch"] else 0
        e["grad"] += s["n"] if "<grad>" in s["sch"] else 0
    out = {}
    for key, e in g.items():
        n = len(e["ids"])
        if n < MIN_ZEILE:
            continue
        out[key] = {"blatt": e["blatt"], "struktur": e["struktur"], "befund": e["befund"], "verneint": e["verneint"],
                    "art": e["art"].most_common(1)[0][0], "haeufigkeit": n, "n_b": e["n_b"], "n_e": e["n_e"],
                    "var": e["var"].most_common(8), "var_e": e["var_e"].most_common(5), "var_v": e["var_v"].most_common(3),
                    "vertr": dict(e["vertr"]), "seite": e["seite"], "grad": e["grad"], "schablonen": e["schablonen"]}
    speichern("gruppen.json", out)
    c = collections.Counter(v["blatt"] for v in out.values())
    print("Gruppen je Blatt:", c.most_common())


# ── Stufe vorschlag (KI) ───────────────────────────────────────────────────────────────────────────────────────────
VORSCHLAG_SYSTEM = """Du bist Radiologe in der Praxis „Röntgen am Kai“ (Österreich) und erstellst eine Wortlaut-Bibliothek
für den Befund-Assistenten KaiScribe. Je Gruppe bekommst du die häufigsten echten Formulierungen der eigenen Ärzte
(maskiert, mit Häufigkeit) aus einem Jahr. Schlage EINEN Standard-Beschreibungssatz und den passenden Ergebnis-Wortlaut vor.
Regeln (verbindlich, freigegeben):
- Wortlaut der Praxis bevorzugen (häufigste Formulierung der Stammärzte kp/rg), nur glätten. NIE schärfer oder
  bestimmter als die Originale (kein erfundener Grad, keine erfundene Diagnose; „Bild wie bei …“ statt Diagnose bei
  „vereinbar mit“). Beschreibung = Morphologie, Ergebnis = Diagnose.
- Seite, Grad, Höhe, Strahl, Messwerte nur als Platzhalter, wenn sie in den Originalen variieren: <Seite>, <Grad>,
  <Höhe> (z. B. L4/L5), <Strahl> (Finger/Zehe römisch I–V), <Wert>. Grad-Adjektive: gering/geringgradig, mäßig/
  mäßiggradig, hochgradig (KOALA/K&L: gering = Grad 2, mäßig = Grad 3, hochgradig = Grad 4).
- Arthrose mit feststehendem Grad im Ergebnis: „<Grad> Gonarthrose <Seite> (Arthrose Grad X nach Kellgren & Lawrence).“
  K&L-Sätze im Befund: Grad 2 „Geringe Osteophytenbildung mit geringer Gelenksspaltverschmälerung und geringer
  Randzuschärfung.“, Grad 3 „Mäßiggradige Gelenksspaltverschmälerung mit multiplen Osteophyten und subchondraler
  Sklerosierung.“, Grad 4 „Aufgehobener Gelenksspalt mit ausgeprägter subchondraler Sklerosierung, Zystenbildung und
  ausgeprägten Osteophyten.“ Knie: femorotibial und femoropatellar getrennt; Kompartiment nennen statt „betont“.
  An der Wirbelsäule nie K&L. Variiert der Grad in den Originalen, steht <Grad> in Beschreibung UND Ergebnis; bei
  Arthrose mit variablem Grad: Beschreibung „<K&L-Satz zum Grad>“, Ergebnis „<Grad> Gonarthrose <Seite>
  (Arthrose Grad <K&L> nach Kellgren & Lawrence).“ – nie einen festen Grad wählen, der nicht in allen Originalen steht.
  Paarige Regionen (Knie, Hüfte, Schulter, Hand, Fuß …): im Ergebnis <Seite>.
- Schreibweisen: „Fersensporn“, „SI-Gelenksarthrose“ (nie ISG-Arthrose), „Enkapsulation“, „Tuberculum Gerdy“,
  „Fibroostose“ (nie Fibrosierung), Erguss nie „degenerativ“, „Konkrement“, „TVT“ (nie DVT), „Th12“, „50%ige“,
  „trochantär“, MCP = Finger / MTP = Zehe, Finger/Zehen römisch, „loco typico“, „Aerobilie“, „Non-ossifying Fibroma (NOF)“,
  „P.M.“, Pleuraerguss nie als Zwerchfellhochstand, Osteochondrose + Diskopathie in einem Satz, angrenzende Segmente
  zusammenfassen, Frakturen ohne Graduierung, RA/SpA „Zeichen einer …“, Stauung „Grad I/II“, Ellbogen-Tendinose lateral
  Extensoren / medial Flexoren, Enthesiopathie im Befund „<Grad> kortikale Unregelmäßigkeiten und vermehrte Sklerosierung
  am <Ort>.“ und im Ergebnis „<Grad> Enthesiopathie am <Ort> <Seite>.“, Gelenkerguss „Geringer Gelenkerguss.“,
  CSA nie ins Ergebnis, Nerv unauffällig „Unauffälliger Befund am N. <Name> <Seite>.“, „unverändert zur Voruntersuchung“
  ist eigener 1. Ergebnispunkt.
- Ergebnis-Wortlaut als Satz mit Großbuchstabe und Punkt (ohne Nummer). Im Ergebnis kein „altersentsprechend/unauffällig“
  außer beim Normalbefund. Physiologische Varianten, Nebensächliches, Technik, Messwert ohne Wertung, Vergleich →
  "ergebnis": "kein Ergebnispunkt". Verneinte Befunde → meist "kein Ergebnispunkt".
- Gehören Gruppen inhaltlich zusammen (Fraktur + Dislokation), trotzdem nur diese Gruppe beantworten.
- "schwierig": true, wenn die Originale sich widersprechen oder du unsicher bist.
Antworte NUR mit JSON: [{"id": 1, "struktur": "...", "befund": "...", "grad_seite": "<Grad>, <Seite> | <Seite> | –",
"beschreibung": "...", "ergebnis": "... | kein Ergebnispunkt", "schwierig": false, "hinweis": "≤ 15 Wörter oder leer"}]"""


def _gruppe_text(j, e):
    zeilen = [f"{j}. Struktur: {e['struktur']} · Befund: {e['befund']}{' (verneint)' if e['verneint'] else ''} · "
              f"in {e['haeufigkeit']} Befunden · Platzhalter-Anteil Seite {e['seite']}, Grad {e['grad']}"]
    for satz, n in e["var"][:6]:
        if ki.satz_ok(satz):
            zeilen.append(f"   Beschreibung {n}×: {satz}")
    for satz, n in e["var_e"][:4]:
        if ki.satz_ok(satz):
            zeilen.append(f"   Ergebnis {n}×: {satz}")
    for satz, n in e["var_v"][:2]:
        if ki.satz_ok(satz):
            zeilen.append(f"   (Vertreter) {n}×: {satz}")
    return "\n".join(zeilen)


def vorschlag():
    gr = laden("gruppen.json")
    vs = laden("vorschlaege.json", {})
    blaetter = collections.defaultdict(list)
    for k, e in gr.items():
        if k in vs or (NUR_BLATT and e["blatt"] != NUR_BLATT):
            continue
        blaetter[e["blatt"]].append(k)

    def lauf(b, modell=ki.SONNET, stapel=12, schluessel=None):
        ks = sorted(schluessel or blaetter[b], key=lambda k: -gr[k]["haeufigkeit"])
        for i in range(0, len(ks), stapel):
            teil = ks[i:i + stapel]
            ids = {j: k for j, k in enumerate(teil, 1)}
            prompt = f"Region/Blatt: {b}\n\nGRUPPEN:\n\n" + "\n\n".join(_gruppe_text(j, gr[k]) for j, k in ids.items())
            try:
                res = ki.json_aus(ki.llm(VORSCHLAG_SYSTEM, prompt, modell=modell, stufe="vorschlag", max_tokens=12000))
            except Exception as ex:  # noqa: BLE001
                print(f"  {b} Stapel {i}: Fehler {type(ex).__name__} {str(ex)[:120]}", flush=True)
                continue
            for x in res:
                try:
                    k = ids[int(x["id"])]
                except (KeyError, ValueError, TypeError):
                    continue
                vs[k] = {"struktur": x.get("struktur") or gr[k]["struktur"], "befund": x.get("befund") or gr[k]["befund"],
                         "grad_seite": x.get("grad_seite") or "–", "beschreibung": x.get("beschreibung") or "",
                         "ergebnis": x.get("ergebnis") or "", "schwierig": bool(x.get("schwierig")),
                         "hinweis": x.get("hinweis") or "", "modell": modell}
            speichern("vorschlaege.json", vs)
            print(f"  {b}: {min(i + stapel, len(ks))}/{len(ks)} (≈{ki.kosten_summe()} $)", flush=True)
        return b

    with ThreadPoolExecutor(max_workers=3) as ex:
        for b in ex.map(lauf, sorted(blaetter, key=lambda b: -len(blaetter[b]))):
            print(f"FERTIG {b}", flush=True)
    # schwierige Gruppen (häufigste zuerst, höchstens 60) mit Opus nachschärfen
    if "--opus" in A:
        schwer = [k for k, v in vs.items() if v.get("schwierig") and v.get("modell") != ki.OPUS
                  and (not NUR_BLATT or gr[k]["blatt"] == NUR_BLATT)]
        schwer = sorted(schwer, key=lambda k: -gr[k]["haeufigkeit"])[:60]
        nach_b = collections.defaultdict(list)
        for k in schwer:
            nach_b[gr[k]["blatt"]].append(k)
        for b, ks in nach_b.items():
            lauf(b, modell=ki.OPUS, stapel=8, schluessel=ks)

# ── Stufe woerter ──────────────────────────────────────────────────────────────────────────────────────────────────
WOERTER_SYSTEM = """Du prüfst seltene Wörter/Fachbegriffe aus einem Jahr radiologischer Befunde (Praxis „Röntgen am Kai“, Österreich)
für eine Wortlaut-Bibliothek. Georg (Radiologe): „Manchmal sind es einzelne Worte die gut klingen.“ Gesucht sind
präzise, gut klingende Fachbegriffe oder Formulierungen, die selten benutzt werden, aber in die Bibliothek passen
(KEINE Tippfehler, keine Abkürzungs-Verstümmelungen, keine Namen/Orte, keine Alltagswörter, keine reinen Schreibvarianten
eines häufigeren Wortes). Je Kandidat: "nehmen": true/false, "art": "Fachbegriff" | "Formulierung" | "Schreibvariante" |
"Tippfehler" | "sonstiges", "standard": übliche Schreibweise (falls abweichend, sonst leer), "kommentar": ≤ 12 Wörter.
Antworte NUR mit JSON: [{"id": 1, "nehmen": true, "art": "...", "standard": "", "kommentar": "..."}]"""


def woerter():
    sch = laden("schablonen.json")
    de = set()
    try:
        de = {z.split()[0].lower() for z in open(pfad("ref/de_50k.txt"), encoding="utf-8") if z.strip()}
    except OSError:
        pass
    bekannt = set()
    for f in ("templates.json", "ordi_bausteine.json", "phrases.json", "misheard_words.json", "radiology_prompt.txt"):
        try:
            bekannt |= {w.lower() for w in re.findall(r"[A-Za-zÄÖÜäöüß][A-Za-zÄÖÜäöüß\-]{3,}", open(os.path.join(Z.REPO, f), encoding="utf-8").read())}
        except OSError:
            pass
    df = collections.defaultdict(set)
    df_v = collections.defaultdict(set)
    blatt = collections.defaultdict(collections.Counter)
    beispiel = {}
    for e in sch.values():
        if e["normal"]:
            continue
        for satz, n in e["var"] + e["var_v"]:
            for w in set(re.findall(r"[A-Za-zÄÖÜäöüß][A-Za-zÄÖÜäöüß\-]{6,}", satz)):
                lw = w.lower()
                if lw in de or lw in bekannt:
                    continue
                df[lw].update(e["ids"][:50])
                blatt[lw][e["blatt"]] += n
                if (satz, n) in e["var_v"]:
                    df_v[lw].update(e["ids"][:50])
                if lw not in beispiel or n > beispiel[lw][1]:
                    beispiel[lw] = (satz, n, w)
    kand = [w for w, ids in df.items() if 2 <= len(ids) <= 25 and ki.satz_ok(beispiel[w][0])]
    kand.sort(key=lambda w: -len(df[w]))
    kand = kand[:900]
    ww = laden("woerter.json", {})
    offen = [w for w in kand if w not in ww]
    for i in range(0, len(offen), 90):
        teil = offen[i:i + 90]
        ids = {j: w for j, w in enumerate(teil, 1)}
        prompt = "KANDIDATEN (Wort · in N Befunden · Beispiel maskiert):\n" + "\n".join(
            f"{j}. {beispiel[w][2]} · {len(df[w])} · {beispiel[w][0][:220]}" for j, w in ids.items())
        try:
            res = ki.json_aus(ki.llm(WOERTER_SYSTEM, prompt, stufe="woerter", max_tokens=12000))
        except Exception as ex:  # noqa: BLE001
            print(f"  Wörter {i}: Fehler {type(ex).__name__} {str(ex)[:120]}", flush=True)
            continue
        for x in res:
            try:
                w = ids[int(x["id"])]
            except (KeyError, ValueError, TypeError):
                continue
            ww[w] = {"wort": beispiel[w][2], "n": len(df[w]), "vertreter": len(df_v[w]),
                     "blatt": blatt[w].most_common(1)[0][0], "beispiel": beispiel[w][0], "nehmen": bool(x.get("nehmen")),
                     "art": x.get("art") or "", "standard": x.get("standard") or "", "kommentar": x.get("kommentar") or ""}
        speichern("woerter.json", ww)
        print(f"  Wörter {min(i + 90, len(offen))}/{len(offen)} (≈{ki.kosten_summe()} $)", flush=True)


if __name__ == "__main__":
    os.makedirs(DATEN, exist_ok=True)
    stufe = A[0] if A else ""
    {"lokal": lokal, "etiketten": etiketten, "gruppen": gruppen, "vorschlag": vorschlag, "woerter": woerter}.get(stufe, lambda: print(__doc__))()
