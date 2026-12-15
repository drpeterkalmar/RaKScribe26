"""Satz-Bibliothek Phlebographie (kaiscribe-phlebo-vorlage-n1, Georg 11.12.2026).

Georg (wie beim Videoschluckakt): „Auch hier wieder die Ordinationstexte auch Pathologien und Beschreibung checken. Auch das
internet durchsuchen“ – und zum Schluckakt: „Du musst keinen eigenen Textbaustein pro Krankheitsbild machen. … Oft ist es so
dass mehrere Pathologien in einem Befund vorkommen und du musst alle in einen Befund einfügen. Die Grundstruktur bleibt wie
bei allen anderen Regionen.“

Grundstruktur = Normalvorlage der Pressphlebographie (templates.json, je Seite). Jede diktierte, nicht verneinte Pathologie
ersetzt genau ihren Normalsatz („ersetzt“) oder kommt nach ihm dazu („nach“); mehrere Pathologien → alle; bei beiden Beinen
nur auf der diktierten Seite. Wortlaut aus den eigenen Befunden (CAS 2002–2026, 4.542 Phlebographien, nur gezählt,
maskiert; kp/rg-Formulierungen zuerst), Internet nur als Vorschlag. Grad/Stadium/Höhe/Seite nur, wenn diktiert – die
Mustersätze tragen dafür {…}-Stellen, die die KI aus dem Diktat füllt oder weglässt.

AKTIV seit kaiscribe-phlebo-bibliothek-an-n1 (Georg 14.12.2026 „Passt“ zu docs/phlebo_satzbibliothek_vorschlag.md, Wortlaut
unverändert; Regel-Register „phlebo-satzbibliothek“). Feinschliff N2: der Normalsatz „Die V. poplitea sowie die V. femoralis
superficialis …“ ist für die Bibliothek in einen Poplitea- und einen Femoralis-Teil getrennt (TEIL); eine Pathologie ersetzt
nur ihren Teil. waechter() prüft nach der KI (nur EXE-Kette, Übung rechnet mit ihr): nicht betroffene Normalsätze je Seite
bleiben bzw. kommen zurück, Pathologie nur auf ihrer Seite, keine {…}-Reste, Stadium/Grad/Höhe/Größe nur wenn diktiert.
Test: tests/offline/test_phlebo_vorlage.py (Teil 6/7).
"""
import re

AKTIV = True

# Normalsätze der Pressphlebographie-Vorlagen (templates.json) – Ziele der Pathologie-Sätze
NORMAL = {
    "unterschenkel": "Die tiefen Unterschenkelvenen paarig angelegt, unauffällig kontrastiert.",
    "poplitea_femoralis": "Die V. poplitea sowie die V. femoralis superficialis regelrecht verlaufend, zeigen unauffälligen "
                          "Klappenapparat.",
    "becken": "Freier Abstrom über die Beckenvenen.",
    "stammvenen": "Beim Pressen kein retrograder Blutstrom im Bereich der V. saphena magna bzw. parva nachweisbar.",
}
# Feinschliff N2 (Vorschlag „Was beim Einschalten noch nachgebessert wird“): N2 getrennt – betrifft eine Pathologie nur die
# V. poplitea (bzw. nur die V. femoralis), bleibt der andere Teil als eigener Normalsatz stehen.
TEIL = {
    "poplitea": "Die V. poplitea regelrecht verlaufend, zeigt unauffälligen Klappenapparat.",
    "femoralis": "Die V. femoralis superficialis regelrecht verlaufend, zeigt unauffälligen Klappenapparat.",
}

# id, Name, Muster (Diktat), Ziel-Normalsatz, ersetzt|nach, Befund-Muster, Ergebnis-Muster, Quelle
# Quelle: „eigen n× (Verfasser)“ = Zählung in den eigenen Befunden; „Internet“ = Vorschlag (eigener Wortlaut hat Vorrang)
PATHOLOGIEN = [
    {"id": "tvt", "name": "Tiefe Venenthrombose (Etage laut Diktat)",
     "muster": r"(?<!post)(?<!post-)thromb(?!ophleb)|(?<![a-zäöü])tvt(?![a-zäöü])|füllungsdefekt|kontrastmittelaussparung|"
               r"umspült",
     "nicht_wenn": r"zustand nach|z\.\s?n\.|anamnestisch|postthromb|muskelvene|gastrocnem|soleus|oberflächlich",
     "ziel": "etage", "art": "ersetzt",
     "befund": "Fehlende Kontrastierung der {Vene/Etage} als Hinweis auf eine {frische/ältere} Thrombose.",
     "ergebnis": "Tiefe Beinvenenthrombose der {Etage}.",
     "quelle": "eigen (kp 2025/26: „Partiell fehlende Kontrastierung der distalen Tibialis-Posteriorgruppe als Hinweis auf "
               "älteren Verschluss.“) + Internet (AWMF S2k Venenthrombose 065-002: Füllungsdefekt/„Kuppelzeichen“)"},
    {"id": "muskelvenenthrombose", "name": "Muskelvenenthrombose",
     "muster": r"(muskelvene|gastrocnem\w*|soleus\w*)\W+(?:\w+\W+){0,3}thromb|muskelvenenthromb",
     "ziel": "unterschenkel", "art": "nach",
     "befund": "Es zeigt sich eine {Länge} lange Muskelvenenthrombose in der {mediale/laterale} Gastrocnemiusgruppe.",
     "ergebnis": "Muskelvenenthrombose der {Gruppe}.",
     "quelle": "eigen 1× (kp 2025)"},
    {"id": "postthrombotisch", "name": "Postthrombotische Veränderungen / postthrombotisches Syndrom",
     "muster": r"postthromb|post-thromb|rekanalis|kaliberschwank|(?<![a-zäöü])pts(?![a-zäöü])",
     "ziel": "etage", "art": "ersetzt",
     "befund": "Postthrombotische Veränderungen der {Etage} mit randständigen Kaliberschwankungen {und Kollateralisation}.",
     "ergebnis": "Postthrombotische residuelle Kaliberschwankungen der {Etage}.",
     "quelle": "eigen (kp 2026, mehrfach; rg: „Bild eines postthrombotischen Syndroms mit deutlich regressiven Veränderungen "
               "und insuffizientem Klappenapparat der tiefen Beinvenen am Unterschenkel.“)"},
    {"id": "verschluss", "name": "Chronischer Venenverschluss mit Kollateralen",
     "muster": r"verschluss|verschlossen|okklu",
     "nicht_wenn": r"kein\w* verschluss",
     "ziel": "etage", "art": "ersetzt",
     "befund": "Chronischer Verschluss der {Etage} mit Kollateralisation über {Kollateralen}.",
     "ergebnis": "Chronischer {postthrombotischer} Verschluss der {Etage} mit Kollateralisation.",
     "quelle": "eigen (kp 2025/26, mehrfach)"},
    {"id": "regressiv", "name": "Regressiv veränderte tiefe Unterschenkelvenen",
     "muster": r"regressiv",
     "ziel": "unterschenkel", "art": "ersetzt",
     "befund": "Die tiefen Unterschenkelvenen paarig angelegt und regressiv verändert.",
     "ergebnis": "Regressiv veränderte tiefe Unterschenkelvenen.",
     "quelle": "eigen: Befund 5× (rg), Ergebnis 13× (rg) bzw. „Regressive Veränderungen der tiefen Unterschenkelvenen.“ 17× (kp)"},
    {"id": "klappen_tief", "name": "Klappeninsuffizienz der tiefen Leitvenen",
     "muster": r"(poplitea|femoralis|leitvene|tiefe\w*\s+vene)\w*\W+(?:\w+\W+){0,4}(klappeninsuff|insuffizien|reflux)|"
               r"(klappeninsuff|insuffizienz|reflux)\w*\W+(?:\w+\W+){0,3}(poplitea|femoralis|tiefen? (?:bein)?venen)|"
               r"popliteainsuff",
     "ziel": "leitvene", "art": "ersetzt",
     "befund": "Klappeninsuffizienz der {V. poplitea/V. femoralis} {mit Reflux bis …}.",
     "ergebnis": "{Sekundäre} Insuffizienz der {V. poplitea/V. femoralis}.",
     "quelle": "eigen (kp 1×, rg: „Sekundäre poplitea Insuffizienz.“) + Internet (Kistner-Einteilung, nur Vorschlag)"},
    {"id": "magna", "name": "Stammveneninsuffizienz V. saphena magna (Hach-Stadium nur diktiert)",
     "muster": r"magna\W+(?:\w+\W+){0,4}(insuff|varik|reflux|retrograd|stadium|grad)|"
               r"(insuff|varik|reflux|retrograd)\w*\W+(?:\w+\W+){0,6}magna|stammvarikose(?!.*parva)",
     "nicht_wenn": r"kein\w* (?:\w+ ){0,3}(?:retrograd|reflux|insuff)",
     "ziel": "stammvenen", "art": "ersetzt",
     "befund": "Beim Pressen {langstreckiger} retrograder Blutstrom in die {bis zu … mm weite} V. saphena magna. Der distale "
               "Insuffizienzpunkt befindet sich {… cm proximal der Innenknöchelspitze}. {Kein retrograder Blutstrom im "
               "Bereich der V. saphena parva.}",
     "ergebnis": "Komplette Insuffizienz der V. saphena magna {im Stadium …}.",
     "quelle": "eigen: Ergebnis „Komplette Insuffizienz der V. saphena magna im Stadium III.“ 47× (kp), „Stammvarikose der "
               "V. saphena magna Grad III/IV.“ 13× (rg); Insuffizienzpunkt-Satz 41× (kp) + Internet (Hach I–IV)"},
    {"id": "parva", "name": "Stammveneninsuffizienz V. saphena parva",
     "muster": r"parva\W+(?:\w+\W+){0,4}(insuff|varik|reflux|retrograd|stadium|grad)|"
               r"(insuff|varik|reflux|retrograd)\w*\W+(?:\w+\W+){0,6}parva",
     "nicht_wenn": r"kein\w* (?:\w+ ){0,3}(?:retrograd|reflux|insuff)",
     "ziel": "stammvenen", "art": "ersetzt",
     "befund": "Beim Pressen retrograder Blutstrom in die V. saphena parva, der distale Insuffizienzpunkt befindet sich "
               "{… cm proximal der Außenknöchelspitze}. {Kein retrograder Blutstrom im Bereich der V. saphena magna.}",
     "ergebnis": "{Komplette} Insuffizienz der V. saphena parva {im Stadium …}.",
     "quelle": "eigen: „Stammvarikose der V. saphena parva.“ 120× (alle), kp 2025 „Komplette Insuffizienz der V. saphena "
               "parva …“"},
    {"id": "accessoria", "name": "Insuffizienz der V. saphena accessoria anterior",
     "muster": r"accessoria|akzessori",
     "ziel": "stammvenen", "art": "nach",
     "befund": "Retrograder Blutstrom in die {bis auf … mm erweiterte} V. saphena accessoria anterior {mit Seitenastvarizen}.",
     "ergebnis": "Insuffizienz der V. saphena accessoria anterior.",
     "quelle": "eigen 5× (kp)"},
    {"id": "perforans", "name": "Perforansinsuffizienz (Cockett/Dodd/Boyd/krural, Lage laut Diktat)",
     "muster": r"perforan|cockett(?!-syndrom)|dodd|boyd|sherman",
     "nicht_wenn": r"kein\w* (?:\w+ ){0,3}perforan",
     "ziel": "stammvenen", "art": "nach",
     "befund": "{Mediale/Laterale} krurale Perforansinsuffizienz {… cm proximal der Innenknöchelspitze}.",
     "ergebnis": "{Kaliberzarte} krurale Perforansinsuffizienz an obengenannter Stelle.",
     "quelle": "eigen: Ergebnis „Krurale Perforansinsuffizienzen an obengenannter Stelle.“ 9× (kp), „Dodd'sche "
               "Perforansinsuffizienz.“ 4× (kp), „Cockett-…-Insuffizienz.“ 10× (kp); rg: „Insuffiziente Cockett'sche "
               "perforans … cm proximal der Spitze des Malleolus medialis.“"},
    {"id": "seitenast", "name": "Seitenastvarikose",
     "muster": r"seitenast|varizenkonvolut|varizengeflecht|retikul",
     "ziel": "stammvenen", "art": "nach",
     "befund": "Es zeigen sich {kaliberkräftige} Seitenastvarizen {entlang …}.",
     "ergebnis": "Seitenastvarikose {der V. saphena magna}.",
     "quelle": "eigen: Befund 2× (kp), Ergebnis 3× (kp), Insuffizienzpunkt „… mit Übergang in ein Seitenastvarizenkonvolut“ "
               "40× (alle)"},
    {"id": "crossektomie", "name": "Zustand nach Varizenoperation / Leistenrezidiv",
     "muster": r"crossektomie|leistenrezidiv|varizen-?op|stripping|phlebektomie|magnarest",
     "ziel": "stammvenen", "art": "ersetzt",
     "befund": "Zustand nach {Crossektomie}. {Beim Pressen Kontrastierung verzweigender Varizen im Leistenbereich mit "
               "Kollateralen zum Magnarest.}",
     "ergebnis": "{Leistenrezidiv mit Kollateralen zum Magnarest.}",
     "quelle": "eigen: „Zustand nach Crossektomie.“ 5× (kp), „Zustand nach Varizenoperation.“ 58× (alle), „Leistenrezidiv …“ "
               "(kp)"},
    {"id": "becken", "name": "Beckenvenen: Kompression / Sporn (May-Thurner)",
     "muster": r"beckenven\w*\W+(?:\w+\W+){0,3}(kompress|sporn|stenos|verschl|thromb)|iliaca|iliakal|may-?thurner|"
               r"beckenvenensporn|cockett-syndrom",
     "ziel": "becken", "art": "ersetzt",
     "befund": "{Kurzstreckige} Kompression der V. iliaca {communis/externa} {Seite} {durch …} {mit Kollateralen}.",
     "ergebnis": "{Beckenvenensporn bzw.} Kompression der V. iliaca {…}.",
     "quelle": "eigen 1× (kp 2025: Hämatom mit Kompression der V. iliaca externa) + Internet (May-Thurner/Cockett-Syndrom, "
               "nur Vorschlag)"},
    {"id": "doppelung", "name": "Gedoppelte Vene (Variante)",
     "muster": r"gedoppelt|doppelt angelegt|doppelung",
     "ziel": "leitvene", "art": "ersetzt",
     "befund": "Die V. poplitea {bzw. V. femoralis} gedoppelt, zeigt unauffälligen Klappenapparat.",
     "ergebnis": "",
     "quelle": "eigen: Ordi-Baustein „phlebo“ („Die V. poplitea gedoppelt, zeigt unauffälligen Klappenapparat …“), "
               "„Gedoppelte V. femoralis superficialis.“ (rg); als Variante nicht ins Ergebnis"},
    {"id": "oedem", "name": "Subkutanödem",
     "muster": r"ödem|oedem",
     "ziel": "becken", "art": "nach",
     "befund": "{Distales} Subcutanödem des Unterschenkels.",
     "ergebnis": "Krurales Subcutanödem.",
     "quelle": "eigen: kp 2024/25 (Befund 3×, Ergebnis „Krurales Subcutanödem.“ 2×)"},
]
_RX = [(p, re.compile(p["muster"], re.I), re.compile(p["nicht_wenn"], re.I) if p.get("nicht_wenn") else None)
       for p in PATHOLOGIEN]
_NEG = re.compile(r"(?<![a-zäöüß])(?:kein\w*|ohne|nicht|frei von)(?![a-zäöüß])", re.I)
_ETAGE = [("becken", r"becken|iliaca|iliakal|cava"),
          ("poplitea_femoralis", r"(?:poplit|kniekehle).*(?:femoral|oberschenkel)|(?:femoral|oberschenkel).*(?:poplit|kniekehle)"),
          ("poplitea", r"poplit|kniekehle"),
          ("femoralis", r"femoral|oberschenkel"),
          ("unterschenkel", r"unterschenkel|tibial|fibular|krural|wade")]
_LEITVENE = [z for z in _ETAGE if z[0].startswith(("poplitea", "femoralis"))]


def ziel_text(ziel):
    """Normalsatz bzw. N2-Teil eines Ziels."""
    return NORMAL.get(ziel) or TEIL[ziel]


_ABK = re.compile(r"(?:^|\s)(?:v|vv|ca|re|li|z|n|bzw|dr|st|m|mm)\.$", re.I)


def _saetze(diktat):
    """Sätze des Diktats; Abkürzungen („V. saphena“, „ca.“, „Z. n.“) trennen nicht."""
    out = []
    for zeile in re.split(r"\n+", diktat or ""):
        puffer = ""
        for teil in re.split(r"(?<=[.;!?])\s+", zeile):
            puffer = f"{puffer} {teil}".strip() if puffer else teil
            if _ABK.search(puffer):
                continue
            out.append(puffer)
            puffer = ""
        if puffer:
            out.append(puffer)
    return [s for s in out if s.strip()]


def _verneint(satz, pos):
    vor = satz[:pos]
    cut = max([m.end() for m in re.finditer(r",|;|(?<![a-zäöüß])(?:jedoch|aber|allerdings|sowie|und)(?![a-zäöüß])", vor)]
              or [0])
    return bool(_NEG.search(vor[cut:]))


def _seite(satz, letzte):
    m = re.search(r"(?<![a-zäöüß])(rechts|links|rechte[nrs]?|linke[nrs]?)(?![a-zäöüß])", satz, re.I)
    return ("rechts" if m.group(1).lower().startswith("r") else "links") if m else letzte


def erkennen(diktat):
    """→ [{id, name, ziel, art, seite, satz}] je diktierter, nicht verneinter Pathologie, in Diktat-Reihenfolge."""
    out, gesehen, seite = [], set(), None
    for satz in _saetze(diktat):
        seite = _seite(satz, seite)
        for p, rx, nicht in _RX:
            m = rx.search(satz)
            if not m or (nicht and nicht.search(satz)) or _verneint(satz, m.start()):
                continue
            key = (p["id"], seite)
            if key in gesehen:
                continue
            gesehen.add(key)
            ziel = p["ziel"]
            if ziel == "etage":
                ziel = next((z for z, r in _ETAGE if re.search(r, satz, re.I)), "unterschenkel")
            elif ziel == "leitvene":
                ziel = next((z for z, r in _LEITVENE if re.search(r, satz, re.I)), "poplitea_femoralis")
            out.append({"id": p["id"], "name": p["name"], "ziel": ziel, "art": p["art"], "seite": seite,
                        "befund": p["befund"], "ergebnis": p["ergebnis"], "satz": satz.strip()})
    return out


def _wo(t, beidseits):
    """Ort einer Pathologie im Prompt: Seite, Ziel-Normalsatz (N2-Teil mit dem Rest, der stehen bleibt)."""
    seite = f"auf der Seite {t['seite']}, " if beidseits and t["seite"] else ""
    art = "ersetzt" if t["art"] == "ersetzt" else "nach"
    if t["ziel"] in TEIL:
        rest = TEIL["femoralis" if t["ziel"] == "poplitea" else "poplitea"]
        if t["art"] == "ersetzt":
            return (f"{seite}ersetzt nur den {'Poplitea' if t['ziel'] == 'poplitea' else 'Femoralis'}-Teil von "
                    f"„{NORMAL['poplitea_femoralis']}“ – der andere Teil bleibt als eigener Satz „{rest}“")
        return f"{seite}nach „{NORMAL['poplitea_femoralis']}“"
    return f"{seite}{art} „{NORMAL[t['ziel']]}“"


def block(diktat, beidseits=False, aktiv=None):
    """Zusatz zum <phlebographie>-Block: je diktierter Pathologie Ziel-Normalsatz + Musterformulierung. "" wenn aus."""
    if not (AKTIV if aktiv is None else aktiv):
        return ""
    treffer = erkennen(diktat)
    if not treffer:
        return ""
    z = ["Satz-Bibliothek (eigene Befunde der Praxis): Für jede diktierte Pathologie den genannten Normalsatz ersetzen "
         "(bzw. danach ergänzen) mit dieser Formulierung; {…} nur aus dem Diktat füllen, sonst samt Klammer weglassen "
         "(Stadium/Grad/Höhe/Größe nie erfinden); alle anderen Normalsätze bleiben wörtlich stehen"
         + (", auf beiden Seiten" if beidseits else "") + ":"]
    for t in treffer:
        z.append(f"- {t['name']}: {_wo(t, beidseits)} → „{t['befund']}“"
                 + (f" | Ergebnis: „{t['ergebnis']}“" if t["ergebnis"] else ""))
    if len(treffer) >= 2:
        z.append("Mehrere Pathologien: alle einfügen, Ergebnis nummeriert in der Reihenfolge des Diktats.")
    return "\n".join(z)


# ───────────── Wächter nach der KI (kaiscribe-phlebo-bibliothek-an-n1, Feinschliff N2) ─────────────
# Reihenfolge der Normal-Einheiten je Seite; „betrifft“ = Schlagwörter, an denen ein Satz der KI als Aussage über diese
# Einheit erkannt wird (dann wird nichts ergänzt – auch keine Pathologie, die die Bibliothek nicht kennt, wird überschrieben).
_EINHEITEN = ["unterschenkel", "poplitea", "femoralis", "becken", "stammvenen"]
_BETRIFFT = {
    "unterschenkel": re.compile(r"unterschenkelvene|tiefen? unterschenkel|tibial|fibular|peroneal|muskelvene|gastrocnem|"
                                r"soleus|wadenvene", re.I),
    "poplitea": re.compile(r"poplit|kniekehle", re.I),
    "femoralis": re.compile(r"femoral|oberschenkelvene", re.I),
    "becken": re.compile(r"becken|iliaca|iliakal|cava", re.I),
    "stammvenen": re.compile(r"magna|parva|stammvar|stammvene|crossekt|magnarest|leistenrezidiv", re.I),
}
_TIEF_ALLE = re.compile(r"tiefe\w* (?:bein|leit)?venen|tiefe\w* venensystem", re.I)
_TECHNIK = re.compile(r"staubinde|fußrückenvene", re.I)
_SEITE_ZEILE = re.compile(r"^\s*\**(Rechts|Links)\**\s*:\s*\**\s*(.*)$", re.I)
_KLAMMER = re.compile(r"\s*\{[^{}\n]*\}")
_ZAHLWORT = {"eins": 1, "ein": 1, "eine": 1, "zwei": 2, "drei": 3, "vier": 4, "fünf": 5, "sechs": 6, "sieben": 7,
             "acht": 8, "neun": 9, "zehn": 10, "elf": 11, "zwölf": 12, "fünfzehn": 15, "zwanzig": 20}
_ROEM = {"i": 1, "ii": 2, "iii": 3, "iv": 4, "v": 5}
_STADIUM = re.compile(r",?\s*(?:im\s+)?(?:Hach-?\s*)?(?:Stadium|Grad)\s+([IVX]+|\d)\b(?:\s*(?:[-–/]|bis)\s*([IVX]+|\d)\b)?",
                      re.I)
_MASS = re.compile(r"(\d+(?:[,.]\d+)?)\s*(cm|mm)(?![a-zäöüß²])", re.I)


def _wert(x):
    x = (x or "").lower().strip()
    return _ROEM.get(x) or (int(x) if x.isdigit() else _ZAHLWORT.get(x))


def _diktat_werte(diktat):
    d = diktat or ""
    stadien = {_wert(m.group(1)) for m in re.finditer(r"(?:stadium|grad)\s+([ivx]+|\d|[a-zäöü]+)\b", d, re.I)}
    stadien |= {_wert(m.group(1)) for m in re.finditer(r"(?:stadium|grad)\s+(?:[ivx]+|\d|[a-zäöü]+)\s*(?:-|–|/|bis)\s*"
                                                        r"([ivx]+|\d|[a-zäöü]+)\b", d, re.I)}
    zahlen = {m.group(1).replace(".", ",") for m in re.finditer(r"(\d+(?:[,.]\d+)?)", d)}
    zahlen |= {str(v) for w, v in _ZAHLWORT.items() if re.search(rf"(?<![a-zäöüß]){w}(?![a-zäöüß])", d, re.I)}
    return stadien - {None}, zahlen


def _nicht_diktiert(text, stadien, zahlen, aend):
    """Stadium/Grad und cm/mm-Angaben, die nicht im Diktat stehen, aus einem Satz/einer Zeile nehmen; {…}-Reste weg."""
    neu = _KLAMMER.sub("", text)
    if neu != text:
        aend.append("{…}-Rest entfernt")

    def stad(m):
        if _wert(m.group(1)) in stadien and (not m.group(2) or _wert(m.group(2)) in stadien):
            return m.group(0)
        aend.append(f"nicht diktiert: „{m.group(0).strip(' ,')}“ entfernt")
        return ""
    neu = _STADIUM.sub(stad, neu)
    for m in reversed(list(_MASS.finditer(neu))):
        if m.group(1).replace(".", ",") in zahlen:
            continue
        a, b = m.start(), m.end()
        vor, nach = neu[:a], neu[b:]
        mv = re.search(r"(?:\s(?:bis\s+(?:zu|auf)|ca\.|etwa|circa))+\s*$", vor)
        if mv:
            a = mv.start()
        mn = re.match(r"\s*(?:(?:lange?[nrs]?|weite[nrs]?|breite[nrs]?|große?[nrs]?)(?![a-zäöüß])|"
                      r"(?:proximal|distal|oberhalb|unterhalb)\s+(?:der|des|vom|von der)\s+[\wäöüß'-]+)", nach)
        if mn:
            b += mn.end()
        aend.append(f"nicht diktiert: „{neu[a:b].strip()}“ entfernt")
        neu = neu[:a] + neu[b:]
    neu = re.sub(r"\(\s*\)", "", neu)
    neu = re.sub(r"[ \t]{2,}", " ", neu)
    neu = re.sub(r"\s+([.,;])", r"\1", neu)
    if re.search(r"(?<![a-zäöüß])befindet sich\s*\.?\s*$", neu, re.I):   # Ort war erfunden → Satz ohne Aussage weg
        aend.append(f"Satz ohne diktierte Angabe entfernt: „{neu.strip()[:60]}“")
        return ""
    return neu


def _satz_liste(text):
    return [s.strip() for s in _saetze(text) if s.strip()]


def _betrifft(satz):
    b = {e for e, rx in _BETRIFFT.items() if rx.search(satz)}
    if _TIEF_ALLE.search(satz):
        b |= {"unterschenkel", "poplitea", "femoralis"}
    return b


def _seite_pruefen(saetze, seite, treffer, beidseits, aend):
    """Sätze einer Seite → Sätze mit wiederhergestellten Normalsätzen; Pathologie der anderen Seite heraus."""
    eigene = [t for t in treffer if not beidseits or t["seite"] in (seite, None)]
    normal = {_norm(v) for v in list(NORMAL.values()) + list(TEIL.values())}
    if beidseits and treffer and all(t["seite"] for t in treffer):
        ids_hier = {t["id"] for t in eigene}
        ids_dort = {t["id"] for t in treffer if t["seite"] != seite}
        behalten = []
        for s in saetze:
            ids = {p["id"] for p, rx, nicht in _RX if _norm(s) not in normal and rx.search(s)
                   and not (nicht and nicht.search(s)) and not _verneint(s, rx.search(s).start())}
            if ids and not (ids & ids_hier) and ids <= ids_dort:
                aend.append(f"Pathologie nur auf ihrer Seite: „{s[:60]}“ aus „{seite.capitalize()}:“ entfernt")
                continue
            behalten.append(s)
        saetze = behalten
    betroffen = set()
    for t in eigene:
        if t["art"] == "ersetzt":
            betroffen |= {"poplitea", "femoralis"} if t["ziel"] == "poplitea_femoralis" else {t["ziel"]}
    da = set()
    for s in saetze:
        da |= _betrifft(s)
    fehlt = [e for e in _EINHEITEN if e not in da and e not in betroffen]
    for e in fehlt:
        if e == "femoralis" and "poplitea" in fehlt:
            continue      # beide Teile fehlen → ganzer N2 (bei poplitea eingefügt)
        if e == "poplitea" and "femoralis" in fehlt:
            text = NORMAL["poplitea_femoralis"]
        else:
            text = NORMAL.get(e) or TEIL[e]
        rang = _EINHEITEN.index(e)
        pos = 0     # hinter den letzten Satz einer früheren Einheit (Unterschenkel → Poplitea → Femoralis → Becken → Saphena)
        for i, s in enumerate(saetze):
            if any(_EINHEITEN.index(x) < rang for x in _betrifft(s)):
                pos = i + 1
        saetze.insert(pos, text)
        aend.append(f"Normalsatz{' ' + seite if seite else ''} wiederhergestellt: „{text[:60]}“")
    return saetze


def _norm(s):
    return re.sub(r"\s+", " ", s or "").strip().lower()


def waechter(report, diktat, beidseits=False, aktiv=None):
    """Nach der KI (Pressphlebographie, nicht Bypass): → (report, Änderungen). Wirkt nur, wenn die Bibliothek an ist."""
    if not (AKTIV if aktiv is None else aktiv) or not report or "## Befund" not in report:
        return report, []
    treffer = erkennen(diktat)
    stadien, zahlen = _diktat_werte(diktat)
    aend = []
    zeilen = report.split("\n")
    try:
        b0 = next(i for i, z in enumerate(zeilen) if z.strip().lower().startswith("## befund"))
    except StopIteration:
        return report, []
    b1 = next((i for i in range(b0 + 1, len(zeilen)) if zeilen[i].lstrip().startswith("#")), len(zeilen))
    befund = zeilen[b0 + 1:b1]
    if beidseits:
        # „Rechts:“ allein auf einer Zeile → mit der folgenden Zeile zusammen
        i = 0
        while i < len(befund):
            m = _SEITE_ZEILE.match(befund[i])
            if m and not m.group(2).strip() and i + 1 < len(befund) and befund[i + 1].strip() \
                    and not _SEITE_ZEILE.match(befund[i + 1]):
                befund[i] = f"{m.group(1).capitalize()}: {befund[i + 1].strip()}"
                del befund[i + 1]
            i += 1
        for i, z in enumerate(befund):
            m = _SEITE_ZEILE.match(z)
            if not m:
                continue
            seite = m.group(1).lower()
            saetze = [_nicht_diktiert(s, stadien, zahlen, aend) for s in _satz_liste(m.group(2))]
            saetze = _seite_pruefen([s for s in saetze if s.strip(" .")], seite, treffer, True, aend)
            befund[i] = f"{seite.capitalize()}: " + " ".join(saetze)
    else:
        idx = [i for i, z in enumerate(befund) if z.strip() and not _TECHNIK.search(z)]
        if idx:
            text = " ".join(befund[i].strip() for i in idx)
            saetze = [_nicht_diktiert(s, stadien, zahlen, aend) for s in _satz_liste(text)]
            saetze = _seite_pruefen([s for s in saetze if s.strip(" .")], None, treffer, False, aend)
            neu = " ".join(saetze)
            if _norm(neu) != _norm(text):
                befund[idx[0]] = neu
                for i in reversed(idx[1:]):
                    del befund[i]
    befund = [_KLAMMER.sub("", z) if _TECHNIK.search(z) else z for z in befund]
    zeilen[b0 + 1:b1] = befund
    # Ergebnis: {…}-Reste, nicht diktierte Stadien/Maße; bei beiden Beinen die Seite ohne Pathologie als unauffällig
    e0 = next((i for i, z in enumerate(zeilen) if z.strip().lower().startswith("## ergebnis")), None)
    if e0 is not None:
        e1 = next((i for i in range(e0 + 1, len(zeilen)) if zeilen[i].lstrip().startswith("#")), len(zeilen))
        erg = [_nicht_diktiert(z, stadien, zahlen, aend) if z.strip() else z for z in zeilen[e0 + 1:e1]]
        erg = [z for z in erg if z.strip() == "" or re.sub(r"^\s*\d+\.\s*", "", z).strip(" .")]
        # „Rechts:“/„Links:“ als eigene Ergebnis-Zeile (echte KI 15.12.: „1. Rechts:“ „2. Unauffälliger Befund rechts.“) →
        # weg, die Punkte tragen die Seite selbst; Leerzeilen zwischen den Punkten weg (eine nummerierte Liste)
        ohne = [z for z in erg if not re.fullmatch(r"\s*(?:\d+\.\s*)?\**(?:rechts|links)\**\s*:?\**\s*", z, re.I)]
        if len(ohne) != len(erg):
            aend.append("Ergebnis: Zwischenzeile „Rechts:“/„Links:“ entfernt")
            inhalt = [i for i, z in enumerate(ohne) if z.strip()]
            if inhalt:
                ohne = ohne[:inhalt[0]] + [z for z in ohne[inhalt[0]:inhalt[-1] + 1] if z.strip()] + ohne[inhalt[-1] + 1:]
            erg = ohne
        if beidseits and treffer and all(t["seite"] for t in treffer):
            for seite in ("rechts", "links"):
                if any(t["seite"] == seite for t in treffer):
                    continue
                if any(re.search(rf"(?<![a-zäöüß]){seite}(?![a-zäöüß])", z, re.I) for z in erg):
                    continue
                inhalt = [i for i, z in enumerate(erg) if z.strip()]
                pos = (inhalt[0] if inhalt else 0) if seite == "rechts" else ((inhalt[-1] + 1) if inhalt else 0)
                erg.insert(pos, f"Unauffälliger Befund {seite}.")
                aend.append(f"Ergebnis: „Unauffälliger Befund {seite}.“ ergänzt")
        zeilen[e0 + 1:e1] = erg
    neu = "\n".join(zeilen)
    return (neu, aend) if neu != report else (report, [])
