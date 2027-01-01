"""Voruntersuchung im Befund (kaiscribe-vorbefund-datum-mammo-n1, Georg 11.12.2026, Übung RH1 vom 09.12.):
„wenn ich sage im vergleich zur Voruntersuchung befundänderung sollst das Datum der Voruntersuchung korrekt eintragen
(das gilt wenn möglich für alle Voruntersuchungen unabhängig von der Untersuchung …). Bei der Mamma kannst du dann den
Vorbefund übernehmen und jene Teile ändern die diktiert wurden“

Teil 1 – Datum (alle Untersuchungen, alle Kürzel): Diktat nennt eine Voruntersuchung OHNE Datum („im Vergleich zur
  Voruntersuchung …“, „unverändert zur Voraufnahme“) → im Befund steht „… zur Voruntersuchung vom TT.MM.JJJJ …“ mit dem
  Datum der passenden Voruntersuchung (Vorbefund der Brücke = jüngste frühere Untersuchung mit derselben CAS-Leistung;
  Mammo: jüngste frühere Mammographie). Ein diktiertes Datum gilt immer. Kein eindeutiger Treffer (kein Vorbefund, andere
  Region/Seite, mehrere Abschnitte gleich passend) → nichts raten, rote Prüfzeile „Datum der Voruntersuchung bitte prüfen“.
Teil 2 – Mammographie (nicht kp: Peters Mammo-Maske bleibt, wie sie ist): unauffälliger Mammo-Vorbefund (BI-RADS 1/2)
  ist der Ausgangstext. Je Feld (Inspektion/Palpation, Mammographie, Sonographie, Ergebnis): nicht diktiert → Vorbefund
  wörtlich (altes Vergleichsdatum im Kopf → Datum des Vorbefunds), „unverändert“ diktiert → Vergleichssatz wie die Maske,
  neu diktiert → das Diktat (die KI-Fassung des Felds). ACR/BI-RADS: diktiert gilt, sonst aus dem Vorbefund mit
  „bitte prüfen“. Gruß, Unterschrift, Befunder, Patienten-Sprachzeilen bleiben draußen (maske.zerlegen). Vorbefund-BI-RADS
  ≥ 3/0/unklar oder Brief ≠ Doppelbefundung → keine Übernahme, Prüfzeile. Die Übernahme ist nie still: immer Prüfzeile.

Der Vorbefund geht NIE an die KI (wie v3.14.0/3.15.0): alles hier ist deterministisch NACH dem Modell-Aufruf.
Tests: tests/offline/test_vorbefund_datum.py. Name „voruntersuchung“, weil der IB-Lab-Abholer ein eigenes Modul „vorbefund“ hat
(tools/uebung/geruest.py lädt es neben source_code).
"""
import re

import befund_regeln as br
import befundfeld as bf
import cas_vorlagen as cv
import detect
import maske as mk

PRUEF_DATUM = "Datum der Voruntersuchung bitte prüfen"
MAMMO_VORLAGEN = ("mammographie_beidseits", "mammasonographie_beidseits")

# „Voruntersuchung“ & Co. (Einzahl). Mehrzahl („den Voruntersuchungen“) ist nie eindeutig → Prüfzeile.
_NOMEN = r"Vor(?:untersuchung|aufnahme|befund(?:e?s)?|mammo[gG]ra(?:ph|f)ie|bild(?:es|s)?)"
_NOMEN_MZ = r"Vor(?:untersuchungen|aufnahmen|befunde|befunden|mammo[gG]ra(?:ph|f)ien|bilder|bildern)"
_ARTIKEL = (r"(?:zur|zum|zu\s+der|zu\s+dem|mit\s+der|mit\s+dem|der|dem|die|den|des)\s+"
            r"(?:(?:letzten|vorigen|vorangegangenen|vorhergehenden|früheren|aktuellen)\s+)?")
# was direkt nach dem Nomen schon ein Datum/eine Zeitangabe ist (diktiert) → nie ein zweites Datum
_SCHON_DATIERT = re.compile(r"\s*(?:\(|vom\b|von\b|aus\s+(?:dem\s+Jahre?\s+)?\d|aus\s+\d|im\s+(?:Jahre?\s+)?\d|am\s+\d|"
                            r"vor\s+(?:\d|ein|zwei|drei|vier|fünf|sechs|sieben|acht|neun|zehn|elf|zwölf|wenigen|einigen|"
                            r"mehreren|kurzem|Jahren|Monaten|Wochen)|\d)", re.I)
_PLATZHALTER_DATUM = re.compile(r"(?P<kopf>\b" + _ARTIKEL + _NOMEN + r"\s+vom\s+)"
                                r"(?P<ph>\[[^\[\]\n]{1,30}\]|…+|\.{3,}|TT\.MM\.JJJJ)", re.I)
_OHNE_DATUM = re.compile(r"\b(?P<kopf>" + _ARTIKEL + r"(?P<nomen>" + _NOMEN + r"))(?![\wäöüß])", re.I)
_MEHRZAHL = re.compile(r"\b" + _NOMEN_MZ + r"\b", re.I)
# Satz spricht von einer FEHLENDEN/fremden Voruntersuchung („keine Voruntersuchung“, „Vergleich mit Vorbefund nicht
# möglich“, „auswärtige Voraufnahme“) → kein Datum. „im Vergleich zur Voruntersuchung nicht wesentlich verändert“ zählt nicht.
_VERNEINT = re.compile(r"\b(?:kein\w*|ohne)\s+(?:\w+e[nrs]?\s+)?Vor(?:untersuch|aufnahm|befund|mammo|bild)|"
                       r"Vor(?:untersuch|aufnahm|befund|mammo|bild)\w*\s+(?:\S+\s+){0,3}?(?:nicht\s+(?:vor\b|vorhanden|"
                       r"verfügbar|zugänglich|möglich|vorliegend|auffindbar)|fehl\w*|ausständig|ausstehend)|"
                       r"\bnicht\s+(?:möglich|vorliegend|vorhanden)\b|\b(?:auswärtig|extern|mitgebracht|nachgereicht|"
                       r"angefordert)\w*", re.I)
_DATUM_DIKTIERT = re.compile(_NOMEN + r"\w*[^.;:\n]{0,30}?(?:\d{1,2}\.\s?\d{1,2}\.\s?\d{2,4}|\b(?:19|20)\d{2}\b|"
                             r"\b(?:Jänner|Januar|Feber|Februar|März|April|Mai|Juni|Juli|August|September|Oktober|"
                             r"November|Dezember)\b|\bvor\s+\S+\s+(?:Jahr|Monat|Woche))", re.I)
_ERWAEHNT = re.compile(r"\b(?:" + _NOMEN + r"|" + _NOMEN_MZ + r")", re.I)
_SATZ = re.compile(r"(?<=[.!?])\s+(?=[A-ZÄÖÜ0-9])")


def datum_kurz(iso):
    return mk.datum_kurz(iso)


# ───────────────────────────── Welcher Abschnitt passt zum Vorbefund? ─────────────────────────────
def _norm(t):
    return br.vorlage_normalisieren(t)


_MAMMO_BRIEF = re.compile(r"(?im)^\s*(?:digitale\s+)?mammogra(?:ph|f)ie(?:\s+(?:beidseits|bds\.?|rechts|links))?\s*:")


def ist_mammo(vb):
    """Mammo-Vorbefund (Brücke 2.1.0: mammo=True; Übung/ältere Brücke: Leistungstext)."""
    if not isinstance(vb, dict):
        return False
    if vb.get("mammo") or vb.get("werte"):
        return True
    if "mammo" in _norm(vb.get("untersuchung") or "") or "mammo" in _norm(vb.get("kurz") or ""):
        return True
    # kaiscribe-rh58-mammo-vb-fehlt-n1 (RH58 18.12.2026: CAS-Leistungen „RÖ-mam4“ + „US-usmo“ = „Mamma (Sono)“): Mamma-
    # Leistung bzw. Kürzel mam* mit Brief, der ein eigenes Feld „Mammographie: …“ hat (Doppelbefund) – ebenso Übung/ältere
    # Brücke ohne Kennzeichen
    t = str(vb.get("text") or "")
    if not _MAMMO_BRIEF.search(t):
        return False
    u = _norm(vb.get("untersuchung") or "") + " " + _norm(vb.get("kurz") or "")
    return not u.strip() or "mamma" in u or bool(re.search(r"(?:^|\W)mam", u))


def _seite(text):
    t = " " + _norm(text) + " "
    if " beidseits " in t or " bds " in t:
        return "beidseits"
    if re.search(r" (?:re|rechts|rechte[rsnm]?) ", t):
        return "rechts"
    if re.search(r" (?:li|links|linke[rsnm]?) ", t):
        return "links"
    return None


def vorbefund_vorlagen(vb, leistungen, templates):
    """→ (Menge der Vorlagen-Keys, Seite) der Untersuchung des Vorbefunds, oder (None, None), wenn unbekannt.
    Die Brücke sucht den Vorbefund über das Leistungskürzel (jüngste frühere Untersuchung mit derselben Leistung) und
    schickt als „untersuchung“ den Text dieser Leistung des heutigen Auftrags → über Kürzel/Text die Leistung finden."""
    if not isinstance(vb, dict):
        return None, None
    if ist_mammo(vb):
        return set(MAMMO_VORLAGEN), None
    kurz = str(vb.get("kurz") or "").strip()
    unt = str(vb.get("untersuchung") or "").strip()
    for l in leistungen or []:
        d = l if isinstance(l, dict) else vars(l)
        if (kurz and str(d.get("kurz") or "").strip() == kurz) or (unt and _norm(d.get("text")) == _norm(unt)):
            v = d.get("vorlage") if d.get("vorlage") in (templates or {}) else None
            v = cv.zusatz_vorlage(v, d.get("text") or "", templates) if v else v
            if not v:
                v = detect.detect_template(d.get("text") or "", templates)
            if v and not cv.generisch(v, templates):
                return {v}, d.get("seite") or _seite(d.get("text") or "")
    if unt:
        v = detect.detect_template(unt, templates)
        if v and not cv.generisch(v, templates):
            return {v}, _seite(unt)
    return None, None


def _block_vorlage(i, b, report, vorlagen, n_bloecke, templates):
    """Vorlage eines Abschnitts: bei gleicher Zahl Abschnitte/Vorlagen nach Reihenfolge, sonst erkannt."""
    if vorlagen and len(vorlagen) == n_bloecke:
        return vorlagen[i]
    text = bf.block_text(report, b)
    return detect.detect_template(text, templates)


def _verwandt(a, b, templates):
    """gleiche Untersuchung? gleicher Key, oder Funktions-/Kombi-Vorlage derselben Region (HWS ↔ HWS mit Funktion)."""
    if not a or not b:
        return False
    if a == b:
        return True
    if a in MAMMO_VORLAGEN and b in MAMMO_VORLAGEN:
        return True
    for grund, funk in cv.FUNKTION_VORLAGEN.values():
        if {a, b} <= {grund, funk}:
            return True
    return False


# ───────────────────────────── Teil 1: Datum einsetzen ─────────────────────────────
def _zeilen_bereich(b):
    """Zeilennummern des Befund- und Ergebnisteils eines Abschnitts (ohne Überschriften)."""
    out = []
    for sek in ("befund", "ergebnis"):
        if b.get(sek):
            out += list(range(b[sek][0], b[sek][1]))
    if not out:                                   # Abschnitt ohne „## Befund“ (Text ohne Überschriften)
        out = [j for j in range(b["start"], b["ende"]) if j != b.get("titel_zeile")]
    return out


def _datum_in_zeile(z, d):
    """→ (neue Zeile, braucht_datum: bool). d = Datum oder None (dann nur zählen, Platzhalter → „…“)."""
    braucht = False

    def ph(m):
        nonlocal braucht
        braucht = True
        return m.group("kopf") + (d or "…")
    z = _PLATZHALTER_DATUM.sub(ph, z)
    teile = _SATZ.split(z)
    neu = []
    for s in teile:
        if _VERNEINT.search(s) and _ERWAEHNT.search(s):
            neu.append(s)
            continue
        out, pos = [], 0
        for m in _OHNE_DATUM.finditer(s):
            danach = s[m.end():]
            if _SCHON_DATIERT.match(danach):
                continue
            braucht = True
            if d:
                out.append(s[pos:m.end()] + f" vom {d}")
                pos = m.end()
        out.append(s[pos:])
        neu.append("".join(out))
    if len(teile) > 1:
        # Original-Leerraum zwischen den Sätzen erhalten
        seps = _SATZ.findall(z)
        z2 = neu[0]
        for sep, s in zip(seps, neu[1:]):
            z2 += sep + s
        return z2, braucht
    return neu[0], braucht


def _mehrzahl(zeilen, idx):
    return any(_MEHRZAHL.search(zeilen[j]) and not _VERNEINT.search(zeilen[j]) for j in idx)


def _datum_je_abschnitt(vb, bloecke, report, vorlagen, leistungen, templates):
    """Kanban #770: „je_leistung“ der Brücke (jüngstes früheres Datum je Leistung des Auftrags) → {Abschnitt: Datum}, nur
    wenn die Leistung zu genau EINEM Abschnitt passt und der Abschnitt zu genau einem Datum."""
    treffer = {}
    for z in (vb.get("je_leistung") or []) if isinstance(vb, dict) else []:
        d = mk.datum_kurz(z.get("datum"))
        v, seite = vorbefund_vorlagen(z, leistungen, templates)
        if not d or not v:
            continue
        ab = [i for i, b in enumerate(bloecke)
              if any(_verwandt(_block_vorlage(i, b, report, vorlagen, len(bloecke), templates), x, templates) for x in v)
              and not (seite in ("rechts", "links") and _seite(b.get("titel") or "") in ("rechts", "links")
                       and _seite(b.get("titel") or "") != seite)]
        if len(ab) == 1:
            treffer.setdefault(ab[0], set()).add(d)
    return {i: next(iter(ds)) for i, ds in treffer.items() if len(ds) == 1}


def datum_einsetzen(report, raw, vb, leistungen, vorlagen, templates, log=None):
    """Teil 1. → (report, [Prüfzeilen]). Ohne Bezug auf eine Voruntersuchung im Diktat bit-gleich."""
    log = log or (lambda *a, **k: None)
    if not report or not raw or not _ERWAEHNT.search(raw):
        return report, []
    if _DATUM_DIKTIERT.search(raw):
        log("[VORBEFUND] Datum der Voruntersuchung diktiert – bleibt")
        return report, []
    zeilen = report.split("\n")
    bloecke = [b for b in bf.bloecke(report) if b["befund"] or b["ergebnis"]] or bf.bloecke(report)
    vb_ok = isinstance(vb, dict) and bool(mk.datum_kurz(vb.get("datum")))
    vb_v, vb_seite = vorbefund_vorlagen(vb, leistungen, templates) if vb_ok else (None, None)
    passend = []
    for i, b in enumerate(bloecke):
        v = _block_vorlage(i, b, report, vorlagen, len(bloecke), templates)
        s = _seite(b.get("titel") or "")
        ok = bool(vb_v) and any(_verwandt(v, x, templates) for x in vb_v) \
            and not (vb_seite in ("rechts", "links") and s in ("rechts", "links") and s != vb_seite)
        passend.append(ok)
    eindeutig = sum(passend) == 1
    je = _datum_je_abschnitt(vb, bloecke, report, vorlagen, leistungen, templates)      # Kanban #770
    mehrzahl_diktiert = bool(_MEHRZAHL.search(raw)) and not _VERNEINT.search(raw)
    d = mk.datum_kurz(vb.get("datum")) if vb_ok else ""
    hinweise, gesetzt = [], 0
    for i, b in enumerate(bloecke):
        idx = _zeilen_bereich(b)
        nutzen = d if (eindeutig and passend[i]) else je.get(i)
        braucht = False
        for j in idx:
            z2, br_ = _datum_in_zeile(zeilen[j], nutzen)
            braucht = braucht or br_
            if br_ and nutzen:
                gesetzt += 1
            zeilen[j] = z2
        mz = mehrzahl_diktiert and _mehrzahl(zeilen, idx)
        if (braucht and not nutzen) or mz:
            titel = (b.get("titel") or "").strip()
            h = (f"{titel}: " if titel and len(bloecke) > 1 else "") + PRUEF_DATUM
            if h not in hinweise:
                hinweise.append(h)
    if gesetzt:
        log(f"[VORBEFUND] Datum der Voruntersuchung {'je Leistung' if je else d} eingesetzt ({gesetzt} Stelle(n))")
    if hinweise:
        grund = ("kein Vorbefund" if not vb_ok else "Vorbefund passt zu keinem Abschnitt" if not any(passend)
                 else "mehrere Abschnitte passen" if not eindeutig else "Mehrzahl/anderer Abschnitt")
        log(f"[VORBEFUND] {len(hinweise)} Prüfzeile(n) Datum – {grund}")
    return "\n".join(zeilen), hinweise


# ───────────────────────────── Teil 2: Mammographie aus dem Vorbefund ─────────────────────────────
def _saetze(t):
    return [s.strip() for s in _SATZ.split(" ".join(str(t or "").split())) if s.strip()]


_UNVERAENDERT_REST = re.compile(r"\b(?:im\s+vergleich|verglichen)\s+(?:zur|zum|zu\s+der|zu\s+dem|mit\s+der|mit\s+dem|mit)\s+"
                                r"(?:letzten\s+|vorigen\s+)?" + _NOMEN + r"(?:\s+vom\s+\S+)?|\b(?:zur|zum|wie\s+(?:zur|zum|in\s+der|im))\s+"
                                + _NOMEN + r"(?:\s+vom\s+\S+)?|\bbeidseits\b|\bbds\b", re.I)


def _unveraendert_satz(s, mdef):
    if mk.ist_unveraendert(s, mdef):
        return True
    rest = " ".join(_UNVERAENDERT_REST.sub(" ", s).split()).strip(" .,:;")
    return bool(rest) and mk.ist_unveraendert(rest, mdef)


def feld_art(text, vorlage_saetze, mdef):
    """→ "leer" | "vorlage" (nur Normaltext der Vorlage) | "unveraendert" | "diktat"."""
    s = _saetze(text)
    if not s:
        return "leer"
    rest = [x for x in s if _norm(x) not in vorlage_saetze]
    if not rest:
        return "vorlage"
    if all(_unveraendert_satz(x, mdef) for x in rest):
        return "unveraendert"
    return "diktat"


def _mammo_def(definition=None):
    d = definition if definition is not None else mk.laden()
    return ((d or {}).get("masken") or {}).get("mammographie")


def _vorlage_saetze(templates, mdef):
    """Normalsätze der Mammo-Vorlagen + Normalbaustein Mammo 1 (normalisiert) — „nicht diktiert“."""
    out = set()
    for k in MAMMO_VORLAGEN:
        t = (templates or {}).get(k) or {}
        body = t.get("body") or ""
        for zeile in body.split("\n")[1:]:
            z = re.sub(r"^[^:\n]{2,40}:\s*", "", zeile.strip())
            for s in _saetze(z):
                out.add(_norm(s))
        erg = mk.werte_aus_text(t.get("ergebnis") or "")[0]
        for s in _saetze(erg):
            out.add(_norm(s))
    out.discard("")
    return out


def _ergebnis_vorlage(templates):
    out = set()
    for k in MAMMO_VORLAGEN:
        erg = mk.werte_aus_text(((templates or {}).get(k) or {}).get("ergebnis") or "")[0]
        for s in _saetze(erg):
            out.add(_norm(s))
    return out


_KONTROLLE = re.compile(r"^\s*(?:verlaufskontrolle|kontrolle|bei\s+zwischenzeitlich|eine\s+(?:weitere\s+)?kontrolle|"
                        r"(?:wir\s+)?empfehlen)", re.I)
_KONTROLLE_DIKTAT = re.compile(r"\b(?:kontroll\w*|empfehl\w*|empfohlen|verlaufs\w*|screening\s+in)\b", re.I)


def _kontrollsatz(rest, mdef):
    """Kontroll-/Empfehlungssatz des Vorbefunds (direkt nach dem Ergebnis) – ohne Gruß, Befunder, Sprachzeilen."""
    stop = [w for w in (mdef.get("ergebnis_ende") or []) if w not in ("verlaufskontrolle", "bei zwischenzeitlich")]
    out = []
    for z in (rest or "").split("\n"):
        k = z.strip()
        if not k:
            continue
        if any(k.lower().startswith(w) for w in stop):
            break
        if _KONTROLLE.match(k) or (out and not out[-1].rstrip().endswith((".", "!", "?"))):
            out.append(k)
            continue
        break
    return "\n".join(out)


_NUR_SEITE = re.compile(r"(?i)^(?:beidseits|beidseitig|bds|rechts|links|re|li|und|sowie|jeweils|[\s.,;:/-])*$")


def _ergebnis_punkte(erg):
    """Ergebnis-Zeilen der KI ohne Nummer und ohne ACR/BI-RADS (die setzt die Übernahme selbst) – Reste wie „beidseits.“
    fallen weg."""
    out = []
    for z in (erg or "").split("\n"):
        k = re.sub(r"^\s*\d+\.\s*", "", z).strip()
        if not k:
            continue
        rest = mk.werte_aus_text(k)[0].strip()
        if not rest or _NUR_SEITE.match(rest):
            continue
        out.append(mk.satz(rest))
    return out


def _birads_zahl(v):
    m = re.match(r"\s*([0-6])", str(v or ""))
    return m.group(1) if m else ""


def _sono_heute(leistungen, raw, mdef):
    e = mk.erkennen(leistungen, mdef) if leistungen else None
    if e is not None and e.get("sono"):
        return True
    return bool(re.search(r"\b(?:sono\w*|ultraschall\w*|mammasono\w*)", raw or "", re.I))


def mammo_uebernehmen(report, raw, vb, leistungen, vorlagen, templates, definition=None, log=None):
    """Teil 2. → (report, [Prüfzeilen]). Nur Abschnitte mit Mammographie-Vorlage, nur mit Mammo-Vorbefund."""
    log = log or (lambda *a, **k: None)
    mdef = _mammo_def(definition)
    if not report or not mdef or not ist_mammo(vb) or not str((vb or {}).get("text") or "").strip():
        return report, []
    bloecke = [b for b in bf.bloecke(report) if b["befund"] or b["ergebnis"]]
    ziel = [i for i, b in enumerate(bloecke)
            if _block_vorlage(i, b, report, vorlagen, len(bloecke), templates) == "mammographie_beidseits"
            or (b.get("titel") or "").lower().startswith("mammographie")]
    if len(ziel) != 1:
        return report, []
    b = bloecke[ziel[0]]
    d = mk.datum_kurz(vb.get("datum"))
    z = mk.zerlegen(vb.get("text"), mdef)
    if not z.felder.get("mammographie"):
        log("[VORBEFUND] Mammo-Vorbefund ohne Mammographie-Teil – keine Übernahme")
        return report, []
    werte_db = {k: str(v).strip() for k, v in (vb.get("werte") or {}).items()
                if k in ("acr", "birads") and str(v or "").strip() not in ("", "-1", "None", "null")}
    vb_birads = _birads_zahl(werte_db.get("birads") or z.werte.get("birads"))
    titel = "Mammographie"
    if werte_db.get("birads") and z.werte.get("birads") and _birads_zahl(werte_db["birads"]) != _birads_zahl(z.werte["birads"]):
        return report, [f"{titel}: Vorbefund vom {d} – BI-RADS im Brief {z.werte['birads']}, Doppelbefundung "
                        f"{werte_db['birads']} – nicht übernommen, bitte prüfen"]
    if vb_birads not in ("1", "2"):
        return report, [f"{titel}: Vorbefund vom {d} " + (f"mit BI-RADS {vb_birads}" if vb_birads else "ohne BI-RADS")
                        + " – nicht übernommen, bitte prüfen"]
    zeilen = report.split("\n")
    bef = "\n".join(zeilen[b["befund"][0]:b["befund"][1]]) if b["befund"] else ""
    erg = "\n".join(zeilen[b["ergebnis"][0]:b["ergebnis"][1]]) if b["ergebnis"] else ""
    heute = mk.zerlegen(bef, mdef)
    vs = _vorlage_saetze(templates, mdef)
    sono = _sono_heute(leistungen, raw, mdef)
    hinweise, felder_out, quellen = [], [], {}
    if heute.titel.strip():                         # Text vor dem ersten Feld (z. B. „Vergleich zur Voruntersuchung …:“)
        felder_out.append(heute.titel.strip())
    for f in mdef.get("felder") or []:
        fid = f["id"]
        if f.get("typ") == "ergebnis":
            continue
        if f.get("nur_mit_sono") and not sono:
            continue
        llm, alt = heute.felder.get(fid, ""), z.felder.get(fid, "")
        art = feld_art(llm, vs, mdef)
        if art == "diktat":
            text, quellen[fid] = llm, "diktat"
        elif alt and art == "unveraendert" and f.get("vergleich"):
            text, quellen[fid] = mk.vergleich(alt, d, mdef), "unverändert"
        elif alt:
            text, quellen[fid] = (mk.vorschlag_mit_datum(alt, d) if f.get("vergleich") else mk.satz(alt)), "vorbefund"
            if f.get("vergleich"):
                weitere = mk.weitere_daten(alt, d)
                if weitere:
                    hinweise.append(f"{f.get('label')}: Vorbefund nennt weiteres Datum ({', '.join(weitere)}) – bitte prüfen")
        else:
            text, quellen[fid] = llm, art
        if text.strip():
            felder_out.append(f"{f.get('label')}: {text.strip()}")
    # Ergebnis + Werte
    diktiert = mk.werte_aus_text(raw)[1]
    erg_punkte = _ergebnis_punkte(erg)
    erg_text = " ".join(erg_punkte)
    erg_art = feld_art(erg_text, _ergebnis_vorlage(templates), mdef)
    d_birads = _birads_zahl(diktiert.get("birads"))
    werte, aus_vb = {}, []
    neu_befund = any(q == "diktat" for q in quellen.values())
    if erg_art == "diktat" or (d_birads and d_birads != vb_birads):
        erg_out = "\n".join(f"{k}. {p}" for k, p in enumerate(erg_punkte, 1)) if len(erg_punkte) > 1 else \
            (erg_punkte[0] if erg_punkte else "")
        quellen["ergebnis"] = "diktat"
    else:
        alt_erg = z.felder.get("ergebnis", "")
        erg_out = mk.satz(alt_erg) if alt_erg else (mk.satz(erg_text) if erg_text.strip() else "")
        quellen["ergebnis"] = "vorbefund" if alt_erg else erg_art
    vb_werte = dict(z.werte)
    vb_werte.update(werte_db)
    for a in ("acr", "birads"):
        if diktiert.get(a):
            werte[a] = diktiert[a]
        elif vb_werte.get(a) and not (a == "birads" and quellen["ergebnis"] == "diktat"):
            werte[a] = vb_werte[a]
            aus_vb.append(a)
    if quellen["ergebnis"] == "diktat" and not werte.get("birads"):
        hinweise.append(f"{titel}: BI-RADS nicht diktiert – bitte prüfen")
    if aus_vb:
        labs = [((mdef.get("werte") or {}).get(a) or {}).get("label") or a.upper() for a in aus_vb]
        hinweise.append(" und ".join(labs) + f" aus dem Vorbefund vom {d} übernommen – bitte prüfen")
    erg_zeilen = [erg_out] if erg_out else []
    for a in ("acr", "birads"):
        if werte.get(a):
            erg_zeilen.append(f"{((mdef.get('werte') or {}).get(a) or {}).get('label') or a.upper()}: {werte[a]}")
    schluss = ""
    if _birads_zahl(werte.get("birads")) == vb_birads and not _KONTROLLE_DIKTAT.search(raw or ""):
        schluss = _kontrollsatz(z.rest, mdef)
    # Abschnitt neu zusammensetzen: Überschrift bleibt, Befund/Ergebnis aus den Feldern
    kopf = zeilen[b["start"]:b["befund"][0]] if b["befund"] else zeilen[b["start"]:b["start"] + 1]
    neu = kopf + ["\n\n".join(felder_out), "", "## Ergebnis"] + erg_zeilen + (["", schluss] if schluss else [])
    ende = b["ende"]
    while ende > b["start"] and not zeilen[ende - 1].strip():
        ende -= 1
    zeilen[b["start"]:ende] = neu
    uebernommen = [f.get("label") for f in mdef.get("felder") or [] if quellen.get(f["id"]) in ("vorbefund", "unverändert")]
    hinweise.insert(0, f"{titel}: Vorbefund vom {d} übernommen" + (f" ({', '.join(uebernommen)})" if uebernommen else "")
                    + (", Diktiertes ersetzt" if neu_befund or quellen["ergebnis"] == "diktat" else "")
                    + " – bitte prüfen")
    log("[VORBEFUND] Mammo aus Vorbefund: " + ", ".join(f"{k}={v}" for k, v in quellen.items()))
    return "\n".join(zeilen), hinweise


# ───────────────────────────── §14 Mammo im Nur-Befund-Gerüst (kaiscribe-besprochenes-bauen-n2) ─────────────────────
# Georg 17.12.2026 („Alles was wir in den letzten Tagen besprochen haben bitte bauen“), Konzept §14: Mammographie /
# Mamma-Sono öffnen in der Nur-Befund-Ansicht mit Befund, wie die Kompakt-Mammo 3.35.27 (kp): EIN Abschnitt (Titel in
# Langform aus den CAS-Leistungen), unauffälliger Vorbefund (BI-RADS 1/2, Brief = Doppelbefundung nach der Zweitlesung)
# WÖRTLICH bis „ACR … BI-RADS …“ (altes Vergleichsdatum → Datum des Vorbefunds, Sonographie nur mit heutiger Sono,
# Empfehlung/Kontrollsatz, Gruß, Befunder, Sprachzeilen nie), erste Befundzeile rot „⚠ Prüfen: Vorbefund vom … übernommen
# – bitte prüfen“. Kein Vorbefund (keiner, BI-RADS ≥ 3/0/unklar, Brief ≠ Doppelbefundung, auffälliger Vorschlag, Vara ≥ 76)
# → nur Titel + rote Zeile „kein Vorbefund übernommen – Befund bitte diktieren“ (nie ein Normalbefund mit BI-RADS 1).
GERUEST_VB_PRUEF = "⚠ Prüfen: Vorbefund vom {d} übernommen – bitte prüfen"
GERUEST_KEIN_VB = "⚠ Prüfen: kein Vorbefund übernommen{grund} – Befund bitte diktieren"
GRUND_KEIN_VB = "kein Vorbefund vorhanden"   # Brücke liefert keinen (bzw. noch keinen: EXE trägt ihn nach)
VARA_SCHWELLE = 76                     # wie die VM (ris-mods opus_senf/senf_vorbefund.VARA_SCHWELLE, Peter)
_VB_PRUEF_ZEILE = re.compile(r"^\s*⚠\s*Prüfen:\s*(?:Vorbefund\s+vom\s+\S+\s+übernommen|kein\s+Vorbefund\s+übernommen)")


def ist_geruest_pruefzeile(z):
    """Rote Mammo-Gerüst-Zeile (Vorbefund übernommen / kein Vorbefund)?"""
    return bool(_VB_PRUEF_ZEILE.match(str(z or "")))


def senf_sperre(senf):
    """Vorschlag (Senf-Ablage der VM) verbietet die Übernahme: auffälliger Mammo-Vorschlag oder Vara ≥ 76 / „suspekt“
    (gleiche Schwelle wie die VM). → Grund ("" = keine Sperre, auch ohne/unfertigen Vorschlag)."""
    if not isinstance(senf, dict) or str(senf.get("status") or "").strip().lower() != "fertig":
        return ""
    for e in [senf] + [x for x in senf.get("eintraege") or [] if isinstance(x, dict)]:
        for a in e.get("abgleich") or []:
            if not isinstance(a, dict) or str(a.get("art") or a.get("modul") or "").lower() != "vara":
                continue
            try:
                score = float(a.get("score"))
            except (TypeError, ValueError):
                score = None
            if (score is not None and score >= VARA_SCHWELLE) or "suspekt" in str(a.get("kategorie") or "").lower():
                return "Vara auffällig"
    for z in list(senf.get("zeilen") or []):
        m = re.search(r"\bVara\b[^\n]*?Score\s*(\d+)", str(z), re.I)
        if m and int(m.group(1)) >= VARA_SCHWELLE:
            return "Vara auffällig"
    bef = str(senf.get("befund") or "").strip().lower()
    if bef and bef not in ("unauffaellig", "unauffällig"):
        return "Vorschlag auffällig"
    return ""


# kaiscribe-rh58-mammo-vb-fehlt-n1 (RH58 18.12.2026, Brief „Mammographie: Vergleich mit einer Untersuchung Dezember 24. …“): Kopf
# ohne „Im“/„Verglichen“, mit „einer“ und Monat + zweistelligem Jahr – maske.vorschlag_mit_datum kennt ihn nicht (Maske/kp
# bleibt unberührt), hier nur im Nur-Befund-Gerüst: altes Datum → Datum des Vorbefunds.
_VGL_KOPF_NB = re.compile(r"^(?P<kopf>(?:Im\s+)?Vergleich\s+(?:mit|zu|zur|zum)\s+(?:(?:einer|einem|der|dem|letzten|vorigen)\s+)*"
                          r"(?:Vor\w*|Mammo[gG]ra(?:ph|f)ie\w*|Untersuchung\w*|Aufnahme\w*)\s+)(?:(?:vom|von|aus|im)\s+)?"
                          r"(?:\d{1,2}\.\s?\d{1,2}\.\s?\d{2,4}|(?:\d{1,2}\.\s?)?" + mk._MONAT + r"\s+(?:\d{4}|\d{2})|(?:19|20)\d{2})(?!\d)",
                          re.I)


def _vergleich_datum_nb(alt, d):
    neu = mk.vorschlag_mit_datum(alt, d)
    t = " ".join(str(alt or "").split())
    if neu.strip() != t.strip() or not d:
        return neu
    m = _VGL_KOPF_NB.match(t)
    return (m.group("kopf") + "vom " + d + t[m.end():]) if m else neu


def mammo_geruest(vb, leistungen, templates, definition=None):
    """Befund-Teil des Mammo-Abschnitts beim Öffnen. → (befund_zeilen, ergebnis_zeilen, übernommen: bool, grund).
    übernommen=False: befund_zeilen = [rote Zeile „kein Vorbefund …“], ergebnis leer. Nur deterministisch, ohne KI."""
    mdef = _mammo_def(definition)

    def kein(grund=""):
        return [GERUEST_KEIN_VB.format(grund=f" ({grund})" if grund else "")], [], False, grund

    # kaiscribe-rh58-mammo-vb-fehlt-n1 (RH58 18.12.2026, Georg-Foto): nie stumm – jede Absage nennt ihren Grund
    if not mdef:
        return kein("Mammo-Felder fehlen")
    if not isinstance(vb, dict):
        return kein(GRUND_KEIN_VB)
    if not str(vb.get("text") or "").strip():
        return kein("Vorbefund-Brief leer")
    if not ist_mammo(vb):
        u = " ".join(str(vb.get("untersuchung") or vb.get("kurz") or "").split())[:60]
        return kein("Vorbefund ist keine Mammographie" + (f": {u}" if u else ""))
    d = mk.datum_kurz(vb.get("datum"))
    z = mk.zerlegen(vb.get("text"), mdef)
    if not z.felder.get("mammographie"):
        return kein("Vorbefund ohne Mammographie-Teil")
    werte_db = {k: str(v).strip() for k, v in (vb.get("werte") or {}).items()
                if k in ("acr", "birads") and str(v or "").strip() not in ("", "-1", "None", "null")}
    if werte_db.get("birads") and z.werte.get("birads") and _birads_zahl(werte_db["birads"]) != _birads_zahl(z.werte["birads"]):
        return kein(f"BI-RADS im Brief {z.werte['birads']}, Doppelbefundung {werte_db['birads']}")
    vb_birads = _birads_zahl(werte_db.get("birads") or z.werte.get("birads"))
    if vb_birads not in ("1", "2"):
        return kein(f"Vorbefund vom {d} mit BI-RADS {vb_birads}" if vb_birads else f"Vorbefund vom {d} ohne BI-RADS")
    sono = _sono_heute(leistungen, "", mdef)
    befund = [GERUEST_VB_PRUEF.format(d=d)]
    absaetze = []
    for f in mdef.get("felder") or []:
        if f.get("typ") == "ergebnis" or (f.get("nur_mit_sono") and not sono):
            continue
        alt = z.felder.get(f["id"], "")
        if not alt.strip():
            continue
        text = _vergleich_datum_nb(alt, d) if f.get("vergleich") else mk.satz(alt)
        absaetze.append(f"{f.get('label')}: {text.strip()}")
    befund += ["\n\n".join(absaetze)] if absaetze else []
    werte = dict(z.werte)
    werte.update(werte_db)
    erg = [mk.satz(z.felder["ergebnis"])] if z.felder.get("ergebnis", "").strip() else []
    for a in ("acr", "birads"):
        if werte.get(a):
            erg.append(f"{((mdef.get('werte') or {}).get(a) or {}).get('label') or a.upper()}: {werte[a]}")
    return befund, erg, True, ""


# ── Diktat im Mammo-Abschnitt (Nur-Befund, ohne KI): „Vorbefund übernehmen und jene Teile ändern die diktiert wurden“
# (Georg 11.12.2026). Je Satz: ACR/BI-RADS diktiert → Wert im Ergebnis (gilt); „unverändert“ → Vorbefund bleibt
# (bestätigt); sonst Feld finden (Überschrift im Satz, sonst Stichwort: Sono-/Tast-/Mammo-Wörter, sonst Mammographie)
# und dort den widersprechenden Vorbefund-Satz ersetzen bzw. anhängen; neues Feld mit Überschrift in Feld-Reihenfolge.
# Ergebnis: „Ergebnis: …“ diktiert → gilt allein; BI-RADS anders als im Vorbefund → Vorbefund-Ergebnis weg (Diktat gilt);
# sonst Vorbefund-Ergebnis + je neuem Befund ein Punkt. Prüfzeilen rot im Abschnitt (nie still): BI-RADS nicht diktiert
# bei neuem Befund, Ergebnis fehlt.
MAMMO_PRUEF_BIRADS = "⚠ Prüfen: BI-RADS nicht diktiert – bitte prüfen"
MAMMO_PRUEF_BIRADS_VB = "⚠ Prüfen: neuer Befund, BI-RADS nicht diktiert (Wert aus dem Vorbefund) – bitte prüfen"
MAMMO_PRUEF_ERGEBNIS = "⚠ Prüfen: BI-RADS geändert – Ergebnis bitte diktieren"
MAMMO_PRUEF_ERG_FEHLT = "⚠ Prüfen: Ergebnis nicht diktiert – bitte ergänzen"
MAMMO_PRUEF_HOCH = "⚠ Prüfen: BI-RADS {b} diktiert – übernommene Teile des Vorbefunds bitte prüfen"
_M_SONO = re.compile(r"sonogra|ultraschall|echo|zyst|solide|hypo\w*echo|hyper\w*echo|anechogen|lymphknoten", re.I)
_M_INSP = re.compile(r"inspektion|palpation|tastbefund|tastbar|getastet|mamille|narbe|hautbefund|einziehung", re.I)
_M_MAMMO = re.compile(r"mammogra|mikrokalk|verkalk|verdicht|architektur|asymmetri|drüsen|parenchym|involut|"
                      r"tomosynth|herdschatten|dichte", re.I)
_M_PATHO = re.compile(r"zyst|herd|knoten|läsion|raumforderung|verkalk|mikrokalk|verdicht|architekturstör|asymmetri|"
                      r"lymphknoten|fibroadenom|narbe|befundänderung|neu\w*\b|suspekt|vergrößer|tastbar|einziehung|"
                      r"mastopath|lipom|hämatom|serom|abszess|ektasie|implantat", re.I)
_M_NORMAL = re.compile(r"^\s*(?:kein\w*|ohne|unauffällig\w*|regelrecht\w*|normal\w*|altersentsprechend\w*|beidseits\s+"
                       r"(?:frei|unauffällig)|axillen\s+(?:beidseits\s+)?frei)\b|\binsuspekt|\bnicht\s+suspekt", re.I)
_M_WERT_ZEILE = re.compile(r"^\s*(?P<k>ACR|BI-?RADS)\s*:\s*(?P<v>.*?)\s*$", re.I)


def _m_felder(mdef):
    """[(fid, label, [Synonyme, Label zuerst])] ohne Ergebnis."""
    out = []
    for f in mdef.get("felder") or []:
        if f.get("typ") == "ergebnis":
            continue
        namen = [f.get("label") or ""] + list(f.get("synonyme") or [])
        out.append((f["id"], f.get("label") or f["id"], sorted({n for n in namen if n}, key=len, reverse=True)))
    return out


def _m_label(absatz, felder):
    """„Mammographie: …“ → (fid, Rest) bzw. (None, absatz)."""
    for fid, _lab, namen in felder:
        for n in namen:
            m = re.match(r"\s*" + re.escape(n) + r"\s*:\s*", absatz, re.I)
            if m:
                return fid, absatz[m.end():]
    return None, absatz


def _m_feld_des_satzes(s, felder, vorhanden, mammo_heute):
    """Feld eines diktierten Satzes → (fid, Satz ohne Überschrift)."""
    fid, rest = _m_label(s, felder)
    if fid:
        return fid, rest.strip()
    for fid2, _lab, namen in felder:                # „Inspektion und Palpation unauffällig.“ → Feld, Rest ohne Namen
        for n in namen:
            m = re.match(r"\s*" + re.escape(n) + r"\s+(?!und\b|sowie\b|bzw\b|oder\b)(?=\S)", s, re.I)
            if m and len(s) > m.end() + 2:
                r = s[m.end():].strip()
                return fid2, r[:1].upper() + r[1:]
    w = s.split(":", 1)[0] if ":" in s[:40] else s
    if _M_INSP.search(w):
        return "inspektion", s
    if _M_SONO.search(w) and not re.search(r"mammogra", w, re.I):
        return "sonographie", s
    if _M_MAMMO.search(w):
        return "mammographie", s
    if mammo_heute:
        return "mammographie", s
    return ("sonographie" if "sonographie" in vorhanden or not vorhanden else vorhanden[0]), s


_M_VERNEINT = re.compile(r"\b(?:ohne|kein\w*|nicht)\b[^,.;]*", re.I)


_M_ORDINAL = re.compile(r"^\s*(?:erstens|zweitens|drittens|viertens|fünftens|fuenftens|sechstens)\b[\s,:]*", re.I)
_M_NORMAL_ERG = re.compile(r"^\s*(?:(?:ansonsten|im übrigen)\s+)?(?:beidseits\s+)?(?:unauffällige[rs]?\s+(?:befund|mammo\w*|sono\w*)|"
                           r"kein\w*\s+(?:hinweis|anhalt)\s+(?:auf|für)\s+malign\w*)\b", re.I)


def _m_relevant(s):
    import normalgeruest as ng   # noqa: PLC0415 (normalgeruest importiert dieses Modul spät)
    if _M_NORMAL.search(s) and not re.search(r"\bneu\w*\b|befundänderung|größenprogred|zunahme", s, re.I):
        return False
    rest = _M_VERNEINT.sub(" ", s)
    return bool(_M_PATHO.search(rest)) or ng.ergebnisrelevant_nb(rest)


# n5 (Übung RH39/RH129/RH88/RH154/RH29/RH136): ohne Vorbefund ist ein diktierter gutartiger Befund („Insuspekte
# Kalzifikationen.“, „Involutionsmammae mit … insuspekten Verkalkungen.“, „… bei Zustand nach Mamma-Ca.“) ein Ergebnispunkt –
# Georg schreibt ihn so ins Ergebnis. Mit Vorbefund bleibt „insuspekt“ Bestätigung (steht schon da).
_M_BENIGNE = re.compile(r"verkalk|kalzifik|involution|restmastopath|zustand\s+nach|\bz\.\s?n\.|status\s+post", re.I)


def _m_benigne_befund(s):
    return bool(_M_BENIGNE.search(s)) and not re.match(r"\s*(?:kein\w*|ohne)\b", s, re.I)


def _m_normal_punkt(p):
    """Normal-Ergebnis der Vorlage („Unauffälliger Befund. BI-RADS 1 beidseits.“) – wird bei neuem Befund ersetzt."""
    rest = mk.werte_aus_text(p)[0]
    return bool(re.match(r"^\s*unauffällige[rs]?\s+(?:befund|mammo\w*|sono\w*)\b", rest, re.I)) and not _m_relevant(rest)


def _brust_regeln():
    """kaiscribe-brust-regeln-0101-n1 (Georg Riegler 01.01.2027): der neue Befund ist Punkt 1, der übernommene Text bleibt danach stehen."""
    import nur_befund as nb      # noqa: PLC0415
    return nb._LAUF_BRUST.get() is not None


def mammo_live(abschnitt, saetze, leistungen=None, definition=None):
    """Mammo-Abschnitt (intern, ## Titel/## Befund/## Ergebnis) + diktierte Sätze [(text, nur_ergebnis)] → (Abschnitt,
    [diktierte Stücke im Text], [rote Prüfzeilen]). Ohne KI, deterministisch."""
    mdef = _mammo_def(definition)
    if not mdef or not saetze:
        return abschnitt, [], []
    felder = _m_felder(mdef)
    labels = {fid: lab for fid, lab, _n in felder}
    ordnung = [fid for fid, _l, _n in felder]
    zeilen = abschnitt.split("\n")
    kopf, bef_z, erg_z, sek = [], [], [], "kopf"
    for z in zeilen:
        k = z.strip().lower().rstrip(":")
        if k == "## befund":
            sek = "befund"
            continue
        if k == "## ergebnis":
            sek = "ergebnis"
            continue
        {"kopf": kopf, "befund": bef_z, "ergebnis": erg_z}[sek].append(z)
    pruef = [z.strip() for z in bef_z if z.strip().startswith("⚠")]
    hat_vb = any(GERUEST_VB_PRUEF.split("{d}")[0] in p for p in pruef)
    absaetze, akt = [], None                  # [[fid|None, text]]
    for z in bef_z:
        if z.strip().startswith("⚠"):
            continue
        if not z.strip():
            akt = None
            continue
        fid, rest = _m_label(z.strip(), felder)
        if akt is None or fid:
            akt = [fid, rest.strip() if fid else z.strip(), z.strip()[:len(z.strip()) - len(rest)].strip().rstrip(":").strip()
                   if fid else ""]
            absaetze.append(akt)
        else:
            akt[1] = (akt[1] + " " + z.strip()).strip()
    werte, punkte_vb = {}, []
    for z in erg_z:
        m = _M_WERT_ZEILE.match(z)
        if m:
            werte["acr" if m.group("k").upper() == "ACR" else "birads"] = m.group("v").strip()
        elif z.strip():
            punkte_vb.append(re.sub(r"^\s*\d+\.\s*", "", z).strip())
    vb_birads = _birads_zahl(werte.get("birads"))
    sono_heute = _sono_heute(leistungen, "", mdef) if leistungen else any(a[0] == "sonographie" for a in absaetze)
    mammo_heute = any(str((x if isinstance(x, dict) else vars(x)).get("vorlage") or "").startswith("mammographie")
                      for x in leistungen or []) if leistungen else True
    diktiert, neue_punkte, erg_diktat, d_werte, befund_neu = [], [], [], {}, False
    normal_diktat = []
    for text, nur_erg in saetze:
        rest, w = mk.werte_aus_text(text)
        d_werte.update({k: v for k, v in w.items() if v})
        rest = re.sub(r"^\s*(?:und|sowie)\s+", "", rest).strip()
        # kaiscribe-diagnose-beschreibung-n4 (Gutachter r14 „format“, RH96/RH146/RH12/RH33): „Zweitens …“ ist ein
        # Sprachbefehl (nächster Punkt), nie Befundtext
        ord_punkt = bool(_M_ORDINAL.match(rest))
        rest = _M_ORDINAL.sub("", rest, count=1).strip()
        if not rest or _NUR_SEITE.match(rest):
            continue
        rest = mk.satz(rest)
        if nur_erg:
            erg_diktat.append(rest)
            continue
        if hat_vb and _unveraendert_satz(rest, mdef):
            continue                                  # Vorbefund steht schon da (bestätigt)
        vorhanden = [a[0] for a in absaetze if a[0]]
        fid, s = _m_feld_des_satzes(rest, felder, vorhanden, mammo_heute)
        if fid == "sonographie" and not sono_heute and not leistungen:
            sono_heute = True
        s = mk.satz(s[:1].upper() + s[1:]) if s else s
        ziel = next((a for a in absaetze if a[0] == fid), None)
        if ziel is None:
            ziel = [fid, "", ""]
            pos = len(absaetze)
            for k, a in enumerate(absaetze):
                if a[0] in ordnung and fid in ordnung and ordnung.index(a[0]) > ordnung.index(fid):
                    pos = k
                    break
            absaetze.insert(pos, ziel)
        wid = br.widerspruch_befunde(s)
        treffer = br.widerspruch_saetze(ziel[1], wid) if (wid and ziel[1]) else []
        if treffer:
            a, e, _ids = treffer[-1]
            ziel[1] = re.sub(r"[ \t]{2,}", " ", (ziel[1][:a] + s + ziel[1][e:])).strip()
        else:
            ziel[1] = (ziel[1].rstrip() + " " + s).strip()
        diktiert.append(s)
        befund_neu = True
        if _m_relevant(s) or (not hat_vb and _m_benigne_befund(s)) or (ord_punkt and not _M_NORMAL_ERG.match(s)
                              and not re.match(r"(?:kein|keine|ohne)\b", s, re.I)):
            neue_punkte.append(s)                     # georg-ergebnis-einfuegen: „Zweitens …“ ist immer ein Punkt
        elif _M_NORMAL_ERG.match(s):
            normal_diktat.append(mk.satz(re.sub(r"^\s*(?:ansonsten|im übrigen)\s+", "", s, flags=re.I)))
    # Ergebnis
    d_birads = _birads_zahl(d_werte.get("birads"))
    rot = []
    if erg_diktat:
        punkte = erg_diktat
    elif hat_vb and d_birads and d_birads != vb_birads and not (neue_punkte and _brust_regeln()):
        punkte = neue_punkte
        if not punkte:
            rot.append(MAMMO_PRUEF_ERGEBNIS)
    else:
        basis = list(punkte_vb)
        if not hat_vb and (neue_punkte or d_birads):     # Normaltext-Gerüst (Mamma-Sono allein): Normal-Ergebnis weicht
            basis = [p for p in basis if not (_m_normal_punkt(p) and (neue_punkte or
                     (_birads_zahl(mk.werte_aus_text(p)[1].get("birads")) not in ("", d_birads))))]
            if d_birads:
                basis = [mk.satz(mk.werte_aus_text(p)[0]) if mk.werte_aus_text(p)[1].get("birads") else p for p in basis]
        punkte = basis + [p for p in neue_punkte if _norm(p) not in {_norm(x) for x in basis}]
    werte.update({k: v for k, v in d_werte.items() if v})
    if not [p for p in punkte if p] and not erg_diktat and normal_diktat:
        # n4 (Gutachter r14 RH140/RH162): diktiertes „Unauffälliger Befund.“ IST das Ergebnis – nicht „Ergebnis nicht diktiert“
        punkte = [normal_diktat[0][:1].upper() + normal_diktat[0][1:]]
    if befund_neu and not hat_vb and not [p for p in punkte if p] and not erg_diktat:
        rot.append(MAMMO_PRUEF_ERG_FEHLT)
    if hat_vb and d_birads and d_birads not in ("1", "2"):
        rot.append(MAMMO_PRUEF_HOCH.format(b=d_birads))     # BI-RADS ≥ 3/0: Vorbefund-Teile nie still stehen lassen
    if (befund_neu or erg_diktat) and not d_birads:
        if not werte.get("birads"):
            rot.append(MAMMO_PRUEF_BIRADS)
        elif hat_vb and neue_punkte:
            rot.append(MAMMO_PRUEF_BIRADS_VB)
    pruef = [p for p in pruef if not (befund_neu and p.startswith(GERUEST_KEIN_VB.split("{grund}")[0]))]
    erg_out = [p for p in punkte if p] + [f"{((mdef.get('werte') or {}).get(a) or {}).get('label') or a.upper()}: {werte[a]}"
                                          for a in ("acr", "birads") if werte.get(a)]
    befund_txt = "\n\n".join((f"{a[2] or labels.get(a[0], a[0])}: {a[1]}" if a[0] else a[1])
                               for a in absaetze if a[1].strip())
    teile = ["\n".join(kopf).rstrip(), "", "## Befund"] + pruef + rot + ([befund_txt] if befund_txt else [])
    if erg_out:
        teile += ["", "## Ergebnis"] + erg_out
    return "\n".join(teile).strip(), diktiert + [p for p in erg_diktat], rot


def mammo_ohne_vorbefund(abschnitt, grund):
    """Vorschlag sperrt die Übernahme (auffällig / Vara ≥ 76): Mammo-Abschnitt mit Vorbefund → nur Titel + rote Zeile."""
    z = abschnitt.split("\n")
    if not any(GERUEST_VB_PRUEF.split("{d}")[0] in x for x in z):
        return abschnitt
    titel = next((x for x in z if x.strip().startswith("## ")), "")
    return f"{titel}\n\n## Befund\n" + GERUEST_KEIN_VB.format(grund=f" ({grund})" if grund else "")


# ── kaiscribe-mammo-befundkonstanz-n1 (Georg Riegler 29.12.2026, nur Übung rg, Schalter mammo_befundkonstanz): diktierte
# Befundkonstanz → „Im Vergleich zum <Datum des Vorbefunds> Befundkonstanz.“ vorn im Absatz Mammographie, danach der
# Vorbefund wörtlich. Die Zeile „Vorbefund vom … übernommen“ bleibt nur innen als Kennzeichen (Sperre, mammo_live).
_K_ZAHL = r"\d{1,2}\.\s?\d{1,2}\.\s?(?:\d{4}|\d{2})(?!\d)"
_K_DATUM = (r"(?:" + _K_ZAHL + r"|(?:\d{1,2}\.\s?)?" + mk._MONAT + r"\s+(?:\d{4}|\d{2})(?!\d)|\d{1,2}/(?:19|20)\d{2}|(?:19|20)\d{2}(?!\d))")
_K_VOR = r"(?:" + _NOMEN_MZ + r"|" + _NOMEN + r"|Vorbildern?)(?![\wäöüß])"
_K_ART = r"(?:(?:der|dem|den|die|einer|einem|unserer|unserem)\s+)?(?P<alt{n}>(?:letzten|vorigen|früheren|vorangegangenen|auswärtigen|externen)\s+)?"
_K_BEZUG = (_K_ART + r"(?:(?P<vor{n}>" + _K_VOR + r")|(?P<unt{n}>(?:Untersuchung|Aufnahme|Mammo[gG]ra(?:ph|f)ie|Befund)(?:en|n)?(?![\wäöüß])))?\s*"
            r"(?:(?:vom|von|aus(?:\s+dem\s+Jahre?)?|im\s+Jahre?|am)\s+)?(?P<dat{n}>\(?" + _K_DATUM + r"\)?(?:\s*(?:und|,)\s*" + _K_DATUM + r")*)?")
_K_KOPF = r"(?:(?:im\s+)?vergleich|verglichen)\s+(?:mit|zur|zum|zu)\s+" + _K_BEZUG
_K_FORMEL = (r"(?:befund\s*konstan[tz]|konstanter\s+befund|status\s+idem|idem|wie\s+(?:im\s+|in\s+der\s+)?vor(?:befundet|befund|untersuchung)|"
             r"(?:vor)?befund\s+unverändert|keine\s+(?:wesentliche\s+)?(?:befund)?(?:ver)?änderung|"
             r"(?:im\s+wesentlichen\s+|beidseits\s+|weiterhin\s+)?(?:unverändert|gleichbleibend|stationär|stabil)(?:er\s+befund|\s+beidseits)?)(?![\wäöüß])")
_K_VERB = r"(?:(?:besteht|bestehen|zeigt|zeigen|findet|finden|ergibt|ergeben|ist|sind|hat|haben|liegt|liegen|lässt|lassen|stellt|stellen|erscheint|erscheinen)(?![\wäöüß]))"
_K_LABEL = re.compile(r"^mammogra(?:ph|f)ie(?:\s+(?:beidseits|bds\.?))?\s*(?::|,|\s(?=(?:im\s+vergleich|verglichen|befund\s*konstan)))\s*", re.I)
_K_VORN = re.compile(r"^" + _K_KOPF.replace("{n}", "1") + r"\s*[,:]?\s*(?:" + _K_VERB + r"\s+(?:sich\s+)?(?:eine?\s+)?)?(?P<f1>" + _K_FORMEL + r")", re.I)
_K_HINTEN = re.compile(r"^(?P<f2>" + _K_FORMEL + r")(?:\s*,?\s*(?:(?:im\s+vergleich\s+|verglichen\s+)?(?:mit|zur|zum|zu|gegenüber)\s+)" + _K_BEZUG.replace("{n}", "2") + r")?", re.I)
_K_KOPF_RX = re.compile(r"^" + _K_KOPF.replace("{n}", "3"), re.I)
_K_MITTE = re.compile(r"\s*,?\s+" + _K_KOPF.replace("{n}", "4"), re.I)
_K_WERT = re.compile(r"^\s*[,;]?\s*(?:und\s+|sowie\s+|bei\s+)?(?=ACR\b|BI-?\s?RADS\b)", re.I)
_K_WEITER = re.compile(r"^\s*(?:[,;]\s*(?:und\s+|sowie\s+)?|(?:und|sowie)\s+)(?=\S)", re.I)
_K_LIEGT_VOR = re.compile(r"\b(?:zum|vergleich\w*|liegt|liegen|vor|eine?|die|der|vom|von|aus|wurden?|wird|werden|herangezogen|mit|und)\b|[\W_]", re.I)
_K_TEILWORT = re.compile(r"^(?:im\s+wesentlichen\s+|beidseits\s+|weiterhin\s+)?(?:unverändert|gleichbleibend|stationär|stabil)(?:\s+beidseits)?$", re.I)
_K_MONATE = ("jä", "fe", "mär", "ap", "mai", "jun", "jul", "au", "se", "ok", "no", "de")


def _k_bezug_ok(m, n):
    """Vergleich mit einer Voruntersuchung (nie „im Vergleich zur Gegenseite“)?"""
    return bool(m.group(f"vor{n}") or m.group(f"dat{n}") or (m.group(f"unt{n}") and m.group(f"alt{n}")))


def _k_datum(roh):
    """Diktiertes Datum → (Anzeige, (Jahr, Monat, Tag) mit None für nicht Gesagtes) oder None."""
    r = " ".join(str(roh or "").strip(" ()").split())
    if not r:
        return None
    m = re.fullmatch(r"(\d{1,2})\.\s?(\d{1,2})\.\s?(\d{2,4})", r)
    if m:
        t, mo, j = int(m.group(1)), int(m.group(2)), int(m.group(3))
    else:
        m = re.fullmatch(r"(?:(\d{1,2})\.\s?)?([A-Za-zäÄ]+)\.?\s+(\d{2,4})", r)
        if m:
            w = m.group(2).lower().replace("januar", "jänner").replace("jan", "jän")
            t, j = int(m.group(1) or 0) or None, int(m.group(3))
            mo = next((i for i, x in enumerate(_K_MONATE, 1) if w.startswith(x)), None)
        else:
            m = re.fullmatch(r"(?:(\d{1,2})/)?(\d{4})", r)
            if not m:
                return r, (None, None, None)          # zwei Daten o. Ä.: wie diktiert
            t, mo, j = None, int(m.group(1) or 0) or None, int(m.group(2))
    j = j + 2000 if j < 100 else j
    return (f"{t:02d}.{mo:02d}.{j}" if t and mo else r), (j, mo, t)


def _k_wort(f):
    """Diktierte Formel im Wortlaut, grammatisch passend hinter „Im Vergleich zum …“."""
    w = " ".join(f.lower().split())
    if re.search(r"konstan|idem|^wie ", w):
        return "Befundkonstanz"
    if w.startswith("keine"):
        return re.sub(r"(befund)?(ver)?änderung", lambda m: m.group(0)[:1].upper() + m.group(0)[1:], w)
    zusatz = "im Wesentlichen " if "im wesentlichen" in w else "weiterhin " if "weiterhin" in w else ""
    return zusatz + re.search(r"unverändert|gleichbleibend|stationär|stabil", w).group(0) + "er Befund"


def vergleich_diktat(satz):
    """Diktierter Vergleich mit der Voruntersuchung („Im Vergleich zur Voruntersuchung vom … Befundkonstanz“, „Befund Konstanz“,
    „idem“, „keine Änderung“ …) → {wort, datum: (Anzeige, Teile)|None, rest: übriges Diktat, label} oder None."""
    s = re.sub(r"[\s.!?;,]+$", "", " ".join(str(satz or "").split()))
    lm = _K_LABEL.match(s)
    s = s[lm.end():] if lm else s
    m = _K_VORN.match(s)
    if m and _k_bezug_ok(m, 1):
        f, d, bezug = m.group("f1"), m.group("dat1"), True
    else:
        m = _K_HINTEN.match(s)
        if not m:
            return None
        f, d, bezug = m.group("f2"), m.group("dat2"), _k_bezug_ok(m, 2)
        if not bezug and m.end() != m.end("f2"):
            return None
    rest = s[m.end():]
    if rest.strip():
        w = _K_WERT.match(rest)
        if not w and bezug and not _K_TEILWORT.match(f.strip()):      # „… stationär, glatt begrenzter Herd“ ist ein eigener Befund
            w = _K_WEITER.match(rest)
        if not w:
            return None
        rest = rest[w.end():].strip()
        rest = rest[:1].upper() + rest[1:] + "."
    return {"wort": _k_wort(f), "datum": _k_datum(d), "rest": rest.strip(), "label": bool(lm)}


def vergleich_satz(v, datum=""):
    """→ (Vergleichssatz, Hinweis neben dem Befund oder ""). Diktiertes Datum gilt, sonst das des Vorbefunds, nie geraten."""
    d = datum if re.fullmatch(r"\d{2}\.\d{2}\.\d{4}", datum or "") else ""
    hinweis, dd = "", v.get("datum")
    if dd:
        anzeige, teile = dd
        soll = tuple(int(x) for x in reversed(d.split("."))) if d else (None, None, None)
        if d and (not any(teile) or any(a and a != b for a, b in zip(teile, soll))):
            hinweis = f"Diktiertes Vergleichsdatum {anzeige}, Vorbefund vom {d} – bitte prüfen"
        kopf = f"Im Vergleich {'zum' if re.match(r'[0-9]{1,2}[.]', anzeige) else 'zu'} {anzeige}"
    else:
        kopf = f"Im Vergleich zum {d}" if d else "Im Vergleich zur Voruntersuchung"
    return f"{kopf} {v['wort']}.", hinweis


def _k_saetze(text):
    """Sätze; „vom 14.11. 2019“ und „vom 3. Mai 2022“ bleiben beisammen."""
    out = []
    for a, e in br.saetze_mit_lage(text, ordinal=True):
        s = text[a:e].strip()
        if out and re.search(r"\d\.$", out[-1]) and re.match(r"(?:(?:19|20)\d{2}(?!\d)|" + mk._MONAT + r")", s, re.I):
            out[-1] += " " + s
        elif s:
            out.append(s)
    return out


def _ohne_vergleich(text, schutz=()):
    """Alte Vergleiche mit früheren Untersuchungen heraus, der übrige Wortlaut bleibt. Diktierte Sätze (schutz) bleiben ganz."""
    out = []
    for s in _k_saetze(text):
        n = _norm(s)
        if any(n and (n in x or x in n) for x in schutz):
            out.append(s)
            continue
        v = vergleich_diktat(s)
        if v and not v["rest"]:
            continue
        m = _K_KOPF_RX.match(s)
        if m and _k_bezug_ok(m, 3):
            r = s[m.end():].strip(" ,:;.")
            if not r:
                continue
            s = ("Es " + r if re.match(_K_VERB, r, re.I) else r[:1].upper() + r[1:]) + "."
        elif re.search(r"\bzum\s+vergleich\b", s, re.I) and not _K_LIEGT_VOR.sub("", re.sub(_K_DATUM + r"|" + _K_VOR, " ", s, flags=re.I)).strip():
            continue
        else:
            s = _K_MITTE.sub(lambda m: "" if _k_bezug_ok(m, 4) else m.group(0), s)
        out.append(s)
    return " ".join(out)


def ist_vb_marke(z):
    """Kennzeichen „Vorbefund vom … übernommen“ (auch ohne Datum)?"""
    return bool(re.match(r"\s*⚠\s*Prüfen:\s*Vorbefund\s+vom\s+(?:\S+\s+)?übernommen", str(z or "")))


def ist_kein_vb(z):
    return str(z or "").strip().startswith(GERUEST_KEIN_VB.split("{grund}")[0])


def ohne_marke(text):
    """Anzeige, Abgabe, Kopie, Druck: ohne das Kennzeichen."""
    return "\n".join(z for z in str(text or "").split("\n") if not ist_vb_marke(z))


def marke_hinweis(datum):
    return f"Text stammt vom Vorbefund vom {datum}" if datum else "Text stammt vom Vorbefund"


def vergleich_einsetzen(zeilen, satz, diktiert=(), definition=None):
    """Vergleichssatz an den Anfang des Absatzes Mammographie (fehlt er: an seiner Stelle neu), alte Vergleiche des
    übernommenen Textes heraus – auch im Ergebnis (dort nie ein Vergleich). zeilen = Mammo-Abschnitt (intern)."""
    felder = _m_felder(_mammo_def(definition))
    ordnung = [f[0] for f in felder]
    schutz = [x for x in (_norm(_m_label(d, felder)[1]) for d in diktiert or ()) if x]
    kopf, bef, erg, ziel = [], [], [], None
    for z in zeilen:
        k = z.strip().lower().rstrip(":")
        if k in ("## befund", "## ergebnis"):
            ziel = bef if k == "## befund" else erg
            continue
        (kopf if ziel is None else ziel).append(z)
    rot = [z for z in bef if z.strip().startswith("⚠")]
    absaetze, akt = [], None                       # [Feld|None, Überschrift, Text]
    for z in bef:
        t = z.strip()
        if t.startswith("⚠"):
            continue
        fid, rest = _m_label(t, felder)
        if not t:
            akt = None
        elif akt is None or fid:
            akt = [fid, t[:len(t) - len(rest)].strip() if fid else "", rest.strip() if fid else t]
            absaetze.append(akt)
        else:
            akt[2] += " " + t
    for a in absaetze:
        neu = _ohne_vergleich(a[2], schutz)
        a[2] = neu if neu or a[0] == "mammographie" else a[2]
    m = next((a for a in absaetze if a[0] == "mammographie"), None)
    if m is None:
        m = ["mammographie", dict((f[0], f[1]) for f in felder).get("mammographie", "Mammographie") + ":", ""]
        pos = next((i for i, a in enumerate(absaetze) if a[0] in ordnung and ordnung.index(a[0]) > ordnung.index("mammographie")),
                   len(absaetze))
        absaetze.insert(pos, m)
    m[2] = (satz + " " + m[2]).strip()
    punkte = [z for z in erg if z.strip()]
    text_p = [z for z in punkte if not _M_WERT_ZEILE.match(z)]
    neu_p = [(z, _ohne_vergleich(re.sub(r"^\s*\d+\.\s+", "", z), schutz)) for z in text_p]
    if text_p and not any(n for _z, n in neu_p):      # Ergebnis war nur ein Vergleich: Aussage bleibt, ohne Datum
        v = vergleich_diktat(re.sub(r"^\s*\d+\.\s+", "", text_p[0]))
        neu_p = [(text_p[0], (v["wort"][:1].upper() + v["wort"][1:] + ".") if v else text_p[0])]
    erg_neu = [n for _z, n in neu_p if n] + [z for z in punkte if _M_WERT_ZEILE.match(z)]
    out = ["\n".join(kopf).rstrip(), "", "## Befund"] + rot
    out += "\n\n".join(f"{a[1]} {a[2]}".strip() for a in absaetze if a[2].strip()).split("\n")
    return out + (["", "## Ergebnis"] + erg_neu if erg_neu else [])


# ───────────────────────────── Einstieg für pipeline.py ─────────────────────────────
def anwenden(report, raw, vb, leistungen, vorlagen, templates, mammo=True, definition=None, log=None):
    """Teil 2 (nur mammo=True, d. h. nicht kp) und danach Teil 1. → (report, [Prüfzeilen])."""
    hinweise = []
    if mammo and vb:
        try:
            report, h = mammo_uebernehmen(report, raw, vb, leistungen, vorlagen, templates, definition, log)
            hinweise += h
        except Exception as e:   # noqa: BLE001 — nie ein Befund verloren wegen der Übernahme
            (log or print)(f"[VORBEFUND] Mammo-Übernahme übersprungen: {type(e).__name__}")
    report, h = datum_einsetzen(report, raw, vb, leistungen, vorlagen, templates, log)
    return report, hinweise + [x for x in h if x not in hinweise]
