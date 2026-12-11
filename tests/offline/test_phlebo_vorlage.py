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

# ───────────────────────────── 6. Satz-Bibliothek (phlebo.py) – inaktiv bis Georgs „passt“ ─────────────────────────────
import phlebo  # noqa: E402

check("Bibliothek ist AUS (AKTIV = False) → kein Zusatz im Prompt", phlebo.AKTIV is False
      and "Satz-Bibliothek" not in cv.phlebo_block(BDS, "Links Stammvarikose der V. saphena magna im Stadium III."))
check("Ziel-Normalsätze stehen wörtlich in allen drei Vorlagen",
      all(n in T[k]["body"] for n in phlebo.NORMAL.values() for k in (RE, LI, BDS)))
check("jede Pathologie: Quelle, Ziel, Art, Befund-Muster", all(p["quelle"] and p["befund"] and p["art"] in ("ersetzt", "nach")
                                                                and (p["ziel"] in phlebo.NORMAL or p["ziel"] == "etage")
                                                                for p in phlebo.PATHOLOGIEN))
DREI = ("Rechts unauffällig. Links Thrombose der V. poplitea. Links komplette Insuffizienz der V. saphena magna im Stadium "
        "III. Zusätzlich links Cockett-Perforansinsuffizienz 12 cm proximal der Innenknöchelspitze.")
t = phlebo.erkennen(DREI)
check("3 Pathologien links erkannt (TVT popliteal → Poplitea-Satz, Magna → Stammvenen-Satz, Perforans danach)",
      [(x["id"], x["ziel"], x["seite"]) for x in t] == [("tvt", "poplitea_femoralis", "links"),
                                                       ("magna", "stammvenen", "links"),
                                                       ("perforans", "stammvenen", "links")], t)
for d in ("Kein Hinweis auf Thrombose.", "Keine Perforansinsuffizienz.", "Beim Pressen kein retrograder Blutstrom in die "
          "V. saphena magna.", "Zustand nach Thrombose vor Jahren, unauffällig.", "Unauffällig."):
    check(f"verneint/anamnestisch nicht als Pathologie: „{d}“", phlebo.erkennen(d) == [], phlebo.erkennen(d))
check("Postthrombotisch ≠ frische Thrombose", [x["id"] for x in phlebo.erkennen("Postthrombotische Veränderungen der "
                                                                               "Unterschenkelvenen.")] == ["postthrombotisch"])
b6 = phlebo.block(DREI, beidseits=True, aktiv=True)
check("aktiv (Test): Block nennt Seite, Ziel-Normalsatz, Musterformulierung und Nummerierung",
      "auf der Seite links, ersetzt „Die V. poplitea sowie" in b6 and "Komplette Insuffizienz der V. saphena magna" in b6
      and "nach „Beim Pressen kein retrograder" in b6 and "Ergebnis nummeriert" in b6, b6)

print(f"\n{'❌ ' + str(fails) + ' Fehler' if fails else '✅ alle grün'}")
sys.exit(1 if fails else 0)
