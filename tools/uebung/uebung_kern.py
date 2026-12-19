"""KaiScribe-Übungsmodus – Kern des Übungsdienstes (kaiscribe-uebung-n1, Peter/Georg 25.11.2026).

Reine Logik ohne Netz, ohne CAS, ohne Windows: Anzeige-Maske, Wort-Vergleich, Word-Datei im CAS-Befundlayout, Konten
(PBKDF2), STT-Deckel der Übung, Zugriffszähler (nur Zahlen), Varianten-Regel (von außen nur „anonym“).

HARTE SPERRE (im Code, nicht Einstellung): Dieses Modul und der Dienst (uebung_dienst.py) bauen KEINE Verbindung nach
außen auf – kein CAS-Auftrag, keine Brücke, kein Roboter/Word ins CAS, keine Plaza/ELGA/marc/Teleimage, kein
SpeechMagic-Senf. Sie lesen nur die vorher gespiegelten Tagesdateien (spiegel.py) und schreiben nur die Übungsablage.
tests/offline/test_uebung.py prüft das (Import-Liste, 0 Aufrufe an Netz/Unterprozess).

Nur Python-Stdlib (läuft auf der Automaten-VM mit py -3.12).
"""
from __future__ import annotations

import datetime as dt
import difflib
import hashlib
import hmac
import html
import io
import json
import os
import re
import secrets
import sys
import threading
import zipfile

VERSION = "1.3.0"            # 1.3.0 kaiscribe-uebung-ordi-setting-n1 (09.12.2026): Gerüst wie in der Ordi, Fälle für kp+rg, Lösung ohne Vergleich; 1.1.0 kaiscribe-uebung-n2 (30.11.2026): Korrektur im Browser
#                              1.2.0 kaiscribe-uebung-versionen-n1 (08.12.2026): Versionswahl + Auto-Auffrischen
HIER = os.path.dirname(os.path.abspath(__file__))
for _p in (HIER, os.path.join(HIER, "..", "..", "source_code")):
    if os.path.isfile(os.path.join(_p, "ki_maske.py")) and _p not in sys.path:
        sys.path.insert(0, _p)
import ki_maske  # noqa: E402

KUERZEL = ("kp", "rg")                 # Peter 25.11.: Übende nur kp und rg
VARIANTEN = ("anonym", "haus")
DECKEL_MIN_JE_KUERZEL = 60             # eigener STT-Deckel der Übung (Live: 240 min/Tag/PC bleibt unberührt)
DECKEL_MIN_ORDIZEIT = 20               # an Ordi-Tagen (Mo–Fr) vor 17:00 zusammen höchstens so viel
ORDI_ENDE_STUNDE = 17
STT_FAKTOR = 2                         # Web: Live-Anzeige (v1) + chirp_3 je Aufnahme → doppelt buchen
PBKDF2_RUNDEN = 200_000
TOKEN_STUNDEN = 12
SPERRE_FEHLVERSUCHE = 5
SPERRE_MIN = 15

TAG_RE = re.compile(r"^\d{8}$")
FALL_RE = re.compile(r"^[A-Z]{1,2}\d{1,4}$")

try:
    from zoneinfo import ZoneInfo
    _WIEN = ZoneInfo("Europe/Vienna")
except Exception:  # noqa: BLE001 – Windows ohne tzdata: Ortszeit (VM steht in Wien)
    _WIEN = None


def jetzt():
    return dt.datetime.now(_WIEN) if _WIEN else dt.datetime.now()


# ───────────────────────────────────────────── Varianten ─────────────────────────────────────────────
def variante_fuer(herkunft, gewuenscht="anonym"):
    """herkunft: 'tailscale' (über tailscale serve / Tailnet-IP) | 'lan' (Ordi-Netz) | sonst → immer 'anonym'.
    Von außen (Tailscale) NUR anonym – egal was gewünscht ist. 'haus' nur aus dem LAN und nur auf Wunsch."""
    if herkunft == "lan" and gewuenscht == "haus":
        return "haus"
    return "anonym"


# ───────────────────────────────────────────── Anzeige-Maske ─────────────────────────────────────────────
_ERSATZ = {"P": "[Name]", "N": "[Nr.]", "A": "[Adresse]", "E": "[E-Mail]"}
# kaiscribe-freigabe-3-35-66-mac (19.12.2026, Fall NB-N10-SCHULTER-VORLAGE): Die KaiFormat-Maske hält „… einer Rissbildung.
# 11 mm …“ für eine Adresse („…g. 11“, g. = Gasse). Folgt dem Adress-Platzhalter eine Maßeinheit/Dezimalstelle, ist es ein
# Messwert → Originaltext bleibt in der Anzeige. (ki_maske.py selbst ist wortgleich mit ris-mods + Web-Maske – dort für die
# KI ungefährlich, weil der Platzhalter nach der Antwort zurückgesetzt wird.)
_MASS_DANACH = re.compile(r"(?:[,.]\d|\s*(?:[,.]\d+\s*)?(?:(?:mm|cm|ml|m|l|g|kg|mg|mSv|Gy|HU|Uhr|Grad|Std|Min|Stunden?|"
                          r"Minuten?|Wochen?|Tagen?|Monaten?|Jahren?)\b|[°%×x]))")


def anzeige_maske(text, namen=(), geburtsdatum=None):
    """Vorbefund/echter Befund für die Variante „anonym“: Namen, Geburtsdatum, Adressen, lange Nummern, E-Mail raus;
    übrige Datumsangaben (Vorbefund vom …) bleiben (Peter: „Vorbefund-Daten bleiben“). Gleiche Maske wie KaiFormat
    (source_code/ki_maske.py), danach Datums-Platzhalter zurück – außer es ist das Geburtsdatum."""
    if not text:
        return ""
    t = str(text).replace(ki_maske.KLAMMER_AUF, "(").replace(ki_maske.KLAMMER_ZU, ")")
    m = ki_maske.Maske(namen, geburtsdatum)
    zeilen = [m.maskieren(z) for z in t.split("\n")]
    geb = set(ki_maske._datum_varianten(geburtsdatum)) if geburtsdatum else set()

    def zurueck(mm):
        ph = mm.group(0)
        art = mm.group(1)
        if art == "D":
            wert = m.zu_wert.get(ph, "")
            if any(g and g in wert for g in geb):
                return "[Geb.-Datum]"
            return wert
        if art == "A" and _MASS_DANACH.match(mm.string, mm.end()):
            wert = m.zu_wert.get(ph, "")
            if wert and not any(n and n.lower() in wert.lower() for n in m.namen):
                return wert
        return _ERSATZ.get(art, "[…]")
    aus = "\n".join(ki_maske._PLATZHALTER.sub(zurueck, z) for z in zeilen)
    for g in sorted(geb, key=len, reverse=True):       # Geburtsdatum in jeder Schreibweise (Restprüfung wie KaiFormat)
        if g and len(g) >= 6:
            aus = aus.replace(g, "[Geb.-Datum]")
    return aus


def rest_unsicher(text, namen=(), geburtsdatum=None):
    """Unabhängige Nachprüfung eines anonymen Texts: bekannter Name, Geburtsdatum, Ziffernfolge ≥ 5, „@“ → Grund."""
    t = str(text or "")
    for v in ki_maske._namen_varianten(namen):
        if re.search(r"(?<!\w)" + re.escape(v) + r"(?!\w)", t, flags=re.IGNORECASE):
            return "name"
    for v in ki_maske._datum_varianten(geburtsdatum) if geburtsdatum else ():
        if v and len(v) >= 6 and v in t:
            return "geburtsdatum"
    if re.search(r"\d{5,}", t):
        return "nummer"
    if "@" in t:
        return "email"
    return None


# ───────────────────────────────────────────── Vergleich ─────────────────────────────────────────────
_WORT = re.compile(r"\S+")


def _klar(md):
    """KaiScribe-Markdown → Klartext für den Vergleich (## und ** weg)."""
    t = re.sub(r"(?m)^#{1,6}\s*", "", str(md or ""))
    t = t.replace("**", "")
    return t


def _wn(w):
    return w.lower().strip(".,;:()!?\"'")


def wort_diff(uebung, echt):
    """→ [[op, text], …] mit op '=' gleich, '-' nur im echten Befund (fehlt in der Übung), '+' nur in der Übung.
    Wortweise, Groß/Klein und Satzzeichen am Rand egal. Zeilenumbrüche bleiben als '\n'-Wörter erhalten."""
    def toks(t):
        out = []
        for z in _klar(t).split("\n"):
            out += _WORT.findall(z)
            out.append("\n")
        while out and out[-1] == "\n":
            out.pop()
        return out
    a, b = toks(echt), toks(uebung)
    sm = difflib.SequenceMatcher(None, [_wn(x) for x in a], [_wn(x) for x in b], autojunk=False)
    ops = []

    def add(op, ws):
        if not ws:
            return
        txt = " ".join(ws).replace(" \n ", "\n").replace("\n ", "\n").replace(" \n", "\n")
        if ops and ops[-1][0] == op:
            ops[-1][1] += " " + txt
        else:
            ops.append([op, txt])
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            add("=", b[j1:j2])
        else:
            add("-", a[i1:i2])
            add("+", b[j1:j2])
    return ops


def diff_zahlen(ops):
    n = {"=": 0, "-": 0, "+": 0}
    for op, t in ops:
        n[op] += len([w for w in t.split() if w])
    gesamt = n["="] + max(n["-"], n["+"])
    return {"gleich": n["="], "fehlt": n["-"], "neu": n["+"],
            "aehnlich_prozent": round(100 * n["="] / gesamt) if gesamt else 100}


def diff_html(ops, kopf, uebung_md, echt_text, diktat=""):
    """Vergleichsdatei für die Ablage (eigenständiges HTML)."""
    e = html.escape
    teile = []
    for op, t in ops:
        t = e(t).replace("\n", "<br>")
        teile.append(t if op == "=" else f'<del title="nur im echten Befund">{t}</del>' if op == "-"
                     else f'<ins title="nur in der Übung">{t}</ins>')
    z = diff_zahlen(ops)
    return f"""<!doctype html><html lang="de"><meta charset="utf-8"><title>Übung {e(kopf)}</title>
<style>body{{font:15px/1.5 system-ui,sans-serif;max-width:60rem;margin:2rem auto;padding:0 1rem}}
.balken{{background:#b00020;color:#fff;padding:.4rem .8rem;font-weight:700}}del{{background:#fde2e2;color:#8a1020}}
ins{{background:#e0f4e4;color:#14532d;text-decoration:none;border-bottom:2px solid #2e7d32}}
.spalten{{display:grid;grid-template-columns:1fr 1fr;gap:1rem}}pre{{white-space:pre-wrap;background:#f6f6f6;padding:.6rem}}</style>
<div class="balken">ÜBUNG – nichts wurde gesendet</div>
<h1>{e(kopf)}</h1>
<p>Gleich {z['gleich']} Wörter · <del>nur im echten Befund</del> {z['fehlt']} · <ins>nur in der Übung</ins> {z['neu']} ·
Übereinstimmung {z['aehnlich_prozent']} %</p>
<h2>Vergleich (Übung gegen den damals vidierten Befund)</h2><p>{''.join(' ' + x for x in teile)}</p>
<div class="spalten"><div><h2>Übung</h2><pre>{e(_klar(uebung_md))}</pre></div>
<div><h2>Echter Befund</h2><pre>{e(echt_text or '')}</pre></div></div>
<h2>Diktat (Spracherkennung)</h2><pre>{e(diktat or '')}</pre>
<p><small>KaiScribe-Übung {VERSION} · {e(jetzt().strftime('%d.%m.%Y %H:%M'))}</small></p></html>"""


# ───────────────────────────────────────────── Word (CAS-Befundlayout) ─────────────────────────────────────────────
_W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'


def _run(text, fett=False, unter=False, pt=None, farbe=None):
    rpr = ""
    if fett or unter or pt or farbe:
        rpr = "<w:rPr>" + ("<w:b/>" if fett else "") + ('<w:u w:val="single"/>' if unter else "") + \
              (f'<w:color w:val="{farbe}"/>' if farbe else "") + (f'<w:sz w:val="{int(pt * 2)}"/>' if pt else "") + "</w:rPr>"
    return f'<w:r>{rpr}<w:t xml:space="preserve">{html.escape(text, quote=False)}</w:t></w:r>'


def _absatz(runs, rechts=False, abstand=0):
    ppr = "<w:pPr>" + ('<w:jc w:val="right"/>' if rechts else "") + f'<w:spacing w:after="{abstand}"/>' + "</w:pPr>"
    return f"<w:p>{ppr}{''.join(runs)}</w:p>"


def _inline(t):
    """**fett** → Runs."""
    runs = []
    for i, teil in enumerate(re.split(r"\*\*", t)):
        if teil:
            runs.append(_run(teil, fett=i % 2 == 1))
    return runs or [_run("")]


def docx_cas(fall, befund_md, kuerzel, uebungstag):
    """Befund als .docx im CAS-Befundlayout: Kopf Praxis, Fallzeile (nur Pseudonym), QR-Platzhalter, Untersuchung fett
    unterstrichen, Befundtext, Ergebnis nummeriert, Unterschrift-Zeile. Fußzeile ÜBUNG. → bytes."""
    rh = fall.get("id") or "?"
    kopf_rechts = [_absatz([_run("Röntgen am Kai", fett=True, pt=14)], rechts=True),
                   _absatz([_run("Fachärzte für Radiologie", pt=9)], rechts=True, abstand=200)]
    falltext = f"{rh} · {fall.get('alter', '?')} J. · {fall.get('geschlecht') or '?'} · Untersuchungstag " \
               f"{uebungstag[6:8]}.{uebungstag[4:6]}.{uebungstag[:4]}"
    qr = ('<w:tbl><w:tblPr><w:tblW w:w="1600" w:type="dxa"/><w:jc w:val="right"/><w:tblBorders>'
          + "".join(f'<w:{s} w:val="single" w:sz="8" w:space="0" w:color="888888"/>' for s in ("top", "left", "bottom", "right"))
          + '</w:tblBorders></w:tblPr><w:tblGrid><w:gridCol w:w="1600"/></w:tblGrid><w:tr><w:trPr><w:trHeight w:val="1600"/>'
          '</w:trPr><w:tc><w:tcPr><w:tcW w:w="1600" w:type="dxa"/><w:vAlign w:val="center"/></w:tcPr>'
          + _absatz([_run("QR", fett=True, farbe="888888")], rechts=False) + "</w:tc></w:tr></w:tbl>")
    koerper = kopf_rechts + [qr, _absatz([_run(falltext, pt=10)], abstand=240)]
    if fall.get("untersuchungen"):
        koerper.append(_absatz([_run("Leistung laut CAS: " + "; ".join(fall["untersuchungen"]), pt=9, farbe="555555")],
                               abstand=160))
    for z in str(befund_md or "").split("\n"):
        s = z.rstrip()
        if not s.strip():
            koerper.append(_absatz([_run("")]))
            continue
        m = re.match(r"^#{1,6}\s*(.*)$", s)
        if m:
            titel = m.group(1).replace("**", "")
            ist_teil = re.match(r"^(befund|ergebnis|zusammenfassung|beurteilung)\s*:?\s*$", titel, re.I)
            koerper.append(_absatz([_run(titel, fett=True, unter=not ist_teil)], abstand=60))
            continue
        koerper.append(_absatz(_inline(s), abstand=0))
    koerper += [_absatz([_run("")]), _absatz([_run(f"Befund: {kuerzel} (Übung)", pt=10)]),
                _absatz([_run("ÜBUNG – nichts wurde gesendet. Nicht für Patienten.", fett=True, farbe="B00020", pt=9)])]
    doc = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document {_W}><w:body>' + "".join(koerper) +
           '<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1134" w:right="1134" w:bottom="1134" '
           'w:left="1418" w:header="567" w:footer="567" w:gutter="0"/></w:sectPr></w:body></w:document>')
    styles = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:styles {_W}><w:docDefaults><w:rPrDefault><w:rPr>'
              '<w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:cs="Arial"/><w:sz w:val="22"/><w:lang w:val="de-AT"/></w:rPr>'
              '</w:rPrDefault></w:docDefaults></w:styles>')
    ct = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/'
          'content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
          '<Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType='
          '"application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/><Override PartName='
          '"/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>'
          '</Types>')
    rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/'
            'package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/'
            '2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>')
    drels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/'
             'package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/'
             '2006/relationships/styles" Target="styles.xml"/></Relationships>')
    puffer = io.BytesIO()
    with zipfile.ZipFile(puffer, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", ct)
        z.writestr("_rels/.rels", rels)
        z.writestr("word/document.xml", doc)
        z.writestr("word/_rels/document.xml.rels", drels)
        z.writestr("word/styles.xml", styles)
    return puffer.getvalue()


_ABSATZ = re.compile(r"<w:p(?:\s[^>]*)?(?:/>|>(.*?)</w:p>)", re.S)        # auch <w:p w:rsidR=…> (von Word gespeichert)
_TEXT = re.compile(r"<w:t(?:\s[^>]*)?>(.*?)</w:t>|<w:tab/>|<w:br/>", re.S)  # <w:delText> (gelöscht) zählt nicht


def docx_text(daten):
    """Klartext einer docx (für Tests und für die Korrektur-Lesung): je Absatz eine Zeile. Robust gegen das, was Word
    beim Speichern daraus macht (Absatz-Attribute, geteilte Runs, Tabulatoren, Änderungsverfolgung: nur eingefügter
    Text zählt, gelöschter nicht)."""
    with zipfile.ZipFile(io.BytesIO(daten)) as z:
        x = z.read("word/document.xml").decode("utf-8")
    zeilen = []
    for m in _ABSATZ.finditer(x):
        teile = []
        for t in _TEXT.finditer(m.group(1) or ""):
            teile.append(t.group(1) if t.group(1) is not None else ("\t" if t.group(0) == "<w:tab/>" else "\n"))
        zeilen.append(html.unescape("".join(teile)))
    return "\n".join(zeilen)


def docx_befund(daten):
    """Nur der Befundteil einer Übungs-docx (zwischen Fall-/Leistungszeile und „Befund: <kürzel> (Übung)“) → Text."""
    zeilen = docx_text(daten).split("\n")
    start, ende = 0, len(zeilen)
    for i, z in enumerate(zeilen):
        if "Untersuchungstag" in z or z.startswith("Leistung laut CAS:"):
            start = i + 1
        elif re.match(r"^Befund: \w+ \(Übung\)", z.strip()):
            ende = i
            break
    return "\n".join(zeilen[start:ende]).strip("\n")


def worte(text):
    """Vergleichs-Wörter (wie wort_diff: Markdown weg, Groß/Klein und Satzzeichen am Rand egal)."""
    return [w for w in (_wn(x) for x in _WORT.findall(_klar(text))) if w]


def text_gleich(a, b):
    return worte(a) == worte(b)


def korrektur_html(abgegeben, korrigiert, kopf, fassungen=1):
    """Ablage-Datei <RH>_<kürzel>.korrektur.html: abgegeben → korrigiert (rot gestrichen = entfernt, grün = neu)."""
    e = html.escape
    ops = wort_diff(korrigiert, abgegeben)
    teile = []
    for op, t in ops:
        t = e(t).replace("\n", "<br>")
        teile.append(t if op == "=" else f'<del title="abgegeben, in der Korrektur entfernt">{t}</del>' if op == "-"
                     else f'<ins title="in der Korrektur neu">{t}</ins>')
    z = diff_zahlen(ops)
    return f"""<!doctype html><html lang="de"><meta charset="utf-8"><title>Korrektur {e(kopf)}</title>
<style>body{{font:15px/1.5 system-ui,sans-serif;max-width:60rem;margin:2rem auto;padding:0 1rem}}
.balken{{background:#b00020;color:#fff;padding:.4rem .8rem;font-weight:700}}del{{background:#fde2e2;color:#8a1020}}
ins{{background:#e0f4e4;color:#14532d;text-decoration:none;border-bottom:2px solid #2e7d32}}
.spalten{{display:grid;grid-template-columns:1fr 1fr;gap:1rem}}pre{{white-space:pre-wrap;background:#f6f6f6;padding:.6rem}}</style>
<div class="balken">ÜBUNG – nichts wurde gesendet</div>
<h1>Korrektur {e(kopf)}</h1>
<p>Fassung {int(fassungen)} · unverändert {z['gleich']} Wörter · <del>entfernt</del> {z['fehlt']} · <ins>neu</ins> {z['neu']}</p>
<h2>Abgegeben → korrigiert</h2><p>{''.join(' ' + x for x in teile)}</p>
<div class="spalten"><div><h2>Abgegeben (KaiScribe)</h2><pre>{e(_klar(abgegeben))}</pre></div>
<div><h2>Korrigiert</h2><pre>{e(_klar(korrigiert))}</pre></div></div>
<p><small>KaiScribe-Übung {VERSION} · {e(jetzt().strftime('%d.%m.%Y %H:%M'))}</small></p></html>"""


def korrektur_lesen(pfad):
    try:
        with open(pfad, encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) and isinstance(d.get("fassungen"), list) else None
    except (OSError, ValueError):
        return None


def korrektur_dazu(pfad, abgegeben, korrigiert, rh, kuerzel, tag, versuch, probe=False, zeit=None, version=None):
    """Neue Fassung an <stamm>.korrektur.json anhängen (alle Fassungen bleiben, die letzte gilt) – atomar. → dict."""
    d = korrektur_lesen(pfad) or {"rh": rh, "kuerzel": kuerzel, "tag": tag, "versuch": versuch, "abgegeben": abgegeben,
                                  "fassungen": []}
    d["abgegeben"] = abgegeben
    d["fassungen"].append({"zeit": zeit or jetzt().isoformat(timespec="seconds"), "text": korrigiert})
    d["korrigiert"] = korrigiert
    d["zeit"] = d["fassungen"][-1]["zeit"]
    if version and VERSION_RE.match(str(version)):
        d["version"] = version                # KaiScribe-Version der Abgabe (kaiscribe-uebung-versionen-n1)
    if probe:
        d["probe"] = True                     # Testeintrag (Live-Probe): zählt nie als Regel-Vorschlag
    tmp = pfad + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    os.replace(tmp, pfad)
    return d


def korrekturen_sammeln(abgaben, seit=None, mit_probe=False, mit_text=False):
    """Regel-Vorschläge einsammeln (nur lesen): je abgegebenem Fall abgegeben → korrigiert, aus der Browser-Korrektur
    (<stamm>.korrektur.json) UND aus einer nachträglich geänderten docx der Ablage (Word bleibt erlaubt).
    abgaben: [{"k", "tag", "id", "befund", "datei", ["probe"]}, …] (abgaben.json des Dienstes). seit: JJJJMMTT
    (Übungstag ODER Korrekturdatum ab). Anonym: nur RH, Kürzel, Tag, Quelle, Wort-Diff + Zahlen. → Liste."""
    aus = []
    for a in abgaben:
        try:
            k, tag, rh, befund, datei = a["k"], a["tag"], a["id"], a["befund"], a["datei"]
        except (KeyError, TypeError):
            continue
        if a.get("probe") and not mit_probe:
            continue
        stamm = datei[:-5] if datei.endswith(".docx") else datei
        kandidaten = []
        kj = korrektur_lesen(stamm + ".korrektur.json")
        if kj and kj.get("korrigiert") is not None and (mit_probe or not kj.get("probe")):
            kandidaten.append(("browser", kj.get("abgegeben") or befund, kj["korrigiert"], kj.get("zeit") or "",
                               len(kj["fassungen"])))
        try:
            with open(datei, "rb") as f:
                roh = f.read()
            word = docx_befund(roh)
            wzeit = dt.datetime.fromtimestamp(os.path.getmtime(datei)).isoformat(timespec="seconds")
            if word.strip() and not text_gleich(word, befund):
                kandidaten.append(("word", befund, word, wzeit, 1))
        except (OSError, KeyError, zipfile.BadZipFile, ValueError):
            pass
        for quelle, ab, korr, zeit, n in kandidaten:
            if seit and tag < seit and zeit.replace("-", "")[:8] < seit:
                continue
            if text_gleich(ab, korr):
                # kaiscribe-rh76-n1 (Georg 19.12.2026): „Korrektur speichern“ ohne Textänderung = Fall markiert (der Hinweis
                # kommt per Sprachnachricht über Hermes) – zählt mit (quelle „markiert“), unveränderte docx weiter nicht.
                if quelle == "browser":
                    aus.append({"tag": tag, "rh": rh, "kuerzel": k, "quelle": "markiert", "zeit": zeit, "fassungen": n,
                                "version": a.get("version") or (kj or {}).get("version") or "?",
                                "zahlen": diff_zahlen([("=", korr)]), "diff": []})
                continue
            ops = wort_diff(korr, ab)
            aus.append({"tag": tag, "rh": rh, "kuerzel": k, "quelle": quelle, "zeit": zeit, "fassungen": n,
                        "version": a.get("version") or (kj or {}).get("version") or "?",
                        "zahlen": diff_zahlen(ops), "diff": ops})
            if mit_text:                      # kaiscribe-normalsatz-raus-allgemein-n1: Normalsatz-Kandidaten (Satzvergleich)
                aus[-1]["abgegeben"], aus[-1]["korrigiert"] = ab, korr
    aus.sort(key=lambda x: (x["tag"], x["kuerzel"], x["rh"], x["quelle"]))
    return aus


# ───────────────────────────────────────────── Versionen (kaiscribe-uebung-versionen-n1) ─────────────────────────────────────────────
# Georg 07.12.2026: „Versionen switchen, z. B. Peters Version für morgen gegen eine ältere“. Jede KaiScribe-Version liegt
# als eigener Web-Bau unter <basis>/versionen/<tag>/ (Vite-Basis /v/<tag>/), dazu versionen.json (vom Mac geschrieben):
#   {"live": "3.35.0", "morgen": "3.36.0"|null, "morgen_stand": "<commit>", "aelter": ["3.33.19", …], "gebaut": {tag: {…}}}
# Wahl je Kürzel: "live" (Standard, folgt jedem Update) · "morgen" · ein fester älterer Tag.
VERSION_RE = re.compile(r"^\d{1,3}\.\d{1,3}\.\d{1,3}$")
WAHL_SYMBOLE = ("live", "morgen")
AELTER_ANZAHL = 5
UEBUNG_AB = "3.29.0"                   # erste KaiScribe-Version mit Übungsmodus (kaiscribe-uebung-n1)
WECHSEL_S = 120                        # Einmal-Code für den Versionswechsel ohne neue Anmeldung


def version_schluessel(v):
    try:
        return tuple(int(x) for x in str(v).split("."))
    except ValueError:
        return (-1,)


def versionen_plan(tags, live, main_version=None, aelter_n=AELTER_ANZAHL, ab=UEBUNG_AB):
    """Welche Versionen die Übung anbietet (Mac, vor dem Bauen). tags: Release-Tags, live: Release „Latest“ (= in der
    Ordi eingespielt), main_version: VERSION auf origin/main (schon zusammengeführt = freigegeben, noch nicht eingespielt).
    morgen = neueste Fassung über live (Tag vor main), sonst None. aelter = die letzten aelter_n Tags unter live."""
    if not VERSION_RE.match(str(live or "")):
        raise ValueError("live-Version unbekannt")
    gueltig = sorted({t for t in tags if VERSION_RE.match(str(t)) and version_schluessel(t) >= version_schluessel(ab)},
                     key=version_schluessel)
    lk = version_schluessel(live)
    ueber = [t for t in gueltig if version_schluessel(t) > lk]
    morgen, quelle = (ueber[-1], "tag") if ueber else (None, None)
    if main_version and VERSION_RE.match(str(main_version)) and version_schluessel(main_version) > lk \
            and (morgen is None or version_schluessel(main_version) > version_schluessel(morgen)):
        morgen, quelle = main_version, "main"
    aelter = [t for t in reversed(gueltig) if version_schluessel(t) < lk][:aelter_n]
    return {"live": live, "morgen": morgen, "morgen_quelle": quelle, "aelter": aelter}


def live_ersatz(tags, latest, alt, ok_fn):
    """kaiscribe-rh43-uebung-3-35-60-mac (18.12.2026): Release „Latest“ noch nicht freigegeben → neueste FREIGEGEBENE
    Version zwischen bisherigem live (alt, exklusiv) und Latest (exklusiv) – „erst testen, dann freigeben“ (Georg 12.12.).
    Kann der Ordi um einen Tausch voraus sein (Tausch auf X: wartet z. B. auf einen offenen PC).
    ok_fn(tag) → bool. Kein Kandidat → None (dann bleibt alt)."""
    lk = version_schluessel(latest)
    ak = version_schluessel(alt) if VERSION_RE.match(str(alt or "")) else None
    kand = sorted({t for t in tags if VERSION_RE.match(str(t)) and version_schluessel(t) < lk
                   and (ak is None or version_schluessel(t) > ak)}, key=version_schluessel, reverse=True)
    return next((t for t in kand if ok_fn(t)), None)


def manifest_lesen(ordner):
    """<basis>/versionen/versionen.json → dict (nur gültige Einträge) oder None."""
    try:
        with open(os.path.join(ordner, "versionen.json"), encoding="utf-8") as f:
            m = json.load(f)
    except (OSError, ValueError):
        return None
    if not isinstance(m, dict) or not VERSION_RE.match(str(m.get("live") or "")):
        return None
    morgen = m.get("morgen") if VERSION_RE.match(str(m.get("morgen") or "")) else None
    aelter = [t for t in (m.get("aelter") or []) if VERSION_RE.match(str(t)) and t not in (m["live"], morgen)]
    return {**m, "morgen": morgen, "aelter": aelter}


def version_da(ordner, tag):
    return bool(VERSION_RE.match(str(tag or ""))) and os.path.isfile(os.path.join(ordner, tag, "index.html"))


def version_art(manifest, tag):
    if not manifest or not tag:
        return None
    if tag == manifest.get("live"):
        return "live"
    if tag == manifest.get("morgen"):
        return "morgen"
    return "aelter" if tag in manifest.get("aelter", []) else None


def wahl_gueltig(wahl, manifest):
    return wahl in WAHL_SYMBOLE or bool(manifest and wahl in manifest.get("aelter", []))


def wahl_aufloesen(wahl, manifest, ordner=None):
    """Gespeicherte Wahl → konkreter Tag. live folgt jedem Update; morgen ohne freigegebene Fassung → live; ein nicht
    mehr angebotener/nicht gebauter Tag → live. Ohne Manifest None (alte Einzel-App unter web/)."""
    if not manifest:
        return None
    live = manifest["live"]
    if wahl == "morgen":
        t = manifest.get("morgen") or live
    elif wahl in manifest.get("aelter", []):
        t = wahl
    else:
        t = live
    if ordner is not None and not version_da(ordner, t):
        return live
    return t


def versionen_liste(manifest, ordner):
    """Menü ☰ → Version: Heute live · Morgen (ausgegraut, wenn keine) · die älteren Tags."""
    if not manifest:
        return []
    aus = [{"wahl": "live", "tag": manifest["live"], "art": "live", "da": version_da(ordner, manifest["live"])}]
    m = manifest.get("morgen")
    aus.append({"wahl": "morgen", "tag": m, "art": "morgen", "da": bool(m) and version_da(ordner, m)})
    aus += [{"wahl": t, "tag": t, "art": "aelter", "da": version_da(ordner, t)} for t in manifest.get("aelter", [])]
    return aus


class WahlSpeicher:
    """Versionswahl je Kürzel auf dem Server (versionen_wahl.json), nicht im Browser – gilt an jedem Gerät."""

    def __init__(self, pfad):
        self.pfad = pfad
        self.lock = threading.Lock()
        try:
            with open(pfad, encoding="utf-8") as f:
                d = json.load(f)
            self.d = {k: v for k, v in d.items() if k in KUERZEL and isinstance(v, str)} if isinstance(d, dict) else {}
        except (OSError, ValueError):
            self.d = {}

    def holen(self, kuerzel):
        return self.d.get(kuerzel, "live")

    def setzen(self, kuerzel, wahl):
        with self.lock:
            self.d[kuerzel] = wahl
            tmp = self.pfad + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(self.d, f)
            os.replace(tmp, self.pfad)


def index_mit_versionsleiste(html_roh, tag, art):
    """index.html eines Versions-Baus ausliefern: vor allen anderen Skripten die Versionsleiste des Dienstes
    (/uebung-version.js: Version im roten Balken, ☰ Version, „Neue Version verfügbar“) einhängen – geht auch in
    alten Bauten, die das Menü noch nicht kennen."""
    s = html_roh.decode("utf-8", "replace") if isinstance(html_roh, bytes) else str(html_roh)
    tag_s = tag if VERSION_RE.match(str(tag or "")) else ""
    art_s = art if art in ("live", "morgen", "aelter") else ""
    zeile = f'<script src="/uebung-version.js" data-version="{tag_s}" data-art="{art_s}"></script>'
    m = re.search(r"<head[^>]*>", s, re.I)
    s = (s[:m.end()] + zeile + s[m.end():]) if m else zeile + s
    return s.encode("utf-8")


# ───────────────────────────────────────────── Spiegel automatisch (kaiscribe-uebung-versionen-n1) ─────────────────────────────────────────────
# kaiscribe-uebung-ferien-viele-tage-n1 (Georg 18.12.2026: „Für die Übungen in den Weihnachtsferien ist es wichtig, dass du
# viele Tage und Übungsfälle in die Übungsversion einfügst.“): ALLE Werktage ab Anfang Oktober statt 1 Tag/Woche aus den
# letzten 10 Tagen; jeder Ordi-Tag am Abend dazu; Tage ohne Senf-Ablage werden trotzdem gespiegelt (Vorschlag leer und
# gekennzeichnet); in den Ferien wird nichts gelöscht (Aufräumen erst ab AUFRAEUMEN_AB).
SPIEGEL_FRISCH_TAGE = 7                # (alt, nur noch für spiegel_faellig) mindestens 1×/Woche ein junger Tag
SPIEGEL_AB = dt.date(2026, 10, 1)      # Ferien-Übung: alle Werktage ab hier (Brief: „mind. Anfang 10/2026“)
SPIEGEL_RUECK_TAGE = 90                # Lücken höchstens so weit zurück füllen (< TAGE_AUFHEBEN: kein Spiegeln-Löschen-Kreis)
SPIEGEL_MIN_FAELLE = 10                # Tage mit weniger fertigen kp/rg-Fällen (Vertretung, Feiertag) nicht aufnehmen
SPIEGEL_MAX = 300                      # Fälle je Tag (volle rg+kp-Tage haben bis ~180)
SPIEGEL_JE_LAUF = 3                    # Tage je nächtlichem Lauf (Cron-Frist 25 min); den Grundstock spiegelt --max-tage
SPIEGEL_NACH_TAGE = 2                  # am Abend gespiegelter Tag: ab 2 Tagen danach einmal nachspiegeln (spät vidierte Fälle)
TAGE_AUFHEBEN = 120                    # alte Tage bleiben 4 Monate, die neuesten 3 immer
AUFRAEUMEN_AB = dt.date(2027, 2, 1)    # Brief: in den Ferien NICHTS löschen – Aufräumen bis mind. 31.01.2027 ausgesetzt
GATE_TAGE = 10                         # Paritäts-Gate: die jüngsten 10 Tage voll …
GATE_TAGE_DAZU = 2                     # … + täglich wechselnd 2 ältere (alle Tage kommen reihum dran, Cron-Frist hält)


def _tag_datum(t):
    return dt.date(int(t[:4]), int(t[4:6]), int(t[6:8]))


def ordifrei(t):
    """Darf die VM jetzt CAS lesen? (stehende Grenze: Mo–Do ab 20:15, Fr ab 13:30, Wochenende; nachts bis 06:30)."""
    m = t.hour * 60 + t.minute
    if t.weekday() >= 5 or m < 6 * 60 + 30:
        return True
    return m >= (13 * 60 + 30 if t.weekday() == 4 else 20 * 60 + 15)


def spiegel_faellig(vorhanden, heute, frisch=SPIEGEL_FRISCH_TAGE):
    """True, wenn der jüngste gespiegelte Tag älter als `frisch` Tage ist (oder keiner da)."""
    ds = [_tag_datum(t) for t in vorhanden if TAG_RE.match(t)]
    return not ds or (heute - max(ds)).days >= frisch


def spiegel_kandidaten(vorhanden, heute, rueck=SPIEGEL_RUECK_TAGE, ab=SPIEGEL_AB, mit_heute=False, ausgelassen=()):
    """Werktage (Mo–Fr) von gestern (mit_heute: von heute) rückwärts bis `ab` bzw. höchstens `rueck` Tage, noch nicht
    gespiegelt und nicht als zu klein vermerkt – jüngster zuerst."""
    aus = []
    for n in range(0 if mit_heute else 1, rueck + 1):
        d = heute - dt.timedelta(days=n)
        if ab and d < ab:
            break
        t = d.strftime("%Y%m%d")
        if d.weekday() < 5 and t not in vorhanden and t not in ausgelassen:
            aus.append(t)
    return aus


def nachspiegeln(staende, heute, nach=SPIEGEL_NACH_TAGE):
    """Tage, die noch am Ordi-Tag selbst (bzw. am Tag danach) gespiegelt wurden und inzwischen ≥ `nach` Tage alt sind →
    einmal neu (Befunde, die erst später vidiert wurden). staende: {tag: 'JJJJ-MM-TTT…' (stand des Spiegels)}."""
    aus = []
    for t, s in sorted(staende.items(), reverse=True):
        try:
            sd = dt.date.fromisoformat(str(s)[:10])
        except ValueError:
            continue
        if TAG_RE.match(t) and (sd - _tag_datum(t)).days < nach <= (heute - _tag_datum(t)).days:
            aus.append(t)
    return aus


def tage_veraltet(vorhanden, heute, frist=TAGE_AUFHEBEN, behalten=3, ab=AUFRAEUMEN_AB):
    """Tage älter als `frist` Tage – die neuesten `behalten` bleiben immer; vor `ab` wird gar nichts gelöscht."""
    if ab and heute < ab:
        return []
    gueltig = sorted((t for t in vorhanden if TAG_RE.match(t)), reverse=True)
    return [t for t in gueltig[behalten:] if (heute - _tag_datum(t)).days > frist]


def gate_tage(vorhanden, heute, n=GATE_TAGE, dazu=GATE_TAGE_DAZU):
    """Paritäts-Gate bei vielen Übungstagen: die jüngsten n voll, dazu `dazu` ältere, reihum nach Datum (jeder Tag kommt
    in ⌈ältere/dazu⌉ Tagen einmal dran)."""
    alle = sorted((t for t in vorhanden if TAG_RE.match(t)), reverse=True)
    rest = alle[n:]
    if not rest or dazu <= 0:
        return alle[:n]
    s = (heute.toordinal() * dazu) % len(rest)
    return alle[:n] + [rest[(s + i) % len(rest)] for i in range(min(dazu, len(rest)))]


# ───────────────────────────── Untersuchungsart je Fall (Tagesauswahl/Filter, ferien-viele-tage-n1) ─────────────────────────────
ARTEN = ("roentgen", "sono", "mammo", "dexa")
ART_NAMEN = {"roentgen": "Röntgen", "sono": "Sono", "mammo": "Mammo", "dexa": "DEXA", "sonstige": "Sonstige"}
_MAMMO = re.compile(r"mammo|mamma|^mam|^soms|^uso$|^usmo$", re.I)
_DEXA = re.compile(r"dexa|dxa|densitometr|fettmessung|knochendichte", re.I)
_SONO = re.compile(r"sono|ultraschall|duplex|^us|^fd", re.I)


def leistung_art(l):
    """Eine CAS-Leistung (kurz/text/modalitaet) → roentgen | sono | mammo | dexa | sonstige. Mamma-Sono zählt zu Mammo."""
    kurz, text = str(l.get("kurz") or ""), str(l.get("text") or "")
    if _MAMMO.search(kurz) or _MAMMO.search(text):
        return "mammo"
    if _DEXA.search(kurz) or _DEXA.search(text):
        return "dexa"
    if str(l.get("modalitaet") or "").lower().startswith("r") and "ntgen" in str(l.get("modalitaet") or "").lower():
        return "roentgen"
    if _SONO.search(kurz) or _SONO.search(text):
        return "sono"
    return "sonstige"


def fall_arten(fall):
    """Arten aller Leistungen des Falls (sortiert wie ARTEN). Kombis zählen in jeder ihrer Arten."""
    a = {leistung_art(l) for l in fall.get("leistungen") or [] if isinstance(l, dict)}
    return [x for x in ARTEN + ("sonstige",) if x in a] or ["sonstige"]


def tag_info(tag, spiegel):
    """Zusammenfassung eines Übungstags für die Tagesauswahl: Fälle gesamt, je damals diktierendem Arzt (kp/rg) und je Art,
    ohne Vorschlag (Senf-Ablage reichte nicht so weit zurück). Nur Zahlen."""
    faelle = (spiegel or {}).get("faelle") or []
    aus = {"faelle": len(faelle), "wochentag": "MoDiMiDoFrSaSo"[2 * _tag_datum(tag).weekday():][:2]}
    for k in KUERZEL:
        aus[k] = sum(1 for f in faelle if f.get("kuerzel") == k)
    for a in ARTEN:
        aus[a] = sum(1 for f in faelle if a in fall_arten(f))
    aus["ohne_vorschlag"] = bool((spiegel or {}).get("ohne_senf_ablage"))
    return aus


# ───────────────────────────────────────────── Konten ─────────────────────────────────────────────
def kennwort_hash(kennwort, salz=None):
    salz = salz or secrets.token_hex(16)
    h = hashlib.pbkdf2_hmac("sha256", kennwort.encode("utf-8"), bytes.fromhex(salz), PBKDF2_RUNDEN).hex()
    return {"salz": salz, "hash": h, "runden": PBKDF2_RUNDEN}


def kennwort_ok(eintrag, kennwort):
    try:
        h = hashlib.pbkdf2_hmac("sha256", str(kennwort).encode("utf-8"), bytes.fromhex(eintrag["salz"]),
                                int(eintrag.get("runden") or PBKDF2_RUNDEN)).hex()
        return hmac.compare_digest(h, eintrag["hash"])
    except (KeyError, ValueError, TypeError):
        return False


class Sitzungen:
    """Anmeldung je Kürzel: Token im Speicher (12 h), Sperre nach 5 Fehlversuchen für 15 min (je Kürzel)."""

    def __init__(self, konten, uhr=None):
        self.konten = {k: v for k, v in (konten or {}).items() if k in KUERZEL}
        self.uhr = uhr or (lambda: dt.datetime.now().timestamp())
        self.token = {}
        self.fehl = {}
        self.wechsel = {}
        self.lock = threading.Lock()

    def anmelden(self, kuerzel, kennwort):
        k = str(kuerzel or "").strip().lower()
        with self.lock:
            n, bis = self.fehl.get(k, (0, 0))
            if bis > self.uhr():
                return None, "gesperrt"
            if k not in self.konten or not kennwort_ok(self.konten[k], kennwort):
                n += 1
                self.fehl[k] = (0, self.uhr() + SPERRE_MIN * 60) if n >= SPERRE_FEHLVERSUCHE else (n, 0)
                return None, "falsch"
            self.fehl.pop(k, None)
            t = secrets.token_urlsafe(32)
            self.token[t] = (k, self.uhr() + TOKEN_STUNDEN * 3600)
            return t, None

    def wer(self, token):
        with self.lock:
            e = self.token.get(str(token or ""))
            if not e:
                return None
            if e[1] < self.uhr():
                self.token.pop(token, None)
                return None
            return e[0]

    def abmelden(self, token):
        with self.lock:
            self.token.pop(str(token or ""), None)

    def wechsel_code(self, token):
        """Versionswechsel (kaiscribe-uebung-versionen-n1): Einmal-Code (WECHSEL_S s) für die neu geladene Seite, damit
        sie ohne neue Kennwort-Eingabe weitermacht. Nur für eine gültige Sitzung."""
        k = self.wer(token)
        if not k:
            return None
        c = secrets.token_urlsafe(18)
        with self.lock:
            self.wechsel = {x: v for x, v in self.wechsel.items() if v[1] > self.uhr()}
            self.wechsel[c] = (k, self.uhr() + WECHSEL_S)
        return c

    def wechsel_einloesen(self, code):
        """Code → neues Token (einmalig, abgelaufen/unbekannt → None)."""
        with self.lock:
            e = self.wechsel.pop(str(code or ""), None)
            if not e or e[1] < self.uhr():
                return None
            t = secrets.token_urlsafe(32)
            self.token[t] = (e[0], self.uhr() + TOKEN_STUNDEN * 3600)
            return t


# ───────────────────────────────────────────── Zähler + Deckel (nur Zahlen) ─────────────────────────────────────────────
class Zaehler:
    """Zugriffe zählen, keine Inhalte: {tag: {kürzel: {anmeldung, fall, abgabe, loesung, word, stt_s}}} – atomar."""

    def __init__(self, pfad, uhr=jetzt):
        self.pfad, self.uhr = pfad, uhr
        self.lock = threading.Lock()

    def _lesen(self):
        try:
            with open(self.pfad, encoding="utf-8") as f:
                d = json.load(f)
            return d if isinstance(d, dict) else {}
        except (OSError, ValueError):
            return {}

    def _schreiben(self, d):
        tmp = self.pfad + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=True)
        os.replace(tmp, self.pfad)

    def zaehlen(self, kuerzel, was, menge=1):
        with self.lock:
            d = self._lesen()
            tag = self.uhr().strftime("%Y%m%d")
            k = d.setdefault(tag, {}).setdefault(str(kuerzel or "-"), {})
            k[was] = k.get(was, 0) + menge
            for alt in sorted(d)[:-60]:          # 60 Tage reichen
                d.pop(alt, None)
            self._schreiben(d)

    def heute(self):
        with self.lock:
            return self._lesen().get(self.uhr().strftime("%Y%m%d"), {})

    def stt_rest_s(self, kuerzel):
        """Restsekunden Übungs-STT für dieses Kürzel heute (Deckel je Kürzel + an Ordi-Tagen vor 17:00 gemeinsam)."""
        h = self.heute()
        eigen = DECKEL_MIN_JE_KUERZEL * 60 - h.get(kuerzel, {}).get("stt_s", 0)
        t = self.uhr()
        if t.weekday() < 5 and t.hour < ORDI_ENDE_STUNDE:
            alle = sum(v.get("stt_s", 0) for v in h.values() if isinstance(v, dict))
            eigen = min(eigen, DECKEL_MIN_ORDIZEIT * 60 - alle)
        return max(0, int(eigen))


# ───────────────────────────────────────────── Spiegel lesen ─────────────────────────────────────────────
def spiegel_lesen(ordner, tag, variante):
    """<ordner>/<tag>/<variante>.json → dict oder None. Nur gültige Tage/Varianten."""
    if not TAG_RE.match(str(tag or "")) or variante not in VARIANTEN:
        return None
    p = os.path.join(ordner, tag, variante + ".json")
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def tage(ordner):
    try:
        return sorted((t for t in os.listdir(ordner) if TAG_RE.match(t) and os.path.isfile(os.path.join(ordner, t, "anonym.json"))),
                      reverse=True)
    except OSError:
        return []


# kaiscribe-uebung-ordi-setting-n1: „vara“ nie (Vara-Ergebnisse nie in der Übung); „kuerzel“ (wer damals diktiert hat)
# bleibt intern – jeder Fall steht kp UND rg zur Verfügung (Georg 08.12.)
FALL_OEFFENTLICH = ("id", "zeit", "untersuchungen", "leistungen", "alter", "geschlecht", "zuweisung", "ibl",
                    "senf", "vorbefund", "hinweise", "patient", "audio")


def fall_ohne_loesung(fall):
    """Fallkarte für die Anzeige: nur freigegebene Felder, NIE die Lösung (echter Befund) und nie die Diktatnummer."""
    return {k: fall[k] for k in FALL_OEFFENTLICH if k in fall}


# ───────────────────────────── Gerüst wie in der Ordi (kaiscribe-uebung-ordi-setting-n1) ─────────────────────────────
def geruest_pfad(ordner, tag, version=None):
    """<daten>/<tag>/geruest/<version>.json (geruest.py) – Version der KaiScribe-Fassung, sonst prog (eingespielt)."""
    if not TAG_RE.match(str(tag or "")) or (version is not None and not VERSION_RE.match(str(version))):
        return None
    return os.path.join(ordner, tag, "geruest", (version or "prog") + ".json")


def geruest_lesen(ordner, tag, version=None):
    """Gerüst-Datei der Fassung, sonst die der eingespielten (prog) → dict oder None."""
    for v in ([version] if version else []) + [None]:
        p = geruest_pfad(ordner, tag, v)
        if not p:
            continue
        try:
            with open(p, encoding="utf-8") as f:
                d = json.load(f)
        except (OSError, ValueError):
            continue
        if isinstance(d, dict) and isinstance(d.get("faelle"), dict):
            return d
    return None


def fall_mit_geruest(fall, g, kuerzel, version=None):
    """Fallkarte (fall_ohne_loesung) + Gerüst des angemeldeten Kürzels: geruest (Text fürs Befundfeld), ansicht
    (kompakt/voll wie in der Ordi), senf nur, wenn die Ordi ihn diesem Kürzel zeigt, IB-Lab-Band/-Hinweise.
    Ohne Gerüst-Datei bleibt die Karte wie bisher (Senf/IB-Lab-Module aus dem Spiegel)."""
    aus = dict(fall)
    e = ((g or {}).get("faelle") or {}).get(str(fall.get("id") or "")) or {}
    k = e.get(kuerzel) if isinstance(e, dict) else None
    if not isinstance(k, dict):
        return aus
    aus["geruest"] = str(k.get("text") or "")
    aus["ansicht"] = k.get("ansicht") if k.get("ansicht") in ("kompakt", "voll") else "voll"
    aus["senf"] = k.get("senf") or None
    ib = k.get("ibl") if isinstance(k.get("ibl"), dict) else {}
    aus["ibl"] = [{"modul": str(m), "text": ""} for m in ib.get("module") or []][:10]
    aus["ibl_band"] = ib.get("band") or ""
    aus["ibl_hinweise"] = [str(h) for h in ib.get("hinweise") or []][:20]
    aus["hinweise"] = list(fall.get("hinweise") or []) + [str(h) for h in k.get("hinweise") or []][:20]
    aus["geruest_version"] = (g or {}).get("version") or version or "prog"
    if k.get("normal"):      # kaiscribe-geruest-n2: Normal-Gerüst (Grau/Live-Check per /api/live)
        aus["geruest_normal"] = True
    return aus


def abgabe_html(kopf, uebung_md, diktat=""):
    """Ablage-Datei zur Abgabe (eigenständiges HTML) – OHNE Vergleich mit dem damals vidierten Befund (Georg 08.12.:
    „Ein Befundvergleich mit dem damals gemachten Befund ist nicht sinnvoll“)."""
    e = html.escape
    return f"""<!doctype html><html lang="de"><meta charset="utf-8"><title>Übung {e(kopf)}</title>
<style>body{{font:15px/1.5 system-ui,sans-serif;max-width:60rem;margin:2rem auto;padding:0 1rem}}
.balken{{background:#b00020;color:#fff;padding:.4rem .8rem;font-weight:700}}pre{{white-space:pre-wrap;background:#f6f6f6;padding:.6rem}}</style>
<div class="balken">ÜBUNG – nichts wurde gesendet</div>
<h1>{e(kopf)}</h1>
<h2>Übung (abgegeben)</h2><pre>{e(_klar(uebung_md))}</pre>
<h2>Diktat (Spracherkennung)</h2><pre>{e(diktat or '')}</pre>
<p><small>KaiScribe-Übung {VERSION} · {e(jetzt().strftime('%d.%m.%Y %H:%M'))}</small></p></html>"""


def ablage_name(fall_id, kuerzel):
    if not FALL_RE.match(str(fall_id or "")) or kuerzel not in KUERZEL:
        raise ValueError("ungültig")
    return f"{fall_id}_{kuerzel}"
