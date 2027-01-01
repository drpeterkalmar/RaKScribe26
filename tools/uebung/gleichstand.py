#!/usr/bin/env python3
"""Ordi = Übung für rg (kaiscribe-ordi-gleichstand-n1). Georg Riegler 01.01.2027: „Bau ab jetzt bitte immer alles für die Übung und für
die Ordi.“  Dauerprüfung, Pflicht in der Freigabe (freigabe.py) und in der CI (tests/offline/test_gleichstand.py). Rot, wenn
  S  ein Schalter in nur_befund_regeln.json für rg in Übung und Ordi verschieden steht,
  A  Code nur die Übung abfragt (ganzes_diktat.UEBUNG) und dieselbe Funktion die Ordi (ORDI) nicht kennt,
  Q  eine Regel, die an der Textquelle hängt, in der EXE-Sitzung (nb_sitzung.Sitzung.ort) nicht gilt,
  B  die Übung im Browser ein Bedienelement oder Ereignis hat, das die EXE nicht kennt.
Ausnahmen NUR hier, je mit Grund. Veraltete Ausnahmen sind auch rot.   Aufruf: python3 tools/uebung/gleichstand.py"""
import ast
import json
import os
import re
import sys
import warnings

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# S: Schalter, die für rg verschieden sein dürfen
SCHALTER = {
    "nachdiktat": "Nachdiktat aus der Vidierliste ersetzt einen nicht vidierten Befund im CAS: in der Ordi erst nach grüner Abnahme am "
                  "Testpatienten (kaiscribe-nachdiktat-vidierliste-n1-abnahme); eingeschaltet wird mit NACHDIKTAT = rg in der config.ini",
    "nachdiktat_mamma_dexa": "wie nachdiktat, für Brust und Knochendichte: in der Ordi erst nach dem 07.01.2027 und grüner Abnahme am Testpatienten; "
                             "eingeschaltet wird mit NACHDIKTAT_MAMMA_DEXA = rg in der config.ini",
}
# A: Funktionen, die nur die Übung abfragen
ABFRAGEN = {
    "nur_befund.hoerfehler_kuerzel": "fragt nur, wer angemeldet ist; in der Ordi gilt das Kürzel des Falls",
    "nur_befund.klassifikation_an": "fragt nur, wer angemeldet ist; in der Ordi gilt das Kürzel des Falls",
    "nur_befund._schalter_kuerzel": "fragt nur, wer angemeldet ist; in der Ordi gilt das Kürzel des Falls",
}
ABFRAGEN["nd_spezial.an"] = "Ordi über NACHDIKTAT_MAMMA_DEXA in der config.ini, siehe SCHALTER nachdiktat_mamma_dexa"
ABFRAGEN["nachdiktat.aus_bruecke"] = "fragt den Ort nur, um in der Ordi zusätzlich die Zusage der Brücke (Feld mamma_dexa) zu verlangen"
ABFRAGEN["nachdiktat.an"] = "Ordi über NACHDIKTAT in der config.ini, siehe SCHALTER nachdiktat"
# B: Ereignisse des Browsers → so heißt der Weg in der EXE; None = Ausnahme mit Grund in EREIGNIS_OHNE
EREIGNISSE = {
    "diktat": '"art": "diktat"', "cursor": '"art": "cursor"', "ersetzen": '"ersetzen"', "doch": '"art": "doch"', "klass": '"art": "klass"',
    "birads": '"art": "birads"', "pruef_weg": '"art": "pruef_weg"', "nd_neu": '"art": "nd_neu"', "handsatz": "self.hand",
    "neu": "neu_ordnen", "seite": "seite_wechseln", "uebernehmen": "senf_alle",
}
# B: Klassen nb-… in App.tsx → Gegenstück in RaKScribe.py / nb_sitzung.py (Text, der dort stehen muss)
ELEMENTE = {
    "nb-aufnahme": "self.nb_record_btn", "nb-sm": "self.nb_sm_label", "nb-sm-verbinden": "self.nb_sm_label", "nb-zustand": "self.nb_status_label",
    "nb-status": "self.nb_kopf", "nb-meldung": "self._kurzhinweis(", "nb-marke-info": "ersetzt markierten Text", "nb-leiste": "self.nb_leiste",
    "nb-knopf": "self.nb_knoepfe", "nb-menue": "def _nb_menue", "nb-spick": "def _nb_spickzettel", "nb-ziel": "self.nb_ziel_btn",
    "nb-feld": "self.result_text", "nb-unten": "self.nb_unten", "nb-tippen": "self.nb_tippen", "nb-tippen-zeile": "self.nb_tippen",
    "nb-klass": '"klass"', "nb-notiz": '"notiz"', "nb-hermes": '"hermes"', "nb-hinweis": '"hinweis"', "nb-nicht": '"nicht"', "nb-pruef": '"pruef"',
    "nb-senf": '"senf"', "nb-senf-gruppe": '"senf_titel"', "nb-senf-titel": '"senf_titel"', "nb-senf-punkt": '"senf"', "nb-senf-nr": '"senf"',
    "nb-senf-text": '"senf"', "nb-senf-knopf": '"einarbeiten"', "nb-senf-sperre": '"sperre"', "br-schalter": "self.nb_birads_btn",
    "br-zeile": '"br"', "br-pruef": 'b.get("pruef")', "nd-neu": "self.nb_neu_btn",
}
# reine Gestaltung bzw. reine Übungsfunktion – kein Gegenstück nötig
OHNE_GEGENSTUECK = {
    "nb-an": "Gestaltung", "nb-reihe": "Gestaltung", "nb-ohne": "Gestaltung", "nb-versteckt": "Gestaltung", "nb-z": "Gestaltung (Zeichen im Spickzettel)",
    "nb-aufnahme-fehlt": "Auftragsname in einem Kommentar",
    "nd-oeffnen": "nur Übung: abgegebenen Fall wieder öffnen; in der Ordi öffnet ihn CAS („Diktieren“ in der Vidierliste)",
}
MENUE = {"Reset (Gerüst)": "Reset (Gerüst des Falls)", "Reset (bestehender Befund)": "Reset (bestehender Befund)", "Clear all": "Clear all",
         "Restructure (KI)": "Restructure", "Vorschau (Druckansicht)": "Vorschau (Druckansicht)", "Spickzettel": "Spickzettel", "Handbuch": "Handbuch",
         "Diktatfenster ausblenden": "Diktat ausblenden"}


def lies(*p):
    with open(os.path.join(REPO, *p), encoding="utf-8") as f:
        return f.read()


def schalter(regeln, kz="rg"):
    rot, versch = [], set()
    for name, e in regeln.items():
        if not isinstance(e, dict) or "ordi" not in e and "uebung" not in e or name == "ganzes_diktat" and "ordi" not in e:
            continue
        u, o = (kz in [str(x).strip().lower() for x in e.get(k) or []] for k in ("uebung", "ordi"))
        u = u or "uebung" not in e                       # ohne Liste gilt die Übung über die Textquelle immer
        if u != o:
            versch.add(name)
            if name not in SCHALTER:
                rot.append(f"S Schalter „{name}“: {kz} Übung {'an' if u else 'aus'}, Ordi {'an' if o else 'aus'}")
    return rot + [f"S Ausnahme „{n}“ veraltet (Schalter gleich)" for n in SCHALTER if n not in versch]


def abfragen(quellen):
    """quellen: {Modul: Text} → rote Zeilen."""
    rot, da = [], set()
    for modul, text in sorted(quellen.items()):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            baum = ast.parse(text)
        innen = [n for n in ast.walk(baum) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))]
        kinder = {id(k) for n in innen if not isinstance(n, ast.ClassDef) for k in ast.walk(n) if k is not n}
        for n in innen:
            if id(n) in kinder or isinstance(n, ast.ClassDef):
                continue                                 # nur äußerste Funktionen (innere gehören dazu)
            namen = {x.attr if isinstance(x, ast.Attribute) else x.id for x in ast.walk(n) if isinstance(x, (ast.Attribute, ast.Name))}
            if "UEBUNG" in namen and "ORDI" not in namen:
                da.add(f"{modul}.{n.name}")
                if f"{modul}.{n.name}" not in ABFRAGEN:
                    rot.append(f"A {modul}.{n.name} (Z. {n.lineno}) fragt nur die Übung, nicht die Ordi")
    return rot + [f"A Ausnahme {n} veraltet" for n in ABFRAGEN if n not in da]


def quelle():
    """In der EXE-Sitzung gelten die Regeln der Textquelle; außerhalb nicht; kp nie."""
    sys.path.insert(0, os.path.join(REPO, "source_code"))
    import befund_texte as bt
    import nb_sitzung as nbs
    import nur_befund as nb
    fragen = [("Textquelle", lambda: bt.QUELLE.get() is not None), ("normalgeruest._uebungstexte_an", nb.ng._uebungstexte_an),
              ("ganzes Diktat", lambda: nb.gd.an("rg")), ("Teile", nb.gd.teile_an), ("Widerspruchssperre", lambda: nb.ws is None or nb.ws.an("rg")),
              ("Sätze von Hand", lambda: nb.handsatz_an("rg"))]
    fragen += [("Schalter " + n, lambda n=n: nb.funktion_an(n, "rg")) for n in nbs.FUNKTIONEN]
    rot = []
    s = nbs.Sitzung("## X\n\n## Befund\nX.\n\n## Ergebnis\nX.", {}, [], [], kuerzel="rg")
    with s.ort():
        rot += [f"Q in der EXE-Sitzung aus: {n}" for n, f in fragen if not f()]
    k = nbs.Sitzung("## X\n\n## Befund\nX.\n\n## Ergebnis\nX.", {}, [], [], kuerzel="kp")
    with k.ort():
        rot += [f"Q bei kp in der Ordi an: {n}" for n in nbs.FUNKTIONEN if nb.funktion_an(n, "kp")] + (["Q bei kp Textquelle an"] if bt.QUELLE.get() is not None else [])
    return rot


def bedienung(app, ts, exe):
    rot = []
    for art in sorted(set(re.findall(r"\bart: '([a-z_]+)'", app + ts))):
        if art not in EREIGNISSE:
            rot.append(f"B neues Ereignis „{art}“ im Browser ohne Eintrag für die EXE")
        elif EREIGNISSE[art] not in exe:
            rot.append(f"B Ereignis „{art}“ fehlt in der EXE ({EREIGNISSE[art]})")
    for k in sorted(set(re.findall(r"\b(?:nb|nd)-[a-z]+(?:-[a-z]+)*\b", app)) | {k for k in ELEMENTE if k.startswith("br-")}):
        if k in OHNE_GEGENSTUECK:
            continue
        if k not in ELEMENTE:
            rot.append(f"B neues Bedienelement „{k}“ im Browser ohne Gegenstück in der EXE")
        elif ELEMENTE[k] not in exe:
            rot.append(f"B Bedienelement „{k}“ fehlt in der EXE ({ELEMENTE[k]})")
    teil = app[app.index('className="nb-menue"'):]
    teil = teil[:teil.index("</nav>")]
    n = teil.count('role="menuitem"')
    if n != 7:
        rot.append(f"B Menü der Übung hat {n} statt 7 Punkte – EXE-Menü nachziehen und hier eintragen")
    for a, b in MENUE.items():
        if a not in teil:
            rot.append(f"B Menüpunkt „{a}“ in der Übung nicht gefunden (MENUE nachziehen)")
        if b not in exe:
            rot.append(f"B Menüpunkt „{b}“ fehlt in der EXE")
    return rot


def pruefen():
    src = os.path.join(REPO, "source_code")
    rot = schalter(json.loads(lies("nur_befund_regeln.json")))
    rot += abfragen({n[:-3]: lies("source_code", n) for n in os.listdir(src) if n.endswith(".py")})
    rot += quelle()
    return rot + bedienung(lies("web_app", "src", "App.tsx"), lies("web_app", "src", "nurBefund.ts") + lies("web_app", "src", "biradsAuswahl.ts"),
                           lies("source_code", "RaKScribe.py") + lies("source_code", "nb_sitzung.py"))


def main():
    rot = pruefen()
    for z in rot:
        print("❌ " + z)
    if not rot:
        print("✅ GLEICHSTAND Ordi = Übung (rg); begründete Ausnahmen: " + ", ".join([*SCHALTER]))
    return 1 if rot else 0


if __name__ == "__main__":
    sys.exit(main())
