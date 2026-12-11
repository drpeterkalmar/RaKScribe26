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

NOCH NICHT AKTIV: AKTIV = False → block() liefert "" (Prompt und Kette bleiben bit-gleich). Freischalten erst nach Georgs
„passt“ (dann AKTIV = True + Regel-Register-Eintrag). Test: tests/offline/test_phlebo_vorlage.py (Teil 6).
"""
import re

AKTIV = False

# Normalsätze der Pressphlebographie-Vorlagen (templates.json) – Ziele der Pathologie-Sätze
NORMAL = {
    "unterschenkel": "Die tiefen Unterschenkelvenen paarig angelegt, unauffällig kontrastiert.",
    "poplitea_femoralis": "Die V. poplitea sowie die V. femoralis superficialis regelrecht verlaufend, zeigen unauffälligen "
                          "Klappenapparat.",
    "becken": "Freier Abstrom über die Beckenvenen.",
    "stammvenen": "Beim Pressen kein retrograder Blutstrom im Bereich der V. saphena magna bzw. parva nachweisbar.",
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
     "ziel": "poplitea_femoralis", "art": "ersetzt",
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
     "ziel": "poplitea_femoralis", "art": "ersetzt",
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
          ("poplitea_femoralis", r"poplit|femoral|oberschenkel|kniekehle"),
          ("unterschenkel", r"unterschenkel|tibial|fibular|krural|wade")]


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
            out.append({"id": p["id"], "name": p["name"], "ziel": ziel, "art": p["art"], "seite": seite,
                        "befund": p["befund"], "ergebnis": p["ergebnis"], "satz": satz.strip()})
    return out


def block(diktat, beidseits=False, aktiv=None):
    """Zusatz zum <phlebographie>-Block: je diktierter Pathologie Ziel-Normalsatz + Musterformulierung. "" solange inaktiv."""
    if not (AKTIV if aktiv is None else aktiv):
        return ""
    treffer = erkennen(diktat)
    if not treffer:
        return ""
    z = ["Satz-Bibliothek (eigene Befunde der Praxis): Für jede diktierte Pathologie den genannten Normalsatz ersetzen "
         "(bzw. danach ergänzen) mit dieser Formulierung; {…} nur aus dem Diktat füllen, sonst weglassen; nicht betroffene "
         "Venen desselben Normalsatzes bleiben normal beschrieben:"]
    for t in treffer:
        wo = f"{'auf der Seite ' + t['seite'] + ', ' if beidseits and t['seite'] else ''}" \
             f"{'ersetzt' if t['art'] == 'ersetzt' else 'nach'} „{NORMAL[t['ziel']]}“"
        z.append(f"- {t['name']}: {wo} → „{t['befund']}“" + (f" | Ergebnis: „{t['ergebnis']}“" if t["ergebnis"] else ""))
    if len(treffer) >= 2:
        z.append("Mehrere Pathologien: alle einfügen, Ergebnis nummeriert in der Reihenfolge des Diktats.")
    return "\n".join(z)
