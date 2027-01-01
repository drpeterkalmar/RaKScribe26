#!/usr/bin/env python3
"""Gate kaiscribe-mammo-befundkonstanz-n1 (Georg Riegler 29.12.2026): Diktiert rg bei der Mammographie „Im Vergleich zur
Voruntersuchung Befundkonstanz“, steht „Im Vergleich zum <Datum des Vorbefunds> Befundkonstanz.“ vorn im Absatz Mammographie, danach
der Vorbefund wörtlich; die Zeile „Prüfen: Vorbefund vom … übernommen“ steht auf keinem Weg im Befund. Vorher wurde der Satz verschluckt.

A Vergleichssatz. B Datum. C ohne passenden Vorbefund. D Prüfzeile auf keinem Weg. E von Hand geändert. F Gegenproben kp, Ordi, Röntgen, Sono.
Alle Texte erfunden. KAISCRIBE_QUELLE=<Ordner source_code> prüft eine andere Fassung.
Aufruf: python3 tests/offline/test_mammo_befundkonstanz.py"""
import copy
import json
import os
import pathlib
import re
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools" / "uebung")]
import befund_kette as BK  # noqa: E402
import soll_faelle as S  # noqa: E402
import uebung_dienst as D  # noqa: E402
import uebung_kern as K  # noqa: E402

QUELLE = os.environ.get("KAISCRIBE_QUELLE") or str(ROOT / "source_code")
F = BK.fassung(QUELLE)
TEXTE = {"arzt": "rg", "texte": [], "regeln": []}
fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅ " if ok else "❌ ") + name + ("" if ok else f"  → {str(detail)[:1100]}"))
    fails += (not ok)


MAM = {"kurz": "MAMS", "text": "Mammographie Screening", "vorlage": "mammographie_beidseits", "mammo": "screening"}
SONO = {"kurz": "MASO", "text": "Mammasonographie beidseits", "vorlage": "mammasonographie_beidseits", "modalitaet": "Sono"}
KNIE = {"kurz": "knier", "text": "Knie re. 2 Ebenen", "appc": "", "modalitaet": "Röntgen", "seite": "rechts",
        "vorlage": "kniegelenk_in_2_ebenen", "ohne_vorlage": False, "bekannt": True}
THORAX = {"kurz": "thx", "text": "Thorax 2 Ebenen", "appc": "", "modalitaet": "Röntgen", "seite": None, "vorlage": "thorax_in_2_ebenen",
          "ohne_vorlage": False, "bekannt": True}
SATZ = "Im Vergleich zur Voruntersuchung Befundkonstanz."
NEU = "Im Vergleich zum 03.05.2024 Befundkonstanz."
MT = "Kein suspekter Herdbefund. Cutis und Subcutis blande."


def vb(mammo=MT, birads="2", datum="2024-05-03", erg="Unaufällige Mammae beidseits.", sono="Keine suspekte Läsion."):
    return {"datum": datum, "kurz": "MAMS", "untersuchung": "Mammographie Screening", "mammo": True, "werte": {"acr": "B", "birads": birads},
            "text": "Mammographie beidseits – Screening\n\nInspektion und Palpation: Unauffällig.\n\nMammographie: " + mammo
            + (f"\n\nSonographie: {sono}" if sono else "") + f"\n\nErgebnis:\n{erg}\nACR: B\nBIRADS: {birads}\n\nVerlaufskontrolle in zwei "
            "Jahren empfehlenswert.\n\nErstbefunder:\t\tZweitbefunder:\nDr. Erst\t\tDr. Zweit"}


def nb(*texte, v="std", leist=(MAM, SONO), k="rg", uebung="rg", **kw):
    evs = [{"art": "diktat", "text": t} for t in texte]
    return F.nur_befund(evs, [dict(x) for x in leist], None, vorbefund=vb() if v == "std" else copy.deepcopy(v), kuerzel=k, uebung=uebung,
                        texte=TEXTE if uebung == "rg" else None, antworten={}, **kw) or {"text": "", "hinweise": []}


def absatz(st, name="Mammographie"):
    return next((z[len(name) + 2:] for z in st["text"].split("\n") if z.startswith(name + ": ")), "")


def erg(st):
    return st["text"].split("## Ergebnis\n", 1)[1] if "## Ergebnis\n" in st["text"] else ""


E0 = "Unaufällige Mammae beidseits.\nACR: B\nBIRADS: 2"        # alter Tippfehler bleibt (Regel 6)
VGL = re.compile(r"im vergleich|verglichen", re.I)

# ── A Vergleichssatz ──
a = nb(SATZ)
check("A1 Befundkonstanz: Vergleich mit Datum zuerst, dann der Vorbefund wörtlich", absatz(a) == f"{NEU} {MT}", a["text"])
check("A2 Sonographie, Ergebnis, ACR, BI-RADS wörtlich, kein Vergleich im Ergebnis", absatz(a, "Sonographie") == "Keine suspekte Läsion."
      and erg(a) == E0, a["text"])
for name, t in (("zweimal, einmal getrennt geschrieben", ["Im Vergleich zur Voruntersuchung Befund Konstanz.", SATZ]), ("in einem Abschnitt", [SATZ + " " + SATZ]),
                ("mit Überschrift", ["Mammographie: " + SATZ]), ("Überschrift ohne Doppelpunkt", ["Mammographie im Vergleich zur Voruntersuchung Befundkonstanz"]),
                ("nur „Befundkonstanz“", ["Befundkonstanz."]), ("idem", ["Idem."]), ("letzte Voruntersuchung", ["Im Vergleich zur letzten Voruntersuchung Befundkonstanz."]),
                ("Verglichen mit", ["Verglichen mit der Voruntersuchung Befundkonstanz."]), ("nachgestellt", ["Befundkonstanz zum Vorbefund."])):
    s = nb(*t)
    check(f"A3 {name}: ein Vergleich, gleicher Befund", s["text"] == a["text"] and NEU in s["text"], s["text"])
for t, soll in (("Unverändert zur Voruntersuchung.", "unveränderter Befund"), ("Im Vergleich zur Voruntersuchung keine wesentliche Befundänderung.", "keine wesentliche Befundänderung"),
                ("Keine Änderung.", "keine Änderung"), ("Im Vergleich zur Voruntersuchung stationär.", "stationärer Befund")):
    s = nb(t)
    check(f"A4 Formel „{t}“ im Wortlaut", absatz(s) == f"Im Vergleich zum 03.05.2024 {soll}. {MT}", s["text"])
s = nb("Im Vergleich zur Voruntersuchung Befundkonstanz, BI-RADS 1.")
check("A5 im selben Satz diktierter BI-RADS gilt", absatz(s).startswith(NEU) and "BIRADS: 1" in erg(s) and "BIRADS: 2" not in s["text"], s["text"])
for alt, neu in (("Verglichen zur Voruntersuchung vom 07.12.2022 beidseits unverändert vereinzelte insuspekte Verkalkungen. " + MT,
                  "Beidseits unverändert vereinzelte insuspekte Verkalkungen. " + MT),
                 ("Im Vergleich zur Voruntersuchung vom 14.11. 2019 Befundkonstanz. " + MT, MT), ("Vergleich mit einer Untersuchung Dezember 22. Keine Befundänderung. " + MT, MT),
                 ("Im Vergleich zu 2021 zeigt sich kein neuer Herd. " + MT, "Es zeigt sich kein neuer Herd. " + MT),
                 ("Kein neuer Herd im Vergleich zur Voruntersuchung vom 3. Mai 2021. " + MT, "Kein neuer Herd. " + MT),
                 ("Im Vergleich zur Gegenseite dichter. " + MT, "Im Vergleich zur Gegenseite dichter. " + MT), ("Im Vergleich zur Voruntersuchung unverändert.", "")):
    s = nb(SATZ, v=vb(alt))
    check(f"A6 alter Vergleich ersetzt: „{alt[:48]}…“", absatz(s) == f"{NEU} {neu}".strip(), s["text"])
s = nb(SATZ, v=vb(erg="Unveränderter Befund im Vergleich zur Voruntersuchung vom 07.12.2022."))
check("A7 Ergebnis des Vorbefunds nur Vergleich: Aussage bleibt, kein Datum", erg(s) == "Unveränderter Befund.\nACR: B\nBIRADS: 2", s["text"])
H = "Rechts oben außen neuer Herdbefund mit 6 mm."
for reihe in ([SATZ, H], [H, SATZ]):
    s = nb(*reihe)
    check("A8 zusätzlich diktierter Herd bleibt" + (" (vorher diktiert)" if reihe[0] == H else ""), absatz(s).startswith(NEU) and H in absatz(s) and erg(s) == H + "\nACR: B"
          and len(VGL.findall(s["text"])) == 1 and "BI-RADS bitte diktieren" in s["hinweise"], s["text"])   # Schalter mammo_herd (01.01.2027): Normalsatz und alter Wert weg
s = nb("Sonographie: Im Vergleich zur Voruntersuchung größenkonstante Zyste rechts 4 mm.", SATZ)
check("A9 selbst diktierter Vergleich in der Sonographie bleibt ganz", "Im Vergleich zur Voruntersuchung größenkonstante Zyste rechts 4 mm." in absatz(s, "Sonographie"), s["text"])
s = nb(SATZ, leist=(MAM,))
check("A10 ohne Sono heute: keine Sonographie", "Sonographie" not in s["text"] and absatz(s) == f"{NEU} {MT}", s["text"])
check("A11 Rückgängig: wie vorher", nb(SATZ, "Rückgängig.")["text"] == nb()["text"])
check("A12 der Vergleichssatz gilt als diktiert (Farbe)", any(a["text"][x:y] == NEU for x, y in a["diktiert"]), a["diktiert"])

# ── B Datum ──
s = nb("Im Vergleich zur Voruntersuchung vom 3.5.2024 Befundkonstanz.")
check("B1 gleiches Datum diktiert: kein Hinweis", s["text"] == a["text"] and not any("Vergleichsdatum" in h for h in s["hinweise"]), (s["text"], s["hinweise"]))
for t, d in (("Im Vergleich zur Voruntersuchung vom 1.2.2023 Befundkonstanz.", "zum 01.02.2023"), ("Im Vergleich zum 1. Februar 2023 Befundkonstanz.", "zum 01.02.2023"),
             ("Im Vergleich zu 2023 Befundkonstanz.", "zu 2023")):
    s = nb(t)
    check(f"B2 „{t}“: sein Datum gilt, Hinweis daneben", absatz(s) == f"Im Vergleich {d} Befundkonstanz. {MT}"
          and any("Vergleichsdatum" in h and "03.05.2024" in h for h in s["hinweise"]) and "Vergleichsdatum" not in s["text"], (s["text"], s["hinweise"]))
for d in ("", None, "unbekannt"):
    s = nb(SATZ, v=vb(datum=d))
    check(f"B3 Vorbefund-Datum {d!r}: ohne Datum, nie geraten, ein Vergleich, nichts im Ergebnis", absatz(s) == f"{SATZ} {MT}" and erg(s) == E0
          and "übernommen" not in s["text"], s["text"])

# ── C ohne passenden Vorbefund ──
AUFF = {"status": "fertig", "befund": "auffaellig", "zeilen": ["RH 1 · Mammo · auffällig"], "eintraege": []}
VARA = {"status": "fertig", "befund": "unauffaellig", "zeilen": [], "eintraege": [{"abgleich": [{"art": "vara", "score": 80}]}]}
DOPPEL = dict(vb(), werte={"acr": "B", "birads": "4"})
for name, kw in (("keiner", {"v": None}), ("BI-RADS 3", {"v": vb(birads="3")}), ("BI-RADS 0", {"v": vb(birads="0")}), ("Doppelbefundung anders", {"v": DOPPEL}),
                 ("auffälliger Vorschlag", {"senf": AUFF}), ("Vara ab 76", {"senf": VARA})):
    s, o = nb(SATZ, **kw), nb(**kw)
    check(f"C1 {name}: „Befund bitte diktieren“ bleibt, nichts übernommen", "Befund bitte diktieren" in o["text"] and "Befund bitte diktieren" in s["text"]
          and "Herdbefund" not in s["text"] and "BIRADS:" not in s["text"] and "## Ergebnis" not in s["text"] and "03.05.2024 Befund" not in s["text"], s["text"])
    check(f"C2 {name}: kein Hinweis auf übernommenen Text", not any("Text stammt" in h for h in s["hinweise"] + o["hinweise"]))
    s = nb("Unauffälliges Parenchym beidseits.", SATZ, **kw)
    check(f"C3 {name}: nach einem diktierten Satz auch nichts übernommen", "Herdbefund" not in s["text"] and "BIRADS:" not in s["text"]
          and "Unauffälliges Parenchym beidseits." in s["text"], s["text"])
s = nb(SATZ, senf=AUFF)
check("C4 gesperrt: der Satz selbst geht nicht verloren", SATZ in s["text"], s["text"])
s = nb("Unverändert.", senf=AUFF)
check("C5 gesperrt und nur „Unverändert.“: wie Georg 18.12.2026", s["text"].endswith("## Befund\nUnverändert."), s["text"])

# ── D Prüfzeile auf keinem Weg ──
ZEILE = re.compile(r"Vorbefund vom.*übernommen")
o = nb()
check("D1 ohne Vergleichssatz: Vorbefund wie bisher, kein Vergleich, keine Prüfzeile", absatz(o) == MT and erg(o) == E0 and "⚠" not in o["text"]
      and not VGL.search(o["text"]), o["text"])
check("D2 Hinweis nur neben dem Befund", "Text stammt vom Vorbefund vom 03.05.2024" in o["hinweise"] and "Text stammt" not in o["text"], o["hinweise"])
for t in ([SATZ], [H], ["Ergebnis: Unauffälliger Befund. BI-RADS 1."], ["Mammographie: Neuer Herd links 9 mm. BI-RADS 4."], ["Prüfzeile weg."], ["Unverändert."], [SATZ, "Fertig."]):
    s = nb(*t)
    check(f"D3 nach „{t[0][:40]}“: keine Prüfzeile, Hinweis bleibt", not ZEILE.search(s["text"]) and "Text stammt vom Vorbefund vom 03.05.2024" in s["hinweise"], (s["text"], s["hinweise"]))

with tempfile.TemporaryDirectory() as td:
    basis = pathlib.Path(td) / "basis"
    basis.mkdir()
    (basis / "konten.json").write_text(json.dumps({"rg": K.kennwort_hash("x-1"), "kp": K.kennwort_hash("x-2")}))
    fa = [{"id": f"{n}/{k}", "art": "nurbefund", "kuerzel": k, "leistungen": [MAM, SONO], "vorbefund": vb(), "ereignisse": [], "senf": se}
          for n, se in (("mit", None), ("gesperrt", AUFF)) for k in ("rg", "kp", "yy")]
    ids = S.basis_bauen(str(basis), quelle=QUELLE, faelle=fa)
    d = D.Dienst(str(basis), ablage=str(pathlib.Path(td) / "a"))
    d.ks_prog = QUELLE
    vor = d.geruest(S.SOLL_TAG)["faelle"]
    for fid, rh in ids.items():
        st = d.nur_befund(S.SOLL_TAG, rh, [], kuerzel="rg", antworten={}) or {"text": ""}
        g = vor[rh]["rg"]["text"]
        check(f"D4 {fid}: vorgerechnetes Gerüst = Öffnen im Dienst, ohne Prüfzeile", g and st["text"] == g and not ZEILE.search(g.replace("kein Vorbefund", "")), (g, st["text"]))
        check(f"D5 {fid}: Sperre wirkt weiter", ("Befund bitte diktieren" in g) == fid.startswith("gesperrt"), g)
        x = d.nur_befund(S.SOLL_TAG, rh, [{"art": "diktat", "text": SATZ}], kuerzel="rg", antworten={})
        check(f"D6 {fid}: Diktat im Dienst", (NEU in x["text"]) == fid.startswith("mit"), x["text"])
    ALT = "## Mammographie beidseits\n\n## Befund\n⚠ Prüfen: Vorbefund vom 03.05.2024 übernommen – bitte prüfen\nMammographie: Text."
    if hasattr(d, "anzeige_text"):
        check("D7 Korrigieren-Fenster: ältere Abgabe ohne die Zeile, sonst gleich; kp unverändert", d.anzeige_text(ALT, "rg") == ALT.replace(
            "⚠ Prüfen: Vorbefund vom 03.05.2024 übernommen – bitte prüfen\n", "") and d.anzeige_text(ALT, "kp") == ALT and d.anzeige_text(None, "rg") is None)
    import mamma_zaehlung as MZ
    z = MZ.zaehlen(d, tage=[S.SOLL_TAG])["befundkonstanz"] if hasattr(MZ, "konstanz") else {}
    check("D9 Zählung am Übungsserver: nur Zahlen, alle Prüfungen", z == {n: 3 for n in ("faelle", "datum_bekannt", "datum_stimmt", "ein_vergleich", "ohne_pruefzeile",
                                                                                   "ergebnis_ohne_vergleich", "acr_birads_gleich")}, z)
    LEIST = [dict(MAM), dict(SONO)]
    k1 = F.befund("Unauffälliger Befund. BI-RADS 1.", LEIST, None, {}, vb(), "rg", geruest=o["text"])
    k0 = F.befund("Unauffälliger Befund. BI-RADS 1.", LEIST, None, {}, vb(), "rg", geruest="")
    check("D8 klassischer Weg ersetzt das Gerüst wie bisher", k1 == k0)

# ── E von Hand geändert ──
hand = a["text"].replace("blande.", "blande (Hand).")
s = nb(SATZ, basis=hand)
check("E1 nochmals diktiert: ein Vergleich, Handänderung bleibt", absatz(s) == f"{NEU} Kein suspekter Herdbefund. Cutis und Subcutis blande (Hand).", s["text"])
s = nb("Links neue Verkalkung.", basis=hand)
check("E2 weiter diktiert: Prüfzeilen wie sonst, Hinweis bleibt", "BI-RADS bitte diktieren" in s["hinweise"] and erg(s) == "Links neue Verkalkung.\nACR: B" and not ZEILE.search(s["text"])
      and any("Text stammt" in h for h in s["hinweise"]), (s["text"], s["hinweise"]))
s = nb(basis=hand, senf=AUFF)
check("E3 auffälliger Vorschlag kommt später: Sperre wirkt auch jetzt", "Befund bitte diktieren" in s["text"] and "Herdbefund" not in s["text"], s["text"])
s = nb(SATZ, basis="## Mammographie beidseits und Mammasonographie beidseits\n\n## Befund\n")
check("E4 Befund geleert: Vorbefund kommt mit dem Vergleich zurück", absatz(s) == f"{NEU} {MT}" and erg(s) == E0, s["text"])
s = nb(SATZ, basis="## Mammographie beidseits\n\n## Befund\nMammographie: Eigener Text.\n\n## Ergebnis\nEigenes Ergebnis.\nBIRADS: 1")
check("E5 eigener Text: nur der Vergleich davor", absatz(s) == f"{NEU} Eigener Text." and erg(s) == "Eigenes Ergebnis.\nBIRADS: 1", s["text"])

# ── F Gegenproben ──
s = nb(SATZ, uebung=False)
check("F1 Ordi (rg): unverändert mit Prüfzeile", ZEILE.search(s["text"]) and absatz(s) == MT and not any("Text stammt" in h for h in s["hinweise"]), s["text"])
VBK = {"datum": "2024-05-03", "kurz": "knier", "untersuchung": "Knie re. 2 Ebenen", "text": "Kniegelenk rechts in 2 Ebenen\n\nBefund:\nGeringe Gelenkspaltverschmälerung "
       "medial.\n\nErgebnis:\nGeringgradige Gonarthrose."}
faelle = [({"k": "kp", "uebung": u, "leist": le, "v": v}) for le, v in (((MAM, SONO), vb()), ((KNIE,), VBK)) for u in ("kp", False)]
faelle += [{"leist": (KNIE,), "v": VBK}, {"leist": (KNIE,), "v": None}, {"leist": (THORAX,), "v": None}, {"leist": (SONO,), "v": vb()}]
DIKT = ([], [SATZ], ["Im Vergleich zum 3. Mai 2024 Befundkonstanz."], ["Unverändert."], ["Im Vergleich zur Voruntersuchung Befundkonstanz, sonst unauffällig."])
mit = [nb(*t, **kw) for kw in faelle for t in DIKT]
with F._eingesetzt():
    import nur_befund as M  # noqa: E402
    schalter = M.regeln().pop("mammo_befundkonstanz", None)
ohne = [nb(*t, **kw) for kw in faelle for t in DIKT]
s = nb(SATZ)
with F._eingesetzt():
    M.regeln()["mammo_befundkonstanz"] = schalter or {}
check("F2 kp, Röntgen, Thorax, Mamma-Sono allein: bit-gleich mit und ohne Schalter", mit == ohne and any(x["text"] for x in mit))
check("F3 Schalter aus: Verhalten wie vorher", bool(ZEILE.search(s["text"])) and absatz(s) == MT, s["text"])
check("F4 Schalter: Übung und Ordi nur rg", schalter is not None and schalter["uebung"] == ["rg"] and schalter["ordi"] == ["rg"])
s = nb(SATZ, leist=(THORAX, MAM))
check("F5 Thorax + Mammographie: Vergleich bei der Mammographie mit Vorbefund", absatz(s) == f"{NEU} {MT}" and "## Thorax" in s["text"], s["text"])
s = nb("Thorax: Geringe Kardiomegalie.", "Mammographie unverändert.", leist=(THORAX, MAM))
check("F6 nur die Mammographie genannt: Thorax bleibt wie diktiert", absatz(s).startswith("Im Vergleich zum 03.05.2024 unveränderter Befund.")
      and len(VGL.findall(s["text"])) == 1 and "ardiomegalie" in s["text"], s["text"])

print(f"\n{'ALLE GRÜN' if not fails else f'{fails} ROT'}")
sys.exit(1 if fails else 0)
