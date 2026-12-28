#!/usr/bin/env python3
r"""Wortlautliste per Diktat durchgehen (kaiscribe-wortlaut-training-n1, Georg 20.12.2026) – Mac-Seite.

Georg: „ein kleines Übungsprogramm, wo man unsere Wortlautliste mittels Diktat übt, damit du dir diese merken kannst“ –
Nachtrag 1: „an die Wortlautliste anpassen, die wir schon haben … direkt aufs Wort tippen und dann diktieren … Nur Klicks
und Diktieren.“ Der Reiter selbst ist ein eigenständiges Modul des Übungsdienstes (tools/uebung/wortlaut_modul.py +
web_app/wortlaut.html); dieses Werkzeug baut die Liste und holt die Ergebnisse zurück.

  python3 tools/wortlaut/training.py liste [--aus sheet_roh.json]   Sheet → tools/uebung/wortlaut_liste.json (ohne
                                                                     Original-Varianten/Beispiele, ohne Mammo/DEXA)
  python3 tools/wortlaut/training.py beispiele                      Beispielsätze der vorhandenen Liste neu (ohne Sheet)
  python3 tools/wortlaut/training.py holen [--aus DIR]              VM: <basis>\wortlaut\*.json → Arbeitsordner (nur Wortlaut)
  python3 tools/wortlaut/training.py blatt                          bestätigte Zeilen → Sheet (NEUE Spalten „Georg bestätigt“,
                                                                     „Georg-Wortlaut“; Bestehendes wird nie überschrieben)
  python3 tools/wortlaut/training.py regeln [--bis JJJJMMTT]        bestätigte Zeilen → Satz-Bibliothek (art „georg“) +
                                                                     Soll-Fälle + Regel-Register (Repo, danach Gates + Commit)
  python3 tools/wortlaut/training.py stt                            STT-Lernen: Fachwörter der Zeilen, die die Spracherkennung
                                                                     anders gehört hat → Kandidaten (Datei, kein Automatismus)
  python3 tools/wortlaut/training.py nacht                          holen + blatt + stt + Kurzstand (stdout), legt bei neuen
                                                                     Bestätigungen den Einspiel-Auftrag an (--ohne-auftrag: nicht)

Arbeitsordner (nur Wortlaut, keine Patientendaten): WL_TRAINING (Standard ~/cj/work/wortlaut-training).
Sheet lesen/schreiben mit der Hermes-venv (google_api); `liste --aus` und alles andere laufen mit jedem python3.
"""
from __future__ import annotations

import datetime as dt
import difflib
import hashlib
import json
import os
import re
import subprocess
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HIER))
UEBUNG = os.path.join(REPO, "tools", "uebung")
LISTE = os.path.join(UEBUNG, "wortlaut_liste.json")
SHEET_ID = "1dR4O_cGMOJHkn_o-xInH4fVa_YTbqxPiYofa8lX-fXE"
ARBEIT = os.environ.get("WL_TRAINING", os.path.expanduser("~/cj/work/wortlaut-training"))
HERMES_PY = os.path.expanduser("~/.hermes/hermes-agent/venv/bin/python")

OHNE = {"Erklärung", "Mammo", "DEXA"}           # Nachtrag 1 Punkt 5: Mammo/DEXA ausblenden (Wortlaut-Auto nie Mammo/DEXA)
OHNE_REGION = {"Mammo", "DEXA"}
OHNE_ZEILE = {("abdomen", "coxarthrose")}        # Georg 28.12.2026: Arthrose gehört nicht zum Abdomen
SPALTE_DATUM = "Georg bestätigt"
SPALTE_WORTLAUT = "Georg-Wortlaut"

# ── Untersuchung je Blatt/Struktur (CAS-Leistung im Brücken-Format wie die Soll-Fälle) ────────────────────────────────
def _l(kurz, text, vorlage, modalitaet="Röntgen", seite=None):
    return {"kurz": kurz, "text": text, "appc": "", "modalitaet": modalitaet, "seite": seite, "vorlage": vorlage,
            "ohne_vorlage": False, "bekannt": True}


LEISTUNGEN = {
    "abd": _l("abd", "Abdomen", "sonografie_abdomen_komplett", "Sonographie"),
    "usabdm": _l("usabdm", "Sonografie Abdomen (männlich)", "sonografie_abdomen_maennlich", "Sono"),
    "usabdf": _l("usabdf", "Sonografie Abdomen (weiblich)", "sonografie_abdomen_weiblich", "Sono"),
    "thorax": _l("thorax", "Thorax 2 Ebenen", "thorax_in_2_ebenen"),
    "lws": _l("lws", "LWS 2 Ebenen", "lendenwirbelsäule_in_2_ebenen"),
    "hws": _l("hws", "HWS 2 Ebenen", "halswirbelsäule_in_2_ebenen"),
    "bws": _l("bws", "BWS 2 Ebenen", "brustwirbelsäule_in_2_ebenen"),
    "gws": _l("gws", "Wirbelsäule gesamt", "wirbelsäule_gesamt"),
    "becken": _l("becken", "Beckenübersicht stehend", "beckenübersicht_stehend"),
    "sig": _l("sig", "ISG", "iliosakralgelenke_a-p"),
    "hüb": _l("hüb", "Hüfte rechts", "hüftgelenk_in_2_ebenen", seite="rechts"),
    "knie": _l("knie", "Kniegelenk rechts", "kniegelenk_in_2_ebenen", seite="rechts"),
    "fuss": _l("fuss", "Fuß rechts", "fuß_in_2_ebenen", seite="rechts"),
    "osg": _l("osg", "Sprunggelenk rechts", "sprunggelenk_in_2_ebenen", seite="rechts"),
    "hand": _l("hand", "Hand rechts", "hand_in_2_ebenen", seite="rechts"),
    "hgl": _l("hgl", "Handgelenk rechts", "handgelenk_in_2_ebenen", seite="rechts"),
    "schultr": _l("schultr", "Schultergelenk rechts", "schultergelenk_in_2_ebenen", seite="rechts"),
    "soschr": _l("soschr", "Sonographie Schulter re.", "sonografie_schultergelenk", "Sono", "rechts"),
    "dupl": _l("dupl", "Duplex Halsgefäße", "sonografie_halsgefaesse", "Sonographie"),
    "fdbv": _l("fdbv", "Farbcodierte Duplexsonographie der Beinvenen", "sonografie_beinvenen", "Sono", "rechts"),
    "ussd": _l("ussd", "Sonographie der Schilddrüse", "sonografie_schilddrüse", "Sono"),
    "ushals": _l("ushals", "Sonographie der Halsweichteile", "sonografie_halsweichteile", "Sono"),
    "nnh": _l("nnh", "Nasennebenhöhlen", "nasennebenhöhlen"),
    "zahn": _l("zahn", "Orthopantomogramm des Kiefer- und Gesichtsschädels",
               "orthopantomogramm_des_kiefer-_und_gesichtsschädels"),
    "schg": _l("schg", "Schädel Gesicht", "allgemein"),
    "usnerv": _l("usnerv", "Hochaufl. Nervenultraschall", "sonografie_nerv_allgemein", "Sono"),
    "uex1": _l("uex1", "Untere Extremit.steh.Ganzaufn.1", "ganzbeinaufnahme_im_stand"),
    "ellb": _l("ellb", "Ellbogengelenk in 2 Ebenen", "ellbogengelenk_in_2_ebenen"),
    "usbewapp": _l("usbewapp", "Sono Bewegungsapparat", "sonografie_allgemein", "Sono"),
    "phlebo": _l("phlebo", "Phlebographie bds.", "aszendierende_pressphlebographie_beider_beine", seite="beidseits"),
    "video": _l("video", "Video Ösoph. Halsorgane Larynx", "videokinematographie_schluckakt"),
}

# Blatt → Standard-Leistung; (Blatt, Struktur-Muster) → abweichende Leistung (erste passende gilt)
BLATT_LEISTUNG = {
    "Hüfte/Becken": "becken", "LWS": "lws", "Knie": "knie", "Fuß": "fuss", "Abdomen": "abd", "Thorax": "thorax",
    "HWS": "hws", "Hand": "hand", "Schulter": "schultr", "Gefäß-Duplex": "dupl", "BWS": "bws", "Weichteil-Sono": "usbewapp",
    "Schilddrüse/Hals": "ushals", "Schädel/Gesicht": "schg", "Wirbelsäule gesamt": "gws", "Nerven-Sono": "usnerv",
    "Ganzbein": "uex1", "Ellbogen/Unterarm": "ellb", "Sonstige": "usbewapp", "Knochenalter": "hand", "Phlebo": "phlebo",
    "Schluckakt": "video",
}
STRUKTUR_LEISTUNG = [
    ("Hüfte/Becken", r"\bISG\b|iliosakral|sakroiliakal", "sig"),
    ("Hüfte/Becken", r"hüft|femurhals|caput|acetabul", "hüb"),
    ("Fuß", r"sprunggelenk|syndesmose|talus", "osg"),
    ("Hand", r"radiocarpal|radioulnar|tfcc|\bulna\b", "hgl"),
    ("Schulter", r"sehne|bursa|rotatoren|labrum", "soschr"),
    ("Gefäß-Duplex", r"unterschenkel|knie|bein", "fdbv"),
    ("Schilddrüse/Hals", r"schilddrüse", "ussd"),
    ("Schädel/Gesicht", r"zähne|zahn|implantat|alveolar|kiefer", "zahn"),
    ("Schädel/Gesicht", r"sinus|nasensept|nnh", "nnh"),
    ("Abdomen", r"prostata", "usabdm"),
    ("Abdomen", r"uterus|adnex", "usabdf"),
]


def leistung_fuer(region, struktur):
    for b, muster, k in STRUKTUR_LEISTUNG:
        if b == region and re.search(muster, struktur or "", re.I):
            return k
    return BLATT_LEISTUNG.get(region, "usbewapp")


def schluessel(region, struktur, befund):
    """Zeilen-Schlüssel: dieselbe Gruppe in Kurzliste/„Automatisch übernommen“/Regionsblatt = EINE Zeile (einmal grün)."""
    b = re.sub(r"\s*\(verneint\)\s*$", "", befund or "").strip()
    return "|".join(x.strip().lower() for x in (region or "", struktur or "", b))


def _zelle(z, i):
    return str(z[i]).strip() if i is not None and i < len(z) else ""


def beispiele_setzen(zeilen):
    """Je Zeile ein fertiger, sprechbarer Satz („Sag z. B. …“, kaiscribe-wortlaut-antippen-n1)."""
    sys.path.insert(0, HIER)
    import beispiele as B  # noqa: PLC0415
    for z in zeilen:
        z["sag"] = B.beispiel(z)
    return zeilen


def liste_schreiben(li):
    with open(LISTE, "w", encoding="utf-8") as f:
        json.dump(li, f, ensure_ascii=False, indent=0)
        f.write("\n")


def cmd_beispiele(a):
    with open(LISTE, encoding="utf-8") as f:
        li = json.load(f)
    for b in li["blaetter"]:
        beispiele_setzen(b["zeilen"])
    liste_schreiben(li)
    print("WORTLAUT BEISPIELE", sum(len(b["zeilen"]) for b in li["blaetter"]))
    return 0


def zusatz_zeilen(alt=None):
    """Zeilen, die Georg selbst bestellt hat und die nicht im Sheet stehen (zusatz) – bleiben beim Neubau der Liste erhalten."""
    if alt is None:
        with open(LISTE, encoding="utf-8") as f:
            alt = json.load(f)
    return {b["name"]: [z for z in b["zeilen"] if z.get("zusatz")] for b in alt.get("blaetter") or []}


def liste_bauen(werte, meta=None):
    """Sheet-Werte {Blatt: [[Kopf…], [Zeile…]]} → Liste für den Reiter. Blätter in der Sheet-Reihenfolge, ohne Erklärung/
    Mammo/DEXA; Spalten der Original-Varianten/Beispiele (maskierte Originalsätze) fallen weg (keine Patientennähe)."""
    reihen = [b for b in werte if b not in OHNE]
    if meta:
        idx = {x["properties"]["title"]: x["properties"]["index"] for x in meta.get("sheets") or []}
        reihen.sort(key=lambda b: idx.get(b, 999))
    blaetter = []
    for b in reihen:
        v = werte.get(b) or []
        if not v:
            continue
        kopf = [str(h).strip() for h in v[0]]
        sp = {h: i for i, h in enumerate(kopf)}
        zeilen = []
        for zi, z in enumerate(v[1:], start=2):
            if not any(str(x).strip() for x in z):
                continue
            if b == "Wörter":
                region = _zelle(z, sp.get("Region"))
                if region in OHNE_REGION:
                    continue
                wort = _zelle(z, sp.get("Wort"))
                if not wort:
                    continue
                zeilen.append({"z": zi, "nr": _zelle(z, sp.get("Nr")), "region": region, "befund": wort,
                               "art": _zelle(z, sp.get("Art")), "beschreibung": _zelle(z, sp.get("übliche Schreibweise")) or wort,
                               "ergebnis": "", "n": _zelle(z, sp.get("in Befunden")), "wort": True,
                               "key": "w|" + wort.lower(), "l": leistung_fuer(region, "")})
                continue
            region = _zelle(z, sp.get("Region")) or b
            if region in OHNE_REGION:
                continue
            struktur = _zelle(z, sp.get("Struktur"))
            befund = _zelle(z, sp.get("Befund"))
            if not befund or (region.lower(), befund.lower()) in OHNE_ZEILE:
                continue
            beschr = _zelle(z, sp.get("Vorschlag Beschreibung")) or _zelle(z, sp.get("Standard-Beschreibung"))
            erg = _zelle(z, sp.get("Vorschlag Ergebnis")) or _zelle(z, sp.get("Ergebnis (gekoppelt)"))
            zeilen.append({"z": zi, "nr": _zelle(z, sp.get("Nr")) or _zelle(z, sp.get("Satz-Nr")), "region": region,
                           "struktur": struktur, "befund": befund, "grad": _zelle(z, sp.get("Grad/Seite")),
                           "beschreibung": beschr, "ergebnis": erg,
                           "n": _zelle(z, sp.get("Häufigkeit")),
                           "schwierig": _zelle(z, sp.get("Hinweis (KI)")).startswith("⚠"),
                           "key": schluessel(region, struktur, befund), "l": leistung_fuer(region, struktur)})
        if zeilen:
            da = {z["key"] for z in zeilen}
            zeilen += [dict(z, nr=str(len(zeilen) + i)) for i, z in enumerate(zusatz_zeilen().get(b) or [], 1) if z["key"] not in da]
            blaetter.append({"name": b, "zeilen": beispiele_setzen(zeilen)})
    return {"_doc": "Wortlautliste für den Reiter „Wortlautliste“ der KaiScribe-Übung (kaiscribe-wortlaut-training-n1). "
                    "Aus dem Sheet „KaiScribe Wortlaut-Liste 12/2025–12/2026“ (nur Wortlaut-Vorschläge, ohne Original-"
                    "Varianten/Beispiele, ohne Mammo/DEXA). Neu: python3 tools/wortlaut/training.py liste.",
            "sheet": SHEET_ID, "stand": dt.date.today().isoformat(), "leistungen": LEISTUNGEN, "blaetter": blaetter}


def sheet_lesen():
    """Alle Blätter des Sheets (Hermes-venv) → (werte, meta)."""
    code = ("import sys,os,json;sys.path.insert(0,os.path.expanduser('~/.hermes/skills/productivity/google-workspace/scripts'));"
            "import google_api as G;s=G.build_service('sheets','v4');"
            f"m=s.spreadsheets().get(spreadsheetId='{SHEET_ID}',fields='sheets(properties(sheetId,title,index))').execute();"
            "t=[x['properties']['title'] for x in m['sheets']];"
            f"r=s.spreadsheets().values().batchGet(spreadsheetId='{SHEET_ID}',ranges=[\"'\"+x+\"'\" for x in t]).execute();"
            "print(json.dumps({'meta':m,'werte':{a:b.get('values',[]) for a,b in zip(t,r['valueRanges'])}},ensure_ascii=False))")
    r = subprocess.run([HERMES_PY, "-W", "ignore", "-c", code], capture_output=True, text=True, timeout=180)
    if r.returncode:
        raise SystemExit("WORTLAUT FEHLER Sheet lesen: " + r.stderr[-400:])
    d = json.loads(r.stdout)
    return d["werte"], d["meta"]


def cmd_liste(a):
    if "--aus" in a:
        d = json.load(open(a[a.index("--aus") + 1], encoding="utf-8"))
        werte, meta = d["werte"], d.get("meta")
    else:
        werte, meta = sheet_lesen()
    li = liste_bauen(werte, meta)
    liste_schreiben(li)
    n = sum(len(b["zeilen"]) for b in li["blaetter"])
    print(f"WORTLAUT LISTE blaetter={len(li['blaetter'])} zeilen={n} schluessel={len({z['key'] for b in li['blaetter'] for z in b['zeilen']})}")
    return 0


# ── Ergebnisse holen (VM) ─────────────────────────────────────────────────────────────────────────────────────────
def stand_laden(ordner=None):
    """Alle Ergebnis-Dateien (je Kürzel) → {kuerzel: {key: eintrag}} (nur der letzte Stand je Zeile)."""
    ordner = ordner or os.path.join(ARBEIT, "stand")
    aus = {}
    try:
        namen = sorted(os.listdir(ordner))
    except OSError:
        return aus
    for n in namen:
        m = re.match(r"^([a-z]{2})\.json$", n)
        if not m:
            continue
        try:
            d = json.load(open(os.path.join(ordner, n), encoding="utf-8"))
        except (OSError, ValueError):
            continue
        aus[m.group(1)] = d.get("zeilen") or {}
    return aus


def cmd_holen(a):
    ziel = os.path.join(ARBEIT, "stand")
    os.makedirs(ziel, exist_ok=True)
    if "--aus" in a:                    # Test/Handweg: Ordner mit <kürzel>.json
        q = a[a.index("--aus") + 1]
        for n in os.listdir(q):
            if re.match(r"^[a-z]{2}\.json$", n):
                with open(os.path.join(q, n), encoding="utf-8") as f, open(os.path.join(ziel, n), "w", encoding="utf-8") as g:
                    g.write(f.read())
        print("WORTLAUT HOLEN aus", q)
        return 0
    sys.path.insert(0, UEBUNG)
    import vm_uebung as V  # noqa: PLC0415
    ok = V.wortlaut_holen(ziel)
    print("WORTLAUT HOLEN", "ok" if ok else "FEHLER")
    return 0 if ok else 1


# ── Sheet zurückschreiben ────────────────────────────────────────────────────────────────────────────────────────
def _datum(zeit):
    try:
        return dt.datetime.fromisoformat(str(zeit)[:19]).strftime("%d.%m.%Y")
    except ValueError:
        return str(zeit)[:10]


def wortlaut_zelle(e):
    teile = []
    if e.get("diktat"):
        teile.append("Diktat: " + e["diktat"])
    if e.get("beschreibung"):
        teile.append("Beschreibung: " + e["beschreibung"])
    if e.get("ergebnis"):
        teile.append("Ergebnis: " + e["ergebnis"])
    return "\n".join(teile)


def blatt_aenderungen(werte, stand, kuerzel="rg"):
    """Sheet-Werte + bestätigte Zeilen → [(Blatt, A1-Bereich, [[Wert]])]: nur die zwei neuen Spalten (rechts angehängt,
    falls noch nicht da) – nie eine bestehende Zelle einer anderen Spalte. Eigene Spalten werden mit dem neuesten Stand
    gefüllt (letztes Diktat gilt)."""
    best = {k: e for k, e in (stand.get(kuerzel) or {}).items() if e.get("bestaetigt")}
    aend = []
    for b, v in werte.items():
        if b in OHNE or not v:
            continue
        kopf = [str(h).strip() for h in v[0]]
        sp = {h: i for i, h in enumerate(kopf)}
        neu_kopf = []
        breite = max(len(z) for z in v)
        if SPALTE_DATUM not in sp:
            sp[SPALTE_DATUM] = max(breite, len(kopf))
            neu_kopf.append((sp[SPALTE_DATUM], SPALTE_DATUM))
        if SPALTE_WORTLAUT not in sp:
            sp[SPALTE_WORTLAUT] = max(breite, len(kopf)) + (1 if neu_kopf else 0)
            neu_kopf.append((sp[SPALTE_WORTLAUT], SPALTE_WORTLAUT))
        zellen = []
        for zi, z in enumerate(v[1:], start=2):
            if b == "Wörter":
                key = "w|" + _zelle(z, sp.get("Wort")).lower()
            else:
                key = schluessel(_zelle(z, sp.get("Region")) or b, _zelle(z, sp.get("Struktur")), _zelle(z, sp.get("Befund")))
            e = best.get(key)
            if not e:
                continue
            for spalte, wert in ((SPALTE_DATUM, _datum(e.get("zeit"))), (SPALTE_WORTLAUT, wortlaut_zelle(e))):
                i = sp[spalte]
                if _zelle(z, i) != wert:
                    zellen.append((zi, i, wert))
        if not zellen:
            continue                     # Kopf erst, wenn es etwas einzutragen gibt
        for i, h in neu_kopf:
            aend.append((b, f"'{b}'!{_a1(i)}1", [[h]]))
        for zi, i, wert in zellen:
            aend.append((b, f"'{b}'!{_a1(i)}{zi}", [[wert]]))
    return aend


def _a1(i):
    s = ""
    i += 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s


def cmd_blatt(a):
    stand = stand_laden()
    if not any(any(e.get("bestaetigt") for e in z.values()) for z in stand.values()):
        print("WORTLAUT BLATT nichts bestätigt")
        return 0
    werte, _m = sheet_lesen()
    aend = []
    for k in sorted(stand):
        aend += blatt_aenderungen(werte, stand, k) if k == "rg" else []
    if not aend:
        print("WORTLAUT BLATT aktuell")
        return 0
    daten = [{"range": r, "values": w} for _b, r, w in aend]
    code = ("import sys,os,json;sys.path.insert(0,os.path.expanduser('~/.hermes/skills/productivity/google-workspace/scripts'));"
            "import google_api as G;s=G.build_service('sheets','v4');d=json.load(sys.stdin);"
            f"s.spreadsheets().values().batchUpdate(spreadsheetId='{SHEET_ID}',body={{'valueInputOption':'RAW','data':d}}).execute();"
            "print('ok')")
    r = subprocess.run([HERMES_PY, "-W", "ignore", "-c", code], input=json.dumps(daten, ensure_ascii=False),
                       capture_output=True, text=True, timeout=180)
    if r.returncode:
        print("WORTLAUT BLATT FEHLER", r.stderr[-300:])
        return 1
    print(f"WORTLAUT BLATT zellen={len(daten)}")
    return 0


# ── STT-Lernen ───────────────────────────────────────────────────────────────────────────────────────────────────
_WORT = re.compile(r"[A-Za-zÄÖÜäöüß][\wÄÖÜäöüß-]{5,}")


def stt_kandidaten(stand):
    """Fachwörter der Zeile (Befund + Vorschlag), die in einem Diktat-Versuch NICHT wörtlich, aber ähnlich gehört wurden
    → [(gehört, richtig, Anzahl)]. Nur Kandidaten (Korrekturliste/Phrasen entscheidet der Einspiel-Auftrag)."""
    zaehl = {}
    for _k, zeilen in stand.items():
        for e in zeilen.values():
            ziel = {w.lower(): w for w in _WORT.findall(" ".join([e.get("befund") or "", e.get("vorschlag") or "",
                                                                     e.get("diktat") or ""]))}
            for v in e.get("versuche") or []:
                roh = v.get("roh") or ""
                gehoert = [w for w in _WORT.findall(roh)]
                gl = {w.lower() for w in gehoert}
                for zl, z in ziel.items():
                    if zl in gl:
                        continue
                    best = difflib.get_close_matches(zl, [w.lower() for w in gehoert], n=1, cutoff=0.72)
                    if best and best[0] not in ziel:
                        h = next(w for w in gehoert if w.lower() == best[0])
                        zaehl[(h, z)] = zaehl.get((h, z), 0) + 1
    return sorted(((h, z, n) for (h, z), n in zaehl.items()), key=lambda x: (-x[2], x[1]))


def cmd_stt(a):
    k = stt_kandidaten(stand_laden())
    os.makedirs(ARBEIT, exist_ok=True)
    p = os.path.join(ARBEIT, "stt_kandidaten.json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump([{"gehoert": h, "richtig": z, "n": n} for h, z, n in k], f, ensure_ascii=False, indent=1)
    print(f"WORTLAUT STT kandidaten={len(k)} datei={p}")
    return 0


# ── Regeln (Repo) ────────────────────────────────────────────────────────────────────────────────────────────────
def regel_eintraege(stand, liste=None, bis=None, offen=None):
    """kaiscribe-wortlaut-frei-n1: Zeilen mit unbekanntem Wort oder verschiedenem Grad/Seite in Beschreibung und Ergebnis werden nicht
    übernommen – sie kommen nach offen [(kuerzel, key, [Hinweise])]. Bestätigte Zeilen (rg + kp) → Einträge für die Satz-Bibliothek (art „georg“). Je Kürzel+Zeile der letzte Stand."""
    liste = liste or json.load(open(LISTE, encoding="utf-8"))
    zeilen = {z["key"]: z for b in liste["blaetter"] for z in b["zeilen"]}
    aus = []
    for k in sorted(stand):
        for key, e in sorted(stand[k].items()):
            if not e.get("bestaetigt") or key.startswith("w|") or not (e.get("diktat") or "").strip():
                continue
            if bis and str(e.get("zeit") or "")[:10].replace("-", "") > bis:
                continue
            z = zeilen.get(key) or {}
            if z.get("region") in OHNE_REGION:
                continue
            if _fehlt(z, e.get("diktat")) and not (e.get("wahl") or e.get("saetze")):
                continue                     # ohne Grad/Seite diktiert = „nochmal“, noch keine Regel (wortlaut-antippen-n1)
            h = _unstimmig(e)
            if h:
                if offen is not None:
                    offen.append((k, key, h))
                continue
            aus.append({"kuerzel": k, "key": key, "zeile": z, "e": e})
    return aus


def _unstimmig(e):
    sys.path.insert(0, UEBUNG)
    import wortlaut_hoeren as WH  # noqa: PLC0415
    return WH.unstimmig(e, os.path.join(REPO, "source_code"))


def offen_melden(offen):
    """Bestätigt, aber noch keine Regel: je Zeile der Grund (steht auch im Einspiel-Auftrag)."""
    for k, key, h in offen:
        print(f"WORTLAUT NICHT_UEBERNOMMEN {k} {key}: {'; '.join(h)}")


def _fehlt(z, diktat):
    sys.path.insert(0, UEBUNG)
    import wortlaut_modul as WM  # noqa: PLC0415
    return WM.fehlt(z, diktat)


def georg_name(k):
    return {"rg": "Georg", "kp": "Peter"}.get(k, k)


def cmd_regeln(a):
    sys.path.insert(0, HIER)
    import training_regeln as TR  # noqa: PLC0415
    bis = a[a.index("--bis") + 1] if "--bis" in a else None
    nicht = []
    neu = TR.uebernehmen(regel_eintraege(stand_laden(), bis=bis, offen=nicht))
    offen_melden(nicht)
    print(f"WORTLAUT REGELN neu={neu['neu']} geaendert={neu['geaendert']} soll={neu['soll']} ohne_soll={neu['ohne_soll']}")
    return 0


def kurzstand(stand, seit=None):
    """Zahlen für den Abend-Kurzstand: je Kürzel bestätigt gesamt / seit <Datum>, davon mit Korrektur (mehrere Versuche)."""
    aus = {}
    for k, zeilen in stand.items():
        best = [e for e in zeilen.values() if e.get("bestaetigt")]
        neu = [e for e in best if not seit or str(e.get("zeit") or "")[:10] >= seit]
        aus[k] = {"bestaetigt": len(best), "neu": len(neu),
                  "korrigiert": sum(1 for e in neu if len(e.get("versuche") or []) > 1)}
    return aus


def cmd_nacht(a):
    rc = cmd_holen([])
    if rc:
        return rc
    stand = stand_laden()
    heute = dt.date.today().isoformat()
    ks = kurzstand(stand, heute)
    cmd_blatt([])
    cmd_stt([])
    zeile = " · ".join(f"{k}: {v['neu']} heute bestätigt ({v['korrigiert']} neu diktiert), gesamt {v['bestaetigt']}"
                       for k, v in sorted(ks.items())) or "noch nichts geübt"
    print("WORTLAUT KURZSTAND " + zeile)
    marke = os.path.join(ARBEIT, "uebernommen.json")
    try:
        alt = json.load(open(marke, encoding="utf-8"))
    except (OSError, ValueError):
        alt = {}
    nicht = []
    offen = [r for r in regel_eintraege(stand, offen=nicht) if alt.get(r["kuerzel"] + "|" + r["key"]) != _fp(r["e"])]
    print(f"WORTLAUT OFFEN {len(offen)}")
    offen_melden(nicht)
    if offen and "--ohne-auftrag" not in a:
        auftrag_anlegen(len(offen))
    return 0


def _fp(e):
    return hashlib.sha256(json.dumps([e.get("diktat"), e.get("text"), e.get("zeit")], ensure_ascii=False)
                          .encode("utf-8")).hexdigest()[:16]


def marke_setzen(eintraege):
    marke = os.path.join(ARBEIT, "uebernommen.json")
    try:
        alt = json.load(open(marke, encoding="utf-8"))
    except (OSError, ValueError):
        alt = {}
    for r in eintraege:
        alt[r["kuerzel"] + "|" + r["key"]] = _fp(r["e"])
    os.makedirs(ARBEIT, exist_ok=True)
    with open(marke, "w", encoding="utf-8") as f:
        json.dump(alt, f, ensure_ascii=False, indent=0)


def auftrag_anlegen(n):
    """Einspiel-Auftrag für die Queue (einmal je Tag): bestätigte Zeilen → Regeln + Soll-Fälle → Gates → Release/Tausch."""
    tag = dt.date.today().strftime("%Y%m%d")
    name = f"kaiscribe-wortlaut-training-einspielen-{tag}"
    p = os.path.join(ARBEIT, f"auftrag_{tag}.angelegt")
    if os.path.exists(p):
        print("WORTLAUT AUFTRAG schon angelegt", name)
        return
    brief = os.path.expanduser(f"~/.hermes/claude-jobs/briefs/{name}.md")
    text = f"""# Wortlaut-Training einspielen ({tag}, automatisch aus dem Nachtlauf)
{n} neu bestätigte Zeilen der Wortlautliste (Reiter „Wortlautliste“ der KaiScribe-Übung).
1. `python3 tools/wortlaut/training.py holen` und `python3 tools/wortlaut/training.py regeln` (Satz-Bibliothek art „georg“ +
   Soll-Fälle + Regel-Register `wortlaut-training-georg`).
2. Tests/Gates wie immer (tests/offline, soll_faelle.py, Satz-Bibliothek-Test, Paritäts-Gate); rot → die betroffene Zeile
   NICHT übernehmen (Hinweis im Bericht), Rest einspielen.
3. Commit, zusammenführen, nächster Release + Tausch wie üblich (Gates grün → einspielen), Übung auffrischen.
4. `python3 tools/wortlaut/training.py marke` nach dem Push; Kurzstand (bestätigt/korrigiert) in den Abschluss.
STT-Kandidaten (`~/cj/work/wortlaut-training/stt_kandidaten.json`) nur übernehmen, wenn ≥ 2× gleich verhört.
VERBOTEN: CAS-DB schreiben, C-MOVE/C-GET/C-STORE, Klicks an Befund-PCs.
"""
    try:
        with open(brief, "w", encoding="utf-8") as f:
            f.write(text)
        r = subprocess.run([sys.executable, os.path.expanduser("~/.hermes/scripts/claude_job.py"), "submit", "--name", name,
                            "--dir", os.path.expanduser("~/dev/RaKScribe26"), "--lane", "light",
                            "--prompt", f"Lies und erledige den Brief {brief}."], capture_output=True, text=True, timeout=120)
        ok = r.returncode == 0
    except (OSError, subprocess.SubprocessError):
        ok = False
    if ok:
        open(p, "w").close()
    print("WORTLAUT AUFTRAG", name, "angelegt" if ok else "NICHT angelegt")


def cmd_marke(a):
    marke_setzen(regel_eintraege(stand_laden()))
    print("WORTLAUT MARKE gesetzt")
    return 0


def main(a):
    befehle = {"liste": cmd_liste, "beispiele": cmd_beispiele, "holen": cmd_holen, "blatt": cmd_blatt, "regeln": cmd_regeln, "stt": cmd_stt,
               "nacht": cmd_nacht, "marke": cmd_marke}
    if not a or a[0] not in befehle:
        print(__doc__)
        return 2
    return befehle[a[0]](a[1:])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
