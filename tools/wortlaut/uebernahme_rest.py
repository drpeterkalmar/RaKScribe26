"""Wortlaut-Liste Rest → Satz-Bibliothek (kaiscribe-diagnose-beschreibung-n2, Stufe 4, Georg 16.12.2026: „Werden die
definierten Regeln eingehalten, integriere die Kaiscribe Wortlaute ebenso bis auf die Kurzliste Georg.“).

Grundlage: Sheet „KaiScribe Wortlaut-Liste 12/2025–12/2026“ (gelesen nach WL_DATEN/sheet_inhalt.json) + Daten der
Jahresauswertung (gruppen/vorschlaege/etiketten/schablonen, nur maskiert). Regel 12.12.: ab 10 Befunden, nie Mammo/DEXA;
Phlebo/Schluckakt haben ihre eigene Bibliothek. AUSGENOMMEN: alle Zeilen des Blatts „Kurzliste Georg“ und die schon
übernommenen 168 („Automatisch übernommen“).
Statt „nichts Neues an Aussage“ (Regel A vom 12.12.) gilt jetzt Georgs Bedingung „Regeln eingehalten“ – feste Prüfung
(Bruchstück/Technik raus) + KI-Gegenprüfung (Claude Opus, nur maskierte Einzelsätze, kein Gemini) gegen das Regel-Register:
nie schärfer als die Originale, keine Empfehlung, Seite/Grad nur als Platzhalter, kein Widerspruch zu Normaltext/Regel.
Ersetzt werden nur Original-Schablonen, die GENAU dasselbe sagen (wie bisher). Neue Einträge bekommen fortlaufende
Nummern (bestehende bleiben unverändert), „Satz N falsch“ gilt wie gehabt.

  WL_DATEN=… python3 tools/wortlaut/uebernahme_rest.py pruefen      → einteilung_rest.json
  WL_DATEN=… python3 tools/wortlaut/uebernahme_rest.py bibliothek   → satz_bibliothek.json + satz_bibliothek_tests.json
"""
from __future__ import annotations

import collections
import json
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import uebernahme as U  # noqa: E402

ki, Z = U.ki, U.Z
REPO = U.REPO
DATUM = "17.12.2026"
_MAMMO_DEXA = re.compile(r"BI-?RADS|\bACR\b|T-?Score|Z-?Score|Mamma|Mammo|Knochendichte", re.I)
A = sys.argv[1:]

PRUEF_SYSTEM = """Du bist Radiologe der Praxis „Röntgen am Kai“ (Österreich) und prüfst Einträge für die Satz-Bibliothek
des Befund-Assistenten KaiScribe. Georg (Leiter) will alle häufigen Wortlaute der Praxis übernehmen, WENN die Regeln
eingehalten werden. Je Eintrag: Vorschlag (Standard-Beschreibungssatz + gekoppelter Ergebnis-Wortlaut), die echten
Original-Formulierungen der eigenen Ärzte (maskiert, mit Häufigkeit), ähnliche Normalsätze/Bausteine, die Satz-Schablonen
der Gruppe (Seite/Grad/Höhe/Zahl als Platzhalter).

„regeltreu“: true NUR, wenn ALLES zutrifft:
1. Schreibweisen/Regel-Register: gering/mäßig/hochgradig, K&L nur mit diktiertem Grad, SI-Gelenksarthrose, Fersensporn,
   Fibroostose (nie Fibrosierung), Langform, Th statt T, TVT nie DVT, „Sonographie“, „%ig“.
2. NIE schärfer/bestimmter als die Originale: keine Diagnose im Ergebnis, die die Originale nicht stellen; Ergebnis nicht
   stärker als die Beschreibung; „Verdacht/fraglich/angedeutet“ bleibt erhalten.
3. Keine feste Seite und kein fester Grad (nur <Seite>/<Grad>-Platzhalter), keine Empfehlung/Kontrolle, keine erfundene Zahl.
4. Kein Widerspruch zu einem Normalsatz/Baustein oder einer Regel; ein ganzer, sinnvoller Befundsatz (kein Bruchstück,
   keine Technik-/Hinweiszeile).
5. Mindestens eine Original-Schablone sagt GENAU dasselbe (sonst nützt der Eintrag nichts).
Uneinheitliche Originale sind KEIN Ausschlussgrund – es werden ohnehin nur die gleichbedeutenden Schablonen ersetzt.

Welche Schablonen (s1, s2 …) sagen GENAU dasselbe wie der Vorschlag, sodass man sie ohne Verlust ersetzen darf? Nichts darf
verloren gehen (Ort/Höhe-Zusatz, Anzahl, Größe, „multiple“, Seite, Grad, „fraglich/V. a.“, Verneinung, Zusatzbefund) und
nichts dazukommen. Teil-B-Schablonen gegen die Beschreibung, Teil-E-Schablonen gegen das Ergebnis. Im Zweifel nicht.

Antworte NUR mit JSON: [{"id": 1, "regeltreu": true, "grund": "" | "schärfer als Originale" | "Diagnose nicht belegt" |
"feste Seite/Grad" | "Empfehlung" | "widerspricht Normaltext/Regel" | "Bruchstück" | "keine gleichbedeutende Schablone",
"warum": "≤ 15 Wörter (leer wenn regeltreu)", "gleich_b": ["s1"], "gleich_e": ["s4"]}]"""


def kandidaten():
    """Sheet → Gruppen-Schlüssel der Rest-Zeilen (≥ 10, nicht Mammo/DEXA/Phlebo/Schluckakt, nicht Kurzliste, nicht schon da)."""
    S = U.laden("sheet_inhalt.json", {})
    gr, vs = U.laden("gruppen.json", {}), U.laden("vorschlaege.json", {})
    idx = {}
    for key, g in gr.items():
        v = vs.get(key)
        if v:
            idx[(g["blatt"], v["struktur"], v["befund"] + (" (verneint)" if str(g["verneint"]) == "True" else ""))] = key
    kurz = {(w[1], w[2], w[3]) for w in S["Kurzliste Georg"][1:] if len(w) > 3}
    bib = json.load(open(os.path.join(REPO, "satz_bibliothek.json"), encoding="utf-8"))["eintraege"]
    schon = {e["schluessel"] for e in bib}
    out, ausgelassen = [], collections.Counter()
    for blatt, werte in S.items():
        if blatt in ("Erklärung", "Wörter", "Kurzliste Georg", "Automatisch übernommen"):
            continue
        for w in werte[1:]:
            w = w + [""] * 14
            try:
                h = int(w[7])
            except ValueError:
                continue
            k = idx.get((w[1], w[2], w[3]))
            if h < U.MIN_AUTO:
                ausgelassen["< 10 Befunde"] += 1
            elif blatt in U.OHNE_AUTO:
                ausgelassen["Mammo/DEXA (nie)"] += 1
            elif blatt in U.EINZELJOB:
                ausgelassen["Phlebo/Schluckakt (eigene Bibliothek)"] += 1
            elif (w[1], w[2], w[3]) in kurz:
                ausgelassen["Kurzliste Georg"] += 1
            elif k is None or k in schon:
                ausgelassen["schon übernommen"] += 1
            else:
                out.append(k)
    return out, ausgelassen


def pruefen():
    gr, vs = U.laden("gruppen.json", {}), U.laden("vorschlaege.json", {})
    et, sch = U.laden("etiketten.json", {}), U.laden("schablonen.json", {})
    keys, ausgelassen = kandidaten()
    print(f"Kandidaten {len(keys)}; ausgelassen {dict(ausgelassen)}", flush=True)
    alt = U.laden("einteilung_rest.json", {}) or {}
    schab_alle = U.gruppe_schablonen(et, sch)
    normal = U._normal_liste()
    out, offen = {}, []
    for key in keys:
        g, v = gr[key], vs[key]
        b = (v.get("beschreibung") or "").strip()
        if (not b or b.lower().startswith("kein beschreibungssatz") or b.rstrip().endswith(":")
                or re.match(r"(?i)bitte wenden|anmerkung", b) or not re.search(r"[A-Za-zÄÖÜäöüß]{4,}", U.PLATZ.sub("", b))):
            out[key] = {"klasse": "nein", "grund": "Bruchstück/Technik"}
        elif U.EMPFEHLUNG.search(U.PLATZ.sub(" ", b + " " + (v.get("ergebnis") or ""))):
            out[key] = {"klasse": "nein", "grund": "Empfehlung"}
        elif key in alt and alt[key].get("ki"):
            out[key] = alt[key]
        else:
            out[key] = {"klasse": "offen"}
            offen.append(key)
    stapel = [offen[i:i + 8] for i in range(0, len(offen), 8)]
    print(f"KI-Gegenprüfung: {len(offen)} in {len(stapel)} Aufrufen", flush=True)

    def lauf(ks):
        teile, sch_map = [], {}
        for j, key in enumerate(ks, 1):
            g, v = gr[key], vs[key]
            s = [x for x in schab_alle.get(key, []) if ki.satz_ok(x[0])][:14]
            sch_map[j] = s
            t = U._ki_text(j, key, g, v, s, U._aehnliche(v["beschreibung"] + " " + v["ergebnis"], normal))
            if not ki.sauber(t):
                return ks, None, sch_map
            teile.append(t)
        try:
            antw = ki.json_aus(ki.llm(PRUEF_SYSTEM, "\n\n".join(teile), modell=ki.OPUS, stufe="uebernahme-rest",
                                      max_tokens=6000))
        except Exception as e:  # noqa: BLE001
            print("KI-Fehler", type(e).__name__, e, flush=True)
            return ks, None, sch_map
        return ks, antw, sch_map

    with ThreadPoolExecutor(3) as ex:
        for ks, antw, sch_map in ex.map(lauf, stapel):
            for x in antw or []:
                try:
                    j = int(x.get("id"))
                    key = ks[j - 1]
                except (TypeError, ValueError, IndexError):
                    continue
                s = sch_map.get(j, [])

                def _wahl(ids, teil, s=s):
                    r = []
                    for i in ids or []:
                        m = re.match(r"s(\d+)$", str(i).strip())
                        if m and 1 <= int(m.group(1)) <= len(s) and s[int(m.group(1)) - 1][2] == teil:
                            r.append(s[int(m.group(1)) - 1][0])
                    return r
                ok = bool(x.get("regeltreu"))
                out[key] = {"ki": True, "klasse": "ja" if ok else "nein",
                            "grund": "" if ok else (str(x.get("grund") or "KI: nein") + (f" – {x['warum']}" if x.get("warum") else "")),
                            "gleich_b": _wahl(x.get("gleich_b"), "B"), "gleich_e": _wahl(x.get("gleich_e"), "E")}
            for key in ks:
                if out[key].get("klasse") == "offen":
                    out[key] = {"klasse": "nein", "grund": "KI-Gegenprüfung ohne Antwort – nicht übernommen"}
            U.speichern("einteilung_rest.json", out)
            print(f"  Stapel fertig ({ki.kosten_summe()} $)", flush=True)
    U.speichern("einteilung_rest.json", out)
    print("Einteilung Rest:", dict(collections.Counter(x["klasse"] for x in out.values())), "Kosten", ki.kosten_summe(), "$")


_ERLAUBT = {"Seite", "Grad", "Höhe", "Wert", "Strahl"}
_GRAD_W = re.compile(r"^(?:gering|mäßig|mässig|mittel|hochgradig|deutlich|leicht|beginnend|klein|groß)\w*$", re.I)


def bibliothek():
    """Zwei Durchgänge: (1) Einträge bauen, Soll je Eintrag rechnen; (2) Einträge, deren Soll die Grad-Endung verbiegt
    („Geringer Digitus quintus varus“ → „Geringe …“), wieder weg – lieber weniger als ein falscher Satz."""
    pfad = os.path.join(REPO, "satz_bibliothek.json")
    tp = os.path.join(REPO, "satz_bibliothek_tests.json")
    vorher = (open(pfad, encoding="utf-8").read(), open(tp, encoding="utf-8").read())
    schlecht = _bibliothek(set())
    if schlecht:
        for p_, t_ in ((pfad, vorher[0]), (tp, vorher[1])):
            with open(p_, "w", encoding="utf-8") as f:
                f.write(t_)
        _bibliothek(set(schlecht))


def _bibliothek(weg):
    gr, vs = U.laden("gruppen.json", {}), U.laden("vorschlaege.json", {})
    ein = U.laden("einteilung_rest.json", {})
    pfad = os.path.join(REPO, "satz_bibliothek.json")
    tp = os.path.join(REPO, "satz_bibliothek_tests.json")
    B = json.load(open(pfad, encoding="utf-8"))
    alt = {e["schluessel"]: e for e in B["eintraege"]}
    nr_frei = max(e["nr"] for e in B["eintraege"]) + 1
    ja = sorted([k for k, x in ein.items() if x.get("klasse") == "ja"], key=lambda k: (-int(gr[k]["haeufigkeit"]), k))
    neu, tests, ohne = [], [], []
    for key in ja:
        if key in alt:
            continue
        g, v, x = gr[key], vs[key], ein[key]
        bes, erg = v["beschreibung"].strip(), v["ergebnis"].strip()
        erg = "" if erg.lower().startswith(U.KEIN_ERGEBNIS) else erg
        if key in weg:
            ohne.append((key, "Soll-Probe: Grad-Endung passt nicht zum Original – nicht übernommen"))
            continue
        if set(re.findall(r"<([^>]+)>", bes + erg)) - _ERLAUBT:
            ohne.append((key, "Platzhalter ohne Wert aus dem Satz (z. B. <Datum>) – nicht übernommen"))
            continue
        if "⟦" in bes + erg:            # maskierter Wert (Datum …) – würde als Platzhalter im Brief landen
            ohne.append((key, "maskierter Platzhalter ⟦…⟧ im Wortlaut – nicht übernommen"))
            continue
        if _MAMMO_DEXA.search(bes + " " + erg):     # Regel 12.12.: nie Mammo/DEXA (auch nicht über andere Blätter)
            ohne.append((key, "Mammo/DEXA-Wortlaut (BI-RADS/ACR/T-Score) – nie automatisch"))
            continue
        mb = [s for s in x.get("gleich_b") or [] if U._passt(s, bes) and s not in U.HAND_VETO]
        me = [s for s in x.get("gleich_e") or [] if erg and U._passt(s, erg) and s not in U.HAND_VETO]
        if not mb:
            ohne.append((key, "keine gleichbedeutende Original-Schablone passt (Platzhalter) – nicht übernommen"))
            continue
        eigen = Z.schablone(U._beispiel(bes))
        if eigen and eigen not in mb and U._passt(eigen, bes):
            mb.append(eigen)
        h = int(g["haeufigkeit"])
        e = {"nr": nr_frei, "schluessel": key, "aktiv": True, "region": g["blatt"], "struktur": v["struktur"],
             "befund": v["befund"], "art": g["art"], "beschreibung": bes, "ergebnis": erg,
             "muster_b": sorted(set(mb)), "muster_e": sorted(set(me)), "haeufigkeit": h,
             "quelle": f"Wortlaut-Jahresauswertung, {h} Befunde, Rest ohne Kurzliste Georg {DATUM} (Regeln geprüft)"}
        nr_frei += 1
        neu.append(e)
        var = g.get("var") or []
        var = json.loads(var.replace("'", '"')) if isinstance(var, str) else var
        orig = [s for s, _n in var if "⟦" not in s and ki.sauber(s)]
        tests.append({"nr": e["nr"], "eingabe": next((s for s in orig if Z.schablone(s) in mb), ""), "region": g["blatt"]})
    B["eintraege"] += neu
    with open(pfad, "w", encoding="utf-8") as f:
        json.dump(B, f, ensure_ascii=False, indent=1)
    sys.path.insert(0, os.path.join(REPO, "source_code"))
    import satz_bibliothek as SB  # noqa: PLC0415
    SB._CACHE.clear()
    T = json.load(open(tp, encoding="utf-8"))
    schlecht = []
    for t in tests:
        e = next(x for x in neu if x["nr"] == t["nr"])
        ein_ = t["eingabe"] or U._beispiel(e["beschreibung"])
        r = SB.treffer(ein_, "B", region=t["region"])
        if r:
            w_ein, w_soll = (ein_.split() or [""])[0], (r["text"].split() or [""])[0]
            if _GRAD_W.match(w_ein) and _GRAD_W.match(w_soll) and w_ein.lower() != w_soll.lower():
                schlecht.append(e["schluessel"])
        T["faelle"].append({"nr": t["nr"], "region": t["region"], "eingabe": ein_, "soll": r["text"] if r else None,
                            "soll_ergebnis": (r["ergebnis"] if r else None)})
    with open(tp, "w", encoding="utf-8") as f:
        json.dump(T, f, ensure_ascii=False, indent=1)
    U.speichern("bibliothek_rest_ohne.json", ohne)
    print(f"neu {len(neu)} Einträge (Nr {neu[0]['nr'] if neu else '-'}–{neu[-1]['nr'] if neu else '-'}), ohne Schablone {len(ohne)}; "
          f"Regionen {collections.Counter(e['region'] for e in neu).most_common()}; Grad-Endung falsch {len(schlecht)}")
    return schlecht


if __name__ == "__main__":
    {"pruefen": pruefen, "bibliothek": bibliothek}[A[0] if A else "pruefen"]()
