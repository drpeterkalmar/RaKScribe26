"""Gate kaiscribe-phlebo-vorlage-n1 (Georg 11.12.2026, Übung 09.12. RH46: „Gibt es für die Phlebographie schon einen
Standardbefund? … es wurde nur der diktierte Text übernommen“). Die Brücke ordnete den Phlebographie-Leistungen der Praxis
keine Vorlage zu („?“, Katalog führt sie als Sono) → nur Diktat. Jetzt:
  1. Leistung „Phlebographie bds./re./li.“ (auch alte „… unt. Extrem.“ → Beinphlebographie) → Aszendierende
     Pressphlebographie beider Beine / des rechten / des linken Beins; obere Extremität und ohne Seite: unverändert.
  2. Diktat „Pressphlebographie …“ ohne CAS: Vorlage nach der Seite (EXE = Web über vorlagen_erreichbar_test).
  3. Diktat-Vorlage (rechts/Beinphlebo) ↔ CAS-Leistung bds. → die CAS-Vorlage (Seite aus CAS).
  4. KM-Standard Georg 11.12.2026 wörtlich: „50ml und nach öffnen 50ml je bein. Wenn was anderes diktiert wird immer
     ändern.“ – Vorlage trägt den Standardsatz ohne Präparat; diktierte Menge/Präparat ersetzt ihn (befund_regeln.phlebo_km).
  5. Ganze EXE-Kette (pipeline.befund_aus_diktat, KI-Attrappe): phlebo2 bds. normal (Bypass, beide Seiten, Ergebnis
     nummeriert je Seite), phlebo re. mit diktiertem Befund (KI-Antwort, KM laut Diktat, Wächter lassen den Befund stehen).
Synthetische Diktate, keine Patientendaten.  Aufruf: python3 tests/offline/test_phlebo_vorlage.py"""
import json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "source_code"))
import befund_regeln as br  # noqa: E402
import cas_vorlagen as cv  # noqa: E402
import detect  # noqa: E402
import pipeline as pl  # noqa: E402

T = json.loads((ROOT / "templates.json").read_text(encoding="utf-8"))
DISPLAY = [v.get("display_name", "") for v in T.values()]
PROMPT = (ROOT / "radiology_prompt.txt").read_text(encoding="utf-8")
RE, LI, BDS = cv.PHLEBO["rechts"], cv.PHLEBO["links"], cv.PHLEBO["beidseits"]
STANDARD = ("Anlegen einer Staubinde in der Knöchelregion. Punktion einer Fußrückenvene sowie Applikation von 50 ml "
            "Kontrastmittel. Danach Öffnen der Staubinde sowie neuerliche Applikation von 50 ml über das oberflächliche "
            "Venensystem.")
fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else f"\n{detail}\n")
    fails += 0 if ok else 1


def L(kurz, text, seite=None, vorlage=None, mod="Sono"):
    # wie die Brücke (ris-mods katalog/kuerzel_vorlage.tsv: phlebo2/phlebol/phlebor „?“, APPC Sono)
    return {"kurz": kurz, "text": text, "appc": "", "modalitaet": mod, "seite": seite, "vorlage": vorlage,
            "ohne_vorlage": False, "bekannt": True}


PHLEBO2 = L("phlebo2", "Phlebographie bds.", "beidseits")
PHLEBOR = L("phlebor", "Phlebographie re.", "rechts")
PHLEBOL = L("phlebol", "Phlebographie li.")                     # ohne Seite von der Brücke → aus dem Text
PHUB = L("phub", "Phlebographie bds.unt.Extrem.", None, "beinphlebographie", "Röntgen")
OBEN = L("PHOL", "Phlebographie linke obere Extremität", "links")
OHNE_SEITE = L("R806", "Phlebographie pro Extremität")

# ───────────────────────────── 1. Vorlagen + CAS-Leistung → Vorlage ─────────────────────────────
check("Vorlagen da: rechts (bisheriger Key), links, beider Beine", all(k in T for k in (RE, LI, BDS)))
check("Titel Langform mit Seite", T[RE]["display_name"].endswith("des rechten Beins")
      and T[LI]["display_name"].endswith("des linken Beins") and T[BDS]["display_name"].endswith("beider Beine"))
for k in (RE, LI):
    check(f"{k}: KM-Standardsatz Georg (50 + 50 ml, ohne Präparat)", STANDARD in T[k]["body"], T[k]["body"])
b = T[BDS]["body"]
check("bds.: KM-Standard je Bein, Abschnitte Rechts:/Links:, Ergebnis je Seite",
      "50 ml Kontrastmittel je Bein" in b and "50 ml je Bein über das oberflächliche" in b
      and "\nRechts: Die tiefen" in b and "\nLinks: Die tiefen" in b
      and T[BDS]["ergebnis"] == "Unauffälliger Befund rechts.\nUnauffälliger Befund links.", b)
check("kein Präparat in den Phlebo-Vorlagen (nur wenn diktiert)",
      not any(p.lower() in T[k]["body"].lower() for k in (RE, LI, BDS) for p in br.KM_PRAEPARATE))
for l, soll in ((PHLEBO2, BDS), (PHLEBOR, RE), (PHLEBOL, LI), (PHUB, BDS), (OBEN, None), (OHNE_SEITE, None)):
    c = cv.CasHinweis([l], T)
    check(f"CAS {l['kurz']} „{l['text']}“ → {soll}", c.alle[0].vorlage == soll and cv.leistung_vorlage(l, T) == soll,
          (c.alle[0].vorlage, cv.leistung_vorlage(l, T)))
c = cv.CasHinweis([PHLEBO2], T)
check("CAS phlebo2: Modalität Röntgen (nicht Sono laut APPC), Label „Phlebographie bds.“",
      c.alle[0].modalitaet == "Röntgen" and c.alle[0].label == "Phlebographie bds.", (c.alle[0].modalitaet, c.alle[0].label))
check("andere Leistung bleibt unberührt", cv.phlebo_vorlage("sonografie_beinvenen", "Phlebographie bds.", "beidseits", T)
      == "sonografie_beinvenen")

# ───────────────────────────── 2. Erkennung aus dem Diktat (ohne CAS) ─────────────────────────────
for d, soll in (("Aszendierende Pressphlebographie rechts unauffällig", RE),
                ("Pressphlebographie links: Insuffizienz der V. saphena magna", LI),
                ("Aszendierende Pressphlebographie beider Beine unauffällig", BDS),
                ("Pressphlebographie bds. unauffällig", BDS),
                ("Aszendierende Pressphlebographie des linken Beins rechts unauffällig", LI),
                ("Aszendierende Pressphlebographie unauffällig", RE),
                ("Beinphlebographie unauffällig", "beinphlebographie")):
    check(f"Diktat „{d}“ → {soll}", detect.detect_template(d, T) == soll, detect.detect_template(d, T))

# ───────────────────────────── 3. Abgleich Diktat ↔ CAS ─────────────────────────────
erkennen = lambda t: detect.detect_template(t, T)  # noqa: E731
for d in ("Pressphlebographie rechts: unauffällig.", "Phlebographie: unauffällig.", "Unauffällig.",
          "Stammvarikose der V. saphena magna links."):
    w = cv.wahl(d, cv.CasHinweis([PHLEBO2], T), T, erkennen)
    check(f"CAS phlebo2 + Diktat „{d}“ → beider Beine", w.vorlage == BDS, w.vorlage)
w = cv.wahl("Phlebographie: unauffällig.", cv.CasHinweis([PHLEBOL], T), T, erkennen)
check("CAS phlebol + Diktat „Phlebographie …“ (Beinphlebo) → linkes Bein", w.vorlage == LI, w.vorlage)

# ───────────────────────────── 4. KM laut Diktat (phlebo_km) ─────────────────────────────
r = "## X\n\n## Befund\n" + STANDARD + "\n"
check("ohne KM im Diktat: Standard bleibt", br.phlebo_km(r, "unauffällig") == (r, []))
o, a = br.phlebo_km(r, "70 ml Iomeron, nach Öffnen 30 ml, unauffällig")
check("diktiert 70 ml Iomeron + 30 ml → beide ersetzt",
      "Applikation von 70 ml Iomeron." in o and "neuerliche Applikation von 30 ml über" in o and len(a) == 2, o)
o, _ = br.phlebo_km(r, "zweimal 60 ml Optiray")
check("„zweimal 60 ml Optiray“ → 60 + 60 ml Optiray", "60 ml Optiray." in o and "neuerliche Applikation von 60 ml" in o, o)
o, _ = br.phlebo_km(r, "100 ml")
check("eine Menge diktiert → erste Applikation, nach Öffnen Standard",
      "Applikation von 100 ml Kontrastmittel." in o and "neuerliche Applikation von 50 ml" in o, o)
o, a = br.phlebo_km(r.replace("Kontrastmittel", "Iomeron"), "unauffällig")
check("nicht diktiertes Präparat (KI) → „Kontrastmittel“", "50 ml Kontrastmittel." in o and a, o)

# ───────────────────────────── 5. ganze EXE-Kette mit KI-Attrappe ─────────────────────────────
prompts = []


def ctx(antwort, leistungen):
    def llm(p):
        prompts.append(p)
        return antwort
    return pl.Kontext(templates=T, display_names=DISPLAY, prompt=PROMPT, llm=llm, log=lambda *a: None,
                      cas=cv.CasHinweis(leistungen, T))


# 5a phlebo2 bds., Diktat normal → Bypass (ohne KI)
e = pl.befund_aus_diktat("Phlebographie unauffällig.", ctx("SOLL NICHT GERUFEN WERDEN", [PHLEBO2]))
rep = e.report
check("phlebo2 bds. normal: ohne KI (Bypass), Titel „Aszendierende Pressphlebographie beider Beine“",
      not prompts and rep.startswith("## Aszendierende Pressphlebographie beider Beine\n"), rep)
check("phlebo2 bds. normal: KM-Standard je Bein + Rechts:/Links: mit Normalsätzen",
      "50 ml Kontrastmittel je Bein" in rep and rep.count("Freier Abstrom über die Beckenvenen.") == 2
      and "Rechts: Die tiefen" in rep and "Links: Die tiefen" in rep, rep)
check("phlebo2 bds. normal: Ergebnis je Seite nummeriert",
      "## Ergebnis\n1. Unauffälliger Befund rechts.\n2. Unauffälliger Befund links." in rep, rep)
check("phlebo2 bds. normal: keine Prüfzeile „nicht diktiert“", not e.cas_hinweise, e.cas_hinweise)

# 5b phlebor re. mit diktiertem Befund → KI; Antwort wie eine gute KI (Normalsatz ersetzt, Präparat erfunden → neutral)
DIKTAT = ("Phlebographie rechts, 80 ml Iomeron und nach Öffnen 20 ml. Beim Pressen retrograder Blutstrom in die "
          "V. saphena magna, komplette Insuffizienz im Stadium III. Sonst unauffällig.")
KI = ("## Aszendierende Pressphlebographie des rechten Beins\n\n## Befund\nAnlegen einer Staubinde in der Knöchelregion. "
      "Punktion einer Fußrückenvene sowie Applikation von 50 ml Kontrastmittel. Danach Öffnen der Staubinde sowie neuerliche "
      "Applikation von 50 ml über das oberflächliche Venensystem.\nDie tiefen Unterschenkelvenen paarig angelegt, unauffällig "
      "kontrastiert. Die V. poplitea sowie die V. femoralis superficialis regelrecht verlaufend, zeigen unauffälligen "
      "Klappenapparat. Freier Abstrom über die Beckenvenen. Beim Pressen retrograder Blutstrom in die V. saphena magna.\n\n"
      "## Ergebnis\nKomplette Insuffizienz der V. saphena magna im Stadium III.")
prompts.clear()
e = pl.befund_aus_diktat(DIKTAT, ctx(KI, [PHLEBOR]))
rep = e.report
check("phlebor + Befund: KI mit Vorlage des rechten Beins + <phlebographie>-Hinweis",
      len(prompts) == 1 and "<untersuchung>Aszendierende Pressphlebographie des rechten Beins</untersuchung>" in prompts[0]
      and "<phlebographie>" in prompts[0] and "BEIDE BEINE" not in prompts[0], prompts[:1])
check("phlebor + Befund: KM laut Diktat (80 ml Iomeron, nach Öffnen 20 ml)",
      "Applikation von 80 ml Iomeron." in rep and "neuerliche Applikation von 20 ml" in rep, rep)
check("phlebor + Befund: diktierter Saphena-Satz ersetzt den Normalsatz, Ergebnis = Diktat",
      "retrograder Blutstrom in die V. saphena magna" in rep and "kein retrograder Blutstrom" not in rep
      and "Komplette Insuffizienz der V. saphena magna im Stadium III." in rep, rep)
check("phlebor + Befund: Titel rechts, Rest der Normalsätze bleibt",
      rep.startswith("## Aszendierende Pressphlebographie des rechten Beins") and "Freier Abstrom über die Beckenvenen." in rep,
      rep)

# 5c bds. mit Pathologie links → KI-Hinweis BEIDE BEINE
prompts.clear()
pl.befund_aus_diktat("Links Stammvarikose der V. saphena magna.", ctx(KI.replace("des rechten Beins", "beider Beine"),
                                                                       [PHLEBO2]))
check("phlebo2 + Pathologie: Prompt mit Vorlage beider Beine und Seiten-Regel",
      prompts and "<untersuchung>Aszendierende Pressphlebographie beider Beine</untersuchung>" in prompts[0]
      and "BEIDE BEINE" in prompts[0], prompts[:1])

# 5d ohne CAS-Phlebo: Prompt bit-gleich (kein <phlebographie>)
prompts.clear()
pl.befund_aus_diktat("Kniegelenk rechts: Gonarthrose.", ctx("## Kniegelenk rechts in 2 Ebenen\n\n## Befund\nx\n\n## Ergebnis\ny",
                                                            []))
check("andere Region: kein <phlebographie>-Block", prompts and "<phlebographie>" not in prompts[0])

# ───────────────────────────── 6. Satz-Bibliothek (phlebo.py) – AN seit Georgs „Passt“ (14.12.2026) ─────────────────────────────
import phlebo  # noqa: E402

DREI = ("Rechts unauffällig. Links Thrombose der V. poplitea. Links komplette Insuffizienz der V. saphena magna im Stadium "
        "III. Zusätzlich links Cockett-Perforansinsuffizienz 12 cm proximal der Innenknöchelspitze.")
check("Bibliothek ist AN (AKTIV = True, Georg 14.12.2026 „Passt“) → Zusatz im Prompt bei diktierter Pathologie",
      phlebo.AKTIV is True and "Satz-Bibliothek" in cv.phlebo_block(BDS, DREI))
check("ohne Pathologie im Diktat: kein Bibliotheks-Zusatz (Prompt wie bisher)",
      "Satz-Bibliothek" not in cv.phlebo_block(BDS, "Rechts und links unauffällig."))
check("Ziel-Normalsätze stehen wörtlich in allen drei Vorlagen",
      all(n in T[k]["body"] for n in phlebo.NORMAL.values() for k in (RE, LI, BDS)))
check("N2 getrennt: Poplitea- und Femoralis-Teil sind eigene Normalsätze aus dem N2-Wortlaut",
      phlebo.TEIL["poplitea"] == "Die V. poplitea regelrecht verlaufend, zeigt unauffälligen Klappenapparat."
      and phlebo.TEIL["femoralis"] == "Die V. femoralis superficialis regelrecht verlaufend, zeigt unauffälligen "
                                     "Klappenapparat.", phlebo.TEIL)
ZIELE = set(phlebo.NORMAL) | set(phlebo.TEIL) | {"etage", "leitvene"}
check("15 Pathologien, jede mit Quelle, Ziel, Art, Befund-Muster", len(phlebo.PATHOLOGIEN) == 15
      and all(p["quelle"] and p["befund"] and p["art"] in ("ersetzt", "nach") and p["ziel"] in ZIELE
              for p in phlebo.PATHOLOGIEN))
# Wortlaut = freigegebener Vorschlag (docs/phlebo_satzbibliothek_vorschlag.md, Georg 14.12.2026 „Passt“) – Befund-Sätze
# der Bibliothek stehen (bis auf Platzhalter-Schreibweise) im Vorschlag
VORSCHLAG = (ROOT / "docs" / "phlebo_satzbibliothek_vorschlag.md").read_text(encoding="utf-8")
_kern = lambda t: [x.strip(" .,") for x in __import__("re").split(r"\{[^}]*\}", t) if len(x.strip(" .,")) > 12]  # noqa: E731
abw = [(p["id"], k) for p in phlebo.PATHOLOGIEN for k in _kern(p["befund"]) + _kern(p["ergebnis"]) if k not in VORSCHLAG]
check("Wortlaut der Bibliothek = freigegebener Vorschlag (Befund- und Ergebnis-Sätze)", not abw, abw)
t = phlebo.erkennen(DREI)
check("3 Pathologien links erkannt (TVT popliteal → nur Poplitea-Teil, Magna → Stammvenen-Satz, Perforans danach)",
      [(x["id"], x["ziel"], x["seite"]) for x in t] == [("tvt", "poplitea", "links"), ("magna", "stammvenen", "links"),
                                                       ("perforans", "stammvenen", "links")], t)
for d in ("Kein Hinweis auf Thrombose.", "Keine Perforansinsuffizienz.", "Beim Pressen kein retrograder Blutstrom in die "
          "V. saphena magna.", "Zustand nach Thrombose vor Jahren, unauffällig.", "Unauffällig."):
    check(f"verneint/anamnestisch nicht als Pathologie: „{d}“", phlebo.erkennen(d) == [], phlebo.erkennen(d))
check("Postthrombotisch ≠ frische Thrombose", [x["id"] for x in phlebo.erkennen("Postthrombotische Veränderungen der "
                                                                               "Unterschenkelvenen.")] == ["postthrombotisch"])
# je Pathologie ein Diktat → richtige Pathologie + Ziel (Gruppen: tiefe Venen, Stammvenen/oberflächlich, Becken/Weichteile)
JE = [("Thrombose der V. femoralis superficialis.", "tvt", "femoralis"),
      ("Thrombose der V. poplitea und der V. femoralis.", "tvt", "poplitea_femoralis"),
      ("Muskelvenenthrombose der medialen Gastrocnemiusgruppe.", "muskelvenenthrombose", "unterschenkel"),
      ("Postthrombotische Veränderungen der V. poplitea.", "postthrombotisch", "poplitea"),
      ("Chronischer Verschluss der V. femoralis mit Kollateralen.", "verschluss", "femoralis"),
      ("Regressiv veränderte tiefe Unterschenkelvenen.", "regressiv", "unterschenkel"),
      ("Sekundäre Insuffizienz der V. poplitea.", "klappen_tief", "poplitea"),
      ("Komplette Insuffizienz der V. saphena magna im Stadium III.", "magna", "stammvenen"),
      ("Insuffizienz der V. saphena parva.", "parva", "stammvenen"),
      ("Insuffizienz der V. saphena accessoria anterior.", "accessoria", "stammvenen"),
      ("Dodd'sche Perforansinsuffizienz.", "perforans", "stammvenen"),
      ("Seitenastvarikose am Unterschenkel.", "seitenast", "stammvenen"),
      ("Zustand nach Crossektomie, Leistenrezidiv.", "crossektomie", "stammvenen"),
      ("Kompression der V. iliaca communis links.", "becken", "becken"),
      ("Die V. femoralis gedoppelt.", "doppelung", "femoralis"),
      ("Distales Subcutanödem des Unterschenkels.", "oedem", "becken")]
for d, pid, ziel in JE:
    t = phlebo.erkennen(d)
    check(f"Pathologie „{d}“ → {pid} ({ziel})", t and (t[0]["id"], t[0]["ziel"]) == (pid, ziel), t)
check("alle 15 Pathologien haben ein Erkennungs-Fixture", {p["id"] for p in phlebo.PATHOLOGIEN} == {x[1] for x in JE})
b6 = phlebo.block(DREI, beidseits=True)
check("Block nennt Seite, NUR den Poplitea-Teil + bleibenden Femoralis-Satz, Musterformulierung und Nummerierung",
      "auf der Seite links, ersetzt nur den Poplitea-Teil" in b6 and phlebo.TEIL["femoralis"] in b6
      and "Komplette Insuffizienz der V. saphena magna" in b6 and "nach „Beim Pressen kein retrograder" in b6
      and "Ergebnis nummeriert" in b6 and "nie erfinden" in b6, b6)

# ───────────────────────────── 7. Wächter nach der KI + ganze EXE-Kette, Übung ≡ EXE ─────────────────────────────
TECHNIK_BDS = ("Anlegen einer Staubinde in der Knöchelregion. Punktion einer Fußrückenvene sowie Applikation von 50 ml "
               "Kontrastmittel je Bein. Danach Öffnen der Staubinde sowie neuerliche Applikation von 50 ml je Bein über das "
               "oberflächliche Venensystem.")
N1, N2, N3, N4 = (phlebo.NORMAL[k] for k in ("unterschenkel", "poplitea_femoralis", "becken", "stammvenen"))
NORMAL_SEITE = f"{N1} {N2} {N3} {N4}"
# P3 = Beispiel aus dem Vorschlag: so lieferte die echte KI am 11.12. (Femoralis-Teil links fehlt)
KI_P3 = ("## Aszendierende Pressphlebographie beider Beine\n\n## Befund\n" + TECHNIK_BDS + "\nRechts: " + NORMAL_SEITE +
         f"\nLinks: {N1} Fehlende Kontrastierung der V. poplitea als Hinweis auf eine Thrombose. {N3} Beim Pressen retrograder "
         "Blutstrom in die V. saphena magna, Stadium III. Krurale Perforansinsuffizienz (Cockett) 12 cm proximal der "
         "Innenknöchelspitze.\n\n## Ergebnis\n1. Unauffälliger Befund rechts.\n2. Thrombose der V. poplitea links.\n"
         "3. Komplette Insuffizienz der V. saphena magna links im Stadium III.\n4. Cockett-Perforansinsuffizienz links 12 cm "
         "proximal der Innenknöchelspitze.")
logs = []


def ctx2(antwort, leistungen):
    def llm(p):
        prompts.append(p)
        return antwort
    return pl.Kontext(templates=T, display_names=DISPLAY, prompt=PROMPT, llm=llm, log=logs.append,
                      cas=cv.CasHinweis(leistungen, T))


def links(rep):
    return next((z for z in rep.splitlines() if z.startswith("Links: ")), "")


def rechts(rep):
    return next((z for z in rep.splitlines() if z.startswith("Rechts: ")), "")


prompts.clear()
logs.clear()
P3 = pl.befund_aus_diktat(DREI, ctx2(KI_P3, [PHLEBO2])).report
check("P3 (3 Pathologien links): Prompt mit Bibliothek (Poplitea-Teil, Femoralis bleibt)",
      prompts and "ersetzt nur den Poplitea-Teil" in prompts[0] and phlebo.TEIL["femoralis"] in prompts[0], prompts[:1])
check("P3: Femoralis-Satz links bleibt (Wächter stellt ihn hinter den Poplitea-Satz) + Logzeile [PHLEBO] Wächter",
      f"Thrombose. {phlebo.TEIL['femoralis']} {N3}" in links(P3) and any("[PHLEBO] Wächter" in x for x in logs),
      (links(P3), logs))
check("P3: rechts unverändert alle Normalsätze, links Unterschenkel/Becken normal, Magna + Cockett links",
      rechts(P3) == "Rechts: " + NORMAL_SEITE and links(P3).startswith("Links: " + N1) and "saphena magna, Stadium III" in
      links(P3) and "Cockett" in links(P3) and "Cockett" not in rechts(P3), P3)
check("P3: Ergebnis nummeriert 1.–4. (rechts unauffällig, drei Pathologien links), diktiertes Stadium/Höhe bleiben",
      P3.split("## Ergebnis\n")[1] == "1. Unauffälliger Befund rechts.\n2. Thrombose der V. poplitea links.\n3. Komplette "
      "Insuffizienz der V. saphena magna links im Stadium III.\n4. Cockett-Perforansinsuffizienz links 12 cm proximal der "
      "Innenknöchelspitze.", P3)
check("P3: keine {…}-Reste", "{" not in P3 and "}" not in P3, P3)

# Gruppe tiefe Venen (phlebol): Thrombose V. femoralis – KI ersetzt den ganzen N2 → Poplitea-Teil zurück
TECHNIK_1 = STANDARD
KI_G1 = ("## Aszendierende Pressphlebographie des linken Beins\n\n## Befund\n" + TECHNIK_1 + f"\n{N1} Fehlende "
         "Kontrastierung der V. femoralis superficialis als Hinweis auf eine frische Thrombose. " + f"{N3} {N4}\n\n## "
         "Ergebnis\nTiefe Beinvenenthrombose der V. femoralis superficialis links.")
logs.clear()
G1 = pl.befund_aus_diktat("Phlebographie links: frische Thrombose der V. femoralis superficialis.",
                          ctx2(KI_G1, [PHLEBOL])).report
check("Gruppe tiefe Venen: Femoralis-Thrombose → Poplitea-Teil bleibt vor dem Thrombose-Satz, Rest normal",
      f"{N1} {phlebo.TEIL['poplitea']} Fehlende Kontrastierung der V. femoralis superficialis" in G1 and N3 in G1
      and N4 in G1 and N2 not in G1, G1)
check("Gruppe tiefe Venen: Ergebnis = ein Punkt (unnummeriert)",
      G1.split("## Ergebnis\n")[1] == "Tiefe Beinvenenthrombose der V. femoralis superficialis links.", G1)

# Gruppe Stammvenen (phlebor): KI erfindet Stadium, Weite und Insuffizienzpunkt, lässt {…} stehen und N3 weg
KI_G2 = ("## Aszendierende Pressphlebographie des rechten Beins\n\n## Befund\n" + STANDARD + f"\n{N1} {N2} Beim Pressen "
         "langstreckiger retrograder Blutstrom in die bis zu 9 mm weite V. saphena magna. Der distale Insuffizienzpunkt "
         "befindet sich 15 cm proximal der Innenknöchelspitze. {Kein retrograder Blutstrom im Bereich der V. saphena "
         "parva.}\n\n## Ergebnis\nKomplette Insuffizienz der V. saphena magna im Stadium IV.")
logs.clear()
G2 = pl.befund_aus_diktat("Phlebographie rechts: langstreckiger Reflux in die V. saphena magna, komplette Insuffizienz.",
                          ctx2(KI_G2, [PHLEBOR])).report
check("Gruppe Stammvenen: nicht diktiertes Stadium/Weite/Insuffizienzpunkt weg, keine {…}-Reste",
      "Stadium" not in G2 and "9 mm" not in G2 and "15 cm" not in G2 and "befindet sich" not in G2 and "{" not in G2
      and "Beim Pressen langstreckiger retrograder Blutstrom in die V. saphena magna." in G2, G2)
check("Gruppe Stammvenen: Becken-Normalsatz wiederhergestellt (vor dem Saphena-Satz), Ergebnis ohne Stadium",
      f"{N2} {N3} Beim Pressen langstreckiger" in G2
      and G2.split("## Ergebnis\n")[1] == "Komplette Insuffizienz der V. saphena magna.", G2)
check("Gruppe Stammvenen: Logzeile nennt die Korrekturen", any("nicht diktiert" in x for x in logs), logs)

# Gruppe Becken (phlebo2): Kompression rechts – KI schreibt sie auch links und vergisst „links unauffällig“ im Ergebnis
KOMP = "Kurzstreckige Kompression der V. iliaca communis."
KI_G3 = ("## Aszendierende Pressphlebographie beider Beine\n\n## Befund\n" + TECHNIK_BDS + f"\nRechts: {N1} {N2} {KOMP} "
         f"{N4}\nLinks: {N1} {N2} {KOMP} {N4}\n\n## Ergebnis\n1. Kurzstreckige Kompression der V. iliaca communis rechts.")
logs.clear()
G3 = pl.befund_aus_diktat("Rechts kurzstreckige Kompression der V. iliaca communis. Links unauffällig.",
                          ctx2(KI_G3, [PHLEBO2])).report
check("Gruppe Becken: Pathologie nur auf ihrer Seite (links entfernt, links Becken-Normalsatz zurück)",
      rechts(G3) == f"Rechts: {N1} {N2} {KOMP} {N4}" and links(G3) == "Links: " + NORMAL_SEITE, G3)
check("Gruppe Becken: Ergebnis nummeriert mit „Unauffälliger Befund links.“",
      G3.split("## Ergebnis\n")[1] == "1. Kurzstreckige Kompression der V. iliaca communis rechts.\n2. Unauffälliger Befund "
                                      "links.", G3)

# echte KI 15.12.2026 (Probe P3): „Rechts:“/„Links:“ als eigene Ergebnis-Zeilen → nummeriert „1. Rechts:“ … → weg, 1.–4.
KI_P3b = KI_P3.split("## Ergebnis\n")[0] + ("## Ergebnis\nRechts:\nUnauffälliger Befund rechts.\n\nLinks:\nThrombose der V. "
                                           "poplitea links.\nKomplette Insuffizienz der V. saphena magna links im Stadium "
                                           "III.\nCockett-Perforansinsuffizienz links 12 cm proximal der "
                                           "Innenknöchelspitze.")
P3b = pl.befund_aus_diktat(DREI, ctx2(KI_P3b, [PHLEBO2])).report
check("P3 (echte KI 15.12.): Zwischenzeilen „Rechts:“/„Links:“ im Ergebnis weg, lückenlos 1.–4.",
      P3b.split("## Ergebnis\n")[1] == P3.split("## Ergebnis\n")[1], P3b)

# Nicht anfassen: KI beschreibt eine Pathologie, die die Bibliothek nicht kennt („tiefe Beinvenen“) → nichts ergänzen
KI_G4 = ("## Aszendierende Pressphlebographie des rechten Beins\n\n## Befund\n" + STANDARD + "\nAusgedehnte Thrombose der "
         f"tiefen Beinvenen. {N3} {N4}\n\n## Ergebnis\nAusgedehnte tiefe Beinvenenthrombose.")
G4 = pl.befund_aus_diktat("Phlebographie rechts: ausgedehnte Thrombose der tiefen Beinvenen.", ctx2(KI_G4, [PHLEBOR])).report
check("tiefe Beinvenen insgesamt betroffen → kein Unterschenkel-/Poplitea-/Femoralis-Normalsatz dazu",
      N1 not in G4 and N2 not in G4 and phlebo.TEIL["poplitea"] not in G4 and phlebo.TEIL["femoralis"] not in G4, G4)
# Gute KI-Antwort bleibt Zeichen für Zeichen (5b oben: Magna + Stadium III diktiert)
check("gute KI-Antwort (phlebor 5b) bleibt unverändert", phlebo.waechter(KI, DIKTAT)[0] == KI, phlebo.waechter(KI, DIKTAT))
check("Wächter aus, wenn Bibliothek aus (aktiv=False)", phlebo.waechter(KI_G2, "Reflux magna", aktiv=False) == (KI_G2, []))

# Übung ≡ EXE: dieselben Fälle über tools/uebung/befund_kette (Fassung = source_code, Modell-Antwort = dieselbe Attrappe)
sys.path.insert(0, str(ROOT / "tools" / "uebung"))
import befund_kette as BK  # noqa: E402
F = BK.Fassung(str(ROOT / "source_code"))
for name, diktat, ki, leist, exe in (("P3", DREI, KI_P3, [PHLEBO2], P3),
                                    ("tiefe Venen", "Phlebographie links: frische Thrombose der V. femoralis superficialis.",
                                     KI_G1, [PHLEBOL], G1),
                                    ("Stammvenen", "Phlebographie rechts: langstreckiger Reflux in die V. saphena magna, "
                                     "komplette Insuffizienz.", KI_G2, [PHLEBOR], G2),
                                    ("Becken", "Rechts kurzstreckige Kompression der V. iliaca communis. Links unauffällig.",
                                     KI_G3, [PHLEBO2], G3)):
    ant = {}
    for _ in range(4):
        r = F.befund(diktat, [dict(x) for x in leist], None, ant)
        if r["fertig"]:
            break
        ant.update({p["id"]: ki for p in r["prompts"]})
    check(f"Übung ≡ EXE: {name} – Übungs-Kette (befund_kette) wörtlich = Ordi-Kette", r.get("report") == exe,
          (r.get("report"), exe))

print(f"\n{'❌ ' + str(fails) + ' Fehler' if fails else '✅ alle grün'}")
sys.exit(1 if fails else 0)
