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
    # Übung/ältere Brücke ohne Kennzeichen: Brief mit eigenem Feld „Mammographie: …“ (Hausform)
    return bool(not vb.get("untersuchung") and _MAMMO_BRIEF.search(str(vb.get("text") or "")))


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
    mehrzahl_diktiert = bool(_MEHRZAHL.search(raw)) and not _VERNEINT.search(raw)
    d = mk.datum_kurz(vb.get("datum")) if vb_ok else ""
    hinweise, gesetzt = [], 0
    for i, b in enumerate(bloecke):
        idx = _zeilen_bereich(b)
        nutzen = d if (eindeutig and passend[i]) else None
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
        log(f"[VORBEFUND] Datum der Voruntersuchung {d} eingesetzt ({gesetzt} Stelle(n))")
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
