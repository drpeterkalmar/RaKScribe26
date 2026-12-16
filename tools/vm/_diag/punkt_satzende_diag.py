"""kaiscribe-punkt-satzende-n1 (16.12.2026), nur lesen: Lauf-Dateien des Tages (X:\\KaiScribe\\Daten\\laeufe) nach wörtlichem
„Punkt“/„Komma“/„Doppelpunkt“ … im Ergebnisvorschlag durchsuchen; je Fundstelle RH, Benutzer, Position (Zeilenende,
vor „ - “, vor Klammer …), Ausschnitt (gekürzt), dazu ob das Wort schon im STT-Rohtext stand, Version, Vorlagen, IB-Lab.
Plus Log-Zeilen dieser Nummern ([KOMPAKT]/[NB]/[STT]/Ergänzung). Nummern maskiert (RH bleibt).
Aufruf: x_lauf_mac.py tools/vm/_diag/punkt_satzende_diag.py <JJJJMMTT> [voll]"""
import glob, json, os, re, sys

tag = sys.argv[1] if len(sys.argv) > 1 else "20261216"
voll = len(sys.argv) > 2 and sys.argv[2] == "voll"
iso = f"{tag[:4]}-{tag[4:6]}-{tag[6:]}"
W = re.compile(r"(?<![\w-])(doppelpunkt|semikolon|strichpunkt|fragezeichen|ausrufezeichen|punkt|komma)(?![\w-])", re.I)


def m(s):
    s = re.sub(r"\d{4}(?:0[1-9]|1[0-2])\d\d(\d{3})\d*", lambda x: "RH" + str(int(x.group(1))), str(s))
    return re.sub(r"\d{9,}", "<N>", s)


def lage(t, a, e):
    nach = t[e:]
    n = nach.lstrip(" \t\u00a0")
    if nach == "":
        return "Textende"
    if n[:1] in "\r\n":
        return "vor Zeilenumbruch" + (" (Absatz)" if re.match(r"[ \t\u00a0]*\r?\n[ \t\u00a0]*\r?\n", nach) else "")
    if n[:1] in ".,;:!?":
        return "vor Satzzeichen " + n[:1]
    if n[:1] in ")]":
        return "vor Klammer zu"
    if re.match(r"[-–]\s", n):
        return "vor Gedankenstrich"
    if n[:1].isdigit():
        return "vor Zahl"
    if n[:1].isupper():
        return "vor Großbuchstabe (Satzbeginn?)"
    if nach[:1] == "\u00a0":
        return "vor NBSP"
    return "mitten im Satz"


dateien = []
for laeufe in (r"X:\KaiScribe\Daten\laeufe", r"X:\RaKScribe\Daten\laeufe"):
    if os.path.isdir(laeufe):
        alle = os.listdir(laeufe)
        tage = {}
        for n in alle:
            mm = re.search(r"_(\d{8})-", n)
            tage[mm.group(1) if mm else "?"] = tage.get(mm.group(1) if mm else "?", 0) + 1
        print("ORDNER", laeufe, len(alle), "je Tag", sorted(tage.items())[-8:])
        dateien += sorted(glob.glob(os.path.join(laeufe, f"*_{tag}-*.json")))
print("LAEUFE", len(dateien))
nummern = set()
treffer = 0
for p in dateien:
    try:
        d = json.load(open(p, encoding="utf-8-sig"))
    except Exception as e:
        print("UNLESBAR", m(os.path.basename(p)), e)
        continue
    erg = d.get("ergebnis_vorschlag") or ""
    roh = d.get("stt_roh") or ""
    dk = d.get("diktat") or ""
    fund = [x for x in W.finditer(erg)]
    if not fund and not voll:
        continue
    nr = str(d.get("nr") or "")
    nummern.add(nr)
    print("\n=====", m(os.path.basename(p)), "benutzer", d.get("benutzer"), "v", d.get("kaiscribe"), "modell", d.get("modell"),
          "vorlagen", d.get("vorlagen"), "ibl", d.get("ibl_module"), "zeit", d.get("zeit"),
          "extra-keys", sorted(k for k in d if k not in ("stt_roh", "diktat", "ergebnis_vorschlag")))
    print("  STT-Worte roh:", [(x.group(1), lage(roh, x.start(), x.end())) for x in W.finditer(roh)][:20])
    print("  STT roh Ende:", repr(m(roh[-160:])))
    if dk:
        print("  Diktat-Worte:", [(x.group(1), lage(dk, x.start(), x.end())) for x in W.finditer(dk)][:20])
    for x in fund:
        treffer += 1
        a = max(0, x.start() - 70)
        print("  TREFFER", x.group(1), "|", lage(erg, x.start(), x.end()), "|", repr(m(erg[a:x.end() + 90])))
    if voll or fund:
        print("  ERGEBNIS:", repr(m(erg))[:4000])
print("\nTREFFER GESAMT", treffer)

lp = r"X:\KaiScribe\Programm\rakscribe.log"
try:
    zeilen = [l.rstrip() for l in open(lp, encoding="utf-8", errors="replace") if l.startswith("[" + iso)]
except Exception as e:
    zeilen = []
    print("LOG unlesbar", e)
for nr in sorted(nummern):
    if not nr:
        continue
    print("\n----- LOG", m(nr))
    for l in zeilen:
        if nr in l:
            print(m(l)[:240])
