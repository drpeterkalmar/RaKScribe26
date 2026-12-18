"""§9 Tagesliste „alter Wortlaut → Standard“ auch aus der Ordi (kaiscribe-besprochenes-bauen-n3, Georg 12.12.2026: „am Ende
des Tages schickst du uns eine Liste“).

Die Übung sammelt jede Vorbefund-Standardisierung („Unverändert zur Voruntersuchung“ → nur_befund.standardisieren) je Tag
in <basis>/teil_b/<JJJJ-MM-TT>.json (uebung_dienst.teil_b_sammeln). Die EXE macht dasselbe – im SELBEN Format, damit
tools/uebung/tagesliste_vorbefund.py beide zu EINER Abendliste zusammenführt:
  X:\\KaiScribe\\Daten\\tagesliste\\<JJJJ-MM-TT>_<RECHNER>.json   (je Befund-PC eine Datei; Praxis-Netzlaufwerk, wie die Lauf-Dateien; fehlt X:, nichts)
  {"standard": {"<alt> → <neu>": {"alt", "neu", "faelle": [Fall-Kennung, …]}}, "quelle": "ordi"}
Ohne Patientendaten: nur der Wortlaut (maskiert wie für die KI: Namen, Nummern, Adressen, E-Mail, Datumsangaben ersetzt;
was danach noch nach Personendaten aussieht – Ziffernfolge ≥ 5, „@“, bekannter Name –, wird gar nicht geschrieben) und eine
Fall-Kennung „ordi/<kürzel>/<8 Zeichen Prüfsumme>“ (Prüfsumme aus Auftragsnummer + Tag – zählt Fälle, verrät keine Nummer).
Schalter: nur_befund_regeln.json → tagesliste_ordi.kuerzel (rg an, kp aus). Nichts Neues am Befund-PC: die Datei liegt
neben den Lauf-Dateien, gelesen wird sie von der Automaten-VM (vm_uebung.py tagesliste).
Die eine Stelle für das Format ist eintragen() – der Übungsdienst nimmt dieselbe Funktion.
"""
from __future__ import annotations

import datetime as _dt
import hashlib
import json
import os
import re

ORDNER_STANDARD = "X:\\KaiScribe\\Daten\\tagesliste"
_ERSATZ = {"P": "[Name]", "N": "[Nr.]", "A": "[Adresse]", "E": "[E-Mail]", "D": "[Datum]"}
_MAX = 400          # Zeichen je Wortlaut (ein Vorbefund-Satz, kein ganzer Brief)


def an(kuerzel):
    """Sammeln für dieses Kürzel? nur_befund_regeln.json → tagesliste_ordi.kuerzel (rg an, kp aus)."""
    k = str(kuerzel or "").strip().lower()
    if not k:
        return False
    try:
        import nur_befund as _nb   # noqa: PLC0415
        liste = (_nb.regeln().get("tagesliste_ordi") or {}).get("kuerzel") or []
    except Exception:              # noqa: BLE001 — ältere Fassung/ohne Regeldatei: aus
        return False
    return k in [str(x).strip().lower() for x in liste]


def kennung(kuerzel, nr, datum):
    """Fall-Kennung ohne Auftragsnummer: ordi/<kürzel>/<Prüfsumme>."""
    h = hashlib.sha256(f"{nr}|{datum}".encode("utf-8")).hexdigest()[:8]
    return f"ordi/{str(kuerzel or '?').strip().lower()}/{h}"


def maskieren(text, namen=()):
    """Wortlaut → maskierter Wortlaut oder None (nicht sicher genug → gar nicht aufnehmen)."""
    import ki_maske   # noqa: PLC0415
    t = re.sub(r"\s+", " ", str(text or "")).strip()
    if not t or len(t) > _MAX:
        return None
    try:
        m = ki_maske.Maske(namen)
        t = m.maskieren(t)
    except Exception:  # noqa: BLE001 — MaskeUnsicher u. a.: lieber weglassen
        return None
    t = ki_maske._PLATZHALTER.sub(lambda mm: _ERSATZ.get(mm.group(1), "[…]"), t)
    if unsicher(t, namen):
        return None
    return t


def unsicher(text, namen=()):
    """Unabhängige Nachprüfung: Ziffernfolge ≥ 5, „@“, bekannter Name → True."""
    import ki_maske   # noqa: PLC0415
    t = str(text or "")
    if re.search(r"\d{5,}|(?<!\d)\d{1,2}\.\d{1,2}\.\d{2,4}(?!\d)", t):
        return True
    if "@" in t:
        return True
    for v in ki_maske._namen_varianten(namen):
        if re.search(r"(?<!\w)" + re.escape(v) + r"(?!\w)", t, flags=re.IGNORECASE):
            return True
    return False


def eintragen(d, fall, standardisiert):
    """Die eine Stelle für das Format (Übung + Ordi): [[alt, neu], …] des Falls in d["standard"] einreihen (je Paar
    die Fall-Kennung einmal). → Zahl neuer Fall-Einträge."""
    st = d.setdefault("standard", {})
    n = 0
    for x in standardisiert or []:
        if not isinstance(x, (list, tuple)) or len(x) != 2:
            continue
        a, neu = str(x[0] or "").strip(), str(x[1] or "").strip()
        if not a:
            continue
        e = st.setdefault(f"{a} → {neu}", {"alt": a, "neu": neu, "faelle": []})
        if fall not in e["faelle"]:
            e["faelle"].append(fall)
            n += 1
    return n


def _lesen(p):
    try:
        with open(p, encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def datei_name(datum, rechner=""):
    """<JJJJ-MM-TT>.json bzw. <JJJJ-MM-TT>_<RECHNER>.json – je Befund-PC eine Datei (kein gleichzeitiges Schreiben)."""
    r = re.sub(r"[^\w-]", "", str(rechner or ""))[:40]
    return f"{datum}_{r}.json" if r else f"{datum}.json"


def sammeln(ordner, kuerzel, nr, standardisiert, namen=(), heute=None, rechner=""):
    """EXE: Standardisierungen eines Falls in <ordner>/<heute>_<RECHNER>.json (maskiert). → Pfad oder None (aus/nichts/kein
    Laufwerk). Wirft nur bei echten Schreibfehlern."""
    if not ordner or str(ordner).strip().lower() in ("aus", "0", "nein", "off") or not an(kuerzel):
        return None
    paare = []
    for x in standardisiert or []:
        if not isinstance(x, (list, tuple)) or len(x) != 2:
            continue
        a, n = maskieren(x[0], namen), maskieren(x[1], namen)
        if a and n is not None:
            paare.append([a, n])
    if not paare:
        return None
    import cas_auftrag as _cas   # noqa: PLC0415 — gleiche Laufwerks-Prüfung wie die Lauf-Dateien
    if not _cas._laufwerk_da(ordner):
        return None
    datum = (heute or _dt.date.today()).isoformat()
    os.makedirs(ordner, exist_ok=True)
    p = os.path.join(ordner, datei_name(datum, rechner))
    d = _lesen(p)
    d["quelle"] = "ordi"
    if not eintragen(d, kennung(kuerzel, nr, datum), paare):
        return p
    tmp = f"{p}.{os.getpid()}.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    os.replace(tmp, p)
    return p
