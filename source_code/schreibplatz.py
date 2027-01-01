"""KaiScribe Schreibarbeitsplatz (kaiscribe-grundgeruest-bau-c, §12 Konzept „Nur Befund“, Georg Riegler 12.12.2026).

Georg: „Bisher wurde Wort für Wort korrigiert und die Damen wussten immer wo was im Text steht. Das lösen wir indem du das
Diktat mit der Zeile matchst.“ Ohne Tk/Windows importierbar (tests/offline/test_schreibplatz.py), EXE und Übung gleich
(der Übungsdienst rechnet mit DIESER Datei der Fassung, wie nur_befund.py).

Was es liefert (aus Befundtext + Nur-Befund-Stand + Ereignissen mit Ton-Zeiten):
  - zeilen(): je Befundzeile Herkunft NUR 2 Klassen „diktiert“ / „Standard“ (Georg 12.12. (1): Senf, Vorbefund, IB Lab,
    Normaltext, abgeleitetes Ergebnis = Standard), die Ton-Stellen (Sekunden) der zugehörigen Diktat-Sätze (Wortzeitstempel,
    sonst anteilig innerhalb des gemessenen Abschnitts), „ersetzt“ (überdiktierte Markierung / Sprachkorrektur) mit dem
    Vorher-Text, „umformuliert“ mit dem Original-Diktat für den Tooltip (Regel: nur Sinnfehler korrigieren), „gelb“ =
    rote/unklare Stelle → Knopf „Rückfrage an Arzt“.
  - ton_plan(): Sprachbefehle im Ton werden beim Abspielen übersprungen (die Datei bleibt vollständig, Georg (4)).
  - zeile_bei(): Abspielen → welche Zeile ist dran (Rückrichtung Zeile → Ton steht in zeilen()[i]["ton"]).
  - cas_text(): was in CAS/Word geht – nie Farben/Marken (Georg (8) „Farben nie nach CAS“), keine Prüfzeilen.
  - Fassungen/Sperre: diktiert der Arzt nach EOL nach, ist der Befund für die Schreibkraft gesperrt, bis die neue Fassung
    da ist (Version +1, Hinweis „Arzt hat nach EOL geändert“).
  - aktiv(arbeitsplatz): Schalter je Arbeitsplatz, STANDARD AUS – für die Damen ändert sich nichts, bevor Georg die
    Einschulung freigibt (Brief bau-c).
Regeln/Belegungen: nur_befund_regeln.json → „schreibplatz“ (EINE Stelle, leicht änderbar).
SpeechMagic-Rückfall bleibt unverändert (dieses Modul berührt den SpeechMagic-Weg nicht).
"""
import copy
import difflib
import json
import os
import re
import time

import nur_befund as nb
import stt_risiko

DIKTIERT = "diktiert"
STANDARD = "standard"
TITEL = "titel"
LEER = "leer"
HERKUNFT_NAME = {DIKTIERT: "diktiert", STANDARD: "Standard"}
_MARKEN = re.compile(r"[\u0001-\u0006]")


def regeln():
    return nb.regeln().get("schreibplatz") or {}


def aktiv(arbeitsplatz, datei=None):
    """Schreibarbeitsplatz-Ansicht an diesem Arbeitsplatz? Schalter-Datei (zentral, Standard laut Regeln) mit
    {"arbeitsplaetze": {"CASWS04": true}}; fehlt die Datei / der Eintrag / das Laufwerk → AUS (Standard)."""
    a = str(arbeitsplatz or "").strip().upper()
    if not a:
        return False
    datei = datei or regeln().get("schalter_datei") or ""
    try:
        with open(datei, encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, ValueError, TypeError):
        return False                      # ohne Datei / Laufwerk immer aus
    plaetze = {str(k).strip().upper(): v for k, v in ((d or {}).get("arbeitsplaetze") or {}).items()}
    if a in plaetze:
        return plaetze[a] is True
    return (d or {}).get("standard") is True


# ───────────────────────────── Diktat-Sätze mit Ton-Zeiten ─────────────────────────────
def _woerter(s):
    return re.findall(r"[\wÄÖÜäöüß]+", s or "")


def _zeit(x):
    try:
        v = float(x)
        return v if v >= 0 else None
    except (TypeError, ValueError):
        return None


def diktat_saetze(ereignisse):
    """Ereignisse ({art, text, ton: [von, bis] s, woerter: [{w, von, bis}]}) → Sätze
    [{ev, si, text, befehl, art_befehl, ton: [von, bis] | None, ersetzt_alt}] in Diktat-Reihenfolge.
    Zeiten: mit Wortzeitstempeln je Satz genau (Wörter der Reihe nach), sonst anteilig nach Zeichen im Abschnitt."""
    out = []
    for ei, ev in enumerate(ereignisse or []):
        ev = ev or {}
        text = str(ev.get("text") or "")
        ss = nb.saetze(text)
        if not ss:
            continue
        ton = ev.get("ton") if isinstance(ev.get("ton"), (list, tuple)) and len(ev.get("ton")) == 2 else None
        a0, e0 = (_zeit(ton[0]), _zeit(ton[1])) if ton else (None, None)
        if a0 is None or e0 is None or e0 < a0:
            a0 = e0 = None
        ww = [w for w in (ev.get("woerter") or []) if isinstance(w, dict)
              and _zeit(w.get("von")) is not None and _zeit(w.get("bis")) is not None]
        n_text = sum(len(_woerter(s)) for s in ss)
        if ww and abs(n_text - len(ww)) > max(2, 0.2 * len(ww)):
            ww = []                         # Fehlhör-Liste hat Wörter zusammengezogen/geteilt → anteilig (sicher)
        zeiten = []
        if ww:
            i = 0
            for s in ss:
                n = max(1, len(_woerter(s)))
                teil = ww[i:i + n]
                i += n
                zeiten.append([_zeit(teil[0]["von"]), _zeit(teil[-1]["bis"])] if teil else None)
        elif a0 is not None:
            laengen = [max(1, len(s)) for s in ss]
            gesamt, pos = float(sum(laengen)), a0
            for n in laengen:
                d = (e0 - a0) * n / gesamt
                zeiten.append([round(pos, 3), round(pos + d, 3)])
                pos += d
        else:
            zeiten = [None] * len(ss)
        for si, s in enumerate(ss):
            b = nb.befehl(s)
            out.append({"ev": ei, "si": si, "text": s, "befehl": b is not None, "art_befehl": b.art if b else "",
                        "ton": zeiten[si] if si < len(zeiten) else None,
                        "ersetzt_alt": str(ev.get("alt") or "") if (ev.get("art") == "ersetzen" and b is None) else "",
                        "korrektur": [b.alt, b.neu] if (b is not None and b.art == "ersetzen") else None})
    return out


def ton_plan(ereignisse, dauer=None):
    """Sprachbefehle im Ton → {"befehle": [[von, bis]], "abspielen": [[von, bis]]}: beim Abspielen werden die
    Befehls-Stellen übersprungen; die Datei selbst bleibt vollständig (Georg 12.12. (4))."""
    weg = sorted([list(s["ton"]) for s in diktat_saetze(ereignisse) if s["befehl"] and s["ton"]])
    zus = []
    for a, e in weg:
        if zus and a <= zus[-1][1] + 0.05:
            zus[-1][1] = max(zus[-1][1], e)
        else:
            zus.append([a, e])
    ende = _zeit(dauer)
    if ende is None:
        alle = [s["ton"][1] for s in diktat_saetze(ereignisse) if s["ton"]]
        ende = max(alle) if alle else 0.0
    spiel, pos = [], 0.0
    for a, e in zus:
        if a > pos:
            spiel.append([round(pos, 3), round(a, 3)])
        pos = max(pos, e)
    if ende > pos:
        spiel.append([round(pos, 3), round(ende, 3)])
    return {"befehle": [[round(a, 3), round(e, 3)] for a, e in zus], "abspielen": spiel}


def ueberspringen(t, plan):
    """Abspielposition t liegt in einem Befehl → Ende des Befehls (dort weiterspielen), sonst t."""
    for a, e in (plan or {}).get("befehle") or []:
        if a <= t < e:
            return e
    return t


# ───────────────────────────── Zeilen ─────────────────────────────
def _norm(s):
    s = re.sub(r"^\s*(?:\d+\.\s+|[-•]\s+)", "", s or "")
    return nb._falten(s)


_KL_KLAMMER = re.compile(r"\s*\(Arthrose Grad [^)]*\)", re.I)


def _aehnlich(a, b):
    # diagnose-beschreibung-n1: K&L-Klammer (feste Regel, nicht diktiert) zählt beim Satz-Vergleich nicht mit
    a, b = _norm(_KL_KLAMMER.sub("", a or "")), _norm(_KL_KLAMMER.sub("", b or ""))
    if not a or not b:
        return 0.0
    if a in b or b in a:
        return max(0.6, min(len(a), len(b)) / max(len(a), len(b)))
    return difflib.SequenceMatcher(None, a.split(), b.split()).ratio()


def _ueberlappt(a, e, bereiche):
    return any(a < y and x < e for x, y in (bereiche or []))


def _satz_rein(s):
    """Diktat-Satz ohne „Ergebnis:“-Kopf (so steht er dann im Befund)."""
    return nb.ergebnis_kopf(s) or s


def _stellen(text):
    """Text → Stellen (Sätze je Zeile; Titel/Leerzeile = eine Stelle) [(zeile, a, e)]."""
    out, pos = [], 0
    for i, z in enumerate(text.split("\n")):
        a0 = pos
        pos += len(z) + 1
        if not z.strip() or z.strip().startswith("#"):
            out.append((i, a0, a0 + len(z)))
            continue
        lage = nb.br.saetze_mit_lage(z) or [(0, len(z))]
        for a, e in lage:
            out.append((i, a0 + a, a0 + e))
    return out


def zeilen(text, stand=None, ereignisse=None):
    """Befundtext + Nur-Befund-Stand (diktiert/standard/gekoppelt/rot als [[a, e]]) + Ereignisse → Stellen (je Satz
    einer Befundzeile; „zeile“ = Zeilennummer im Text, Titel/Leerzeilen als eigene Stelle)
    [{nr, zeile, text, a, e, herkunft, ton, original, umformuliert, ersetzt, vorher, gelb, rueckfrage, abschnitt}]."""
    stand = stand or {}
    text = _MARKEN.sub("", text or "")
    alle = diktat_saetze(ereignisse)
    saetze_d = [s for s in alle if not s["befehl"]]
    korrekturen = [s["korrektur"] for s in alle if s["korrektur"]]
    out, abschnitt = [], ""
    for nr, (zi, a, e) in enumerate(_stellen(text)):
        roh = text[a:e].strip()
        info = {"nr": nr, "zeile": zi, "text": text[a:e], "a": a, "e": e, "herkunft": LEER, "ton": [], "original": "",
                "umformuliert": False, "ersetzt": False, "vorher": "", "gelb": False, "rueckfrage": False,
                "abschnitt": abschnitt}
        if not roh:
            out.append(info)
            continue
        if roh.startswith("#"):
            abschnitt = roh.lstrip("#").strip()
            info.update(herkunft=TITEL, abschnitt=abschnitt)
            out.append(info)
            continue
        ohne_bereiche = "diktiert" not in stand        # von Hand geänderter Text: Herkunft nur über den Satz-Vergleich
        diktiert = _ueberlappt(a, e, stand.get("diktiert"))
        gekoppelt = _ueberlappt(a, e, stand.get("gekoppelt")) or ohne_bereiche
        info["herkunft"] = DIKTIERT if diktiert else STANDARD
        info["gelb"] = _ueberlappt(a, e, stand.get("rot")) or roh.startswith(nb.PRUEF.strip())
        info["rueckfrage"] = info["gelb"]
        treffer = []
        if diktiert or gekoppelt:
            # Stelle ↔ Diktat-Satz (Zeilen-Match auch für gekoppelte Standard-Stellen, Georg (2)): alle Sätze ≥ 0,5
            # ähnlich, sonst der ähnlichste (≥ 0,34)
            def vergleich(s):
                o = _satz_rein(s["text"])
                for alt, neu_ in korrekturen:
                    o = _korr(o, alt, neu_)
                return o
            kand = sorted(((_aehnlich(vergleich(s), roh), k) for k, s in enumerate(saetze_d)), key=lambda x: (-x[0], x[1]))
            # der ähnlichste Satz (≥ 0,5; ohne Bereiche ≥ 0,6; als einziger Kandidat ≥ 0,34), weitere nur fast gleich (≥ 0,85)
            treffer = []
            if kand and kand[0][0] >= (0.6 if ohne_bereiche else 0.5 if len(kand) > 1 else 0.34):
                treffer = [kand[0][1]] + [k for r, k in kand[1:] if r >= 0.85]
            treffer.sort()
            if ohne_bereiche and treffer:
                diktiert = True
                info["herkunft"] = DIKTIERT
            for k in treffer:
                s = saetze_d[k]
                if s["ton"]:
                    info["ton"].append(list(s["ton"]))
                if s["ersetzt_alt"]:
                    info.update(ersetzt=True, vorher=f"„{s['ersetzt_alt']}“")
            if treffer and diktiert:
                info["original"] = " ".join(_satz_rein(saetze_d[k]["text"]) for k in treffer)
                info["vergleich"] = " ".join(vergleich(saetze_d[k]) for k in treffer)   # mit Sprachkorrektur (für stt_risiko)
                info["umformuliert"] = _norm(" ".join(vergleich(saetze_d[k]) for k in treffer)) != _norm(roh)
            info["_treffer"] = treffer
            info["_gekoppelt"] = gekoppelt and not diktiert and not ohne_bereiche
            info["_aehnlich"] = kand[0][0] if kand else 0.0
        orig_f = nb._falten(" ".join(saetze_d[k]["text"] for k in treffer))
        for alt, neu_ in korrekturen:      # Sprachkorrektur „korrigiere X statt Y“ / „ersetze Y durch X“
            if neu_ and nb._falten(neu_) in nb._falten(roh) and (
                    (treffer and nb._falten(alt) in orig_f) or (diktiert and not treffer)):
                info.update(ersetzt=True, vorher=(info["vorher"] + " · " if info["vorher"] else "") + f"„{alt}“ → „{neu_}“")
        out.append(info)
    # Angeglichene Stelle (Kopplung Beschreibung↔Ergebnis): steht ihr Diktat-Satz NIRGENDS sonst als diktierte Stelle,
    # ist sie der diktierte Satz selbst (nur angeglichen) → „diktiert“ + Original im Tooltip. Steht er schon woanders
    # (z. B. Beschreibung diktiert → Ergebnis abgeleitet), bleibt sie „Standard“ (Georg (1): abgeleitetes Ergebnis).
    schon = {k for z in out if z["herkunft"] == DIKTIERT for k in z.get("_treffer") or []}
    for z in out:
        tr = z.get("_treffer") or []
        if z.get("_gekoppelt") and tr and z.get("_aehnlich", 0) >= 0.5 and not (set(tr) & schon):
            z.update(herkunft=DIKTIERT, angeglichen=True, umformuliert=True,
                     original=" ".join(_satz_rein(saetze_d[k]["text"]) for k in tr))
            schon |= set(tr)
    for z in out:
        for k in ("_treffer", "_gekoppelt", "_aehnlich"):
            z.pop(k, None)
        z.setdefault("angeglichen", False)
    return out


def mit_klaeren(zeilen_, stand):
    """Offene Punkte, die NEBEN dem Befund stehen (Stand.klaeren, Georg 31.12.2026: nie im Befundtext), als gelbe Stellen mit
    „Rückfrage an Arzt“ unter den Text hängen. Nur Anzeige – Befundtext und CAS-Text bleiben unberührt."""
    offen = [str(x).strip() for x in (stand or {}).get("klaeren") or [] if str(x).strip()]
    if not offen:
        return zeilen_
    out = list(zeilen_)
    ende = max((z["e"] for z in out), default=0)
    zi = max((z["zeile"] for z in out), default=-1) + 1
    for text in [""] + [nb.PRUEF + x for x in offen]:
        out.append({"nr": len(out), "zeile": zi, "text": text, "a": ende, "e": ende, "herkunft": STANDARD if text else LEER, "ton": [],
                    "original": "", "umformuliert": False, "ersetzt": False, "vorher": "", "gelb": bool(text),
                    "rueckfrage": bool(text), "abschnitt": "", "angeglichen": False, "neben": True})
        zi += 1
    return out


def _korr(s, alt, neu_):
    """Sprachkorrektur auf einen Diktat-Satz anwenden (ohne Groß/klein), damit „ersetzt“ ≠ „umformuliert“."""
    i = s.lower().find((alt or "").lower())
    if not alt or i < 0:
        return s
    n = neu_[:1].upper() + neu_[1:] if i == 0 else neu_
    return s[:i] + n + s[i + len(alt):]


def zeile_bei(zeilen_, t):
    """Abspielen → Zeile: Index der Zeile, deren Ton-Stelle t enthält (diktierte Zeilen zuerst), sonst None."""
    beste = None
    for z in zeilen_ or []:
        for a, e in z.get("ton") or []:
            if a <= t < e:
                if z.get("herkunft") == DIKTIERT:
                    return z["nr"]
                beste = z["nr"] if beste is None else beste
    return beste


def ton_von(zeilen_, nr):
    """Zeile/Stelle → Ton: Beginn der ersten Ton-Stelle (Klick auf die Zeile springt dorthin), sonst None."""
    z = next((x for x in zeilen_ or [] if x.get("nr") == nr), None)
    return min(a for a, _e in z["ton"]) if z and z.get("ton") else None


def zusammenfassung(zeilen_):
    """Zahlen für die Kopfzeile: nur diktierte Zeilen prüfen (Georg (1))."""
    n = {"diktiert": 0, "standard": 0, "umformuliert": 0, "ersetzt": 0, "gelb": 0}
    for z in zeilen_ or []:
        if z["herkunft"] == DIKTIERT:
            n["diktiert"] += 1
        elif z["herkunft"] == STANDARD and not z.get("neben"):
            n["standard"] += 1
        n["umformuliert"] += int(bool(z.get("umformuliert")))
        n["ersetzt"] += int(bool(z.get("ersetzt")))
        n["gelb"] += int(bool(z.get("gelb")))
    return n


def tooltip(z):
    """Tooltip einer Zeile (Georg (3): nur Sinnfehler korrigieren)."""
    t = [f"Herkunft: {HERKUNFT_NAME.get(z.get('herkunft'), z.get('herkunft'))}"]
    if z.get("angeglichen") and z.get("original"):
        t.append(f"Original diktiert: „{z['original']}“ – ans Ergebnis/die Beschreibung angeglichen (Kopplung), "
                 "nur Sinnfehler korrigieren")
    elif z.get("umformuliert") and z.get("original"):
        t.append(f"Original diktiert: „{z['original']}“ – in Ordi-Wortlaut gebracht, nur Sinnfehler korrigieren")
    if z.get("ersetzt"):
        t.append(f"Ersetzt (überdiktiert/korrigiert) – vorher: {z.get('vorher') or '?'}")
    if z.get("gelb"):
        t.append("Unklar – nicht raten: „Rückfrage an Arzt“")
    if z.get("ton"):
        t.append("Klick = Ton an dieser Stelle")
    return "\n".join(t)


def cas_text(text):
    """Text für CAS/Word: nie Farben/Marken, keine Prüfzeilen („⚠ Prüfen: …“). → (text, offene_pruefzeilen)."""
    t = _MARKEN.sub("", text or "")
    zeilen_, offen = [], 0
    for z in t.split("\n"):
        if z.strip().startswith(nb.PRUEF.strip()):
            offen += 1
            continue
        zeilen_.append(z)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(zeilen_)).strip("\n"), offen


# ───────────────────────────── Fassungen / Sperre bei Nachdiktat nach EOL ─────────────────────────────
ABGEGEBEN = "abgegeben"
IN_ARBEIT = "in_arbeit"
GESPERRT = "gesperrt"
ERLEDIGT = "erledigt"


def _jetzt(jetzt=None):
    return time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(jetzt if jetzt is not None else time.time()))


def neu():
    return {"version": 0, "zustand": "", "fassungen": [], "rueckfragen": [], "schreibkraft": None, "hinweis": ""}


def abgabe(d, text, ereignisse=None, stand=None, ton=None, jetzt=None, leistungen=None):
    """EOL des Arztes → neue Fassung (Version +1). War die Schreibkraft schon dran (in Arbeit/gesperrt), bekommt sie den
    Hinweis „Arzt hat nach EOL geändert (vN)“ und die Änderungen. → geändertes d."""
    d = copy.deepcopy(d) if d else neu()
    vorher = d["fassungen"][-1]["text"] if d["fassungen"] else None
    war = d.get("zustand")
    d["version"] = int(d.get("version") or 0) + 1
    d["fassungen"].append({"v": d["version"], "text": text, "zeit": _jetzt(jetzt), "ereignisse": list(ereignisse or []),
                           "stand": {k: (stand or {}).get(k) for k in ("diktiert", "standard", "gekoppelt", "rot", "notizen",
                                                               "leistung_pruefen", "ganzes_diktat", "klaeren")
                                     if (stand or {}).get(k) is not None}, **({"ton": ton} if ton else {}),
                           **({"leistungen": [{"text": str(x.get("text") or ""), "seite": x.get("seite"),
                                               **({"modalitaet": x["modalitaet"]} if x.get("modalitaet") else {})}
                                              for x in leistungen]}
                              if leistungen else {})})
    d["zustand"] = ABGEGEBEN
    d["hinweis"] = ""
    if vorher is not None:
        d["hinweis"] = f"Arzt hat nach EOL geändert – neue Fassung v{d['version']}"
        if war in (IN_ARBEIT, GESPERRT):
            d["hinweis"] += " (Schreibkraft hatte schon geöffnet – bitte Änderungen ansehen)"
        d["aenderung"] = aenderungen(vorher, text)
    return d


def nachdiktat(d, jetzt=None):
    """Arzt diktiert nach EOL nach → gesperrt für die Schreibkraft, bis die neue Fassung da ist."""
    d = copy.deepcopy(d) if d else neu()
    if d.get("fassungen") and d.get("zustand") != ERLEDIGT:
        d["zustand"] = GESPERRT
        d["gesperrt_seit"] = _jetzt(jetzt)
        d["hinweis"] = "Arzt diktiert nach – gesperrt, bis die neue Fassung da ist"
    return d


def oeffnen(d, wer, jetzt=None):
    """Schreibkraft öffnet → (d, ok, meldung). Gesperrt → nur lesen."""
    d = copy.deepcopy(d) if d else neu()
    if not d.get("fassungen"):
        return d, False, "Noch kein Befund abgegeben"
    if d.get("zustand") == GESPERRT:
        return d, False, d.get("hinweis") or "Gesperrt – Arzt diktiert nach"
    if d.get("zustand") != ERLEDIGT:
        d["zustand"] = IN_ARBEIT
    d["schreibkraft"] = {"wer": str(wer or ""), "seit": _jetzt(jetzt), "v": d["version"]}
    return d, True, d.get("hinweis") or ""


def erledigt(d, wer, jetzt=None):
    d = copy.deepcopy(d) if d else neu()
    if d.get("zustand") == GESPERRT:
        return d, False
    d["zustand"] = ERLEDIGT
    d["erledigt"] = {"wer": str(wer or ""), "zeit": _jetzt(jetzt), "v": d.get("version")}
    return d, True


def rueckfrage(d, zeile, text, frage="", wer="", jetzt=None):
    """„Rückfrage an Arzt“ statt raten (Georg (7)): gelbe Stelle → Liste beim Arzt (Vidierliste)."""
    d = copy.deepcopy(d) if d else neu()
    d.setdefault("rueckfragen", []).append({"zeile": int(zeile), "text": str(text or "")[:500],
                                            "frage": str(frage or "")[:500], "wer": str(wer or ""),
                                            "zeit": _jetzt(jetzt), "v": d.get("version"), "offen": True})
    return d


def aenderungen(alt, neu_text):
    """Zeilen-Unterschied zweier Fassungen → [["-", zeile] | ["+", zeile]] (ohne Marken)."""
    a = _MARKEN.sub("", alt or "").split("\n")
    b = _MARKEN.sub("", neu_text or "").split("\n")
    out = []
    for op in difflib.ndiff(a, b):
        if op[:1] in "+-" and op[2:].strip():
            out.append([op[:1], op[2:]])
    return out


def risiko(f, kuerzel="rg", ohne_schalter=False):
    """STT-Risikoprüfung (Seite/Verneinung/Zahl) für Fassung f – NUR für Schreibraum/Vidier-Ansicht (Georg 20.12.2026), nie
    im Diktat. kp erst mit Peters Wort (Schalter kp_an). → [{art, nr, zeile, satz, grund, ton, anzeige}]"""
    r = nb.regeln().get("stt_risiko") or {}
    if not ohne_schalter and (not r.get("an", True) or not stt_risiko.aktiv(kuerzel, r)):
        return []
    zeit = [ev.get("zweit") for ev in f.get("ereignisse") or [] if isinstance(ev, dict) and ev.get("zweit")]
    try:                    # kaiscribe-seitenregel-n1: Seiten-Prüfzeilen nur in Stufe „voll“ (Schalter seitenregel, aus)
        import seitenregel as _sr   # noqa: PLC0415
        sr_an = _sr.modus(kuerzel) == _sr.VOLL
    except ImportError:
        sr_an = False
    out = stt_risiko.pruefen(zeilen(f["text"], f.get("stand"), f.get("ereignisse")), f.get("leistungen"), " ".join(zeit) or None,
                             seitenregel=sr_an, person=nb.hoerfehler_kuerzel(kuerzel, [z["text"] for z in zeilen(f["text"], f.get("stand"),
                                                                                       f.get("ereignisse")) if z.get("herkunft") == "titel"]))
    for x in out:
        x["anzeige"] = stt_risiko.anzeige(x)
    return out


def ansicht(d, v=None):
    """Alles, was die Schreibkraft-Ansicht braucht, für Fassung v (Standard: neueste)."""
    if not d or not d.get("fassungen"):
        return None
    f = next((x for x in d["fassungen"] if x["v"] == v), d["fassungen"][-1])
    z = mit_klaeren(zeilen(f["text"], f.get("stand"), f.get("ereignisse")), f.get("stand"))
    return {"v": f["v"], "version": d["version"], "zustand": d.get("zustand"), "hinweis": d.get("hinweis") or "",
            "aenderung": d.get("aenderung") or [], "zeilen": z, "zahlen": zusammenfassung(z),
            "tooltips": [tooltip(x) for x in z], "plan": ton_plan(f.get("ereignisse"), (f.get("ton") or {}).get("dauer")),
            "notizen": list((f.get("stand") or {}).get("notizen") or []), "rueckfragen": list(d.get("rueckfragen") or []),
            "cas": cas_text(f["text"])[0], "risiko": risiko(f), "pruefzeilen": pruefzeilen(f)}


def pruefzeilen(f):
    """kaiscribe-senf-korrigieren-pruefzeile-n1 (Georg 20.12.2026): offene rote Prüfzeilen des Arztes – EINE Anzeige mit der
    STT-Risikoprüfung (rote Kopfzeilen über dem Text, nie im CAS-Text). Quelle: ⚠-Zeilen der Fassung + „Prüfen: …“-Notizen
    (EOL der EXE nimmt sie aus dem Text). → [Text ohne „⚠ Prüfen:“]"""
    out = []
    for z in nb.pruefzeilen(f.get("text") or "") + [n for n in ((f.get("stand") or {}).get("notizen") or [])
                                                    if str(n).lower().startswith("prüfen")] \
            + list((f.get("stand") or {}).get("leistung_pruefen") or []) + list((f.get("stand") or {}).get("klaeren") or []) \
            + list(((f.get("stand") or {}).get("ganzes_diktat") or {}).get("pruefen") or []):   # seite-aus-plaza-bild-n1 · ganzes-diktat-n1
        t = re.sub(r"^\s*⚠\s*(?:Prüfen:\s*)?|^\s*Prüfen:\s*", "", str(z)).strip()
        if t and t not in out:
            out.append(t)
    return out


def laden(pfad):
    try:
        with open(pfad, encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) and "fassungen" in d else neu()
    except (OSError, ValueError):
        return neu()


def speichern(pfad, d):
    tmp = pfad + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    os.replace(tmp, pfad)
