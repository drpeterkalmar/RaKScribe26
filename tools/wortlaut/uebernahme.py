"""Wortlaut-Liste → Satz-Bibliothek (wortlaut-auto-uebernahme-n1, Go Georg 12.12.2026 „ja mach mal so“).

Georg: „die ist genial aber ewig lang … glaubst du kann man das meiste in unsere Standardbefunde einpflegen und die
widersprüchlichen rausfiltern?“ – Regel (verbindlich, Brief):
  A  AUTOMATISCH (ohne Georg), nur wenn ALLES zutrifft: ≥ 10 Befunde; kein ⚠; passt zum Regel-Register / den
     Schreibweisen, nie schärfer als die Originale; nichts Neues an Aussage (kein neuer Grad, keine feste Seite – nur
     <Seite>-Platzhalter –, keine Empfehlung, keine Verneinung, die nicht in den Originalen steht); widerspricht keinem
     Normaltext/Baustein.
  B  KURZLISTE Georg: ⚠-Zeilen + Zeilen mit neuer Aussage (Grad/Seite/Empfehlung/neuer Satztyp), nach Häufigkeit,
     zuerst höchstens 50 (Blatt „Kurzliste Georg“). Rest von B bleibt im Sheet.
  C  Häufigkeit < 10: weder übernehmen noch vorlegen (Archiv im Sheet).
  D  Mammo + DEXA: nie automatisch (eigene Regeln) → nur Kurzliste, falls häufig.
  E  Rücknahme: „Satz N falsch“ → Eintrag aus (Schalter, kein Löschen) – source_code/satz_bibliothek.py.

  python3 tools/wortlaut/uebernahme.py pruefen [--neu]  # feste Regeln + KI-Gegenprüfung (Opus 5.5) → einteilung.json
  python3 tools/wortlaut/uebernahme.py bibliothek       # → satz_bibliothek.json + satz_bibliothek_tests.json (Repo)
  ~/.hermes/hermes-agent/venv/bin/python tools/wortlaut/uebernahme.py blatt   # Blätter „Kurzliste Georg“ + „Automatisch übernommen“

Daten (nur maskiert): WL_DATEN (Standard ~/cj/work/wortlaut-auto-uebernahme-n1/daten = Kopie der Jahresauswertung).
KI nur auf maskierte Einzelsätze (Sperre in ki.py), Claude (Konto A), kein Gemini.
"""
from __future__ import annotations

import collections
import difflib
import json
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HIER))
DATEN = os.environ.get("WL_DATEN", os.path.expanduser("~/cj/work/wortlaut-auto-uebernahme-n1/daten"))
os.environ.setdefault("WL_KOSTEN", os.path.join(DATEN, "kosten_uebernahme.json"))
sys.path.insert(0, HIER)
import ki  # noqa: E402
import zerlegen as Z  # noqa: E402

MIN_AUTO = 10
KURZ_MAX = 50
DATUM = "12.12.2026"
OHNE_AUTO = {"Mammo", "DEXA"}                       # D: eigene Regeln
EINZELJOB = {"Phlebo", "Schluckakt"}                # schon als eigene Satz-Bibliothek vorgelegt (#769/#767)
A = sys.argv[1:]

# ── feste Prüfungen ────────────────────────────────────────────────────────────────────────────────────────────────
SEITE_FEST = re.compile(r"(?<![<\w])(rechts|links|beidseits|beidseitig|bds\.|rechte[nrms]?|linke[nrms]?|beide[nrms]?)"
                        r"(?![\w>])", re.I)
EMPFEHLUNG = re.compile(r"empf[oe]hl|kontroll|abklärung|abzuklären|weiterführend|korrelation|\bggf\b|gegebenenfalls|"
                        r"\bMRT\b|\bCT\b|nachuntersuch|verlaufs|zuweis", re.I)
VERNEINUNG = re.compile(r"\b(kein\w*|ohne|nicht|frei von|regelrecht\w*|unauffällig\w*)\b", re.I)
GRAD_WORT = re.compile(r"\b" + Z.GRAD + r"\b", re.I)
PLATZ = re.compile(r"<[^>]+>")
KL_SATZ = re.compile(r"<K&L", re.I)
KEIN_ERGEBNIS = "kein ergebnispunkt"
# Handdurchsicht 12.12. (Job): diese Original-Schablonen sagen MEHR als der Standard (ginge verloren) → nie ersetzen
HAND_VETO = {"inzipiente costotransversalgelenksarthrosen <höhe> <höhe> <seite>",
             "ossär regelrecht integriertes implantat <zahl>", "ossär regelrecht integriertes implantat in der regio <zahl>",
             "prominentes tuberculum posterius <höhe> bilateral"}


def laden(n, leer=None):
    try:
        return json.load(open(os.path.join(DATEN, n), encoding="utf-8"))
    except (OSError, ValueError):
        return leer


def speichern(n, d):
    p = os.path.join(DATEN, n)
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    os.replace(tmp, p)


def _stamm(w):
    w = w.lower()
    for end in ("gradigen", "gradiger", "gradiges", "gradige", "gradig", "en", "er", "es", "em", "e"):
        if w.endswith(end) and len(w) - len(end) >= 4:
            return w[: -len(end)]
    return w


def _varianten_text(g):
    return " ".join(s for s, _n in (g.get("var") or []) + (g.get("var_e") or []) + (g.get("var_v") or []))


def feste_pruefung(g, v):
    """→ (klasse, grund) mit klasse ∈ auto_kandidat | kurz | archiv | bruchstueck; grund = Klartext für Georg."""
    b, e = (v.get("beschreibung") or "").strip(), (v.get("ergebnis") or "").strip()
    n = g["haeufigkeit"]
    if g["blatt"] in EINZELJOB:
        return "archiv", "schon als Satz-Bibliothek des Einzel-Jobs vorgelegt"
    if n < MIN_AUTO:
        return "archiv", f"nur {n} Befunde (< {MIN_AUTO})"
    if v.get("schwierig"):
        return "kurz", "⚠ Originale widersprüchlich bzw. KI unsicher" + (f": {v['hinweis']}" if v.get("hinweis") else "")
    if g["blatt"] in OHNE_AUTO:
        return "kurz", f"{g['blatt']}: eigene Regeln, nie automatisch"
    ohne_platz = PLATZ.sub(" ", b + " " + ("" if e.lower().startswith(KEIN_ERGEBNIS) else e))
    if KL_SATZ.search(b + e):
        return "kurz", "neue Aussage: K&L-Grad wird aus dem Grad abgeleitet"
    if (not b or b.lower().startswith("kein beschreibungssatz") or b.rstrip().endswith(":")
            or not re.search(r"[A-Za-zÄÖÜäöüß]{4,}", PLATZ.sub("", b)) or re.match(r"(?i)bitte wenden", b)
            or re.fullmatch(r"(?i)(strahl|zehe|finger)\s*<(strahl|seite)>\.?", b)):
        return "bruchstueck", "kein vollständiger Beschreibungssatz (Bruchstück/Technik)"
    if g.get("verneint"):
        return "kurz", "neue Aussage: Verneinung als eigener Satztyp"
    if EMPFEHLUNG.search(ohne_platz):
        return "kurz", "neue Aussage: Empfehlung"
    m = SEITE_FEST.search(ohne_platz)
    if m:
        return "kurz", f"neue Aussage: feste Seite („{m.group(0)}“)"
    orig = _varianten_text(g)
    orig_staemme = {_stamm(w) for w in re.findall(r"[\wäöüß]+", orig)}
    for m in GRAD_WORT.finditer(ohne_platz):
        if _stamm(m.group(0)) not in orig_staemme:
            return "kurz", f"neue Aussage: fester Grad „{m.group(0)}“ (nicht in den Originalen)"
    for m in VERNEINUNG.finditer(ohne_platz):
        if _stamm(m.group(0)) not in orig_staemme:
            return "kurz", f"neue Aussage: Verneinung „{m.group(0)}“ (nicht in den Originalen)"
    return "auto_kandidat", ""


# ── Normalsätze (Vorlagen + Bausteine) für die KI-Gegenprüfung ──────────────────────────────────────────────────────
def _normal_liste():
    out = []
    t = json.load(open(os.path.join(REPO, "templates.json"), encoding="utf-8"))
    for k, v in t.items():
        if isinstance(v, dict):
            for teil in ("body", "ergebnis"):
                for z in str(v.get(teil) or "").split("\n"):
                    for s in Z.saetze(z):
                        if len(s) > 8 and not s.startswith("#"):
                            out.append((s, v.get("display_name") or k))
    b = json.load(open(os.path.join(REPO, "ordi_bausteine.json"), encoding="utf-8")).get("bausteine", {})
    for k, v in b.items():
        for feld in ("text", "befund", "ergebnis"):
            for z in str(v.get(feld) or "").split("\n"):
                for s in Z.saetze(z):
                    if len(s) > 8:
                        out.append((s, "Baustein " + k))
    return list(dict.fromkeys(out))


def _aehnliche(text, liste, k=3):
    t = text.lower()
    w = {x for x in re.findall(r"[a-zäöüß]{5,}", t)}
    kand = [(s, q) for s, q in liste if w & set(re.findall(r"[a-zäöüß]{5,}", s.lower()))]
    sm = difflib.SequenceMatcher(None, "", t)
    bew = []
    for s, q in kand:
        sm.set_seq1(s.lower())
        if sm.real_quick_ratio() < 0.3:
            continue
        bew.append((sm.ratio(), s, q))
    bew.sort(reverse=True)
    return [(s, q) for r, s, q in bew[:k] if r >= 0.35]


def gruppe_schablonen(et, sch):
    """Gruppe → [(schablone, n Befunde, Teil B/E, Beispielsatz)] (häufigste zuerst)."""
    out = collections.defaultdict(list)
    for k, v in et.items():
        if v.get("art") == "normal":
            continue
        s = sch.get(k)
        if not s:
            continue
        key = f"{v['blatt']}|{v['struktur'].lower()}|{v['befund'].lower()}|{v['verneint']}"
        teil = "E" if s["teil"].get("E", 0) > s["teil"].get("B", 0) else "B"
        bsp = (s.get("var") or s.get("var_v") or [["", 0]])[0][0]
        out[key].append((s["sch"], len(s["ids"]), teil, bsp))
    for key in out:
        out[key].sort(key=lambda x: -x[1])
    return out


PRUEF_SYSTEM = """Du bist Radiologe der Praxis „Röntgen am Kai“ (Österreich) und prüfst Einträge für die Satz-Bibliothek
des Befund-Assistenten KaiScribe. Je Eintrag: Vorschlag (Standard-Beschreibungssatz + gekoppelter Ergebnis-Wortlaut) aus der
Jahresauswertung, die echten Original-Formulierungen der eigenen Ärzte (maskiert, mit Häufigkeit), ähnliche bestehende
Normalsätze/Bausteine und die Satz-Schablonen der Gruppe (Seite/Grad/Höhe/Zahl als Platzhalter).

Georgs Regel – „auto“: true NUR, wenn ALLES zutrifft:
1. Der Vorschlag passt zum Regel-Register/den Schreibweisen (gering/mäßig/hochgradig, KOALA/K&L, Fersensporn,
   SI-Gelenksarthrose, Enkapsulation, Tuberculum Gerdy, Fibroostose, Langform) und ist NIE schärfer/bestimmter als die
   Originale (keine Diagnose, die die Originale nicht stellen; Ergebnis nicht stärker als die Beschreibung).
2. Er bringt nichts Neues an Aussage: kein neuer/fester Grad (nur <Grad>-Platzhalter), keine feste Seite (nur <Seite>),
   keine Empfehlung, keine Verneinung oder Zusatzaussage („homogen“, „ohne fokale Läsion“ …), die nicht in den Originalen
   steht, kein neuer Satztyp.
3. Er widerspricht keinem bestehenden Normalsatz/Baustein (gleicher Sachverhalt anders benannt = Widerspruch nur, wenn
   der Inhalt sich widerspricht; reine Schreibweise ist ok) und keiner Regel.
4. Die Originale meinen dasselbe (sonst „uneinheitlich“).
Ergebnis „kein Ergebnispunkt“ ist erlaubt (physiologisch/nebensächlich), wenn das zu den Originalen passt.

Außerdem: Welche Schablonen (s1, s2 …) sagen GENAU dasselbe wie der Vorschlag, sodass man sie ohne Verlust durch den
Standard-Wortlaut ersetzen darf? Nichts darf verloren gehen (Ort/Höhe-Zusatz wie „der unteren BWS“, Anzahl, Größe,
„multiple“, Seite, Grad, Einschränkung „fraglich/V. a.“, Verneinung, Zusatzbefund) und nichts darf dazukommen. Platzhalter
<seite>/<grad>/<höhe>/<zahl>/<strahl> werden übernommen (der Standard muss dafür eine Stelle haben, außer <grad>/<seite>
fehlen im Original – dann bleiben sie leer). Beschreibungs-Schablonen (Teil B) gegen die Beschreibung, Ergebnis-
Schablonen (Teil E) gegen das Ergebnis. Im Zweifel NICHT aufnehmen.

Antworte NUR mit JSON: [{"id": 1, "auto": true, "grund": "" | "neue Aussage: Grad|Seite|Empfehlung|Verneinung|Diagnose|
Satztyp" | "schärfer als Originale" | "widerspricht Normaltext/Baustein" | "widerspricht Regel" | "uneinheitlich",
"warum": "≤ 15 Wörter, für Georg verständlich (leer wenn auto)", "gleich_b": ["s1"], "gleich_e": ["s4"]}]"""


def _ki_text(j, key, g, v, schab, normal):
    z = [f"### Eintrag {j}: {g['blatt']} · {v['struktur']} · {v['befund']}{' (verneint)' if g['verneint'] else ''} · "
         f"{g['haeufigkeit']} Befunde",
         f"Vorschlag Beschreibung: {v['beschreibung']}",
         f"Vorschlag Ergebnis: {v['ergebnis']}",
         "Originale (Beschreibung): " + " | ".join(f"{n}× {s}" for s, n in g.get("var") or []),
         "Originale (Ergebnis): " + (" | ".join(f"{n}× {s}" for s, n in g.get("var_e") or []) or "–"),
         "Originale (Vertreter): " + (" | ".join(f"{n}× {s}" for s, n in g.get("var_v") or []) or "–")]
    if normal:
        z.append("Ähnliche Normalsätze/Bausteine: " + " | ".join(f"„{s}“ ({q})" for s, q in normal))
    z.append("Schablonen: " + " | ".join(f"s{i} [{teil}, {n}×] {s}" for i, (s, n, teil, _b) in enumerate(schab, 1)))
    return "\n".join(z)


def pruefen():
    gr, vs = laden("gruppen.json", {}), laden("vorschlaege.json", {})
    et, sch = laden("etiketten.json", {}), laden("schablonen.json", {})
    alt = {} if "--neu" in A else laden("einteilung.json", {}) or {}
    schab_alle = gruppe_schablonen(et, sch)
    normal = _normal_liste()
    out, offen = {}, []
    for key, g in gr.items():
        v = vs.get(key)
        if not v:
            continue
        kl, grund = feste_pruefung(g, v)
        out[key] = {"klasse": kl, "grund": grund, "fest": kl}
        if kl == "auto_kandidat":
            if key in alt and alt[key].get("ki"):
                out[key] = alt[key]
            else:
                offen.append(key)
    print(f"feste Prüfung: {collections.Counter(x['fest'] for x in out.values())}; KI offen {len(offen)}", flush=True)
    stapel = [offen[i:i + 8] for i in range(0, len(offen), 8)]

    def lauf(keys):
        teile, sch_map = [], {}
        for j, key in enumerate(keys, 1):
            g, v = gr[key], vs[key]
            s = [x for x in schab_alle.get(key, []) if ki.satz_ok(x[0])][:14]
            sch_map[j] = s
            nm = _aehnliche(v["beschreibung"] + " " + v["ergebnis"], normal)
            t = _ki_text(j, key, g, v, s, nm)
            if not ki.sauber(t):
                return keys, None, sch_map
            teile.append(t)
        try:
            antw = ki.json_aus(ki.llm(PRUEF_SYSTEM, "\n\n".join(teile), modell=ki.OPUS, stufe="uebernahme-pruefen",
                                      max_tokens=6000))
        except Exception as e:  # noqa: BLE001
            print("KI-Fehler", type(e).__name__, e, flush=True)
            return keys, None, sch_map
        return keys, antw, sch_map

    with ThreadPoolExecutor(3) as ex:
        for keys, antw, sch_map in ex.map(lauf, stapel):
            if antw is None:
                for key in keys:
                    out[key].update(klasse="kurz", grund="KI-Gegenprüfung nicht möglich – Georg prüfen")
                continue
            for x in antw:
                try:
                    j = int(x.get("id"))
                    key = keys[j - 1]
                except (TypeError, ValueError, IndexError):
                    continue
                s = sch_map.get(j, [])

                def _wahl(ids, teil):
                    r = []
                    for i in ids or []:
                        m = re.match(r"s(\d+)$", str(i).strip())
                        if m and 1 <= int(m.group(1)) <= len(s) and s[int(m.group(1)) - 1][2] == teil:
                            r.append(s[int(m.group(1)) - 1][0])
                    return r
                auto = bool(x.get("auto"))
                out[key].update(ki=True, klasse="auto" if auto else "kurz",
                                grund="" if auto else (str(x.get("grund") or "KI: nicht eindeutig") +
                                                       (f" – {x['warum']}" if x.get("warum") else "")),
                                gleich_b=_wahl(x.get("gleich_b"), "B"), gleich_e=_wahl(x.get("gleich_e"), "E"))
            for key in keys:
                if not out[key].get("ki"):
                    out[key].update(klasse="kurz", grund="KI-Gegenprüfung ohne Antwort – Georg prüfen")
            speichern("einteilung.json", out)
            print(f"  Stapel fertig ({ki.kosten_summe()} $)", flush=True)
    speichern("einteilung.json", out)
    c = collections.Counter(x["klasse"] for x in out.values())
    print("Einteilung:", dict(c), "Kosten", ki.kosten_summe(), "$")


# ── Satz-Bibliothek bauen ──────────────────────────────────────────────────────────────────────────────────────────
def _slots(text):
    return collections.Counter(m.lower() for m in re.findall(r"<(Seite|Grad|Höhe|Wert|Strahl)>", text))


def _sch_slots(s):
    s = re.sub(r"<(höhe|zahl|strahl)>(?:\s(?:und |sowie |bis )?<\1>)+", r"<\1>", s)    # „L3/L4 und L4/L5“ = 1 Wert
    c = collections.Counter(re.findall(r"<(seite|grad|höhe|zahl|strahl)>", s))
    c["wert"] = c.pop("zahl", 0)
    return c


def _passt(sch_s, ziel):
    """Schablone → Standard: jede Stelle des Originals braucht eine Stelle im Standard (sonst ginge etwas verloren);
    Höhe/Wert/Strahl müssen genau aufgehen (sonst bliebe eine Lücke)."""
    a, z = _sch_slots(sch_s), _slots(ziel)
    for k, n in _sch_slots(Z.schablone(PLATZ.sub(" ", ziel))).items():     # wörtliche Werte im Standard („C7“, „12.“)
        if k in ("höhe", "wert", "strahl"):
            z[k] = z.get(k, 0) + n
    if a.get("wert") and not z.get("wert") and z.get("höhe") and not a.get("höhe"):     # Zahnschema: Zahl = Höhe
        a["höhe"], a["wert"] = a.pop("wert"), 0
    for k in ("seite", "grad", "höhe", "wert", "strahl"):
        if a.get(k, 0) > z.get(k, 0):
            return False
        if k in ("höhe", "wert", "strahl") and a.get(k, 0) != z.get(k, 0):
            return False
    return True


def _beispiel(bes):
    return PLATZ.sub(lambda m: {"<Seite>": "rechts", "<Grad>": "geringe", "<Höhe>": "L4/L5", "<Wert>": "5",
                                "<Strahl>": "D II"}.get(m.group(0), ""), bes).replace("Geringe", "geringe")


def bibliothek():
    gr, vs = laden("gruppen.json", {}), laden("vorschlaege.json", {})
    ein = laden("einteilung.json", {})
    alt_bib = {}
    pfad = os.path.join(REPO, "satz_bibliothek.json")
    try:
        for e in json.load(open(pfad, encoding="utf-8")).get("eintraege", []):
            alt_bib[e["schluessel"]] = e
    except (OSError, ValueError):
        pass
    auto = [k for k, x in ein.items() if x.get("klasse") == "auto"]
    auto.sort(key=lambda k: (-gr[k]["haeufigkeit"], k))
    nr_frei = max([e["nr"] for e in alt_bib.values()] + [0]) + 1
    eintraege, tests, ausgelassen = [], [], []
    for key in auto:
        g, v, x = gr[key], vs[key], ein[key]
        bes = v["beschreibung"].strip()
        erg = v["ergebnis"].strip()
        erg = "" if erg.lower().startswith(KEIN_ERGEBNIS) else erg
        mb = [s for s in x.get("gleich_b") or [] if _passt(s, bes) and s not in HAND_VETO]
        me = [s for s in x.get("gleich_e") or [] if erg and _passt(s, erg) and s not in HAND_VETO]
        eigen = Z.schablone(_beispiel(bes))
        if not mb:
            ausgelassen.append((key, "keine gleichbedeutende Original-Schablone – nur der Standard-Satz selbst"))
        if eigen and eigen not in mb and _passt(eigen, bes):
            mb.append(eigen)
        for m in list(mb):                                  # „rechtskonvex“ ↔ „linkskonvex“ (Seite im Wort)
            for a, b_ in (("rechtskonvex", "linkskonvex"), ("linkskonvex", "rechtskonvex")):
                if a in m and m.replace(a, b_) not in mb:
                    mb.append(m.replace(a, b_))
        a = alt_bib.get(key) or {}
        nr = a.get("nr") or nr_frei
        if not a.get("nr"):
            nr_frei += 1
        e = {"nr": nr, "schluessel": key, "aktiv": a.get("aktiv", True), "region": g["blatt"], "struktur": v["struktur"],
             "befund": v["befund"], "art": g["art"], "beschreibung": bes, "ergebnis": erg,
             "muster_b": sorted(set(mb)), "muster_e": sorted(set(me)), "haeufigkeit": g["haeufigkeit"],
             "quelle": f"Wortlaut-Jahresauswertung, {g['haeufigkeit']} Befunde, auto {DATUM}"}
        if a.get("aus_grund"):
            e["aus_grund"] = a["aus_grund"]
        eintraege.append(e)
        # Soll-Fall: häufigstes echtes Original, das zu einem Muster passt (maskiert, ohne ⟦…⟧)
        orig = [s for s, _n in (g.get("var") or []) + (g.get("var_v") or []) if "⟦" not in s and ki.sauber(s)]
        beispiel = next((s for s in orig if Z.schablone(s) in mb), None)
        tests.append({"nr": nr, "eingabe": beispiel or "", "region": g["blatt"], "eigen": eigen})
    eintraege.sort(key=lambda e: e["nr"])
    for k, e in alt_bib.items():                     # nie löschen: frühere Einträge bleiben (ggf. aus)
        if k not in {x["schluessel"] for x in eintraege}:
            e = dict(e, aktiv=False, aus_grund=e.get("aus_grund") or "nicht mehr in der Auswertung")
            eintraege.append(e)
    doku = ("Satz-Bibliothek KaiScribe (wortlaut-auto-uebernahme-n1, Go Georg 12.12.2026 „ja mach mal so“). Je Eintrag "
            "Standard-Beschreibungssatz + gekoppelter Ergebnis-Wortlaut (\"\" = kein Ergebnispunkt) mit Region/Struktur/"
            "Befund. Automatisch übernommen nur, was Georgs Regel A erfüllt (≥ 10 Befunde, kein ⚠, nichts Neues an Aussage, "
            "nie schärfer, kein Widerspruch zu Normaltext/Baustein; Mammo/DEXA nie). muster_b/muster_e = Satz-Schablonen "
            "(tools/wortlaut/zerlegen.schablone) der eigenen Original-Formulierungen, die GENAU dasselbe sagen – nur sie "
            "werden ersetzt. Platzhalter <Seite>/<Grad>/<Höhe>/<Wert>/<Strahl> nur aus dem Originalsatz (nie geraten). "
            "Genutzt von nur_befund (Senf-/Vorbefund-Übernahme, Ergebnis-Kopplung) über source_code/satz_bibliothek.py. "
            "Rücknahme: \"aktiv\": false (+ aus_grund) bzw. Sprachbefehl/Meldung „Satz N falsch“ → Schalter-Datei; nie löschen. "
            "Neu erzeugen: python3 tools/wortlaut/uebernahme.py bibliothek (Nummern bleiben).")
    alt = json.load(open(pfad, encoding="utf-8")) if os.path.isfile(pfad) else {}
    bleibt = {k: v for k, v in alt.items() if k.startswith("klassifikationen")}   # Georgs Lehrbuch: nie überschreiben
    with open(pfad, "w", encoding="utf-8") as f:
        json.dump({"_doc": doku, "version": DATUM, "regionen": [[n, p] for n, p in Z.REGIONEN], "eintraege": eintraege, **bleibt},
                  f, ensure_ascii=False, indent=1)
    # Soll je Eintrag (von Hand durchgesehen, s. Bericht): Original → Standard + gekoppeltes Ergebnis
    sys.path.insert(0, os.path.join(REPO, "source_code"))
    import satz_bibliothek as SB  # noqa: PLC0415
    SB._CACHE.clear()
    soll = []
    for t in tests:
        e = next(x for x in eintraege if x["nr"] == t["nr"])
        ein = t["eingabe"] or _beispiel(e["beschreibung"])
        r = SB.treffer(ein, "B", region=t["region"])
        soll.append({"nr": t["nr"], "region": t["region"], "eingabe": ein, "soll": r["text"] if r else None,
                     "soll_ergebnis": (r["ergebnis"] if r else None)})
    with open(os.path.join(REPO, "satz_bibliothek_tests.json"), "w", encoding="utf-8") as f:
        json.dump({"_doc": "Je Eintrag der Satz-Bibliothek ein Soll-Fall (wortlaut-auto-uebernahme-n1): echtes Original "
                           "(maskiert, häufigste passende Formulierung) → Standard-Beschreibung + gekoppeltes Ergebnis "
                           "(\"\" = kein Ergebnispunkt). Von Hand geprüft; Test: tests/offline/test_satz_bibliothek.py.",
                   "faelle": soll}, f, ensure_ascii=False, indent=1)
    speichern("bibliothek_tests_roh.json", tests)
    speichern("bibliothek_ausgelassen.json", ausgelassen)
    print(f"Bibliothek: {len(eintraege)} Einträge (ausgelassen {len(ausgelassen)}), "
          f"Regionen {collections.Counter(e['region'] for e in eintraege).most_common()}")


# ── Sheet: „Kurzliste Georg“ + „Automatisch übernommen“ ─────────────────────────────────────────────────────────────
def kurzliste():
    """→ (zeilen_kurz (max 50), alle_b) nach Häufigkeit; Spalten wie bisher + „Warum vorgelegt“."""
    gr, vs, ein = laden("gruppen.json", {}), laden("vorschlaege.json", {}), laden("einteilung.json", {})
    import blatt as BL  # noqa: PLC0415
    b = [k for k, x in ein.items() if x.get("klasse") == "kurz"]
    b.sort(key=lambda k: -gr[k]["haeufigkeit"])
    zeilen = []
    for i, k in enumerate(b, 1):
        g, v = gr[k], vs[k]
        zeilen.append([i, g["blatt"], v["struktur"], v["befund"] + (" (verneint)" if g["verneint"] else ""),
                       v["grad_seite"], v["beschreibung"], v["ergebnis"], g["haeufigkeit"], BL._vertreter(g),
                       BL._varianten(g), "", "", (("⚠ " if v.get("schwierig") else "") + (v.get("hinweis") or "")).strip(),
                       ein[k]["grund"]])
    return zeilen[:KURZ_MAX], zeilen


def blatt():
    os.environ["WL_DATEN"] = DATEN
    import blatt as BL  # noqa: PLC0415
    G = BL.G
    meta = laden("sheet.json", {})
    sid = meta["id"]
    sh = G.build_service("sheets", "v4")
    kurz, alle_b = kurzliste()
    bib = json.load(open(os.path.join(REPO, "satz_bibliothek.json"), encoding="utf-8"))["eintraege"]
    kopf_k = BL.KOPF + ["Warum vorgelegt"]
    kopf_a = ["Satz-Nr", "Region", "Struktur", "Befund", "Standard-Beschreibung", "Ergebnis (gekoppelt)", "Häufigkeit",
              "aktiv", "Quelle", "Georg: falsch? (dann „Satz N falsch“)", "Kommentar"]
    tabs = {"Kurzliste Georg": kopf_k, "Automatisch übernommen": kopf_a}
    info = sh.spreadsheets().get(spreadsheetId=sid, fields="sheets.properties").execute()
    vorhanden = {x["properties"]["title"]: x["properties"]["sheetId"] for x in info["sheets"]}
    neu = [t for t in tabs if t not in vorhanden]
    if neu:
        r = sh.spreadsheets().batchUpdate(spreadsheetId=sid, body={"requests": [
            {"addSheet": {"properties": {"title": t, "index": 1 + i}}} for i, t in enumerate(neu)]}).execute()
        for rep in r["replies"]:
            pr = rep["addSheet"]["properties"]
            vorhanden[pr["title"]] = pr["sheetId"]
    # Georgs Eingaben behalten
    alt = {}
    for t in tabs:
        if t in neu:
            continue
        werte = sh.spreadsheets().values().get(spreadsheetId=sid, range=f"'{t}'!A1:N1000").execute().get("values", [])
        for w in werte[1:]:
            w = w + [""] * 14
            if t == "Kurzliste Georg" and (w[10] or w[11]):
                alt[f"K|{w[1]}|{w[2]}|{w[3]}"] = (w[10], w[11])
            elif t == "Automatisch übernommen" and (w[9] or w[10]):
                alt[f"A|{w[0]}"] = (w[9], w[10])
    for z in kurz:
        if f"K|{z[1]}|{z[2]}|{z[3]}" in alt:
            z[10], z[11] = alt[f"K|{z[1]}|{z[2]}|{z[3]}"]
    za = []
    for e in sorted(bib, key=lambda e: e["nr"]):
        z = [e["nr"], e["region"], e["struktur"], e["befund"], e["beschreibung"], e["ergebnis"] or "kein Ergebnispunkt",
             e["haeufigkeit"], "ja" if e.get("aktiv", True) else f"aus ({e.get('aus_grund') or ''})", e["quelle"], "", ""]
        if f"A|{e['nr']}" in alt:
            z[9], z[10] = alt[f"A|{e['nr']}"]
        za.append(z)
    daten = [{"range": "'Kurzliste Georg'!A1", "values": [kopf_k] + kurz},
             {"range": "'Automatisch übernommen'!A1", "values": [kopf_a] + za}]
    for t in tabs:
        sh.spreadsheets().values().clear(spreadsheetId=sid, range=f"'{t}'!A1:Z3000").execute()
    sh.spreadsheets().values().batchUpdate(spreadsheetId=sid, body={"valueInputOption": "RAW", "data": daten}).execute()
    fmt = BL._format(vorhanden["Kurzliste Georg"], len(kurz) + 1, BL.BREITE + [260], georg_spalte=10)
    fmt += BL._format(vorhanden["Automatisch übernommen"], len(za) + 1,
                      [60, 110, 150, 170, 330, 260, 80, 70, 260, 150, 220], georg_spalte=9)
    # Spalte „falsch?“ nur ja/leer
    for r in fmt:
        dv = r.get("setDataValidation")
        if dv and dv["range"]["sheetId"] == vorhanden["Automatisch übernommen"]:
            dv["rule"]["condition"]["values"] = [{"userEnteredValue": "falsch"}]
    fmt += [{"updateSheetProperties": {"properties": {"sheetId": vorhanden["Kurzliste Georg"], "index": 1}, "fields": "index"}},
            {"updateSheetProperties": {"properties": {"sheetId": vorhanden["Automatisch übernommen"], "index": 2},
                                       "fields": "index"}}]
    sh.spreadsheets().batchUpdate(spreadsheetId=sid, body={"requests": fmt}).execute()
    # Erklärung: zwei Zeilen ergänzen (am Ende, nichts überschreiben)
    werte = sh.spreadsheets().values().get(spreadsheetId=sid, range="'Erklärung'!A1:B200").execute().get("values", [])
    if not any(w and w[0] == "Kurzliste Georg" for w in werte):
        zus = [[""], ["Kurzliste Georg", f"Neu {DATUM} (Georg „ja mach mal so“): nur die Zeilen, die du ansehen musst – "
                      f"widersprüchliche (⚠) und solche mit neuer Aussage (Grad/Seite/Empfehlung/neuer Satztyp), nach "
                      f"Häufigkeit, höchstens {KURZ_MAX}. Spalte „Warum vorgelegt“ sagt den Grund."],
               ["Automatisch übernommen", "Eindeutige häufige Zeilen (≥ 10 Befunde, kein ⚠, nichts Neues) sind ohne dich in "
                "die Satz-Bibliothek gekommen. Ist einer falsch: „Satz N falsch“ diktieren oder melden (N = Satz-Nr) – der "
                "Eintrag wird ausgeschaltet, nicht gelöscht."],
               ["Seltene Zeilen", "Zeilen mit weniger als 10 Befunden werden weder übernommen noch vorgelegt (bleiben als "
                "Archiv in den Regionsblättern)."]]
        sh.spreadsheets().values().update(spreadsheetId=sid, range=f"'Erklärung'!A{len(werte) + 1}",
                                          valueInputOption="RAW", body={"values": zus}).execute()
    print(json.dumps({"url": meta.get("url"), "kurzliste": len(kurz), "kurz_gesamt": len(alle_b), "auto": len(za)},
                     ensure_ascii=False))


if __name__ == "__main__":
    {"pruefen": pruefen, "bibliothek": bibliothek, "blatt": blatt}[A[0] if A else "pruefen"]()
