"""KaiScribe „Nur Befund“ in der EXE (kaiscribe-nur-befund-exe-n1, Georg Riegler 15.12.2026).

Georg 15.12.2026: „Ich will in der Ordi aber auch jene Version sehen die ich bei mir zuhause in der Übung habe“ – und
„Schau bitte dass es morgen bei mir sicher funktioniert.“

Tk-freier Ablauf der Nur-Befund-Ansicht (Port von web_app/src/App.tsx nb… + nurBefund.ts), den RaKScribe.py nur noch
anzeigt. Gerechnet wird ausschließlich mit nur_befund.fall_rendern – DERSELBE Aufruf wie der Übungsdienst
(tools/uebung/befund_kette._nb_fassung) → Parität EXE ≡ Übung (Gate tests/offline/test_nur_befund_exe.py).

- Sitzung je Fall: Gerüst intern + Ereignisliste; von Hand geändertes Feld wird die neue Grundlage (basis), wie die Übung.
- Leisten-Klick = derselbe Sprachbefehl (leisten_text), Markierung beim Record festhalten (marke_aus), Statuszeile.
- Notausgang „Alte Ansicht“ (Nachtrag Georg 15.12.): zentraler Schalter je Arzt X:\\KaiScribe\\Daten\\nur_befund.json
  ({"rg": "aus"} = alte Ansicht), gelesen beim Fall-Öffnen; Menü ⋯ → „Alte Ansicht“ bzw. Sprachbefehl „alte Ansicht“
  schreibt ihn und schaltet sofort um. Fehlt/kaputt → Standard (config.ini NUR_BEFUND bzw. nur_befund_regeln.json).
"""
from __future__ import annotations

import contextlib
import datetime as _dt
import json
import os
import queue
import re
import threading
import time

import notiz_hermes as nh
import nur_befund as nb

SCHALTER_DATEI_STANDARD = "X:\\KaiScribe\\Daten\\nur_befund.json"
ZIEL_DATEI_STANDARD = "X:\\KaiScribe\\Daten\\nur_befund_ziel.json"
GANZ_DATEI_STANDARD = "X:\\KaiScribe\\Daten\\ganzes_diktat.json"            # Rückweg ganzes Diktat ({"rg": "aus"}), ohne neue EXE
FUNKTIONEN_DATEI_STANDARD = "X:\\KaiScribe\\Daten\\ordi_funktionen.json"     # Rückweg je Funktion ({"rg": {"cursor_nachsatz": "aus"}})
BIRADS_DATEI_STANDARD = "X:\\KaiScribe\\Daten\\birads_merkmale.json"          # Merkmal-Datei (nie im Repo); fehlt = Knopf aus
BIRADS_AN_DATEI_STANDARD = "X:\\KaiScribe\\Daten\\birads_auswahl_an.json"     # Knopf „BI-RADS ein/aus“ je Kürzel
TEXTE_DATEI_STANDARD = "X:\\KaiScribe\\Daten\\befund_texte_{k}.json"      # Wortlautliste + Hörfehler (tools/uebung/befund_texte_export.py)
AN, AUS = "an", "aus"
_AN_WORTE = ("an", "ein", "ja", "1", "true", "neu", "nur befund", "nurbefund")
_AUS_WORTE = ("aus", "nein", "0", "false", "alt", "alte ansicht")

OHNE_FALL = "Bitte Fall wählen"      # kaiscribe-startansicht-n1 (≡ uebung.ts OHNE_FALL)
FALLS_ES_KLEMMT = "Falls etwas klemmt: ⋯ → Alte Ansicht (oder „alte Ansicht“ sagen), diktieren geht sofort weiter."


# ───────────────────────────── Schalter „Ansicht alt“ je Arzt (zentral) ─────────────────────────────
def schalter_lesen(pfad):
    """Zentrale Schalter-Datei → dict (jeder Fehler, fehlende Datei, „aus“ als Pfad → {})."""
    p = str(pfad or "").strip().strip('"')
    if not p or p.lower() in ("aus", "-", "0", "nein"):
        return {}
    try:
        with open(p, encoding="utf-8-sig") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def schalter_wert(d, kuerzel):
    """{"rg": "aus"} bzw. {"befunder": {"rg": "aus"}} bzw. {"rg": {"ansicht": "aus"}} → "an" | "aus" | "" (kein Eintrag)."""
    k = str(kuerzel or "").strip().lower()
    if not k or not isinstance(d, dict):
        return ""
    quelle = d.get("befunder") if isinstance(d.get("befunder"), dict) else d
    v = {str(x).strip().lower(): y for x, y in quelle.items()}.get(k)
    if isinstance(v, dict):
        v = v.get("ansicht", v.get("nur_befund"))
    if isinstance(v, bool):
        return AN if v else AUS
    v = str(v if v is not None else "").strip().lower()
    if v in _AN_WORTE:
        return AN
    if v in _AUS_WORTE:
        return AUS
    return ""


def ansicht_an(kuerzel, config_schalter=None, schalter=None):
    """Nur-Befund-Ansicht für dieses Kürzel? config_schalter = config.ini NUR_BEFUND (None = Standard rg), schalter =
    Inhalt der zentralen Datei: „aus“ gewinnt immer (Notausgang), „an“ schaltet auch ein Kürzel außerhalb der Liste ein."""
    w = schalter_wert(schalter or {}, kuerzel)
    if w == AUS:
        return False
    if w == AN and str(kuerzel or "").strip():
        return True
    return nb.aktiv(kuerzel, config_schalter)


def schalter_schreiben(pfad, kuerzel, wert, jetzt=None, wer=""):
    """„an“ / „aus“ für ein Kürzel merken – atomar (tmp + replace), andere Kürzel bleiben."""
    if wert not in (AN, AUS) or not str(kuerzel or "").strip():
        raise ValueError("wert/kuerzel")
    p = str(pfad or "").strip().strip('"')
    d = schalter_lesen(p)
    d[str(kuerzel).strip().lower()] = wert
    d.setdefault("_protokoll", [])
    if isinstance(d["_protokoll"], list):
        d["_protokoll"] = (d["_protokoll"] + [{"kuerzel": str(kuerzel).lower(), "wert": wert, "wer": str(wer or ""),
                                               "zeit": (jetzt or _dt.datetime.now()).isoformat(timespec="seconds")}])[-50:]
    os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    os.replace(tmp, p)
    return d


# ───────────── kaiscribe-ganzes-diktat-ordi-n1 (Georg 26.12.2026 „Bezüglich Ordi ja“): ganzes Diktat in der EXE ─────────────
def ganz_schalter(pfad, kuerzel):
    """Zentrale Datei beim Fall-Öffnen: {"rg": "aus"} → dieser und jeder weitere Fall rechnet wie vor dem ganzen Diktat.
    „aus“ gewinnt immer; „an“, fehlend oder kaputt → es gilt nur_befund_regeln.json (die Datei schaltet nie ein). → an?"""
    aus = schalter_wert(schalter_lesen(pfad), kuerzel) == AUS
    if nb.gd is None:
        return False
    nb.gd.ordi_sperren(kuerzel, aus)
    return nb.gd.an(kuerzel, uebung=False)


# ───────────── kaiscribe-ordi-gleichstand-n1 (Georg 01.01.2027 „Am 7.1. … muss alles ganz gleich sein“) ─────────────
# Alles, was die Rückweg-Datei je Funktion ausschalten kann (Name = Schalter in nur_befund_regeln.json)
FUNKTIONEN = ("saetze_einordnen", "cursor_nachsatz", "nerven_antworten", "mammo_herd", "mammo_befundkonstanz", "birads_auswahl",
              "klassifikation_erkennen", "handsatz_bleibt", "ohne_vorlage", "notiz_hermes", "brust_regeln",
              "nerven_regeln", "ansage_nie_im_befund", "empfehlung_ergebnis", "ergebnis_diktiert", "nachdiktat_grad")


def funktionen_schalter(pfad, kuerzel):
    """Beim Fall-Öffnen: {"rg": {"klassifikation_erkennen": "aus"}} → diese Funktion rechnet wie vor kaiscribe-ordi-gleichstand-n1, alles andere
    bleibt. „aus“ gewinnt, „an“/fehlend/kaputt → nur_befund_regeln.json gilt (die Datei schaltet nie ein). → ausgeschaltete Namen"""
    d = schalter_lesen(pfad)
    d = d.get("befunder") if isinstance(d.get("befunder"), dict) else d
    e = {str(k).strip().lower(): v for k, v in d.items()}.get(str(kuerzel or "").strip().lower())
    e = {str(k).strip().lower(): v for k, v in e.items()} if isinstance(e, dict) else {}
    aus = sorted(n for n in FUNKTIONEN if n in e and schalter_wert({"x": e[n]}, "x") == AUS)
    if nb.gd is not None:
        nb.gd.funktionen_sperren(kuerzel, aus)
    return aus


def ohne_vorlage_an(kuerzel):
    """Leistung ohne Vorlage (24/30, DEXA …): Nur Befund mit leerem Feld wie in der Übung statt der alten Ansicht (Georg 01.01.2027)."""
    k = str(kuerzel or "").strip().lower()
    return bool(nb.gd is not None and nb.gd.an(k, uebung=False) and not nb.gd.funktion_aus(k, "ohne_vorlage")
                and k in ((nb.regeln().get("ohne_vorlage") or {}).get("ordi") or []))


_BIRADS = {}                                # Pfad → (Änderungszeit, Größe, Katalog)


def birads_laden(pfad, log=None):
    """Merkmal-Katalog für die Auswahlzeile (Kopie der Datei des Übungsservers auf X:) oder None = kein Knopf, kein Fehler."""
    p = str(pfad or "").strip().strip('"')
    if not p or p.lower() in ("aus", "-", "0", "nein") or nb.ba is None:
        return None
    try:
        s = os.stat(p)
        alt = _BIRADS.get(p)
        if alt and alt[:2] == (s.st_mtime_ns, s.st_size):
            return alt[2]
        with open(p, encoding="utf-8-sig") as f:
            d = json.load(f)
        if not isinstance(d, dict) or not nb.ba.pruefe_katalog(d):
            raise ValueError("Aufbau")
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as e:
        if log:
            log(f"[NURBEFUND] BI-RADS-Merkmale nicht lesbar ({type(e).__name__}) – Auswahl aus")
        return None
    _BIRADS[p] = (s.st_mtime_ns, s.st_size, d)
    return d


def klass_mitnehmen(st):
    """Feld von Hand geändert (neue Grundlage): übernommene Einteilungen bleiben zurücknehmbar (≡ nurBefund.ts klassMitnehmen)."""
    return [{"art": "klass", "id": k["id"], "an": True, "text": "", "fest": True, "rueck": k.get("rueck"),
             "v": {x: k.get(x) for x in ("text", "grund", "gruppe", "titel")}}
            for k in getattr(st, "klass_vorschlag", None) or [] if k.get("aktiv")]


def klass_ergaenzen(evs, ev):
    """Klick auf etwas, das schon fest in der Grundlage steht → Rücknahme-Angaben mitgeben (≡ klassErgaenzen)."""
    if ev.get("art") != "klass" or ev.get("fest"):
        return ev
    f = next((e for e in reversed(evs) if e.get("art") == "klass" and e.get("id") == ev.get("id") and e.get("fest")), None)
    return dict(ev, fest=True, rueck=f.get("rueck"), v=f.get("v")) if f else ev


def birads_mitnehmen(st):
    """≡ biradsAuswahl.ts biradsMitnehmen: jede Zeile behält ihre Auffälligkeit, Gewähltes bleibt zurücknehmbar."""
    return [{"art": "birads", "id": z["id"], "an": True, "text": "", "fest": True, "anker": z["anker"], "satz_neu": z["satz"],
             "mod": z["mod"], "wahl": z["wahl"]} for z in (getattr(st, "birads", None) or {}).get("zeilen") or []]


def birads_klick(z, merkmal, wert):
    """Klick auf einen Wert → Ereignis; None = Diktiertes (nimmt man im Diktat zurück) (≡ biradsKlick)."""
    basis = {"art": "birads", "id": z["id"], "text": "", "anker": z["anker"], "merkmal": merkmal, "wert": wert}
    if merkmal == "_mod":
        return dict(basis, an=True)
    w = next((x for m in z["merkmale"] if m["id"] == merkmal for x in m["werte"] if x["id"] == wert), None)
    if w is None:
        return None
    if wert in ((z.get("wahl") or {}).get(merkmal) or []):
        return dict(basis, an=False)
    return None if w.get("an") else dict(basis, an=True)


def birads_an_lesen(pfad, kuerzel):
    """Knopf „BI-RADS ein/aus“ des Kürzels (an jedem PC gleich); nie geschaltet, fehlend, kaputt = ein (≡ Übungsdienst birads_an)."""
    e = schalter_lesen(pfad).get(str(kuerzel or "").strip().lower())
    return bool(e.get("an", True)) if isinstance(e, dict) else True


def birads_an_schreiben(pfad, kuerzel, an, jetzt=None):
    """Knopf merken – atomar, andere Kürzel bleiben (≡ Übungsdienst birads_an_setzen)."""
    p = str(pfad or "").strip().strip('"')
    if not p or p.lower() in ("aus", "-", "0", "nein") or not str(kuerzel or "").strip():
        return
    d = schalter_lesen(p)
    d[str(kuerzel).strip().lower()] = {"an": bool(an), "zeit": (jetzt or _dt.datetime.now()).isoformat(timespec="seconds")}
    os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    os.replace(tmp, p)


BIRADS_DIKTIERT = "Diktiertes Merkmal – anderes Merkmal antippen oder neu diktieren"


def hinweise_mit_hand(st, feld):
    """Hinweise des Stands; ist ein Befund aus der Vidierliste von Hand weitergeschrieben, gelten die Grad-Hinweise zum jetzigen Text
    (kaiscribe-nachdiktat-grad-n1, ≡ App.tsx nbGradHand)."""
    alt, info = list(getattr(st, "hinweise", None) or []), getattr(st, "nachdiktat", None) or {}
    if not info.get("grad") or not feld or feld == getattr(st, "text", None):
        return alt
    import nd_grad as ndg   # noqa: PLC0415
    hand = ndg.von_hand(info, feld)
    return alt if hand is None else [h for h in alt if not str(h).startswith(ndg.VORN)] + hand


def unten(st, feld="", birads_an=True, mehr=(), hermes=(), hermes_hinweise=()):
    """Alles, was die Übung unter dem Befund zeigt (≡ App.tsx nb-unten), in derselben Reihenfolge und ungekürzt – nur die Zeilen,
    gezeichnet wird in RaKScribe.py. → [{"typ", "teile": [str | Knopf]}], Knopf = {"text", "an", "aus", "diktiert", "ev", "mehr"}:
    ev = Ereignis (None = diktiertes Merkmal, nur Meldung), mehr = Zeile, deren übrige Merkmale auf-/zugeklappt werden.
    hermes = gespeicherte „Notizen an Hermes“ dieses Falls (kaiscribe-notiz-hermes-n1), hermes_hinweise = nicht sicher erkannt."""
    out = []

    def knopf(text, ev=None, **kw):
        return dict({"text": text, "an": False, "aus": False, "diktiert": False, "ev": ev, "mehr": None}, **kw)

    def zeile(typ, *teile):
        out.append({"typ": typ, "teile": [t for t in teile if t]})
    for n in hermes or ():
        zeile("hermes", f"Notiz gespeichert: {n['text']}", knopf("doch in den Befund", {"art": "hermes_doch", "id": n["id"], "text": n["text"]}))
    for h in hermes_hinweise or ():
        zeile("hinweis", str(h))
    if st is None:
        return out
    b = (getattr(st, "birads", None) or {}) if birads_an else {}
    for z in b.get("zeilen") or []:
        zeile("br_titel", "Merkmale · " + str(z.get("titel") or ""))
        if z.get("bereiche"):
            zeile("br", "Welche Merkmale?", *[knopf(w["text"], birads_klick(z, "_mod", w["id"])) for w in z["bereiche"]])

        def gruppe(m):
            teile, unter = [], ""
            for w in m["werte"]:
                if w.get("unter") and w["unter"] != unter:
                    teile.append(w["unter"] + ":")
                unter = w.get("unter") or ""
                teile.append(knopf(w["text"], birads_klick(z, m["id"], w["id"]), an=bool(w.get("an")), diktiert=bool(w.get("an") and w.get("diktiert"))))
            zeile("br", m["name"], *teile)
        rest = [m for m in z["merkmale"] if not m.get("haupt")]
        for m in z["merkmale"]:
            if m.get("haupt"):
                gruppe(m)
        if rest:
            auf, n = z["id"] in mehr, sum(1 for m in rest for w in m["werte"] if w.get("an"))
            zeile("br", knopf("weniger" if auf else "mehr" + (f" ({n})" if n else ""), mehr=z["id"]))
            for m in rest if auf else []:
                gruppe(m)
        if z.get("hinweis"):
            zeile("hinweis", str(z["hinweis"]))
    for h in b.get("pruef") or []:
        zeile("pruef", f"⚠ {h}")
    for k in getattr(st, "klass_vorschlag", None) or []:
        an = bool(k.get("aktiv"))
        zeile("klass", knopf(("✓ Übernommen" if an else "Vorschlag") + (f" {k['titel']}" if k.get("titel") else "") + f": {k.get('text') or ''}",
                             {"art": "klass", "id": k["id"], "an": not an, "text": ""}, an=an), f"({k.get('grund') or ''})")
    for n in getattr(st, "notizen", None) or []:
        zeile("notiz", f"📝 Notiz fürs Sekretariat: {n}")
    for h in hinweise_mit_hand(st, feld):
        zeile("hinweis", str(h))
    for x in (getattr(st, "nicht", None) or [])[-3:]:
        zeile("nicht", f"Nicht im Befund: „{x['text']}“ ({x['grund']})",
              knopf("doch übernehmen", {"art": "doch", "text": x["inhalt"]}) if x.get("inhalt") else None)
    for p in nb.pruefzeilen(feld or ""):
        zeile("pruef", knopf("×", {"art": "pruef_weg", "zeile": p, "text": ""}), p)
    senf = getattr(st, "senf", None) or []
    einarbeiten = bool(getattr(st, "einarbeiten", None))

    def sagen(text):
        return {"art": "diktat", "text": text}
    if senf and einarbeiten:
        zeile("senf", knopf("alle einarbeiten", sagen("Vorschlag einarbeiten.")))
    for u in dict.fromkeys(x.get("untersuchung") or "" for x in senf):
        zeile("senf_titel", f"Vorschlag · {u}")
        for x in senf:
            if (x.get("untersuchung") or "") != u:
                continue
            nr, text = x["nr"], " → ".join(t for t in (x.get("befund"), x.get("ergebnis")) if t)
            zeile("senf", f"{nr}" + (f" ⚠ ({x['sperre']})" if x.get("sperre") else ""), text,
                  knopf("✓" if x.get("uebernommen") else "übernehmen", sagen(f"Vorschlag {nr} übernehmen."), aus=bool(x.get("uebernommen"))),
                  knopf("✓ eingearbeitet" if x.get("eingearbeitet") else "einarbeiten", sagen(f"Vorschlag {nr} einarbeiten."),
                        aus=bool(x.get("eingearbeitet"))) if einarbeiten else None,
                  knopf("✗ falsch" if x.get("falsch") else "falsch", sagen(f"Vorschlag {nr} falsch."), aus=bool(x.get("falsch"))))
    return out


def cursor_aus(text, c, letzter):
    """Dieselbe Stelle in einem inzwischen neu geordneten Text (Zeichen davor bzw. dahinter genau einmal) – sonst None (≡ cursorAus)."""
    if text == c["text"]:
        return c
    for n in (60, 30, 15):
        v, h = c["text"][max(0, c["pos"] - n):c["pos"]], c["text"][c["pos"]:c["pos"] + n]
        for x, dazu in ((v, len(v)), (h, 0)):
            i = text.find(x) if len(x.strip()) >= 12 else -1
            if i >= 0 and text.find(x, i + 1) < 0:
                return {"text": text, "pos": i + dazu, "letzter": letzter}
    return None


_TEXTE = {}                                 # Pfad → (Änderungszeit, Größe, Quelle)
_TEXTE_LOCK = threading.Lock()


def texte_laden(pfad, kuerzel, log=None):
    """Vom Arzt bestätigte Wortlaute + gelernte Hörfehler (Auszug des Übungsdienstes auf X:) → befund_texte.QUELLE. Gleiche
    Datei → dasselbe Objekt (der Index wird nur einmal gebaut). Fehlt/kaputt → letzter guter Stand bzw. None (dann ohne
    eigene Wortlaute, das ganze Diktat geht trotzdem)."""
    k = str(kuerzel or "").strip().lower()
    p = str(pfad or "").strip().strip('"').replace("{k}", k)
    if not k or not p or p.lower() in ("aus", "-", "0", "nein"):
        return None
    with _TEXTE_LOCK:
        alt = _TEXTE.get(p)
        try:
            s = os.stat(p)
            if alt and alt[:2] == (s.st_mtime_ns, s.st_size):
                return alt[2]
            with open(p, encoding="utf-8-sig") as f:
                d = json.load(f)
            if d.get("arzt") != k or not isinstance(d.get("texte"), list) or not all(
                    isinstance(x, dict) and x.get("key") and isinstance(x.get("b"), list) and isinstance(x.get("e"), list) for x in d["texte"]):
                raise ValueError("Format")
            q = {"arzt": k, "texte": d["texte"], "regeln": list(d.get("regeln") or []), "hoerfehler": list(d.get("hoerfehler") or [])}
            _index_bauen(q)
        except Exception as e:   # noqa: BLE001 – nie ein Diktat an dieser Datei scheitern lassen
            if log:
                log(f"[NURBEFUND] Wortlautliste {k} nicht gelesen ({type(e).__name__}) – " + ("letzter Stand" if alt else "ohne eigene Wortlaute"))
            return alt[2] if alt else None
        _TEXTE[p] = (s.st_mtime_ns, s.st_size, q)
        if log:
            log(f"[NURBEFUND] Wortlautliste {k}: {len(q['texte'])} Zeilen, {len(q['hoerfehler'])} Hörfehler, Stand {str(d.get('stand') or '?')[:16]}")
        return q


def _index_bauen(q):
    """Index gleich hier bauen (dauert bei der echten Liste Sekunden) – im Hintergrund-Faden, nie beim ersten Diktat."""
    import befund_texte as bt   # noqa: PLC0415
    m = bt.QUELLE.set(q)
    try:
        bt._index()
    finally:
        bt.QUELLE.reset(m)


class KeineKI(RuntimeError):
    """Kein Schlüssel / Handschalter: Warten ändert nichts → sofort ohne KI (kein weiterer Versuch)."""


PAUSEN = (2, 5, 10, 20, 30, 30)             # Sekunden zwischen Versuchen (≡ nurBefund.ts NbGanz), danach „ohne KI“
ZWEIT_S = 10.0                              # so lange ohne Antwort → zweiter Aufruf daneben (einzelne hängen bis 50 s)


def schnellster(ruf, zweit_s=None):
    """Ein Aufruf; nach zweit_s ohne Antwort läuft ein zweiter daneben, die erste gute Antwort zählt (≡ nurBefund.ts)."""
    q = queue.Queue()

    def lauf():
        try:
            q.put((True, ruf()))
        except BaseException as e:   # noqa: BLE001 – der Aufrufer entscheidet (auch Kostengrenze der Tests)
            q.put((False, e))

    def los():
        threading.Thread(target=lauf, daemon=True).start()
    los()
    offen, zweit = 1, False
    while True:
        try:
            ok, x = q.get(timeout=None if zweit else (ZWEIT_S if zweit_s is None else zweit_s))
        except queue.Empty:
            zweit, offen = True, offen + 1
            los()
            continue
        offen -= 1
        if ok:
            return x
        if not offen:
            raise x


def _versuche(e):
    """Wie oft lohnt derselbe Aufruf insgesamt? 1 = Warten ändert nichts (Schlüssel, Maske, HTTP 4xx), 2 = Antwort kam, war
    aber unbrauchbar (kostet jedes Mal), sonst Netz/Überlast: bis die Pausen aufgebraucht sind."""
    t = str(getattr(e, "grund", "") or "")
    if isinstance(e, KeineKI) or re.search(r"Schlüssel|Maske|HTTP 4(?!08|29)", t):
        return 1
    return 2 if re.search(r"Platzhalter|abgebrochen|unvollständig", t) else 99


def handsaetze(letzter, feld, bisher=()):
    """Von Hand ins Feld eingefügte Sätze: was in den letzten KaiScribe-Ständen (letzter) nicht vorkommt, zusammenhängend
    als ein Stück, + früher Eingefügtes, das noch dasteht (≡ web_app/src/nurBefund.ts handsaetze)."""
    def teile(t):
        return [re.split(r"(?<=[.!?])\s+", re.sub(r"^\d+\.\s+", "", z)) for z in (x.strip() for x in (t or "").split("\n"))
                if z and not re.match(r"##|⚠", z)]

    def n(x):
        return re.sub(r"\s+", " ", x.lower()).strip()
    zahl = {}
    for l in letzter:
        z = {}
        for x in (y for t in teile(l) for y in t):
            z[n(x)] = z.get(n(x), 0) + 1
        for x, k in z.items():
            zahl[x] = max(k, zahl.get(x, 0))
    neu = []
    for z in teile(feld):
        block = []
        for x in z:
            if not re.search(r"\w", x):            # einzelner „.“ nach dem Löschen ist kein eingefügter Satz
                continue
            if zahl.get(n(x), 0):
                zahl[n(x)] -= 1
                if block:
                    neu.append(" ".join(block))
                block = []
            else:
                block.append(x)
        if block:
            neu.append(" ".join(block))
    return list(dict.fromkeys([x for x in bisher if n(x) in n(feld)] + neu))[:200]


_ALTE_ANSICHT = re.compile(r"^\s*(?:zur(?:ück\s+zur)?\s+|zurueck\s+zur\s+)?alten?\s+ansicht\s*[.!]?\s*$", re.I)


def alte_ansicht_heraus(text):
    """Sprachbefehl „alte Ansicht“ (nur als eigener Satz) aus einem Abschnitt nehmen → (Rest, gefunden)."""
    rest, gefunden = [], False
    for s in nb.saetze(text or ""):
        if _ALTE_ANSICHT.match(s):
            gefunden = True
        else:
            rest.append(s)
    return (" ".join(rest) if gefunden else (text or "")), gefunden


def _vorschau_muster():
    m = str((nb.regeln().get("vorschau") or {}).get("muster") or "")
    return re.compile(m, re.I) if m else None


def vorschau_heraus(text):
    """Sprachbefehl „Vorschau“ / „Druckansicht“ (nur als eigener Satz, Georg 17.12.2026) aus einem Abschnitt nehmen →
    (Rest, gefunden). ≡ web_app/src/nurBefund.ts vorschauHeraus."""
    mu = _vorschau_muster()
    if mu is None:
        return text or "", False
    rest, gefunden = [], False
    for s in nb.saetze(text or ""):
        if mu.match(s.strip().rstrip(".!?").strip()):
            gefunden = True
        else:
            rest.append(s)
    return (" ".join(rest) if gefunden else (text or "")), gefunden


def vorschau_an(kuerzel):
    """Befund-Vorschau für dieses Kürzel? (nur_befund_regeln.json → vorschau.kuerzel; rg an, kp aus)"""
    return str(kuerzel or "").strip().lower() in [str(k).lower() for k in (nb.regeln().get("vorschau") or {}).get("kuerzel") or []]


# ───────────────────────────── Oberfläche (≡ web_app/src/nurBefund.ts) ─────────────────────────────
def leiste(kuerzel="", alle=False, text=None):
    """Zeichen mit „schalter“ (⟲ Neu ordnen, U✕ Ultraschall weg) nur, wo der Schalter in der Ordi an ist. alle = auch die
    übrigen (die EXE baut die Leiste vor dem ersten Fall und blendet sie je Fall ein). text = Befund im Feld: U✕ nur, wenn dort
    bei einer Mammographie ein Ultraschall steht (≡ nurBefund.ts leisteFuer)."""
    if alle:
        return list(nb.regeln().get("leiste") or [])
    an = {"ganzes_diktat": nb.gd is not None and nb.gd.an(kuerzel, uebung=False),
          "brust_regeln": nb.funktion_an("brust_regeln", kuerzel, uebung=False) and (text is None or sono_im_text(text))}
    return [z for z in nb.regeln().get("leiste") or [] if not z.get("schalter") or an.get(z["schalter"])]


def sono_im_text(text):
    """Mammographie mit Ultraschall im Titel oder als Absatz?"""
    return bool(re.search(r"^##.*Mammographie.*Mammasonographie", text or "", re.M)
                or re.search(r"^##.*Mammographie", text or "", re.M) and re.search(r"^Sonographie:", text or "", re.M))


def spickzettel(kuerzel=""):
    """Mit ganzem Diktat (rg) wie in der Übung: zuerst die Sätze des Handbuchs, dann die Sprachbefehle."""
    zeilen = [tuple(x) for x in nb.regeln().get("spickzettel_sprache") or []]
    if nb.gd is None or not nb.gd.an(kuerzel, uebung=False):
        return zeilen
    vorn = [(z["sagen"], z["spick"]) for seite in (nb.regeln().get("handbuch") or {}).get("seiten") or []
            for teil in (seite if isinstance(seite, list) else [seite]) for z in teil.get("zeilen") or [] if z.get("spick")]
    return vorn + [z for z in zeilen if z[0] not in [v[0] for v in vorn]]


def tooltip(z):
    """Name, Wirkung, Sprachbefehl, SpeechMike-Taste (Georg: jedes Zeichen mit sichtbarer Beschreibung)."""
    return (f"{z.get('name', '')}\n{z.get('wirkung', '')}\nSprache: {z.get('sprache', '')}\nTaste: {z.get('taste', '')}"
            + (f"\n(folgt mit {z['folgt']})" if z.get("folgt") else ""))


def leisten_text(ereignis, saetze=0, titel_cursor=""):
    """Leisten-Klick = derselbe Sprachbefehl als Ereignis-Text (ein Weg für Klick und Sprache). None = nicht anwendbar."""
    return {"unauffaellig": "Rest unauffällig." if saetze > 0 else "Alles unauffällig.",
            "nicht_durchgefuehrt": f"{titel_cursor} nicht durchgeführt." if titel_cursor else None,
            "seite_wechseln": "Seite wechseln.",
            "sono_weg": "Die Sonographie bitte streichen.",  # kaiscribe-brust-regeln-0101-n1 (Georg 01.01.2027)
            "rueckgaengig": "Rückgängig.",
            "senf_alle": "Vorschlag übernehmen.",
            "neu_ordnen": "Befund neu ordnen.",             # kaiscribe-ganzes-diktat-n1
            "senf_einarbeiten": "Vorschlag einarbeiten.",  # kaiscribe-vorschlag-einarbeiten-n1 (Georg 25.12.2026)
            "pruef_weg": "Prüfzeile weg.",                 # kaiscribe-senf-korrigieren-pruefzeile-n1
            "unveraendert": "Unverändert zur Voruntersuchung."}.get(ereignis)


_TITEL = re.compile(r"^##\s+(.+)$")
_KEIN_TITEL = re.compile(r"^(befund|ergebnis|nebenbefunde?):?$", re.I)


def titel_am_cursor(text, pos):
    """Titel (## …) des Abschnitts, in dem pos liegt ("" = keiner / Ergebnis am Schluss)."""
    vor = (text or "")[:max(0, int(pos or 0))].split("\n")
    for z in reversed(vor):
        s = z.strip()
        if re.match(r"^##\s*ergebnis:?$", s, re.I):
            return ""
        m = _TITEL.match(s)
        if m and not _KEIN_TITEL.match(m.group(1).strip()):
            return m.group(1).strip()
    return ""


def marke_aus(text, von, bis):
    """Markierung beim Record festhalten (§5): {alt, nr, von, bis} – nr = die wievielte gleiche Stelle. None = keine."""
    text = text or ""
    if not (bis > von) or von < 0 or bis > len(text):
        return None
    alt = text[von:bis]
    if not alt.strip():
        return None
    nr, i = 0, text.find(alt)
    while 0 <= i < von:
        nr += 1
        i = text.find(alt, i + 1)
    return {"alt": alt, "nr": nr, "von": von, "bis": bis}


def ereignis_aus(text, marke=None, ton=None):
    """Diktat-Abschnitt (bzw. Leisten-Befehl) → Ereignis; mit Markierung → „ersetzen“ (überdiktieren)."""
    ev = ({"art": "ersetzen", "alt": marke["alt"], "nr": marke.get("nr", 0), "text": text} if marke
          else {"art": "diktat", "text": text})
    if ton:
        ev.update(ton)
    return ev


def status_text(aufnahme, pause, offen, eol_vorgemerkt):
    """Statuszeile §1: „● Aufnahme“ / „⟳ wird eingearbeitet (n)“ / „EOL vorgemerkt“ / „✓ fertig“."""
    if eol_vorgemerkt:
        return f"⟳ wird eingearbeitet ({max(1, offen)}) · EOL vorgemerkt"
    if offen > 0:
        return f"⟳ wird eingearbeitet ({offen})"
    if aufnahme:
        return "❚❚ Pause – alles eingearbeitet" if pause else "● Aufnahme"
    return "✓ fertig"


# ───────────────────────────── Sitzung je Fall ─────────────────────────────
BESCHREIBUNG_SYSTEM = "Du bist ein radiologischer Schreibassistent. Antworte nur mit JSON."   # ≡ nurBefund.ts


class Sitzung:
    """Nur-Befund-Stand eines Falls (≡ App.tsx nbFallStart/nbRechnen/nbZuruecksetzen). Keine Oberfläche, kein Modell."""

    def __init__(self, intern, templates, cas=None, ibl_saetze=(), ziel=None, senf=None, vorbefund=None,
                 leistungen=None, kuerzel="", nr="", bild=None, bestand=None, neu=None, texte=None, alter=None, geschlecht=None,
                 birads=None):
        self.intern, self.templates, self.cas = intern, templates, cas
        self.ibl_saetze = list(ibl_saetze or [])
        self.ziel_start = ziel if ziel in nb.ZIELE else None
        self.senf, self.vorbefund, self.leistungen = senf, vorbefund, list(leistungen or [])
        self.kuerzel, self.nr = str(kuerzel or "").lower(), str(nr or "")
        self.bild = bild             # seite-aus-plaza-bild-n1: Senf-Ablage mit Seitenmarkern (auch solange der Senf läuft)
        self.ereignisse, self.basis = [], ""
        self.letzter = None          # zuletzt von KaiScribe gesetzter Text (≠ Feld → von Hand geändert)
        self.stand = None
        self.hermes, self.hermes_hinweise = [], []      # kaiscribe-notiz-hermes-n1: [{"id", "text", "e"}], nur Anzeige
        self.hermes_neu, self.vorschau_da = [], False    # noch nicht abgelegt; Live-Vorschau steht im Feld
        self.offen = 0
        self.eol = nb.EolVormerkung()
        self.marke = None
        self.fertig_gemerkt = False
        self.ziel = self.ziel_start or nb.ZIEL_VIDIERLISTE
        self.ziel_dienst = self.ziel_start   # zuletzt vom Stand gemeldetes Ziel („zur Korrektur“ diktiert)
        self.antworten = {}          # diagnose-beschreibung-n1: KI-Antworten (Diagnose → Beschreibung) dieses Falls
        self.ki_offen = 0            # … laufende KI-Aufrufe (EOL wartet wie auf einen offenen Abschnitt)
        # kaiscribe-nachdiktat-vidierliste-n1: vorhandener Befund (cas_auftrag.mit_bestand) + Gerüst aus allen Leistungen
        # {intern, cas, ibl_saetze, leistungen}; None = Weg wie bisher
        self.bestand, self.neu = bestand, neu
        # kaiscribe-ganzes-diktat-ordi-n1: ganzes Diktat (ganzes_diktat.ordi) → dieselben Regeln wie in der Übung, seit
        # ordi-gleichstand-n1 auch bei Mammo/Mamma-Sono/DEXA (ohne KI, das entscheidet nur_befund). Gilt für den ganzen
        # Fall (der Schalter wird nur beim Öffnen gelesen).
        self.ganz = bool(nb.gd is not None and nb.gd.an(self.kuerzel, uebung=False))
        self.alter = alter if isinstance(alter, (int, float)) and not isinstance(alter, bool) else None
        self.geschlecht = str(geschlecht) if geschlecht else None      # beides nur, wenn die Brücke es mitschickt
        self.birads = birads if self.ganz else None                    # Merkmal-Katalog (birads_laden)
        self.cursor = None           # {text, pos, letzter}: Cursor beim Start des Nachdiktats (cursor_festhalten)
        self.texte = texte           # Wortlautliste + Hörfehler (texte_laden); None = ohne eigene Wortlaute
        self.hand = []               # von Hand eingefügte Sätze (handsatz_bleibt)
        self.rueck_text = None       # von Strg+Z zurückgeholter KaiScribe-Stand (keine Handänderung)
        self._lock = threading.RLock()
        self._laufend = {}           # Prompt, der gerade beim Modell ist → (Event, Beginn)
        self._ki_lauf, self.ki_bis = None, None
        self.gilt = lambda: True     # Oberfläche: False = Fall geschlossen → keine weiteren Aufrufe
        self.nachgeholt = None       # Ereignisse, für die ein liegen gebliebener Lauf schon nachgeholt wurde

    @contextlib.contextmanager
    def ort(self):
        """Regeln dieses Falls gelten (Rechnen, Nummerieren). Ohne ganzes Diktat: nichts – Weg wie bisher."""
        if not self.ganz:
            yield
            return
        import befund_texte as bt   # noqa: PLC0415
        m1 = nb.gd.ORDI.set(self.kuerzel)
        m2 = bt.QUELLE.set(self.texte or bt.leer(self.kuerzel))
        m3 = nb.HANDSAETZE.set(tuple(self.hand))
        m4, m5 = nb.GERUEST.set(""), nb.HANDTEXT.set("")
        try:
            yield
        finally:
            nb.HANDTEXT.reset(m5)
            nb.GERUEST.reset(m4)
            nb.HANDSAETZE.reset(m3)
            bt.QUELLE.reset(m2)
            nb.gd.ORDI.reset(m1)

    def rechnen(self, ereignisse, basis=None):
        if not self.ganz:
            return self._rechnen(ereignisse, basis)
        import befund_texte as bt   # noqa: PLC0415
        hinweise = []
        with self.ort():
            if self.bestand is not None:          # Vorarbeit nur fürs Gerüst (nachdiktat.rendern ruft sie je Teil auf)
                leist = (self.neu or {}).get("leistungen") or self.leistungen

                def vb(evs):
                    evs, h = nb.texte_vorarbeit(evs, leist, self.senf)
                    hinweise.extend(h)
                    return evs
                st = self._rechnen(ereignisse, basis, vorbereiten=vb)
            else:
                evs, h = nb.texte_vorarbeit([dict(e) for e in ereignisse], self.leistungen, self.senf)
                hinweise.extend(h)
                st = self._rechnen(evs, basis)
        dazu = [h for h in dict.fromkeys(hinweise) if h not in (st.hinweise or [])]
        if dazu:
            st.hinweise = list(st.hinweise or []) + dazu
        return st

    def _rechnen(self, ereignisse, basis=None, **kw):
        if self.bestand is not None:
            import nachdiktat as nd   # noqa: PLC0415
            offen = {"intern": self.intern, "cas": self.cas, "ibl_saetze": self.ibl_saetze,
                     "leistungen": self.leistungen} if self.bestand.get("offen") else None
            return nd.rendern(self.bestand, list(ereignisse), self.templates, basis=self.basis if basis is None else basis,
                              kuerzel=self.kuerzel, offen=offen, neu=self.neu, ziel_start=self.ziel_start, senf=self.senf,
                              vorbefund=self.vorbefund, antworten=self.antworten, bild=self.bild,
                              **({"alter": self.alter, "geschlecht": self.geschlecht} if self.ganz else {}), **kw)
        basis = self.basis if basis is None else basis
        if self.ganz:                                 # genau der Aufruf der Übung (befund_kette._nb_fassung)
            hand = bool(basis.strip())
            basis = nb.ohne_punktrest(basis) if hand else ""
            nb.GERUEST.set(self.intern or "")         # gilt bis zum Ende von ort()
            nb.HANDTEXT.set(basis)
            return nb.fall_rendern(nb.intern_aus_text(basis) if hand else self.intern, list(ereignisse), self.templates, self.cas,
                                   [] if hand else self.ibl_saetze, ziel_start=self.ziel_start, senf=self.senf,
                                   vorbefund=self.vorbefund, leistungen=self.leistungen, antworten=self.antworten,
                                   kuerzel=self.kuerzel, bild=self.bild, alter=self.alter, geschlecht=self.geschlecht,
                                   birads=self.birads, **({"hand": True} if hand else {}))
        return nb.fall_rendern(self.intern, list(ereignisse), self.templates, self.cas, self.ibl_saetze,
                               basis=basis, ziel_start=self.ziel_start,
                               senf=self.senf, vorbefund=self.vorbefund, leistungen=self.leistungen,
                               antworten=self.antworten, kuerzel=self.kuerzel, bild=self.bild)

    def beschreiben(self, st, modell):
        """diagnose-beschreibung-n1 (≡ nurBefund.ts nbBeschreiben): fehlende Antworten holen (modell(prompt, system) →
        Text, wirft bei „ohne KI“) und neu rechnen. Läuft im Hintergrund-Faden; gibt den neuen Stand zurück (oder st)."""
        if self.ganz:
            return self._beschreiben_ganz(st, modell)
        for _r in range(4 if any(p.get("ganz") for p in st.prompts or []) else 2):   # ganzes Diktat + eine Reparatur
            offen = [p for p in (st.prompts or []) if p["id"] not in self.antworten]
            if not offen:
                break
            for p in offen:
                try:
                    self.antworten[p["id"]] = (modell(p["prompt"], BESCHREIBUNG_SYSTEM, p) if p.get("ganz")
                                               else modell(p["prompt"], BESCHREIBUNG_SYSTEM))
                except Exception as e:   # noqa: BLE001 – ohne KI: Hinweisleiste, Befund bleibt wie eingearbeitet
                    self.antworten[p["id"]] = {"ohne_ki": type(e).__name__[:40], **({"ganz": True} if p.get("ganz") else {})}
            st = self.rechnen(self.ereignisse)
        return st

    # ── ganzes Diktat: Antworten nebeneinander holen (≡ nurBefund.ts NbGanz.lauf) ──
    def _beschreiben_ganz(self, st, modell, pausen=None):
        """→ fertiger Stand oder None (inzwischen weiter diktiert / Fall zu: der jüngere Lauf übernimmt; was schon da ist
        oder gerade kommt, verwendet er mit)."""
        evs = self.ereignisse

        def alt():
            return self.ereignisse is not evs or not self.gilt()
        for _r in range(6):
            offen = [p for p in (st.prompts or []) if p["id"] not in self.antworten]
            if not offen or alt():
                break
            faeden = [threading.Thread(target=self._holen, args=(p, modell, alt, pausen), daemon=True) for p in offen]
            for f in faeden:
                f.start()
            for f in faeden:
                f.join()
            if alt():
                return None
            st = self.rechnen(evs)
        return None if alt() else st

    def _holen(self, p, modell, alt, pausen=None):
        """Eine Antwort; ist derselbe Prompt schon unterwegs (z. B. nach „Fertig“), wird auf ihn gewartet."""
        while not alt():
            with self._lock:
                if p["id"] in self.antworten:
                    return
                da = self._laufend.get(p["id"])
                if da is None:
                    da = self._laufend[p["id"]] = (threading.Event(), time.monotonic())
                    break
            da[0].wait(1.0)
        else:
            return
        a = None
        pausen = PAUSEN if pausen is None else pausen
        try:
            for n in range(len(pausen) + 1):
                try:
                    a = schnellster(lambda: modell(p["prompt"], BESCHREIBUNG_SYSTEM, p))
                    break
                except Exception as e:   # noqa: BLE001
                    if n >= len(pausen) or n + 1 >= _versuche(e):
                        a = {"ohne_ki": type(e).__name__[:40], **({"ganz": True} if p.get("ganz") else {})}
                        break
                bis = time.monotonic() + pausen[n]
                while time.monotonic() < bis and not alt():
                    time.sleep(0.05)
                if alt():
                    return
        finally:
            with self._lock:
                if a is not None:
                    self.antworten[p["id"]] = a
                self._laufend.pop(p["id"], None)
            da[0].set()

    def ki_beginnt(self, st):
        """Hintergrund-Lauf beginnt → Marke dafür. Frist (ganzes_diktat.ordi_frist_s) läuft ab dem ersten Aufruf für diese
        Prompts: „Fertig“ gleich danach verlängert sie nicht."""
        self.ki_offen += 1
        lauf = object()
        jetzt = time.monotonic()
        with self._lock:
            seit = [self._laufend[p["id"]][1] for p in st.prompts or [] if p["id"] in self._laufend]
        self._ki_lauf = lauf
        self.ki_bis = min(seit + [jetzt]) + nb.gd.ordi_frist() if self.ganz else None
        return lauf

    def ki_fertig(self, lauf):
        self.ki_offen = max(0, self.ki_offen - 1)
        if self._ki_lauf is lauf:
            self._ki_lauf = None

    def ki_laeuft(self):
        """Wird für den jetzigen Stand gerade noch gerechnet?"""
        return self._ki_lauf is not None if self.ganz else bool(self.ki_offen)

    def ki_wartet(self, feld=None):
        """Muss EOL noch auf die KI warten? Ohne ganzes Diktat wie bisher (bis der Aufruf zurück ist); mit ganzem Diktat
        höchstens bis zur Frist und nie, wenn der Befund inzwischen von Hand geändert ist."""
        if not self.ganz:
            return bool(self.ki_offen)
        return self._ki_lauf is not None and time.monotonic() < (self.ki_bis or 0) and not (feld is not None and self.hand_geaendert(feld))

    def ganz_pruefen(self):
        """Prüfzeilen des ganzen Diktats für EOL (Schreibraum): KI-Antwort fehlt noch, KI-Ausfall, nicht sicher eingeordnet."""
        g = getattr(self.stand, "ganzes_diktat", None) or {}
        if g.get("weg") == "wartet":
            return [nb.gd.HINWEIS_WARTET] if self.ganz else []
        return list(g.get("pruefen") or [])

    def abgabe_pruefen(self, feld, birads_an=True):
        """Notizen für den Schreibraum wie bei der Abgabe in der Übung (sp_abgabe): offene Widersprüche, Normalsatz neben
        Auffälligkeit (nur mit Knopf BI-RADS ein), klärende Punkte. Der Text bleibt, nichts hält auf."""
        if not self.ganz:
            return []
        gleich = not self.hand_geaendert(feld)
        out = [str(x) for x in getattr(self.stand, "klaeren", None) or []] if gleich else []
        with self.ort():
            if nb.ws is not None and nb.ws.an(self.kuerzel):
                out += nb.ws.abgabe_pruefen(nb.intern_aus_text(feld), nb.gd._teile)
        b = getattr(self.stand, "birads", None) or {}
        if b and birads_an:
            if not gleich:
                b = getattr(self.rechnen(birads_mitnehmen(self.stand), basis=feld), "birads", None) or {}
            out += list(b.get("pruef") or [])
        return list(dict.fromkeys(out))

    def ganz_status(self):
        """Statuszeile zum ganzen Diktat ("" = nichts zu sagen)."""
        if not self.ganz:
            return ""
        weg = (getattr(self.stand, "ganzes_diktat", None) or {}).get("weg")
        if self.ki_laeuft():
            return "⟳ Befund wird noch geordnet …" + ("" if time.monotonic() < (self.ki_bis or 0) else " – EOL geht schon")
        return {"neu": "✓ Befund geordnet", "repariert": "✓ Befund geordnet", "ohne_ki": "⚠ KI nicht erreichbar – ⟲ Neu ordnen",
                "wartet": "⚠ Befund noch nicht geordnet – ⟲ Neu ordnen", "alt": "⚠ Befund nicht sicher geordnet – bitte prüfen"}.get(weg, "")

    def beschreibung_uebernehmen(self, st, ereignisse, feld):
        """Neuer Stand nach dem KI-Schritt nur, wenn inzwischen nichts passiert ist (gleiche Ereignisse, Feld unverändert)."""
        if ereignisse is not self.ereignisse or self.hand_geaendert(feld):
            return None
        self.stand, self.letzter = st, st.text
        return st

    def start(self):
        """Fall geöffnet: Gerüst gerendert (Marken grau), keine Ereignisse."""
        self.ereignisse, self.basis = [], ""
        self.hand, self.rueck_text, self.cursor = [], None, None
        st = self.rechnen([])
        self.stand, self.letzter = st, st.text
        return st

    def vorbefund_nachtragen(self, vb, intern_neu=None, feld=None):
        """kaiscribe-rh58-mammo-vb-fehlt-n1 (RH58/RH74 18.12.2026): Die Brücke schreibt den Kontext (Vorbefund) Sekunden
        NACH den Leistungen – die Sitzung startete dann ohne Vorbefund („kein Vorbefund übernommen“, „unverändert“ →
        „Keine Voruntersuchung vorhanden“). Vorbefund jetzt merken (gilt für alle Untersuchungsarten, jedes weitere
        Ereignis rechnet damit), intern_neu = mit Vorbefund neu gebautes Gerüst (Mammo §14) ersetzt das alte, solange
        nicht von Hand geändert. → neuer Stand fürs Feld, oder None (nichts zu zeigen / Feld von Hand geändert)."""
        if not isinstance(vb, dict) or not str(vb.get("text") or "").strip() or self.vorbefund:
            return None
        self.vorbefund = vb
        hand = feld is not None and self.hand_geaendert(feld)
        neu_intern = bool(intern_neu) and intern_neu != self.intern and not self.basis and not hand
        if neu_intern:
            self.intern = intern_neu
        if hand or (not neu_intern and not self.ereignisse):
            return None
        st = self.rechnen(self.ereignisse)
        self.stand, self.letzter = st, st.text
        return st

    def hand_geaendert(self, feld):
        return self.letzter is not None and feld != self.letzter

    def ereignis(self, ev, feld):
        """Ein Ereignis einarbeiten. feld = jetziger Text im Befundfeld (von Hand geändert → neue Grundlage)."""
        c = self.cursor if self.ganz and ev.get("art") == "diktat" else None
        if c is not None and self.hand_geaendert(feld):      # während des Sprechens von Hand geändert: Stelle neu suchen
            c = cursor_aus(feld, c, self.letzter)
        if c is not None and self._im_bestand() and c["text"] == c["letzter"]:      # Vidierliste: Kette bleibt (Rückgängig je Schritt)
            ev = dict(ev, art="cursor", pos=c["pos"], gesehen=c["text"])
        elif c is not None:                     # Grundlage = genau der Text, in dem der Cursor stand (zusatzdiktat-n1)
            self.hand = handsaetze([c["letzter"], self.rueck_text], c["text"], self.hand)
            self.basis, self.ereignisse = c["text"], self.nach_hand()
            ev = dict(ev, art="cursor", pos=c["pos"], gesehen=c["text"])
        elif self.hand_geaendert(feld):
            if self.ganz:                       # #969: eingefügter Normalsatz bleibt beim nächsten Diktat stehen
                self.hand = handsaetze([self.letzter, self.rueck_text], feld, self.hand)
            self.basis, self.ereignisse = feld, self.nach_hand()
        ev = klass_ergaenzen(self.ereignisse, ev)
        # kaiscribe-ganzes-diktat-n1: KI war nicht erreichbar → beim nächsten Diktat/„Neu ordnen“ wieder versuchen
        with self._lock:
            self.antworten = {k: a for k, a in self.antworten.items() if not (isinstance(a, dict) and a.get("ganz"))}
        if feld and ev.get("art") != "cursor" and "punkt" in str(ev.get("text") or "").lower():
            ev = dict(ev, gesehen=feld)         # „Streiche Punkt 3“: der Punkt, den der Arzt gerade sieht
        evs = self.ereignisse + [ev]
        st = self.rechnen(evs)
        self.ereignisse, self.stand, self.letzter = evs, st, st.text
        if ev.get("art") == "ersetzen":
            self.marke = None
        if ev.get("art") == "cursor":           # der nächste Abschnitt schließt dort an, wo dieser aufgehört hat
            pos = (getattr(st, "cursor", None) or {}).get("pos")
            self.cursor = {"text": st.text, "pos": pos, "letzter": st.text} if isinstance(pos, int) else None
        return st

    # ── kaiscribe-zusatzdiktat-n1: Nachdiktat am Cursor (≡ App.tsx nbCursorFesthalten) ──
    def _im_bestand(self):
        """Steht der bestehende Befund aus der Vidierliste im Feld (nicht „Befund neu“)?"""
        i = getattr(self.stand, "nachdiktat", None) or {}
        return bool(i.get("aktiv")) and not i.get("neu")

    def cursor_festhalten(self, pos, feld):
        """Record/Weiter: Cursor im Befund als Ziel merken – nur, wenn die Regeln es können und schon etwas diktiert oder
        geändert ist (im frischen Gerüst wird normal diktiert). pos None = kein Cursor. → gemerkt? Im Befund aus der Vidierliste
        gilt der Cursor sofort (nachdiktat-cursor-n1), nach „Befund neu“ wieder erst ab dem ersten Diktat."""
        st = self.stand
        ok = (self.ganz and pos is not None and (getattr(st, "cursor", None) or {}).get("an") and (feld or "").strip()
              and (self._im_bestand() or self.basis or self.hand_geaendert(feld)
                   or (st.saetze if getattr(st, "nachdiktat", None) else self.ereignisse)))
        self.cursor = {"text": feld, "pos": int(pos), "letzter": self.letzter if self.letzter is not None else feld} if ok else None
        return self.cursor is not None

    def cursor_angezeigt(self, feld):
        """Ein neuer Stand steht im Feld (KI fertig, Nummern gesetzt): dieselbe Stelle darin suchen."""
        if self.cursor is not None:
            self.cursor = cursor_aus(feld, self.cursor, feld)

    def nach_hand(self):
        """Feld von Hand geändert → neue Ereignisliste; galt „Befund neu“, bleibt es dabei (nachdiktat.rendern)."""
        nd = getattr(self.stand, "nachdiktat", None) or {}
        return ([{"art": "nd_neu"}] if nd.get("neu") else []) + (klass_mitnehmen(self.stand) + birads_mitnehmen(self.stand) if self.ganz else [])

    def hermes_trennen(self, text, vorlaeufig=False):
        """„Notiz an Hermes: …“ vor dem Einarbeiten heraus (notiz_hermes.trennen); aus → Text unverändert."""
        with self.ort():
            an = nh.an(self.kuerzel)
        return nh.trennen(text, vorlaeufig) if an else {"rest": text, "notizen": [], "hinweise": [], "leer": False}

    def vorschau(self, text, feld):
        """§2 laufender Abschnitt als Vorschau (nicht gemerkt). None = jetzt keine Vorschau (Feld von Hand geändert)."""
        if self.hand_geaendert(feld) or self.offen > 0 or not (text or "").strip():
            return None
        c = self.cursor if not self.marke else None
        if c is not None:
            if self.ki_laeuft():                # Befund wird noch geordnet: keine Vorschau an einer alten Stelle
                return None
            if self._im_bestand() and c["text"] == c["letzter"]:
                return self.rechnen(self.ereignisse + [{"art": "cursor", "text": text, "pos": c["pos"], "gesehen": c["text"]}])
            nd = getattr(self.stand, "nachdiktat", None) or {}
            return self.rechnen(([{"art": "nd_neu"}] if nd.get("neu") else [])
                                + [{"art": "cursor", "text": text, "pos": c["pos"], "gesehen": c["text"]}], basis=c["text"])
        return self.rechnen(self.ereignisse + [ereignis_aus(text, self.marke)])

    def zuruecksetzen(self):
        """⋯ → Reset: Gerüst des Falls, alle Ereignisse weg."""
        self.letzter = None
        return self.start()

    def ziel_aus_stand(self, st):
        """„zur Korrektur“ / „direkt vidieren“ diktiert → neues Ziel (immer als Einstellung merken) bzw. None."""
        if st.ziel and st.ziel != self.ziel_dienst:
            self.ziel_dienst = st.ziel
            if st.ziel != self.ziel:
                self.ziel = st.ziel
                return st.ziel
        return None

    def ziel_umschalten(self):
        self.ziel = nb.ZIEL_SCHREIBRAUM if self.ziel == nb.ZIEL_VIDIERLISTE else nb.ZIEL_VIDIERLISTE
        self.ziel_start = self.ziel_dienst = self.ziel
        return self.ziel

    def fertig_neu(self, st):
        """„Fertig“ diktiert → EOL vormerken (einmal je Fall)."""
        if st.fertig and not self.fertig_gemerkt:
            self.fertig_gemerkt = True
            self.eol.vorgemerkt = True
            return True
        return False


def marken(st, text):
    """Tk-Bereiche je Marke (Vorrang wie nbMarken: rot > gekoppelt > diktiert > standard > grau) → {tag: [(a, e)]}.
    Bereiche, die nicht in text passen (Feld inzwischen anders), fallen weg."""
    out = {}
    belegt = []
    for tag, liste in (("nb_rot", st.rot), ("nb_gekoppelt", st.gekoppelt), ("nb_diktiert", st.diktiert),
                       ("nb_standard", getattr(st, "standard", []) or []), ("nb_grau", st.grau)):
        for x in liste or []:
            try:
                a, e = int(x[0]), int(x[1])
            except (TypeError, ValueError, IndexError):
                continue
            if not (0 <= a < e <= len(text)) or any(a < e2 and a2 < e for a2, e2 in belegt):
                continue
            belegt.append((a, e))
            out.setdefault(tag, []).append((a, e))
    return out
