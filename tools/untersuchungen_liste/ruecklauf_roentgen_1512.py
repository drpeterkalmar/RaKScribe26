#!/usr/bin/env python3
"""Röntgen-Rücklauf Georg 15.12.2026 → plan.json/plan.md + Anwendung auf templates.json (Arbeitskopie).
Aufruf: python3 plan_bauen.py <repo> [--anwenden]"""
import json
import os
import re
import sys

HIER = os.path.expanduser("~/dev/RaKScribe26-work/roentgen_ruecklauf_n1")  # Arbeitsordner (roentgen.json, plan.json)
REPO = sys.argv[1]
ANWENDEN = "--anwenden" in sys.argv
rows = json.load(open(os.path.join(HIER, "roentgen.json"), encoding="utf-8"))
kopf = rows[0]
Z = {}
for i, r in enumerate(rows[1:], 2):
    r = list(r) + [""] * (len(kopf) - len(r))
    Z[i] = dict(zip(kopf, r))
T = json.load(open(os.path.join(REPO, "templates.json"), encoding="utf-8"))

KOR = "Georg: Korrektur (Freitext)"
ERG_KOPF = re.compile(r"^\s*(ergebnis|beurteilung)\s*:?\s*$", re.I)
KONJ = re.compile(r"^(und|oder|bzw\.?|sowie)\b")
tippfehler = []


def zeilen_fuegen(zeilen):
    """PDF-Zeilen → Absätze. Silbentrennung am Zeilenende wird aufgelöst („Ge-“ + „sichtsschädels“), „intra-“ + „oder“ bleibt."""
    absaetze, cur = [], ""
    for z in zeilen:
        z = z.strip()
        if not z:
            if cur:
                absaetze.append(cur)
            cur = ""
            continue
        if not cur:
            cur = z
        elif cur.endswith("-") and not KONJ.match(z) and z[:1].islower():
            cur = cur[:-1] + z
        else:
            cur = cur + " " + z
    if cur:
        absaetze.append(cur)
    return absaetze


def text_zerlegen(kor):
    zeilen = kor.replace("\r\n", "\n").split("\n")
    titel = zeilen[0].strip()
    rest = zeilen[1:]
    erg = None
    for j, z in enumerate(rest):
        if ERG_KOPF.match(z):
            erg = " ".join(zeilen_fuegen(rest[j + 1:]))
            rest = rest[:j]
            break
    body_abs = zeilen_fuegen(rest)
    return titel, body_abs, erg


# Korrekturen offensichtlicher Tippfehler (jeder im Bericht genannt)
TIPP = [
    ("mittelständi-gem", "mittelständigem", "Trennstrich mitten im Wort (Kopierrest)"),
    ("Abduktion.Keine", "Abduktion. Keine", "Leerzeichen nach Punkt fehlte"),
]


def tipp(s, quelle):
    for a, b, g in TIPP:
        if a in s:
            s = s.replace(a, b)
            tippfehler.append("%s: „%s“ → „%s“ (%s)" % (quelle, a, b, g))
    return s


def punkt(s, quelle, was):
    if s and not s.rstrip().endswith((".", "!", "?")):
        tippfehler.append("%s: Schlusspunkt im %s ergänzt („…%s.“)" % (quelle, was, s.rstrip()[-25:]))
        return s.rstrip() + "."
    return s


# Zeilen, deren Freitext ein ganzer Normaltext ist (ändern, oder ohne Auswahl aber mit vollem Text: Handgelenk, Defilee)
GANZTEXT = [2, 3, 20, 23, 24, 25, 26, 31, 32, 34, 39, 48, 51, 54, 55, 57, 21, 60]
# Titel-Anweisungen (eindeutig)
TITEL_ANW = {18: ("schrägaufnahme_der_halswirbelsäule", "Schrägaufnahme/Neuroforaminaaufnahmen der Halswirbelsäule"),
             72: ("sprunggelenk_mortise_view", "Sprunggelenk in 2 Ebenen")}

plan, rueckfragen, nichts, offen_neu = [], [], [], []
titel_rueck = []
TITEL_BEHALTEN = None  # alle: Titel bleibt (Titelzeile = display_name, Erkennung); Georgs Titel → Folgejob
for i in GANZTEXT:
    z = Z[i]
    key = z["Schlüssel"].strip()
    alt = T[key]
    q = "Röntgen Z%d (%s)" % (i, z["Titel (Langform)"])
    kor = tipp(z[KOR], q)
    titel, abs_, erg = text_zerlegen(kor)
    if titel != alt["display_name"]:
        titel_rueck.append("%s: Georgs Titel „%s“ – bestehender Titel „%s“ bleibt (Umbenennung folgt mit Erkennung, Folgejob)" % (q, titel, alt["display_name"]))
        titel = alt["display_name"]
    abs_ = [punkt(a, q, "Normaltext") for a in abs_]
    body = titel + "\n\n" + "\n\n".join(abs_)
    erg = punkt(erg, q, "Ergebnis") if erg else None
    neu = {"display_name": alt["display_name"], "body": body, "ergebnis": erg if erg else alt.get("ergebnis")}
    if "ergebnis" not in alt and not erg:
        del neu["ergebnis"]
    if neu == alt:
        nichts.append("%s: Georgs Text = bestehende Vorlage (unverändert)" % q)
        continue
    plan.append({"zeile": i, "quelle": q, "vorlage": key, "entscheidung": z["Georg: ok / ändern / neu"].strip() or "(leer, voller Text im Freitext)",
                 "freitext": z[KOR], "alt": alt, "neu": neu, "ergebnis_aus_georg": bool(erg)})
for i, (key, titel) in ({} if True else TITEL_ANW).items():
    alt = T[key]
    neu = dict(alt)
    neu["body"] = re.sub(r"^[^\n]*", titel, alt["body"], count=1)
    plan.append({"zeile": i, "quelle": "Röntgen Z%d (%s)" % (i, Z[i]["Titel (Langform)"]), "vorlage": key,
                 "entscheidung": "(leer, Titel-Anweisung)", "freitext": Z[i][KOR], "alt": alt, "neu": neu, "ergebnis_aus_georg": False})

if ANWENDEN:
    for p in plan:
        T[p["vorlage"]] = p["neu"]
    with open(os.path.join(REPO, "templates.json"), "w", encoding="utf-8") as f:
        json.dump(T, f, ensure_ascii=False, indent=2)
        f.write("\n")
json.dump({"aenderungen": plan, "tippfehler": tippfehler, "unveraendert": nichts, "titel_rueckfrage": titel_rueck}, open(os.path.join(HIER, "plan.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
md = ["# Plan Röntgen-Rücklauf Georg 15.12.2026", ""]
for p in plan:
    md += ["## %s → `%s` (%s)" % (p["quelle"], p["vorlage"], p["entscheidung"]), "", "**Freitext Georg:**", "```", p["freitext"], "```",
           "**alt:** %s" % p["alt"]["display_name"], "```", p["alt"]["body"], "Ergebnis: " + str(p["alt"].get("ergebnis")), "```",
           "**neu:** %s" % p["neu"]["display_name"], "```", p["neu"]["body"], "Ergebnis: " + str(p["neu"].get("ergebnis")), "```", ""]
md += ["## Tippfehler korrigiert", ""] + ["- " + t for t in tippfehler] + ["", "## Unverändert", ""] + ["- " + t for t in nichts] + ["", "## Titel behalten (Rückfrage)", ""] + ["- " + t for t in titel_rueck]
open(os.path.join(HIER, "plan.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
print("%d Änderungen, %d Tippfehler, %d unverändert" % (len(plan), len(tippfehler), len(nichts)))
for p in plan:
    print("-", p["vorlage"], "|", p["neu"]["display_name"], "| erg:", p["neu"].get("ergebnis"))
for t in tippfehler + nichts:
    print("*", t)
