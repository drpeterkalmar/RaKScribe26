"""Gate kaiscribe-birads-auswahl-n1/-n2 (Georg Riegler 28.12.2026 09:43/09:47): Auswahlzeile direkt bei der Brust-Auffälligkeit.

Alle Merkmale hier sind ERFUNDEN: die echten Listen sind geschützt und liegen nur am Übungsserver (nie im Repo, auch nicht in Tests).
A Schalter/Daten: nur Übung rg, Ordi leer, ohne oder mit kaputter Datei aus, kein echter Katalog im Repo.
B Erkennen und Gegenproben. C Satz bilden, ersetzen, zurücknehmen. D ganze Kette: Nachdiktat, Korrigieren, Handänderung, Prüfzeile."""
import copy
import json
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "source_code"), str(ROOT / "tools" / "uebung")]
import befund_kette as bk  # noqa: E402
import befund_regeln as br  # noqa: E402
import birads_auswahl as ba  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else str(detail)[:1800])
    fails += (not ok)


def wert(i, text=None, **k):
    return {"id": i, "text": text or i, **(k or {"adj": i})}


FORM = {"id": "form", "name": "Form", "haupt": True, "werte": [wert("wolkig", adj="wolkig", syn=["wölkchenartig"]), wert("kantig")]}
RAND = {"id": "rand", "name": "Rand", "haupt": True, "werte": [wert("zackig", adj="zackig umrandet"), wert("weich", adj="weich umrandet", syn=["zart umrandet"])]}
FARBE = {"id": "farbe", "name": "Farbe", "haupt": True, "werte": [wert("blau"), wert("gruen", "grün", adj="grün")]}
LAGE = {"id": "lage", "name": "Lage", "haupt": True, "werte": [wert("quer", nach="quer zur Haut liegend", syn=["quer zur Haut"]), wert("nquer", nach="nicht quer zur Haut liegend", syn=["nicht quer zur Haut"])]}
SAUM = {"id": "saum", "name": "Saum", "haupt": True, "werte": [wert("glitzer", mit="glitzerndem Saum", syn=["Glitzersaum"]), wert("ohne", nach="ohne Saum"), wert("matt", mit="mattem Saum")]}
DAZU = {"id": "dazu", "name": "Dazu", "mehrfach": True, "werte": [wert("punkte", mit="Pünktchen"), wert("falten", mit="Faltenwurf"), wert("kalk", mit="Verkalkungen", syn=["Mikroverkalkungen"])]}
KORN = {"id": "korn", "name": "Korn", "haupt": True, "statt": ["harmlos"], "werte": [wert("krümelig"), wert("fädig")]}
HARMLOS = {"id": "harmlos", "name": "Harmlos", "haupt": True, "mehrfach": True, "statt": ["korn"], "werte": [
    wert("staub", nach="im Sinne von Staubverkalkungen", syn=["Staubverkalkungen"], nomen=["Staubverkalkungen"]), wert("perlig")]}
GRUPPE = {"id": "gruppe", "name": "Gruppe", "haupt": True, "werte": [wert("verstreut"), wert("gereiht")]}
KAT = {"version": 1, "sono": {"herd": {"name": "Herd", "merkmale": [FORM, LAGE, RAND, FARBE, SAUM, DAZU]},
                              "nonmass": {"name": "x", "merkmale": [GRUPPE]}},
       "mammo": {"herd": {"name": "Herd", "merkmale": [FORM, RAND, DAZU]}, "kalk": {"name": "Kalk", "merkmale": [KORN, GRUPPE, HARMLOS]},
                 "asymmetrie": {"name": "A", "merkmale": [{"id": "art", "name": "Art", "haupt": True, "werte": [wert("schief")]}]},
                 "architektur": {"name": "S", "merkmale": [dict(DAZU, haupt=True)]}}}

# ── A ──
S = json.loads((ROOT / "nur_befund_regeln.json").read_text(encoding="utf-8"))["birads_auswahl"]
check("A Schalter: Übung nur rg, Ordi leer", S["uebung"] == ["rg"] and S["ordi"] == [], S)
check("A erfundener Katalog gültig, kaputter nicht", ba.pruefe_katalog(KAT) and not ba.pruefe_katalog({}) and not ba.pruefe_katalog([1])
      and not ba.pruefe_katalog({"sono": {"herd": {"merkmale": [{"id": "x", "name": "x", "werte": [{"id": "a", "text": "a"}]}]}}}))
git = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8").stdout.split("\n")
check("A keine Merkmal-Datei im Repo (Rechte)", not [x for x in git if x.endswith("birads_auswahl.json")])

F = bk.fassung(str(ROOT / "source_code"))
SO, MA = ("mammasonographie_beidseits", "Mammasonographie beidseits"), ("mammographie_beidseits", "Mammographie beidseits")


def rechne(evs, vorlage=SO, basis="", uebung="rg", kat=KAT, kuerzel="rg"):
    ls = [{"kurz": "x", "text": t, "appc": "", "modalitaet": "Mammographie" if v.startswith("mammog") else "Ultraschall", "seite": "beidseits", "vorlage": v,
           "ohne_vorlage": False, "bekannt": True} for v, t in ([vorlage] if isinstance(vorlage[0], str) else vorlage)]
    evs = [{"art": "diktat", "text": e} if isinstance(e, str) else copy.deepcopy(e) for e in evs]
    return F.nur_befund(evs, ls, None, kuerzel=kuerzel, basis=basis, uebung=uebung, birads=copy.deepcopy(kat), antworten={})


def zeilen(st):
    return (st.get("birads") or {}).get("zeilen") or []


def klick(z, merkmal, w, an=True):
    return {"art": "birads", "id": z["id"], "an": an, "text": "", "anker": z["anker"], "merkmal": merkmal, "wert": w}


def fest(st):
    return [{"art": "birads", "id": z["id"], "an": True, "fest": True, "text": "", "anker": z["anker"], "satz_neu": z["satz"], "mod": z["mod"],
             "wahl": z["wahl"]} for z in zeilen(st)]


def an(z):
    return {m["id"]: [w["id"] for w in m["werte"] if w["an"]] for m in z["merkmale"] if any(w["an"] for w in m["werte"])}


def befund(st):
    return st["text"].split("## Ergebnis")[0]


D1 = "Herd links, 2 Uhr, 8 mm, blau."
ohne = rechne([D1], kat=None)
s1 = rechne([D1])
z1 = zeilen(s1)
check("A ohne Datei: aus, kein Fehler", not ohne.get("birads") and "Herd links" in ohne["text"], ohne.get("birads"))
check("A mit Datei ohne Klick: Befund Zeichen für Zeichen gleich", s1["text"] == ohne["text"])
for was, st in (("kp in der Übung", rechne([D1], uebung="kp")), ("Ordi rg", rechne([D1], uebung=False))):
    check(f"A {was}: aus", not st.get("birads"), st.get("birads"))
check("A kaputte Datei: aus", not rechne([D1], kat={"sono": {"herd": 1}}).get("birads"))
check("A Klick ohne Datei: Befund unverändert", rechne([D1, klick(z1[0], "form", "wolkig")], kat=None)["text"] == ohne["text"])

# ── B ──
check("B eine Zeile, Diktiertes markiert, nichts anderes", len(z1) == 1 and an(z1[0]) == {"farbe": ["blau"]} and z1[0]["mod"] == "sono", z1)
check("B Zeile steht nie im Befund, nie ein BI-RADS-Wert", "Form" not in s1["text"] and "Farbe" not in s1["text"] and "bi-rads" not in json.dumps(s1["birads"]).lower())
for t in ("Beidseits ohne suspekte Herdbefunde.", "Kein Herd.", "Keine Läsion links 3 Uhr.", "Zustand nach Entfernung eines Fibroadenoms links.", "Zur Abklärung des Herdes MRT empfohlen.",
          "Einfache Zyste links 2 Uhr, 11 mm.", "Herd rechts nicht mehr nachweisbar.", "Axilla links: Lymphknoten 8 mm.", "Kein Nachweis solider Läsionen oder Raumforderungen."):
    check(f"B keine Zeile: „{t}“", not zeilen(rechne([t])), zeilen(rechne([t])))
for t, n in (("Komplexe Zyste links 2 Uhr, 11 mm.", 1), ("Knoten rechts 4 Uhr, 9 mm.", 1), ("Fibroadenom links, 15 mm.", 1), ("Links kein Herd, rechts Herd 8 mm.", 1),
             ("Herd links 2 Uhr 8 mm und Herd rechts 10 Uhr 5 mm.", 2), ("Herd links 9 mm, Kontrolle in 6 Monaten empfohlen.", 1), ("Läsion ohne Raumforderung rechts, 14 mm.", 1)):
    check(f"B {n} Zeile(n): „{t}“", len(zeilen(rechne([t]))) == n, zeilen(rechne([t])))
check("B Gerüst allein: keine Zeile, aber Knopf möglich", rechne([])["birads"]["zeilen"] == [] and not rechne([], ("kniegelenk_in_2_ebenen", "Kniegelenk")).get("birads"))
b = zeilen(rechne(["Verkalkungen rechts, 11 mm.", "Asymmetrie links.", "Architekturstörung rechts 3 Uhr."], MA))
check("B Mammographie: Verkalkungen, Asymmetrie, Architekturstörung je eigene Zeile", sorted(z["anker"]["art"] for z in b) == ["architektur", "asymmetrie", "kalk"] and all(z["mod"] == "mammo" for z in b), b)
BEIDE = (MA, SO)
u = zeilen(rechne([D1], BEIDE))
check("B Mammo und Sono in einem Befund, unklar: nicht raten, „Mammo | Sono“", len(u) == 1 and not u[0]["mod"] and [x["id"] for x in u[0]["bereiche"]] == ["mammo", "sono"] and not u[0]["merkmale"], u)
u2 = zeilen(rechne([D1, klick(u[0], "_mod", "sono")], BEIDE))
check("B … nach dem Antippen die Sono-Merkmale", u2[0]["mod"] == "sono" and any(m["id"] == "lage" for m in u2[0]["merkmale"]))
u3 = zeilen(rechne(["Sonographie: Herd links 2 Uhr, 8 mm, echoarm.", "Mammographisch dichter Herd rechts, 9 mm."], BEIDE))
check("B Mammo- und Sono-Herd: je eigene Liste", sorted(z["mod"] for z in u3) == ["mammo", "sono"], u3)
check("B Folgesatz gehört zur selben Auffälligkeit", [an(z) for z in zeilen(rechne(["Herd links, 8 mm.", "Der Herd ist zackig umrandet."]))] == [{"rand": ["zackig"]}])
b = zeilen(rechne(["Herd links, 8 mm, mit Faltenwurf und Mikroverkalkungen.", "Der Herd ist zackig umrandet."], MA))
check("B „mit … und Verkalkungen“: Begleitbefunde beim Herd, Verkalkungen mit eigener Zeile", [z["anker"]["art"] for z in b] == ["herd", "kalk"] and an(b[0]).get("dazu") == ["falten", "kalk"], b)
check("B Verneintes Merkmal ist nicht markiert", "farbe" not in an(zeilen(rechne(["Herd links, 8 mm, nicht blau."]))[0]))


# ── C ──
def nach(t, *wahl, vorlage=SO, nr=0):
    z = zeilen(rechne([t], vorlage))[nr]
    return rechne([t] + [klick(z, *w) for w in wahl], vorlage)


ALLES = (("form", "wolkig"), ("rand", "weich"), ("lage", "quer"))
s2 = nach(D1, *ALLES)
check("C Stichwort-Satz wird richtig gebildet", "Links auf 2 Uhr wolkiger, weich umrandeter, blauer Herd, quer zur Haut liegend, 8 mm." in befund(s2), s2["text"])
check("C Ergebnis bleibt, wie es war", s2["text"].split("## Ergebnis")[1] == s1["text"].split("## Ergebnis")[1])
z2 = zeilen(s2)[0]
check("C Gewähltes und Diktiertes markiert", an(z2) == {"form": ["wolkig"], "rand": ["weich"], "farbe": ["blau"], "lage": ["quer"]} and z2["id"] == z1[0]["id"], z2)
check("C jede Rücknahme → Text wie diktiert", rechne([D1] + [klick(z1[0], *w) for w in ALLES] + [klick(z2, *w, an=False) for w in ALLES])["text"] == s1["text"])
s3 = nach(D1, ("form", "wolkig"), ("form", "kantig"))
check("C Einfachauswahl: anderer Klick ersetzt", "kantiger" in befund(s3) and "wolkig" not in s3["text"], s3["text"])
s4 = nach(D1, ("farbe", "gruen"))
check("C Diktiertes ersetzt …", "grüner Herd" in befund(s4) and "blau" not in befund(s4) and an(zeilen(s4)[0]) == {"farbe": ["gruen"]}, s4["text"])
check("C … Klick zurück stellt das Diktierte wieder her", nach(D1, ("farbe", "gruen"), ("farbe", "gruen", False))["text"] == s1["text"])
SATZ = [("Links bei 2 Uhr findet sich ein 8 mm großer blauer Herd mit Glitzersaum.", ALLES,
         "Links bei 2 Uhr findet sich ein 8 mm großer wolkiger, weich umrandeter, blauer Herd mit Glitzersaum. Der Herd ist quer zur Haut liegend."),
        ("Links bei 2 Uhr findet sich ein 8 mm großer blauer Herd mit Glitzersaum.", (("saum", "ohne"),), "ein 8 mm großer blauer Herd ohne Saum."),
        ("Nachweis eines blauen Herdes links bei 2 Uhr.", (("form", "wolkig"),), "Nachweis eines wolkigen, blauen Herdes links bei 2 Uhr."),
        ("Mehrere blaue Herde beidseits bis 6 mm.", (("form", "kantig"),), "Mehrere kantige, blaue Herde beidseits bis 6 mm."),
        ("Fibroadenom links 4 Uhr, 15 mm.", (("form", "wolkig"),), "Links auf 4 Uhr wolkiges Fibroadenom, 15 mm."),
        ("Links zeigt sich eine blaue Raumforderung von 9 mm.", (("form", "wolkig"),), "Links zeigt sich eine wolkige, blaue Raumforderung von 9 mm."),
        ("Man sieht links Herd 5 mm.", (("form", "wolkig"),), "Man sieht links Herd 5 mm. Der Herd ist wolkig."),
        ("Herd links, 8 x 5 x 4 mm, MA 3 cm, zart umrandet.", (("form", "wolkig"), ("dazu", "punkte"), ("dazu", "falten")),
         "Links wolkiger, zart umrandeter Herd mit Pünktchen und Faltenwurf, MA 30 mm, 8 x 5 x 4 mm."),
        ("Herd links 2 Uhr 8 mm und Herd rechts 10 Uhr 5 mm.", (("form", "wolkig"),), "Links auf 2 Uhr wolkiger Herd, 8 mm und Herd rechts 10 Uhr 5 mm.")]
for t, w, soll in SATZ:
    st = nach(t, *w)
    check(f"C „{t}“ + {'/'.join(x[1] for x in w)}", soll in befund(st), befund(st))
zwei = nach(SATZ[-1][0], ("form", "wolkig"), nr=1)
check("C zwei Herde in einem Satz: der zweite Klick trifft nur den zweiten", "Herd links 2 Uhr 8 mm und rechts auf 10 Uhr wolkiger Herd, 5 mm." in befund(zwei)
      and [an(z) for z in zeilen(zwei)] == [{}, {"form": ["wolkig"]}], zwei["text"])
k = nach("Verkalkungen rechts, 11 mm, krümelig.", ("harmlos", "perlig"), vorlage=MA)
check("C Merkmale, die sich ausschließen, ersetzen einander", "perlige Verkalkungen" in befund(k) and "krümelig" not in befund(k), k["text"])
k = nach("Staubverkalkungen rechts.", ("korn", "fädig"), vorlage=MA)
check("C steckt es im diktierten Wort: nichts ändern, Hinweis an der Zeile", "Staubverkalkungen rechts." in befund(k) and "bitte im Text ändern" in zeilen(k)[0]["hinweis"], k["text"])
m = nach("Herd links 8 mm mit Mikroverkalkungen.", ("gruppe", "gereiht"), vorlage=MA, nr=1)
check("C „mit …“ wird richtig gebeugt, Begleitbefund beim Herd markiert", "Herd links 8 mm mit gereihten Mikroverkalkungen." in befund(m), m["text"])
for t, w, _s in SATZ:
    zahl = lambda x: sorted(re.findall(r"\d+", x))  # noqa: E731
    check(f"C Maße, Uhrzeit, Seite bleiben: „{t[:40]}“", zahl(befund(nach(t, *w))) == zahl(befund(rechne([t]))))

# ── D ──
KL = [klick(z1[0], *w) for w in ALLES]
SOLL = "Links auf 2 Uhr wolkiger, weich umrandeter, blauer Herd, quer zur Haut liegend, 8 mm."
d = rechne([D1] + KL + ["Herd rechts, 5 Uhr, 6 mm, grün."])
check("D Nachdiktat: zwei Zeilen, Wahl bleibt beim ersten Herd", SOLL in d["text"] and [an(z).get("form") for z in zeilen(d)] == [["wolkig"], None], d["text"])
d = rechne(["Herd rechts, 5 Uhr, 6 mm, grün."] + [D1] + KL)
check("D Reihenfolge egal", SOLL in d["text"] and "Herd rechts, 5 Uhr, 6 mm, grün." in d["text"], d["text"])
d = rechne([D1] + KL + [{"art": "ersetzen", "alt": "8 mm", "text": "9 mm", "nr": 0}])
check("D Maß korrigiert: Wahl bleibt, neues Maß", SOLL.replace("8 mm", "9 mm") in d["text"], d["text"])
d = rechne([D1] + KL + ["Lösche den letzten Satz."])
check("D Auffälligkeit gelöscht: Zeile und Gewähltes weg", not zeilen(d) and "wolkig" not in d["text"], d["text"])
hand = s2["text"].replace("Axillen beidseits frei", "Axillen beidseits ganz frei", 1)
h = rechne(fest(s2), basis=hand)
check("D Handänderung daneben: Text bleibt, Zeile und Wahl bleiben", hand != s2["text"] and h["text"] == hand and an(zeilen(h)[0]) == an(z2), h["text"])
h2 = rechne(fest(s2) + [klick(zeilen(h)[0], *w, an=False) for w in ALLES], basis=hand)
check("D … und bleibt zurücknehmbar", D1 in befund(h2) and "ganz frei" in h2["text"], h2["text"])
hand2 = s2["text"].replace("blauer Herd", "leuchtend blauer Herd", 1)
h3 = rechne(fest(s2), basis=hand2)
check("D Handänderung im Satz selbst: nie überschrieben", h3["text"] == hand2 and len(zeilen(h3)) == 1, (h3["text"], zeilen(h3)))
h4 = rechne(fest(s2) + ["Herd rechts, 5 Uhr, 6 mm."], basis=hand)
check("D nach Handänderung weiterdiktiert", SOLL in h4["text"] and "Herd rechts, 5 Uhr, 6 mm." in h4["text"] and len(zeilen(h4)) == 2, h4["text"])
p = rechne([D1, "Links ohne suspekte Herdbefunde."])
check("D Widersprechender Normalsatz derselben Seite: Prüfzeile, nie im Befund", any("neben „Herd links 2 Uhr“" in x for x in p["birads"]["pruef"]) and "Prüfen: „Links" not in p["text"], p["birads"]["pruef"])
check("D andere Seite: keine Prüfzeile", not rechne([D1, "Rechts ohne suspekte Herdbefunde."])["birads"]["pruef"])
vb = "## Mammasonographie beidseits\n\n## Befund\nMammasonographie: Herd rechts 7 Uhr, 5 mm.\n\n## Ergebnis\nHerd rechts."
check("D Übernommener Text ohne Diktat bekommt keine Zeile", not zeilen(rechne([], basis=vb)) and len(zeilen(rechne([D1], basis=vb))) == 1)
f = ba.finden("## Mammasonographie\n\n## Befund\n" + D1 + " " + D1 + "\n\n## Ergebnis\n1. x", br.saetze_mit_lage, [D1], KAT)[0]
check("D zwei gleiche Sätze: verschiedene Kennungen", len({x.id for x in f}) == 2)

# ── F kaiscribe-birads-auswahl-n2 (Georg Riegler 31.12.2026, RH19): Menü auch bei „Herdläsion“ & Co., Hörfehler, Verlauf ──
RH19 = "Sonographie Doppelpunkt neu aufgetretene Herdlesion mit 12 mm x 5 mm im oberen äußeren Quadranten rechts"
VERLAUF = {"id": "verlauf", "name": "Verlauf", "haupt": True, "vorn": True, "werte": [    # kein Katalog-Merkmal, Georgs Wunsch
    wert("neu", "neu aufgetreten", adj="neu aufgetreten", syn=["neu*"]), wert("konstant", adj="größenkonstant", syn=["stationär"]), wert("progredient", adj="größenprogredient"),
    wert("regredient", adj="größenregredient")]}
KATV = copy.deepcopy(KAT)
for _m in ("mammo", "sono"):
    KATV[_m]["herd"]["merkmale"].insert(0, VERLAUF)
for name, vl in (("Mammasonographie", SO), ("Mammographie + Sono", BEIDE)):
    r19 = rechne([RH19], vl, kat=KATV)
    z19 = zeilen(r19)
    check(f"F RH19 {name}: „Herdläsion“ geschrieben, Menü da, Sono-Liste, „neu aufgetreten“ markiert", "eu aufgetretene Herdläsion mit 12 mm x 5 mm im oberen äußeren Quadranten rechts." in befund(r19)
          and "Herdlesion" not in r19["text"] and len(z19) == 1 and z19[0]["mod"] == "sono" and an(z19[0]) == {"verlauf": ["neu"]}, (r19["text"], z19))
    kv = [klick(z19[0], "verlauf", "progredient")]
    g19 = rechne([RH19] + kv, vl, kat=KATV)
    check(f"F RH19 {name}: Verlauf angetippt ersetzt, ohne Datum, Ergebnis bleibt", "rößenprogrediente Herdläsion mit 12 mm x 5 mm" in befund(g19) and "neu aufgetreten" not in befund(g19).lower()
          and not re.search(r"\d\d\.\d\d\.\d{4}", g19["text"]) and g19["text"].split("## Ergebnis")[1:] == r19["text"].split("## Ergebnis")[1:], g19["text"])
    check(f"F RH19 {name}: Rücknahme wörtlich", rechne([RH19] + kv + [klick(zeilen(g19)[0], "verlauf", "progredient", an=False)], vl, kat=KATV)["text"] == r19["text"])
    check(f"F RH19 {name}: ohne Klick Befund wie ohne Menü", r19["text"] == rechne([RH19], vl, kat=None)["text"])
f1 = rechne([RH19, klick(zeilen(rechne([RH19], kat=KATV))[0], "form", "wolkig")], kat=KATV)
check("F „neu aufgetretene“ bleibt vorne", "eu aufgetretene wolkige Herdläsion mit 12 mm" in befund(f1), f1["text"])
for h in ("Herdel ist schon rechts, 9 mm.", "Herdlesion rechts, 9 mm.", "Herd-Läsion rechts, 9 mm.", "Herd Läsion rechts, 9 mm."):
    check(f"F Hörfehler „{h}“", "Herdläsion rechts, 9 mm." in befund(rechne([h])), rechne([h])["text"])
check("F Hörfehler nur bei Brust, nur rg in der Übung", all("Herdlesion" in x["text"] for x in (
    rechne(["Herdlesion rechts, 9 mm."], ("kniegelenk_in_2_ebenen", "Kniegelenk")), rechne(["Herdlesion rechts, 9 mm."], uebung="kp", kuerzel="kp"),
    rechne(["Herdlesion rechts, 9 mm."], uebung=False))))
check("F „Herd ist schon“ bleibt", "Herd ist schon" in ba.hoerfehler([{"art": "diktat", "text": "Der Herd ist schon länger bekannt."}])[0]["text"])

JA = {"herd": ["Herdläsion", "Rundherdläsion", "Herdformation", "Formation", "Solide Formation", "Knotige Struktur", "Verschattung", "Herdverschattung", "Tumor", "Papillom", "Milchgangspapillom",
               "Lipom", "Blastomschatten", "Fibroadenomknoten", "Mammaläsion", "Echokomplex", "Verdichtungszone", "Verdichtungsbezirk", "Verdichtungsareal", "Parenchymverdichtung", "Karzinom", "Mammakarzinom"],
      "kalk": ["Verkalkungsgruppe", "Gefäßkalk"], "asymmetrie": ["Parenchymasymmetrie", "Drüsenkörperasymmetrie"], "architektur": ["Distorsion", "Architekturdistorsion"]}
MEHR = [("Mehrere Herdläsionen links bis 9 mm.", "herd"), ("Mehrere solide Formationen links bis 9 mm.", "herd"), ("Mehrere knotige Strukturen links bis 9 mm.", "herd"), ("Zwei Papillome links, 5 mm.", "herd"),
        ("Nachweis eines Lipoms links, 9 mm.", "herd"), ("Nachweis einer knotigen Struktur links, 9 mm.", "herd"), ("Verschattungen links bis 9 mm.", "herd"), ("Nachweis eines Tumors links, 9 mm.", "herd")]
for t, art in [(f"{w} rechts 10 Uhr, 9 mm.", a) for a, ws_ in JA.items() for w in ws_] + MEHR:
    st = rechne([t], MA)
    z = zeilen(st)
    check(f"F Menü: „{t}“", len(z) == 1 and z[0]["anker"]["art"] == art and st["text"] == rechne([t], MA, kat=None)["text"], (z, st["text"]))
    w = t.split(" rechts")[0]
    for nein in ([f"Kein Hinweis auf {w}.", f"Zustand nach {w} rechts.", f"{w} rechts nicht mehr nachweisbar."] if art in JA and w in JA[art] else []):
        check(f"F Gegenprobe: „{nein}“", not zeilen(rechne([nein], MA)), zeilen(rechne([nein], MA)))
for t in ("Großmutter an Mammakarzinom erkrankt.", "Mutter mit 45 Jahren Mammakarzinom rechts.", "Familienanamnese: Karzinom der Schwester.", "Anamnese: Tumor links.", "Mammakarzinom links 2019, 12 mm.",
          "Mammakarzinom rechts operiert, damals 14 mm.", "Mammakarzinom rechts.", "Vereinbar mit Fibroadenomknoten.", "Verdacht auf Papillom.", "Tante väterlicherseits Mammakarzinom.",
          "Kein Nachweis einer soliden oder zystischen Herdläsion.", "Beidseits kein Nachweis einer suspekten Herdläsion.", "Axilla links: Lymphknoten 8 mm.", "Biopsie der Herdläsion empfohlen."):
    check(f"F keine Zeile: „{t}“", not zeilen(rechne([t], MA)), zeilen(rechne([t], MA)))
check("F Deutung im selben Satz ist keine zweite Auffälligkeit", len(zeilen(rechne(["Herdläsion rechts 10 Uhr, 9 mm, vereinbar mit Papillom."], MA))) == 1)
f2 = rechne(["Knotige Struktur links, 8 mm."])
f2 = rechne(["Knotige Struktur links, 8 mm.", klick(zeilen(f2)[0], "form", "wolkig")])
check("F „Knotige Struktur“ im umgestellten Satz klein", "Links wolkige knotige Struktur, 8 mm." in befund(f2), f2["text"])

# ── E Übungsdienst: Merkmal-Datei, Knopf, Eingaben ──
import tempfile  # noqa: E402
import uebung_dienst as D  # noqa: E402
import uebung_kern as K  # noqa: E402
with tempfile.TemporaryDirectory() as td:
    ba_dir = pathlib.Path(td)
    (ba_dir / "daten" / "20261228").mkdir(parents=True)
    (ba_dir / "konten.json").write_text(json.dumps({"rg": K.kennwort_hash("x-1"), "kp": K.kennwort_hash("x-2")}))
    fall = {"id": "RH1", "kuerzel": "kp", "leistungen": [{"kurz": "x", "text": "Mammasonographie beidseits", "appc": "", "modalitaet": "Ultraschall", "seite": "beidseits",
            "vorlage": SO[0], "ohne_vorlage": False, "bekannt": True}]}
    for n in ("roh", "anonym", "haus"):
        (ba_dir / "daten" / "20261228" / (n + ".json")).write_text(json.dumps({"tag": "20261228", "faelle": [fall]}))
    d = D.Dienst(str(ba_dir), ablage=str(ba_dir / "ablage"))
    d.ks_prog = str(ROOT / "source_code")
    ev = [{"art": "diktat", "text": D1}, {"art": "diktat", "text": "Links ohne suspekte Herdbefunde."}]
    q = lambda k: d.nur_befund("20261228", "RH1", copy.deepcopy(ev), kuerzel=k, antworten={})  # noqa: E731
    vor = q("rg")
    check("E ohne Merkmal-Datei: kein Knopf, kein Fehler", "birads" not in vor and "Herd links" in vor["text"], vor)
    (ba_dir / "daten" / "birads_auswahl.json").write_text("{kaputt")
    check("E kaputte Merkmal-Datei: aus", "birads" not in q("rg"))
    (ba_dir / "daten" / "birads_auswahl.json").write_text(json.dumps(KAT))
    import os  # noqa: E402
    os.utime(ba_dir / "daten" / "birads_auswahl.json", (1, 1))
    st = q("rg")
    check("E rg: Startwert ein, Zeile da, Befund gleich", st["birads"]["an"] is True and len(st["birads"]["zeilen"]) == 1 and st["text"] == vor["text"], st.get("birads"))
    check("E kp im selben Fall: unverändert", "birads" not in q("kp"))
    d.birads_an_setzen("rg", False)
    check("E Knopf aus wird je Kürzel gemerkt", q("rg")["birads"]["an"] is False and D.Dienst(str(ba_dir)).birads_an("rg") is False and d.birads_an("kp"))
    check("E aus: keine Prüfzeile bei der Abgabe", d.birads_pruefen("20261228", "RH1", "rg", st["text"], st, None) == [])
    d.birads_an_setzen("rg", True)
    check("E ein: Prüfzeile für den Schreibraum, auch nach Handänderung", all(len(d.birads_pruefen("20261228", "RH1", "rg", t, st, None)) == 1 for t in (st["text"], st["text"] + "\nZusatz.")))
    v = d.sp_abgabe("20261228", "RH1", "rg", st["text"], copy.deepcopy(ev), antworten={})
    sp = d.sp_lesen("20261228", "rg", "RH1")[1]
    check("E Schreibraum: Prüfzeile in den Notizen, nie im Text", v and any("neben „Herd links 2 Uhr“" in x for x in sp["fassungen"][-1]["stand"]["notizen"]) and "neben „" not in sp["fassungen"][-1]["text"], sp)
    kl = klick(st["birads"]["zeilen"][0], "form", "wolkig")
    check("E Klick geht durch die Eingabeprüfung unverändert", D._ereignisse([kl]) == [kl], D._ereignisse([kl]))
    check("E „fest“ ebenso", D._ereignisse(fest(st)) == fest(st), D._ereignisse(fest(st)))
    check("E kaputte Klicks: abgelehnt", all(D._ereignisse([dict(kl, **x)]) is None for x in ({"id": "../x"}, {"merkmal": "<b>"}, {"wert": ""})))

# Web (nur Anzeige, ohne Browser)
r = subprocess.run(["node", "--experimental-strip-types", "--no-warnings", "birads_auswahl_test.mjs"], cwd=ROOT / "web_app", capture_output=True, text=True, encoding="utf-8")
print(r.stdout[-3000:])
check("Web: birads_auswahl_test.mjs", r.returncode == 0, r.stderr)

print("\nALLES GRÜN" if not fails else f"\n{fails} ROT")
sys.exit(1 if fails else 0)
