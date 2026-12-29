#!/usr/bin/env python3
r"""Stufe 5 „selbst üben bis stimmig“ (kaiscribe-diagnose-beschreibung-n3, Georg 16.12.2026: „Probier das selbst an allen
Untersuchungen die wir haben durch … Übe solange bis es stimmig ist“).

Je Übungsfall (Übungsdienst-Daten der Automaten-VM, schon maskiert: anonym.json → „loesung“ = vidierter Befund ohne Namen,
dazu die CAS-Leistungen ohne Accession; Datei bleibt AUSSERHALB des Repos, Pfad mit --faelle):
  1. aus dem vidierten Befund NUR die Ergebnissätze → Diktat (2. Punkt mit „Zweitens …“ usw.),
  2. KaiScribe Nur-Befund-Weg mit DERSELBEN Logik wie EXE/Übung (befund_kette.Fassung → nur_befund.fall_rendern, Arzt-
     Schalter je Kürzel, Diagnose → Beschreibung über die Produktions-Weiche llm_anbieter, maskiert, Testschlüssel Konto B),
  3. (a) feste Prüfungen (qualitaet_gate.pruefungen + Ergebnis = Diktat, Seite nur wie Leistung, nichts doppelt, kein
     „unauffällig“ neben Pathologie im selben Abschnitt),
     (b) optional Gutachter (Claude Opus, nur maskierter Text): Beschreibung passt zum Ergebnis, nichts erfunden, nichts
     schärfer, kein Widerspruch Normaltext↔Diagnose, Ordi-Wortlaut, Formatierung → „stimmig“ | „nicht stimmig“ + Fehler.
Ausgabe: JSON je Fall (--aus) + Kurzstand auf stdout (Fälle, grün, rot, Hauptfehler).

  python3 tools/uebung/selbst_ueben.py --faelle ~/cj/work/<job>/daten/faelle.json --aus <datei.json>
         [--ki] [--gutachter N|alle] [--nur ID,…] [--quelle source_code]
Mammo (BI-RADS/ACR) und DEXA (T-/Z-Werte) haben Sonderregeln: ihr Ergebnis wird diktiert, Zahlenzeilen bleiben weg.
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HIER))
sys.path.insert(0, HIER)
sys.path.insert(0, os.path.join(REPO, "tools"))

_DATUM = re.compile(r"\b\d{1,2}\.\s?\d{1,2}\.\s?(?:\d{4}|\d{2})?(?!\d)")
_ZAHLZEILE = re.compile(r"^(?:ACR|BI-?RADS|T-?Score|T-?Wert|Z-?Score|Z-?Wert|BMD|Gesamt|L\d)\b[\s:]", re.I)
_EMPF = re.compile(r"^(?:-*\s*bitte wenden|Verlaufskontrolle|Kontrolle|Empfehl|Bei zwischenzeitlich|Weitere Abklärung|Eine? \w+ wird empfohlen|"
                   r"Zur weiteren|Klinische Korrelation|Anmerkung|Notiz|Vergleich zu)", re.I)
_ORD = ["Zweitens", "Drittens", "Viertens", "Fünftens", "Sechstens", "Siebtens", "Achtens", "Neuntens", "Zehntens"]


def art(f):
    """Untersuchungsart grob (für Kurzstand je Art)."""
    t = " ".join(f.get("untersuchungen") or []).lower() + " " + " ".join(l.get("kurz", "") for l in f["leistungen"])
    for k, w in (("mammo", r"mammo|mams|mamk|mamma"), ("dexa", r"dexa|knochendicht|osteodens"), ("phlebo", r"vene|phleb|tvt"),
                 ("schluckakt", r"schluck"), ("dvt", r"\bdvt|volumentomo"), ("ganzbein", r"ganzbein|beinachse"),
                 ("sono", r"ultraschall|sono|\bus"), ("roentgen", r".")):
        if re.search(w, t):
            return k
    return "roentgen"


class _Titel(str):
    """Abschnitts-Titel + Seite aus einer „Rechts:“/„Links:“-Zeile des Befundteils (Phlebographie beider Beine)."""
    def __new__(cls, t, seite=""):
        o = super().__new__(cls, t)
        o.seite = seite
        return o


def _block_seiten(bl):
    """n5 (RH38/RH46/RH40): Phlebo-Blöcke je Bein → Seite je Block („Rechts“/„Links“/""). Seite aus der „Rechts:“-Zeile,
    sonst aus dem Titel („des rechten Beins“); zwei Blöcke mit derselben Seite (Tippfehler im Original) → rechts, links."""
    def s_(t):
        if getattr(t, "seite", ""):
            return t.seite
        m = re.search(r"\b(rechten|linken)\s+bein", t, re.I)
        return ("Rechts" if m.group(1).lower() == "rechten" else "Links") if m else ""
    phl = [bool(re.search(r"phlebo|bein|^(?:rechts|links)\s*:", t, re.I)) for t, _p in bl]
    se = [s_(t) if ph else "" for (t, _p), ph in zip(bl, phl)]
    bekannt = [x for x in se if x]
    if sum(phl) >= 2 and (len(set(bekannt)) < len(bekannt) or len(bekannt) < sum(phl)):
        frei = ["Rechts", "Links"]
        for k, x in enumerate(se):
            if phl[k] and x and x in frei and bekannt.count(x) == 1:
                frei.remove(x)
        for k, x in enumerate(se):
            if phl[k] and (not x or bekannt.count(x) > 1) and frei:
                se[k] = frei.pop(0)
    return se if sum(phl) >= 2 else [""] * len(bl)


def bloecke(loesung):
    """Vidierter Befund → [(abschnitt-titel, [Ergebnispunkte])] je Ergebnis-Block. Ohne BI-RADS-/ACR-/DEXA-Zahlenzeilen,
    ohne Empfehlungs-/Vergleichszeilen; Daten werden neutralisiert (01.01.2025). Titel = erste Zeile des Abschnitts."""
    zeilen = (loesung or "").replace("\r", "").split("\n")
    out, drin, titel, neu_abschnitt, seite = [], False, "", True, ""
    for k, z in enumerate(zeilen):
        s = z.strip()
        m = re.match(r"^(?:Ergebnis|Zusammenfassung|Beurteilung)\s*:?\s*(.*)$", s, re.I)
        # n5 (RH123): Überschrift einer Untersuchung ohne eigenes Ergebnis dazwischen – kurze Zeile ohne Satzende
        # zwischen Leerzeilen ist ein neuer Titel (sonst bekam der nächste Block den Titel der vorigen Untersuchung)
        if not drin and s and not m and len(s) < 90 and not s.endswith((".", ":", ",")) and not _EMPF.match(s) \
                and (k == 0 or not zeilen[k - 1].strip()) and (k + 1 >= len(zeilen) or not zeilen[k + 1].strip()):
            titel, neu_abschnitt = s, False
        if m and (s.endswith(":") or ":" in s[:16] or len(s) < 16):
            drin = True
            out.append((_Titel(titel, seite), []))
            seite = ""
            if m.group(1):
                out[-1][1].append(m.group(1))
            continue
        if not drin:
            if s and neu_abschnitt:
                titel, neu_abschnitt = s, False
            ms = re.match(r"(Rechts|Links)\s*:", s)
            if ms:
                seite = ms.group(1)
            continue
        if not s:
            if out[-1][1]:
                drin, neu_abschnitt = False, True   # Leerzeile nach dem Ergebnis beendet den Block
            continue
        if _ZAHLZEILE.match(s) or _EMPF.match(s):
            continue
        vor = out[-1][1][-1] if out[-1][1] else ""
        if vor and not vor.rstrip().endswith((".", "!", "?", ":", ";")) and not re.match(r"^\(?\d{1,2}[.)]\s", s) \
                and (re.match(r"^[a-zäöüß0-9]", s) or vor.count("(") > vor.count(")")):
            # n9 (Gutachter g5 kp RH9/RH11): Zeilenumbruch MITTEN im Satz („… Leberpforte bis⏎27 mm x 20 mm …“,
            # „(Voruntersuchung⏎19 mm)“) ist kein neuer Punkt – der Arzt diktiert den Satz am Stück (vorher
            # „bis. Zweitens 27 mm …“ → zerrissener Satz und Fragment als eigener Ergebnispunkt)
            out[-1][1][-1] = vor.rstrip() + " " + s
            continue
        out[-1][1].append(s)
    res = []
    for t, roh in out:
        pkt = []
        for s in roh:
            s = re.sub(r"^\(?\d{1,2}[.)]\s*", "", s).strip()
            s = re.sub(r"^[-•–]\s*", "", s)
            s = _DATUM.sub("01.01.2025", s)
            if s and not _ZAHLZEILE.match(s):
                pkt.append(s if s.endswith((".", "!", "?", ":")) else s + ".")
        if pkt:
            res.append((t, pkt))
    return res


def ergebnis_saetze(loesung):
    return [p for _t, pk in bloecke(loesung) for p in pk]


def _hat_region(t):
    """Titel nennt eine Region, die KaiScribe kennt (sonst wäre der Titel ein Befundsatz)."""
    try:
        import cas_vorlagen as cv  # noqa: PLC0415 (nur innerhalb F._eingesetzt() geladen)
    except ImportError:
        return True
    return bool(cv.regionen(t))


def _nur_region(t):
    """Titel wählt in KaiScribe nur den Abschnitt (wie „BWS in 2 Ebenen.“) – sonst wäre er ein Befundsatz → weglassen."""
    try:
        import normalgeruest as ng  # noqa: PLC0415
    except ImportError:
        return _hat_region(t)
    return _hat_region(t) and ng._nur_region(t.rstrip(":.") + ".")


def diktat_aus(bl):
    """Ergebnis-Blöcke → Diktat-Ereignisse wie am Diktier-PC: bei mehreren Blöcken zuerst der Abschnitt
    („BWS in 2 Ebenen.“ – wählt den Abschnitt), 1. Punkt direkt, dann „Zweitens …“."""
    ev = []
    seiten = _block_seiten(bl)
    for (t, punkte), seite in zip(bl, seiten):
        ts = re.search(r"\b(rechten|linken)\s+bein", t or "", re.I)
        ts = ("Rechts" if ts.group(1).lower() == "rechten" else "Links") if ts else ""
        if len(bl) > 1 and t and _nur_region(t) and (not seite or not ts or ts == seite):
            ev.append({"art": "diktat", "text": t.rstrip(":.") + "."})
        if ts and ts == seite:
            seite = ""                    # Titel „… des rechten Beins.“ wählt die Seite schon
        for i, p in enumerate(punkte):
            tx = p if i == 0 else f"{_ORD[min(i - 1, len(_ORD) - 1)]} {p[0].lower() + p[1:] if p[:2] != p[:2].upper() else p}"
            if i == 0 and seite:          # wie der Arzt diktiert: „Rechts: …“ wählt das Bein
                tx = f"{seite}: {tx}"
            ev.append({"art": "diktat", "text": tx})
    return ev


def _abschnitte(text):
    import qualitaet_gate as Q  # noqa: PLC0415
    return Q.abschnitte(text)


_SEITE = re.compile(r"\b(rechts|links|re\.|li\.|beidseits|bds\.)", re.I)


def _doppelte(Q, text):
    """Sätze (> 12 Zeichen, ohne „Rechts:“/„Links:“), die in einem Abschnitt mehrfach stehen."""
    out = set()
    for _t, b, _e in Q.abschnitte(text):
        n = [re.sub(r"^(?:rechts|links)\s*:\s*", "", x.lower()) for x in Q._saetze(b) if len(x) > 12]
        out |= {x for x in n if n.count(x) > 1}
    return out


def feste_pruefungen(F, fall, punkte, text, rel, dikt_saetze):
    """→ [Fehler-Kürzel: Beschreibung]."""
    import qualitaet_gate as Q  # noqa: PLC0415
    fehler = []
    p = Q.pruefungen(text, dikt_saetze, rel)
    for k, ok in p.items():
        if ok:
            continue
        if k == "weichteil_satz_am_ende" and fall.get("_art") != "roentgen":
            continue                      # Sono der Weichteile: „Weichteile“ steht schon im 1. Normalsatz
        if k == "weichteil_satz_am_ende" and fall.get("_geruest") and \
                not Q.pruefungen(fall["_geruest"], [], rel).get(k, True):
            continue                      # Vorlage selbst (Hemithorax: Pleura-Satz nach dem Weichteil-Satz) – Ordi-Wortlaut
        if k == "keine_doppelten_saetze" and _doppelte(Q, text) <= _doppelte(Q, fall.get("_geruest") or ""):
            continue                      # gleiche Normalsätze je Seite schon im Gerüst (Phlebo „Rechts:“/„Links:“)
        if k == "kein_platzhalter" and all(x == "[X]" for x in Q._PLATZ.findall(text)) \
                and re.search(r"blockade|injektion|infiltration", text, re.I):
            continue                      # Dosis-/Medikamenten-Platzhalter der Blockade-Vorlage (nicht diktiert, gewollt)
        if k == "kein_platzhalter" and all(x in (fall.get("_geruest") or "") for x in Q._PLATZ.findall(text)):
            continue                      # Platzhalter der Vorlage (z. B. Dosis [X] ml) – nicht diktiert, rot für den Arzt
        fehler.append(k)
    a = Q.abschnitte(text)
    erg = [re.sub(r"^\d+\.\s*", "", z) for _t, _b, e in a for z in e]
    ergt = " ".join(erg).lower()
    # jeder diktierte Ergebnispunkt steht im Ergebnis (Wortlaut-tolerant: ≥ 70 % der Inhaltswörter)
    einzel = [x for pk in punkte for x in re.split(r"(?<=[A-Za-zäöüß)][A-Za-zäöüß)])\.\s+(?=[A-ZÄÖÜ])", pk)]
    for pk in einzel:
        if not rel(pk) or re.match(r"\s*(?:kein\w*|ohne)\b", pk, re.I):
            continue                      # Normal-/verneinter Punkt („Unauffälliger Befund.“, „Keine … Lymphknoten.“):
            #                               muss nicht ins Ergebnis (Gutachter-Regel „verneinte Sätze“)
        w = [x.lower() for x in re.findall(r"[A-Za-zÄÖÜäöüß]{5,}", pk)]
        if "tendinosis calcarea" in ergt and re.search(r"verkalk|kalzifi|kalk", pk, re.I):
            continue                      # rh85-tendinose-roentgen (Georg 19.12.2026): Verkalkung → „Tendinosis calcarea“
        if w and sum(1 for x in w if x in ergt) < 0.7 * len(w):
            fehler.append("ergebnis_punkt_fehlt: " + pk[:60])
    # Seite: keine Seite im Text, die keine Leistung hat (bei einseitigen Leistungen)
    seiten = {(l.get("seite") or "").lower() for l in fall["leistungen"]} - {""}
    if seiten and seiten <= {"rechts", "links"}:
        andere = {"rechts": "links", "links": "rechts"}
        if len(seiten) == 1:
            s = next(iter(seiten))
            dikt = " ".join(punkte).lower()
            if re.search(rf"\b{andere[s]}\b", text, re.I) and andere[s] not in dikt:
                fehler.append(f"seite_falsch: {andere[s]} bei Leistung {s}")
    # Abschnitt mit Pathologie im Ergebnis darf im Befund nicht nur „unauffällig“ sagen (Widerspruch Normal ↔ Diagnose)
    for t, b, e in a:
        ep = [z for z in e if rel(z)]
        if ep and re.search(r"(?:^|\.\s)(?:Unauffälliger Befund|Regelrechte Darstellung)\.", b):
            fehler.append("widerspruch_normal_diagnose: " + t[:40])
    # Organ-Normalsatz neben Organ-Befund (Sono Abdomen/Hals …)
    with F._eingesetzt():
        import normalgeruest as ng  # noqa: PLC0415
        import befund_regeln as br  # noqa: PLC0415
        if hasattr(ng, "_organe"):
            for t, b, _e in a:
                ss = [b[x:y] for x, y in br.saetze_mit_lage(b, ordinal=True)]
                for pk in einzel:
                    og = ng._organe(pk)
                    if len(og) != 1 or not rel(pk):
                        continue
                    for x in ss:
                        if ng._organe(x) == og and ng._ORGAN_NORMAL.search(x) and not rel(x) and "o. B." not in x \
                                and "reflexband" not in x.lower() \
                                and not re.search(r"\b(?:ansonsten|im übrigen|sonst)\b", x, re.I) \
                                and "isthmus" not in x.lower():      # Isthmus normal neben vergrößerter SD (Georg-Original)
                            fehler.append(f"widerspruch_organ: {next(iter(og))}")
                            break
        if hasattr(ng, "normalsatz_widersprueche"):     # kaiscribe-normalsatz-endgueltig-n1: hartes Gate (deterministisch)
            try:
                import wortlaut_regeln as wr  # noqa: PLC0415
            except ImportError:                         # ältere Fassung
                wr = None
            for x, d in ng.normalsatz_widersprueche(text):
                if wr is not None and wr.vom_arzt_behalten(x, d):    # bestätigte Wahl „bleibt“ (kaiscribe-wortlaut-antippen-n1)
                    continue
                fehler.append(f"normalsatz_widerspruch: {x[:50]} ↔ {d[:40]}")
        if hasattr(br, "einheiten_gemischt") and br.einheiten_gemischt(text):   # Regel rh9-einheit-mm: hartes Gate
            fehler.append("einheit_gemischt: mm und cm")
        if hasattr(br, "ergebnis_nummern_fehler"):     # Regel rh9-nummer-wurzel (Georg 20.12.2026): hartes Gate
            fehler += [f"nummer: {x}" for x in br.ergebnis_nummern_fehler(text)]
        if hasattr(br, "ergebnis_ansage_fehler"):      # Regel rh23-ansage-ueberall (Georg 25.12.2026): hartes Gate
            fehler += [f"ansage: {x}" for x in br.ergebnis_ansage_fehler(text)]
    if re.search(r"\b(?:Zweitens|Drittens|Viertens)\b", text):
        fehler.append("steuerwort_ordinal")
    return fehler


GUTACHTER = """Du bist Radiologe (Röntgen am Kai, Österreich) und prüfst einen Befund, den der Befund-Assistent KaiScribe
aus einem kurzen Diktat geschrieben hat. Der Arzt hat NUR die Ergebnissätze diktiert; KaiScribe setzt sie in das Gerüst
(Normaltext je Untersuchung) ein und schreibt das Ergebnis.
GEWOLLT (kein Fehler): diktierte Sätze stehen WÖRTLICH im Befundteil (statt des passenden Normalsatzes oder am Ende),
auch Empfehlungen; ein gemeinsames Ergebnis am Ende für alle Untersuchungen (Ordi-Format); verneinte/normale Sätze
(„Keine …“, „Im Übrigen unauffällig“) müssen nicht ins Ergebnis; Normalsätze anderer, nicht betroffener Strukturen bleiben;
Detailbefunde, die nur im Original-Befundteil standen, fehlen; andere Formulierung als das Original; Platzhalter der
Vorlage (z. B. „[X] ml“) bei nicht diktierter Dosis; „Unauffälliger Befund“/„Regelrechte Darstellung …“ als Ergebnis einer
Untersuchung, zu der nichts Pathologisches diktiert wurde;
Georg-Regeln zum Knochendichtescreening (Rho, KI-Software): diktiertes „Opportunistisches Knochendichtescreening auffällig“
wird bei einer LWS-Untersuchung zum eigenen Schluss-Teil „Opportunistisches Knochendichtescreening (KI)“, und in JEDER
Röntgen-Untersuchung des Auftrags ersetzt dann „Osteopenischer Knochenaspekt.“ den Mineralisations-Normalsatz; ohne LWS
(Becken, Hüfte, Hand …) gibt es KEINEN Rho-Text und keinen Ergebnispunkt dazu (Rho-Regel).
FEHLER (nur diese melden, nur wenn Georg so nicht vidieren würde):
 widerspruch – ein Normalsatz widerspricht der diktierten Diagnose (z. B. „Gelenkspalt normal weit“ neben Arthrose,
   „Leber normal“ neben Steatose, Nativ-Gelenk-Normaltext neben TEP);
 erfunden – Pathologie/Seite/Höhe/Grad/Messwert, die nicht diktiert ist; schaerfer – stärker als diktiert;
 fehlt – eine diktierte Pathologie steht gar nicht im Text oder das Ergebnis sagt „unauffällig“ trotz Pathologie;
 abschnitt – diktierter Inhalt steht in der falschen Untersuchung;
 seite – Seite falsch; format – Steuerwörter („Zweitens“, „Punkt“), kaputte/doppelte Sätze, falsche Nummerierung;
 beschreibung – KI-Beschreibung einer Diagnose passt nicht (falsche Lage, verliert Lokalisation/Seite).
Das vidierte Original dient nur zur Orientierung.
Antworte NUR mit JSON: {"urteil": "stimmig"|"nicht stimmig", "fehler": [{"art": "widerspruch|erfunden|schaerfer|fehlt|
abschnitt|seite|format|beschreibung", "stelle": "≤ 15 Wörter aus dem KaiScribe-Text", "warum": "≤ 20 Wörter"}]}"""


def gutachter(diktat, text, original):
    import wortlaut.ki as ki  # noqa: PLC0415  (Claude Konto A, kein Gemini; Text ist maskiert)
    def m(x):
        x = re.sub(r"\b\d{1,2}\.\s?\d{1,2}\.\s?(?:19|20)?\d{2}\b", "⟦Datum⟧", x or "")   # genau die Sperre aus wortlaut/ki.py
        x = re.sub(r"\b(Dr|Prof|Prim|DDr|OA|Herr|Herrn|Frau)\.?\s+(?!⟦)[A-ZÄÖÜ][a-zäöüß]+", r"\1 ⟦Name⟧", x)
        return re.sub(r"\d{5,}", "⟦Nr⟧", x).replace("@", "(at)")
    t = (f"### Diktat\n{m(diktat)}\n\n### KaiScribe-Befund\n{m(text)}\n\n### Vidiertes Original (nur Orientierung)\n"
         f"{m(original)}")
    for _v in range(2):
        antwort = ki.llm(GUTACHTER, t, modell=ki.OPUS,
                         stufe="selbst-ueben-n3", max_tokens=900, effort="low")
        m = re.search(r"\{.*\}", antwort or "", re.S)
        if m:
            try:
                return json.loads(m.group(0))
            except ValueError:
                pass
    return {"urteil": "?", "fehler": [{"art": "gutachter", "stelle": "", "warum": "keine JSON-Antwort"}]}


def rechnen(F, fall, frage=None):
    """→ (punkte, diktat-ereignisse, stand-dict, ki-antworten)."""
    bl = bloecke(fall["loesung"])
    punkte = [p for _t, pk in bl for p in pk]
    with F._eingesetzt():
        ev = diktat_aus(bl)
    leist = F.leistungen(fall["leistungen"], None, fall["kuerzel"])
    roh = []
    if frage is None:
        st = F.nur_befund(ev, leist, None, None, fall["kuerzel"]) or {}
        return punkte, ev, st, roh
    ant = {}
    st = {}
    for _r in range(3):
        st = F.nur_befund(ev, leist, None, None, fall["kuerzel"], antworten=ant) or {}
        pr = st.get("prompts") or []
        if not pr:
            break
        for p in pr:
            a = frage(p["prompt"])
            ant[p["id"]] = a
            roh.append(a)
    return punkte, ev, st, roh


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--faelle", required=True)
    ap.add_argument("--aus", required=True)
    ap.add_argument("--quelle", default=os.path.join(REPO, "source_code"))
    ap.add_argument("--ki", action="store_true", help="Diagnose → Beschreibung mit Claude (Konto B, maskiert)")
    ap.add_argument("--gutachter", default="", help="N (nur Fälle mit Änderung/ki, max N) | alle")
    ap.add_argument("--nur", default="")
    ap.add_argument("--teil", default="", help="i/n – nur jeder n-te Fall ab i (Lauf in Teilen)")
    ap.add_argument("--alt", default="", help="Vorlauf-JSON: Gutachter-Urteile unveränderter Texte übernehmen")
    a = ap.parse_args()
    import befund_kette as BK  # noqa: PLC0415
    F = BK.fassung(a.quelle)
    faelle = json.load(open(os.path.expanduser(a.faelle), encoding="utf-8"))
    nur = {x for x in a.nur.split(",") if x}
    alt = {}
    if a.alt and os.path.exists(a.alt):
        alt = {r["key"]: r for r in json.load(open(a.alt, encoding="utf-8"))["faelle"]}
    frage = None
    if a.ki:
        import testkosten as tk  # noqa: PLC0415
        with F._eingesetzt():
            import llm_anbieter as la  # noqa: PLC0415
            weiche = la.Weiche("anthropic", sender=tk._anthropic_test_sender("beschreibung"))

        cache_datei = os.path.join(os.path.dirname(os.path.abspath(a.aus)), "ki_cache.json")
        try:
            cache = json.load(open(cache_datei, encoding="utf-8"))
        except (OSError, ValueError):
            cache = {}

        def frage(prompt):
            import hashlib  # noqa: PLC0415
            h = hashlib.sha1(prompt.encode("utf-8")).hexdigest()
            if h in cache:          # gleicher Prompt → gleiche Antwort (Kostenbremse, ruhige Vergleiche je Runde)
                return cache[h]
            a_ = _frage(prompt)
            if isinstance(a_, str):
                cache[h] = a_
                json.dump(cache, open(cache_datei, "w", encoding="utf-8"), ensure_ascii=False)
            return a_

        def _frage(prompt):
            with F._eingesetzt():
                try:
                    return weiche(prompt, "Du bist ein radiologischer Schreibassistent. Antworte nur mit JSON.",
                                  rolle="beschreibung")
                except la.OhneKi as e:
                    return {"ohne_ki": e.grund}
    with F._eingesetzt():
        import normalgeruest as ng  # noqa: PLC0415
        import nur_befund as nb  # noqa: PLC0415
        rel = getattr(ng, "ergebnisrelevant_nb", ng.ergebnisrelevant)
    erg = []
    g_max = 10 ** 9 if a.gutachter == "alle" else int(a.gutachter or 0)
    g_n = 0
    offen = []
    t0 = time.time()
    if a.teil:
        i, n = (int(x) for x in a.teil.split("/"))
        faelle = [f for k, f in enumerate(faelle) if k % n == i - 1]
    for f in faelle:
        key = f"{f['tag']}:{f['id']}:{f['kuerzel']}"
        if nur and key not in nur and f["id"] not in nur:
            continue
        try:
            punkte, ev, st, roh = rechnen(F, f, frage)
        except Exception as ex:  # noqa: BLE001
            erg.append({"key": key, "art": art(f), "kuerzel": f["kuerzel"], "fehler": [f"absturz: {type(ex).__name__}: {ex}"],
                        "punkte": [], "text": ""})
            continue
        if not punkte:
            erg.append({"key": key, "art": art(f), "kuerzel": f["kuerzel"], "leer": True, "fehler": [], "punkte": [],
                        "text": ""})
            continue
        text = st.get("text") or ""
        if not text.strip() and not any(l.get("vorlage") for l in f["leistungen"]):
            erg.append({"key": key, "art": art(f), "kuerzel": f["kuerzel"], "ohne_vorlage": True, "fehler": [],
                        "punkte": punkte, "text": ""})
            continue
        if not re.search(r"^## (?!Befund\s*$|Ergebnis\s*$)", text, re.M) and f["kuerzel"] == "kp" \
                and (art(f) in ("mammo", "dexa") or re.sub(r"\W+", "", text.replace("## Befund", "")) ==
                     re.sub(r"\W+", "", " ".join(e["text"] for e in ev))):
            # kaiscribe-regeln-festschreiben-2012-n1: kp ohne Kompakt-Vorlage (Mammo/DEXA/Phlebo: Kompakt-Vorschlag kommt im
            # Betrieb aus dem Senf) → Diktat wörtlich als „Nur Text“ (Regel nb-diktat-ohne-vorlage-bleibt) – eigener Weg wie
            # früher der leere Text, kein Regelverstoß
            erg.append({"key": key, "art": art(f), "kuerzel": f["kuerzel"], "ohne_vorlage": True, "fehler": [],
                        "punkte": punkte, "text": text})
            continue
        if not text.strip() and art(f) in ("mammo", "dexa"):
            erg.append({"key": key, "art": art(f), "kuerzel": f["kuerzel"], "eigener_weg": True, "fehler": [],
                        "punkte": punkte, "text": ""})
            continue
        f["_art"] = art(f)
        f["_geruest"] = (F.nur_befund([], F.leistungen(f["leistungen"], None, f["kuerzel"]), None, None,
                                      f["kuerzel"]) or {}).get("text", "")
        with F._eingesetzt():
            ds = [s for e in ev for s in nb.saetze(e["text"]) if nb.befehl(s) is None
                  and not ng._nur_region(s)]      # gesprochene Abschnittswahl („… des linken Beins.“) ist kein Befund
            ds = [re.sub(r"^(?:%s)\s+" % "|".join(_ORD), "", s) for s in ds]   # „Zweitens …“ = Steuerwort
            # n6 (RH18): „Nervus axillaris“ ist ein Nervenname, kein axillärer Befund (Stichwort „axillar“ der Prüfung)
            ds = [re.sub(r"\b(N\.|Nervus|Nervi)\s+axillar\w*", r"\1 Axill.", s, flags=re.I) for s in ds]
        hinw = [h for h in st.get("hinweise") or [] if isinstance(h, str)]
        if any(h.startswith("Rho: kein Rho-Text") for h in hinw):
            # n11 (RH73): die Rho-Regel (rho-eine-regel, Georg 23.11.) lässt den diktierten Rho-Satz bewusst weg (Region
            # nicht LWS/BWS / DEXA) – kein verlorenes Diktat, kein fehlender Ergebnispunkt
            rho_rx = re.compile(r"opportunistische\w*\s+knochen(?:dichte)?[\s-]*screening|abklärung\s+mittels\s+(?:dexa|dxa)", re.I)
            ds = [x for x in ds if not rho_rx.search(x)]
            punkte_p = [x for x in punkte if not rho_rx.search(x)]
        else:
            punkte_p = punkte
        komp = getattr(nb, "komposita", None)
        if komp is not None:              # kaiscribe-uebung-korrekturen-1912-n1: Georgs Schreibregeln (Segment „L2/L3“,
            with F._eingesetzt():         # Komposita) gelten auch für den Vergleich Diktat ↔ Text (sonst Schein-Rot)
                ds = [komp(x) for x in ds]
                punkte_p = [komp(x) for x in punkte_p]
        fehler = feste_pruefungen(F, f, punkte_p, text, rel, ds)
        if any("nicht automatisch" in h or "verworfen" in h for h in hinw):
            fehler.append("ki_verworfen")
        r = {"key": key, "art": art(f), "kuerzel": f["kuerzel"], "punkte": punkte,
             "diktat": [e["text"] for e in ev], "text": text, "fehler": fehler, "ki": len(roh), "hinweise": hinw[:6]}
        if fehler and any("Nerv nicht erkannt" in h for h in hinw) and \
                all(x.split(":")[0] in ("ergebnis_punkt_fehlt", "ergebnis_nicht_unauffaellig_bei_pathologie") for x in fehler):
            # n5: Konzept §15 (Georg 17.12.2026, Soll NS-UNBEKANNT): Nerv nicht erkannt → Diktat wörtlich + Prüfzeile, kein
            # geratenes Ergebnis – kein Regelverstoß, einzeln begründet
            r["begruendet"], r["fehler_begruendet"], r["fehler"] = "§15 Nerv nicht erkannt – Prüfzeile", fehler, []
        vor = alt.get(key)
        if vor and vor.get("text") == text and vor.get("gutachter"):
            r["gutachter"] = vor["gutachter"]
        elif g_n < g_max:
            g_n += 1
            offen.append((r, f["loesung"]))
        erg.append(r)
    if offen:   # Gutachter parallel (4 gleichzeitig), Text ist maskiert
        from concurrent.futures import ThreadPoolExecutor  # noqa: PLC0415

        def _g(x):
            r, lo = x
            try:
                r["gutachter"] = gutachter(" / ".join(r["diktat"]), r["text"], lo)
            except Exception as ex:  # noqa: BLE001
                r["gutachter"] = {"urteil": "?", "fehler": [{"art": "gutachter", "warum": f"{type(ex).__name__}"}]}
        with ThreadPoolExecutor(4) as ex:
            list(ex.map(_g, offen))
    dauer = time.time() - t0
    json.dump({"faelle": erg, "dauer_s": round(dauer)}, open(a.aus, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    kurz(erg)


def kurz(erg):
    ew = [r for r in erg if r.get("eigener_weg")]
    ov = [r for r in erg if r.get("ohne_vorlage")]
    n = [r for r in erg if not r.get("leer") and not r.get("eigener_weg") and not r.get("ohne_vorlage")]
    rot = [r for r in n if r["fehler"]]
    g = [r for r in n if r.get("gutachter")]
    gr = [r for r in g if r["gutachter"].get("urteil") != "stimmig"]
    c = collections.Counter(x.split(":")[0] for r in rot for x in r["fehler"])
    ga = collections.Counter(e.get("art") for r in gr for e in r["gutachter"].get("fehler") or [])
    print(f"Fälle {len(erg)} (ohne Ergebnis {len(erg) - len(n) - len(ew) - len(ov)}, Mammo/DEXA eigener Weg {len(ew)}, ohne Vorlage {len(ov)}), fest grün {len(n) - len(rot)}, fest rot {len(rot)}; "
          f"Gutachter {len(g)}: stimmig {len(g) - len(gr)}, nicht stimmig {len(gr)}")
    print("Hauptfehler fest:", ", ".join(f"{k} {v}" for k, v in c.most_common(8)))
    bg = [r for r in n if r.get("begruendet")]
    if bg:
        print(f"begründet (kein Regelverstoß, einzeln): {len(bg)} –", ", ".join(f"{r['key']} ({r['begruendet']})" for r in bg))
    print("Hauptfehler Gutachter:", ", ".join(f"{k} {v}" for k, v in ga.most_common(8)))
    je = collections.Counter(r["art"] for r in n)
    jr = collections.Counter(r["art"] for r in rot)
    print("je Art (Fälle/rot):", ", ".join(f"{k} {je[k]}/{jr[k]}" for k in sorted(je)))


if __name__ == "__main__":
    main()
