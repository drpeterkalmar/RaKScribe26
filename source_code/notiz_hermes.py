"""„Notiz an Hermes: …“ beim Diktieren (kaiscribe-notiz-hermes-n1, Georg Riegler 01.01.2027 „ja beides so bauen.“).

Der Arzt hat in der Ordination keine Zeit für Nachrichten: was er beim Diktieren „an Hermes“ sagt, kommt nie in den Befund und
liegt abends für die Auswertung bereit (kaiscribe-lernen-abend-n1 liest es). EINE Rechnung für Ordi (RaKScribe._nb_abschnitt_fertig)
und Übung (uebung_dienst /api/notiz): trennen() läuft VOR dem Einarbeiten, der Befund sieht die Notiz gar nicht – eine
reine Notiz ist kein Ereignis, Befund, Markierung und Cursor bleiben unberührt.

Erkennung (nur am Satzanfang):
- sicher:   „Notiz an Hermes/Hermi/Hermann …“ → bis zum Ende dieser Aufnahme (Pause/Stopp) bzw. bis „Notiz Ende“.
- unsicher: ähnlicher Name („Notiz an Herms…“), mitten im Satz, nur „An Hermes“ → alles bleibt im Befund + Hinweis.
Andere „Notiz …“ = Notiz fürs Sekretariat wie bisher.

Ablage, je Notiz EINE Datei (kein gemeinsames Schreiben, nichts geht bei zwei PCs verloren):
  Ordi   X:\\KaiScribe\\Daten\\notizen_hermes\\<JJJJ-MM-TT>\\<HHMMSS>_<kürzel>_<id>.json
  Übung  <Übungsordner>\\notizen_hermes\\<JJJJ-MM-TT>\\<HHMMSS>_<kürzel>_<id>.json
  {"schema": 1, "id", "zeit" (Ortszeit ISO, Sekunden), "kuerzel", "ort": "ordi"|"uebung", "rechner", "version",
   "fall" (Ordi: Auftragsnummer, Übung: Fall-Id), "falltag" (nur Übung: Tag des Falls), "untersuchung": [Name, …],
   "notiz", "befund" (KaiScribe-Text zu diesem Zeitpunkt), "zurueckgeholt": null | Zeit („doch in den Befund“ gedrückt)}
Ordi: erst lokal (Puffer), dann nach X:; Netz weg → bleibt im Puffer und wird nachgereicht. Die Dateien enthalten Befundtext:
nie ins Repo, nie in Protokolle oder Chats. Schalter: nur_befund_regeln.json → notiz_hermes (rg Übung + Ordi, kp aus).
"""
from __future__ import annotations

import datetime as _dt
import difflib
import json
import os
import re
import threading
import uuid

SCHALTER = "notiz_hermes"
_PUFFER = threading.Lock()          # Puffer schreiben (Oberfläche) ↔ prüfen und löschen (Hintergrund)
ORDNER_STANDARD = "X:\\KaiScribe\\Daten\\notizen_hermes"
HINWEIS = "„{x}“ – als Notiz an Hermes gemeint? Nicht sicher erkannt, der Satz steht im Befund"

_ANFANG = r"(?:^|(?<=[.!?:;\n])|(?<=\bPunkt)|(?<=\bAbsatz)|(?<=\bZeile))[\s,–-]*"
_WORT = r"(?:eine\s+)?(?:Notiz(?:en)?|Notitz|Notis)[,:]?\s+(?:an|am|für)\s+(?:den\s+|die\s+|unseren\s+)?"
# verhörte Formen, die nichts anderes heißen können als der Name
_NAME = (r"(?:H?[eä]rr?m(?:es|ess?|eß|és|e|é|i|ie|y|is|iss|as|us|s|ann|an|anns|anne|ens|en)|Herr\s+M[eä](?:s|ss|ß)|Her\s?mes|Hermes\W?s)")
_START = re.compile(_ANFANG + r"(" + _WORT + _NAME + r")(?![\wäöüß-])\s*(?:(?:Doppelpunkt|Komma)\b|[,;.:–-])*\s*(?:Doppelpunkt\b[\s:,.]*)?", re.I)
_ENDE = re.compile(r"[\s,;–-]*\b(?:Notiz[\s,.:]*(?:zu\s+)?Ende|Notizende|Ende\s+(?:der\s+)?Notiz|Notiz\s+(?:beenden|beendet|fertig|stopp?))\b[\s:,;.!–-]*(?:(?:Punkt|Doppelpunkt)\b[\s.:,]*)?", re.I)
_AEHNLICH = re.compile(r"\b(?:Notiz(?:en)?|Notitz|Notis)[,:]?\s+(?:an|am|für)\s+(?:den\s+|die\s+|unseren\s+)?([A-Za-zÄÖÜäöüéß]+)", re.I)
_NUR_NAME = re.compile(_ANFANG + r"(an\s+(?:Hermes|Hermi|Hermie|Hermy))(?![\wäöüß-])", re.I)
_ANGEFANGEN = re.compile(_ANFANG + r"(?:eine\s+)?(?:Notiz(?:en)?|Notitz|Notis)[,:]?(?:\s+(?:an|am|für)(?:\s+H[\wäöüé]*)?)?\s*$", re.I)


def an(kuerzel, uebung=None):
    """Übung: uebung = angemeldetes Kürzel. Ordi: nur in der Sitzung mit den Regeln der Übung (nb_sitzung.Sitzung.ort)."""
    import nur_befund as nb   # noqa: PLC0415
    return nb.funktion_an(SCHALTER, kuerzel, uebung=uebung)


def _aehnlich(wort):
    w = str(wort or "").lower()
    return w not in ("herr", "herrn", "her") and any(difflib.SequenceMatcher(None, w, n).ratio() >= 0.66 for n in ("hermes", "hermi", "hermann"))


def trennen(text, vorlaeufig=False):
    """Abschnitt einer Aufnahme → {"rest": Befundteil, "notizen": [Text, …], "hinweise": [Text, …], "leer": Auslöser ohne Text}.
    vorlaeufig = Live-Vorschau: ein gerade erst begonnenes „Notiz an …“ am Schluss wird auch weggelassen. Ohne Auslöser kommt der
    Text zeichengleich zurück."""
    t = str(text or "")
    befund, notizen, leer, pos = [], [], False, 0
    while True:
        m = _START.search(t, pos)
        if m is None:
            break
        befund.append(t[pos:m.start()])
        e = _ENDE.search(t, m.end())
        n = t[m.end():e.start() if e else len(t)].strip(" \t\n,;:–-")
        if re.search(r"\w", n):
            notizen.append(" ".join(n.split()))
        else:
            leer = True
        pos = e.end() if e else len(t)
    getrennt = bool(befund)
    befund.append(t[pos:])
    rest = " ".join(x.strip() for x in befund if x.strip()) if getrennt else t
    hinweise = []
    if not vorlaeufig:
        for m in _AEHNLICH.finditer(rest):
            if _aehnlich(m.group(1)):
                hinweise.append(HINWEIS.format(x=" ".join(m.group(0).split())))
        for m in _NUR_NAME.finditer(rest):
            hinweise.append(HINWEIS.format(x=" ".join(m.group(1).split())))
        if hinweise:             # am Satzanfang nähme der Befehl „Notiz …“ (Sekretariat) den Satz aus dem Befund → das Wort davor weg
            rest = re.sub(r"(" + _ANFANG + r")(?:eine\s+)?(?:Notiz(?:en)?|Notitz|Notis)[,:]?\s+(an|am|für)(?=\s+(?:den\s+|die\s+|unseren\s+)?([A-Za-zÄÖÜäöüéß]+))",
                          lambda m: m.group(1) + m.group(2).capitalize() if _aehnlich(m.group(3)) else m.group(0), rest, flags=re.I)
    else:
        rest = _ANGEFANGEN.sub("", rest)
    return {"rest": rest, "notizen": notizen, "hinweise": list(dict.fromkeys(hinweise)), "leer": leer and not notizen}


def kennung():
    return uuid.uuid4().hex[:12]


def eintrag(notiz, kuerzel, ort, fall, befund, untersuchung=(), version="", rechner="", falltag="", jetzt=None, id_=""):
    """Eine Notiz im Ablageformat (siehe oben)."""
    e = {"schema": 1, "id": id_ or kennung(), "zeit": (jetzt or _dt.datetime.now()).isoformat(timespec="seconds"),
         "kuerzel": str(kuerzel or "").strip().lower(), "ort": ort, "rechner": str(rechner or ""), "version": str(version or ""),
         "fall": str(fall or ""), "untersuchung": [str(x) for x in untersuchung or () if x], "notiz": str(notiz or ""),
         "befund": str(befund or ""), "zurueckgeholt": None}
    if falltag:
        e["falltag"] = str(falltag)
    return e


def datei(e):
    """Ort unter dem Ablageordner: <Tag>/<HHMMSS>_<kürzel>_<id>.json (nur aus geprüften Zeichen)."""
    z = _dt.datetime.fromisoformat(e["zeit"])
    sauber = [re.sub(r"[^0-9a-z]", "", str(e[k]).lower())[:32] or "x" for k in ("kuerzel", "id")]
    return os.path.join(z.strftime("%Y-%m-%d"), f"{z:%H%M%S}_{sauber[0]}_{sauber[1]}.json")


def schreiben(ordner, e):
    """Atomar ablegen. Gleiche Notiz noch einmal → dieselbe Datei. → Pfad"""
    p = os.path.join(ordner, datei(e))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    tmp = f"{p}.{os.getpid()}.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(e, f, ensure_ascii=False, indent=1)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, p)
    return p


def lesen(ordner, tag):
    """Alle Notizen eines Tages (JJJJ-MM-TT), nach Zeit – für die Abendauswertung. Kaputte Dateien werden übersprungen."""
    out, d = [], os.path.join(ordner, str(tag))
    for n in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if n.endswith(".json"):
            try:
                with open(os.path.join(d, n), encoding="utf-8") as f:
                    e = json.load(f)
                if isinstance(e, dict) and e.get("notiz"):
                    out.append(e)
            except (OSError, ValueError):
                continue
    return sorted(out, key=lambda e: str(e.get("zeit") or ""))


def puffern(puffer, e):
    """Ordi: Notiz sofort auf die eigene Platte (nachreichen() bringt sie nach X:). → Pfad"""
    with _PUFFER:
        return schreiben(puffer, e)


def offen(puffer):
    """Liegt noch etwas im lokalen Puffer?"""
    return any(n.endswith(".json") for _w, _d, namen in os.walk(puffer) for n in namen)


def nachreichen(puffer, ordner, da=None):
    """Ordi: alles aus dem lokalen Puffer nach X: – erst wenn es dort liegt, lokal löschen. → (abgelegt, noch offen)"""
    gut, offen = 0, 0
    for wurzel, _d, namen in os.walk(puffer):
        for n in sorted(namen):
            if not n.endswith(".json"):
                continue
            p = os.path.join(wurzel, n)
            try:
                with open(p, "rb") as f:
                    roh = f.read()
                e = json.loads(roh.decode("utf-8"))
                if not ordner or da is not None and not da(ordner):
                    raise OSError("Laufwerk weg")
                schreiben(ordner, e)
                with _PUFFER:
                    with open(p, "rb") as f:         # inzwischen „doch in den Befund“ nachgetragen → nächste Runde
                        gleich = f.read() == roh
                    if gleich:
                        os.remove(p)
                if gleich:
                    gut += 1
                else:
                    offen += 1
            except (OSError, ValueError, KeyError, TypeError):
                offen += 1
    return gut, offen
