#!/usr/bin/env python3
"""Rücklauf Georg Teil 2 (standardbefunde-ruecklauf-n2, 16.12.2026): neue Vorlagen aus Georgs „ok“ (Röntgen, Vorschlag 1:1)
und „ändern“ (Ultraschall, Georgs Freitext), Georgs neue Titel, Mortise → Sprunggelenk in 2 Ebenen.
Liest den Sheet-Abzug ~/dev/RaKScribe26-work/ruecklauf_n2/alle_1612.json (gws, 16.12.2026), schreibt plan_n2.json/.md dorthin.
Aufruf: python3 ruecklauf_n2_1612.py <repo> [--anwenden]"""
import json
import os
import re
import sys

ARBEIT = os.path.expanduser("~/dev/RaKScribe26-work/ruecklauf_n2")
REPO = sys.argv[1]
B = json.load(open(os.path.join(ARBEIT, "alle_1612.json"), encoding="utf-8"))
T = json.load(open(os.path.join(REPO, "templates.json"), encoding="utf-8"))


def zeilen(blatt):
    rows = B[blatt]
    kopf = rows[0]
    return {i: dict(zip(kopf, list(r) + [""] * (len(kopf) - len(r)))) for i, r in enumerate(rows[1:], 2)}


RO, US = zeilen("Röntgen"), zeilen("Ultraschall")
hinweise, plan = [], []

# Röntgen „ok“ → Vorschlag (Spalte „Normaltext (voll)“ + „Normal-Ergebnis“) wörtlich. Schlüssel → (Zeile, Anzeigename).
# „<Seite>“ im Vorschlag: der Titel bekommt die Seite aus CAS/Diktat (titel_mit_seite) → Anzeigename ohne Platzhalter.
RO_NEU = {
    "röntgen_gesichtsschädel": (7, None),
    "röntgen_kiefergelenke_beidseits": (8, None),
    "röntgen_kiefergelenk": (9, "Röntgen des Kiefergelenks"),
    "röntgen_felsenbeine": (10, None),
    "röntgen_unterkiefer": (11, None),
    "röntgen_oberkiefer": (14, None),
    "röntgen_schädelbasis_sella": (15, None),
    "röntgen_sternoklavikulargelenk": (40, None),
}
for key, (i, name) in RO_NEU.items():
    z = RO[i]
    assert z["Georg: ok / ändern / neu"].strip() == "ok", (i, z["Georg: ok / ändern / neu"])
    assert z["Schlüssel"].startswith("VORSCHLAG-"), i
    nt = z["Normaltext (voll)"].replace("\r\n", "\n").strip()
    titel, rest = nt.split("\n\n", 1)
    if name:
        hinweise.append("Röntgen Z%d: Titel „%s“ → „%s“ + Seite aus CAS/Diktat (z. B. „%s links“)" % (i, titel, name, name))
        titel = name
    erg = z["Normal-Ergebnis"].strip()
    neu = {"display_name": titel, "body": titel + "\n\n" + rest.strip(), "ergebnis": erg}
    plan.append({"zeile": "Röntgen Z%d" % i, "vorlage": key, "art": "neu (ok)", "kuerzel": z["CAS-Leistungen (Kürzel)"], "neu": neu})

# Ultraschall „ändern“ mit Georgs Text (Vorschlag → neue Vorlage)
US_NEU = {"sonografie_oberbauch": 6, "sonografie_nieren": 8, "sonografie_oberbauch_nieren": 9}
TIPP_US = [("o. B..", "o. B.", "doppelter Punkt"), ("Nieren-Becken", "Nierenbecken", "Bindestrich mitten im Wort")]
for key, i in US_NEU.items():
    z = US[i]
    assert z["Georg: ok / ändern / neu"].strip() == "ändern", i
    kor = z["Georg: Korrektur (Freitext)"].replace("\r\n", "\n").strip()
    for a, b, g in TIPP_US:
        if a in kor:
            kor = kor.replace(a, b)
            hinweise.append("Ultraschall Z%d: „%s“ → „%s“ (%s)" % (i, a, b, g))
    zl = kor.split("\n")
    titel = zl[0].strip()
    rest = "\n".join(zl[1:])
    m = re.search(r"(?:^|\n)\s*Ergebnis\s*:?\s*\n?(.*)$", rest, re.S)
    erg = " ".join(m.group(1).split())
    rest = rest[:m.start()]
    absaetze = [" ".join(a.split()) for a in re.split(r"\n\s*\n", rest) if a.strip()]
    neu = {"display_name": titel, "body": titel + "\n\n" + "\n\n".join(absaetze), "ergebnis": erg}
    plan.append({"zeile": "Ultraschall Z%d" % i, "vorlage": key, "art": "neu (ändern, Georgs Text)",
                 "kuerzel": z["CAS-Leistungen (Kürzel)"], "neu": neu})

# Georgs neue Titel (Titelzeile = Anzeigename; Text bleibt)
TITEL = {
    "clavicula": "Clavikulaaufnahme",
    "naviculareserie": "Kahnbeinserie",
    "schultergelenke_a-p_unter_belastung": "Beide Schultergelenke a.-p. unter Belastung",
    "beckenübersicht_mit_beidseitiger_hüftprothese": "Becken a.-p. (im Stand) mit beidseitiger Hüftprothese",
    "schrägaufnahme_der_halswirbelsäule": "Schrägaufnahme/Neuroforaminaaufnahmen der Halswirbelsäule",
    "sonografie_abdomen_weiblich": "Sonographie des Abdomens",
    "sonografie_abdomen_maennlich": "Sonographie des Abdomens",
    "sonografie_abdomen_komplett": "Sonographie des Abdomens",
}
for key, titel in TITEL.items():
    alt = T[key]
    erste, rest = alt["body"].split("\n", 1)
    assert erste == alt["display_name"], key
    neu = dict(alt, display_name=titel, body=titel + "\n" + rest)
    plan.append({"zeile": "-", "vorlage": key, "art": "Titel", "alt": alt["display_name"], "neu": neu})

if "--anwenden" in sys.argv:
    for p in plan:
        T[p["vorlage"]] = p["neu"]
    T.pop("sprunggelenk_mortise_view", None)   # Georg Z72: „Doppelt weg“ → Erkennung „Mortise“ = Sprunggelenk in 2 Ebenen
    open(os.path.join(REPO, "templates.json"), "w", encoding="utf-8").write(json.dumps(T, ensure_ascii=False, indent=2) + "\n")
json.dump({"plan": plan, "hinweise": hinweise}, open(os.path.join(ARBEIT, "plan_n2.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
md = ["# Plan Rücklauf Georg Teil 2 (16.12.2026)", ""]
for p in plan:
    md += ["## %s → `%s` (%s)%s" % (p["zeile"], p["vorlage"], p["art"], " Kürzel: " + p["kuerzel"] if p.get("kuerzel") else ""),
           "", ("alt: " + p["alt"]) if p.get("alt") else "", "```", p["neu"]["body"], "Ergebnis: " + str(p["neu"].get("ergebnis")), "```", ""]
md += ["## Hinweise", ""] + ["- " + h for h in hinweise]
open(os.path.join(ARBEIT, "plan_n2.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
for p in plan:
    print("-", p["vorlage"], "|", p["neu"]["display_name"], "|", p["neu"].get("ergebnis"))
for h in hinweise:
    print("*", h)
