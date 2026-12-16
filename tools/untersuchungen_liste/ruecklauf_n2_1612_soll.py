#!/usr/bin/env python3
"""Soll-Fälle standardbefunde-ruecklauf-n2: neue Vorlagen (CAS-Leistung wie die Brücke sie HEUTE liefert: „allgemein“/„?“),
Georgs neue Titel (bestehende STB-Fälle), Mortise, Fuß-Winkel. Soll aus Georgs Text gebaut, dann gegen die EXE-Kette geprüft.
Aufruf (venv): python soll_n2.py <repo> [--schreiben]"""
import json, os, sys
REPO = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "tools", "uebung"))
import befund_kette as BK  # noqa
import soll_faelle as SF  # noqa
T = json.load(open(os.path.join(REPO, "templates.json"), encoding="utf-8"))
R_NEU, R_FUSS = "georg-standardbefunde-ruecklauf-n2-1612", "georg-fuss-winkel-1512"
f = BK.fassung(os.path.join(REPO, "source_code"))


def L(kurz, text, mod, vorlage, seite=None):
    return {"kurz": kurz, "text": text, "appc": "", "modalitaet": mod, "seite": seite, "vorlage": vorlage,
            "ohne_vorlage": False, "bekannt": True}


def soll_aus(key, titel=None, body_ersatz=None):
    t = T[key]
    kopf, rest = t["body"].split("\n\n", 1)
    rest = body_ersatz(rest) if body_ersatz else rest
    return "## %s\n\n## Befund\n%s\n\n## Ergebnis\n%s" % (titel or kopf, rest.replace("\n\n", "\n"), t["ergebnis"])


NEU = [  # (id, Leistung wie die Brücke sie heute liefert, Vorlage, Titel im Befund)
    ("STB2-RO-GESICHTSSCHAEDEL", L("schg", "Schädel Gesicht", "Röntgen", "allgemein"), "röntgen_gesichtsschädel", None),
    ("STB2-RO-KIEFERGELENKE-BDS", L("kieb", "Kiefergelenk bds.", "Röntgen", "allgemein", "beidseits"), "röntgen_kiefergelenke_beidseits", None),
    ("STB2-RO-KIEFERGELENK-LINKS", L("kiel", "Kiefergelenk links", "Röntgen", "allgemein", "links"), "röntgen_kiefergelenk", "Röntgen des Kiefergelenks links"),
    ("STB2-RO-KIEFERGELENK-RECHTS", L("kiefgelr", "Kiefergelenk rechts", "Röntgen", "allgemein", "rechts"), "röntgen_kiefergelenk", "Röntgen des Kiefergelenks rechts"),
    ("STB2-RO-FELSENBEINE", L("pyrb", "Schläfenbein bds. nach Schülle", "Röntgen", "allgemein", "beidseits"), "röntgen_felsenbeine", None),
    ("STB2-RO-UNTERKIEFER", L("ukb", "Kiefer Unterkiefer bds.", "Röntgen", "allgemein", "beidseits"), "röntgen_unterkiefer", None),
    ("STB2-RO-OBERKIEFER", L("okr", "Kiefer Oberkiefer re.", "Röntgen", "allgemein", "rechts"), "röntgen_oberkiefer", None),
    ("STB2-RO-SCHAEDELBASIS", L("schb", "Schädelbasis", "Röntgen", "allgemein"), "röntgen_schädelbasis_sella", None),
    ("STB2-RO-SELLA", L("sel", "Sella", "Röntgen", "allgemein"), "röntgen_schädelbasis_sella", None),
    ("STB2-RO-STERNOKLAVIKULAR-LINKS", L("stcl", "Sternoclavikulargelenk li", "Röntgen", "allgemein", "links"), "röntgen_sternoklavikulargelenk", "Röntgen des Sternoklavikulargelenks links"),
    ("STB2-US-OBERBAUCH", L("usob", "Sono Oberbauch", "Sono", "?"), "sonografie_oberbauch", None),
    ("STB2-US-OBERBAUCH-NIEREN", L("usobn", "Sono Oberbauch + Nieren Retrop", "Sono", "?"), "sonografie_oberbauch_nieren", None),
]
faelle, rot = [], []


def pruefen(fall, seite_ok=False):
    ist = SF.exe_ist(f, fall)
    it, st = SF.norm(ist["text"]), SF.norm(fall["soll"])
    if seite_ok and it != st:
        # Seite der CAS-Leistung in Titel/Ergebnis (titel_mit_seite / ergebnis_mit_seite wie bei allen Vorlagen);
        # Befundteil muss Georgs Text wörtlich sein, Titel = Georgs Titel + Seite
        bi, bs = it.split("## Befund", 1)[1].split("## Ergebnis")[0], st.split("## Befund", 1)[1].split("## Ergebnis")[0]
        if bi == bs and it.split("\n", 1)[0].startswith(st.split("\n", 1)[0]):
            print("Seite laut CAS:", fall["id"], "|", it.split("\n", 1)[0], "|", it.rsplit("\n", 1)[1])
            fall["soll"] = it
    ok, grund = SF.vergleichen(fall, ist)
    if not ok:
        rot.append((fall["id"], grund, ist["text"]))
    faelle.append(fall)


for fid, l, key, titel in NEU:
    l = dict(l)
    if l["vorlage"] == "?":
        l["vorlage"] = None      # Brücke: „?“ → keine Vorlage (nur Anzeige)
    pruefen({"id": fid, "herkunft": "Georg Rücklauf Standardbefunde 15.12.2026, neue Vorlage (standardbefunde-ruecklauf-n2): "
             "CAS-Leistung %s „%s“, Brücke ordnet sie noch „%s“ zu" % (l["kurz"], l["text"], l["vorlage"] or "?"),
             "regeln": [R_NEU], "leistungen": [l], "kuerzel": "rg", "soll": soll_aus(key, titel)}, seite_ok=bool(l.get("seite")))

# Mortise: Diktat ohne CAS → Sprunggelenk in 2 Ebenen (Normalbefund)
pruefen({"id": "STB2-RO-MORTISE-DIKTAT", "herkunft": "Georg 15.12.2026 Röntgen Z72 „Doppelt weg … nennen es Sprunggelenk in 2 Ebenen“ "
         "(Diktat „Mortise View“ ohne CAS → Vorlage Sprunggelenk in 2 Ebenen, Titel der Attrappe = Vorlagenname)",
         "regeln": [R_NEU], "leistungen": [], "kuerzel": "rg", "diktat": "Sprunggelenk rechts Mortise View: Weichteilschwellung lateral.",
         "soll": "## Sprunggelenk in 2 Ebenen\n\n## Befund\nWeichteilschwellung lateral.\n\n## Ergebnis\nWeichteilschwellung lateral."})

# Fuß-Winkel: die Attrappe übernimmt die diktierten Sätze – hier „vergisst“ das Modell, die zwei Vorlagensätze zu streichen
fuss = T["fuß_in_2_ebenen"]["body"].split("\n\n", 1)[1]
s1, s2 = fuss.split(". ")[0] + ".", fuss.split(". ")[1] + "."
pruefen({"id": "STB2-FUSS-WINKEL-HALLUX", "herkunft": "Georg 15.12.2026 Röntgen Z62/Z66 (Fuß: bei auffälligen Winkelmessungen die ersten 2 Sätze raus); "
         "Modell-Attrappe lässt die zwei Vorlagensätze stehen",
         "regeln": [R_FUSS], "leistungen": [L("fussr", "Fuß re.", "Röntgen", "fuß_in_2_ebenen", "rechts")], "kuerzel": "rg",
         "diktat": "Fuß rechts: Hallux valgus. " + s1 + " " + s2 + " Mineralgehalt und Knochenstruktur sind regelrecht.",
         "soll": "## Fuß rechts in 2 Ebenen\n\n## Befund\nHallux valgus. Mineralgehalt und Knochenstruktur sind regelrecht.\n\n## Ergebnis\nHallux valgus."})
pruefen({"id": "STB2-FUSS-WINKEL-VERNEINT", "herkunft": "Gegenprobe zu STB2-FUSS-WINKEL-HALLUX: „kein Hallux valgus“ → Sätze bleiben",
         "regeln": [R_FUSS], "leistungen": [L("fussr", "Fuß re.", "Röntgen", "fuß_in_2_ebenen", "rechts")], "kuerzel": "rg",
         "diktat": "Fuß rechts: Kein Hallux valgus. " + s1 + " " + s2,
         "soll": "## Fuß rechts in 2 Ebenen\n\n## Befund\nKein Hallux valgus. " + s1 + " " + s2 + "\n\n## Ergebnis\nKein Hallux valgus."})

print("%d Fälle, %d rot" % (len(faelle), len(rot)))
for r in rot:
    print("ROT", r[0], r[1]); print(r[2]); print("---")
if "--schreiben" in sys.argv and not rot:
    pf = os.path.join(REPO, "tests", "regel_register", "soll_faelle.json")
    d = json.load(open(pf, encoding="utf-8"))
    ids = {x["id"] for x in faelle}
    d["faelle"] = [x for x in d["faelle"] if x["id"] not in ids] + faelle
    open(pf, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
    print("geschrieben")
