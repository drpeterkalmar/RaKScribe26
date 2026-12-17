"""kaiscribe-rh59-punkt-senf-kopplung-n1 (17.12.2026), nur lesen: Herkunft einzelner Sätze eines Befunds – stand ein Satz
schon im STT-Rohtext (Diktat), erst im Ergebnisvorschlag (KaiScribe/KI) oder in der Senf-Ablage? Und: wo klebte ein
„…punkt“ am Wort (STT-Rohtext oder später)?

Aufruf: x_lauf_mac.py|x_lauf_hetzner.py tools/vm/_diag/rh_herkunft_diag.py <JJJJMMTT> <RH> [muster,muster,…]
  Standard-Muster (RH59 16.12.): arthrodes, zugschraube, lockerungszeichen, materialbruch, durchbau, gelenkspalt
Ausgabe: je Lauf-Datei der Nummer (Tag + RH) Version/Benutzer/Weg, je Muster Fundstellen in stt_roh / diktat /
ergebnis_vorschlag (Satz, gekürzt), angeklebte „…punkt“-Wörter je Feld, Senf-Ablage (C:\\RaK\\opus_senf\\senf) je Muster,
und die Log-Zeilen dieser Nummer. Nummern maskiert (RH bleibt), keine Namen (Befundsätze sind ohne Patientendaten)."""
import glob, json, os, re, sys

tag = sys.argv[1] if len(sys.argv) > 1 else "20261216"
rh = int(sys.argv[2]) if len(sys.argv) > 2 else 59
muster = (sys.argv[3].split(",") if len(sys.argv) > 3 else
          ["arthrodes", "zugschraube", "lockerungszeichen", "materialbruch", "durchbau", "gelenkspalt"])
iso = f"{tag[:4]}-{tag[4:6]}-{tag[6:]}"
KLEBE = re.compile(r"(?<![\w-])[A-Za-zÄÖÜäöüß]{5,}punkt(?![\w-])")


def m(s):
    s = re.sub(r"\d{4}(?:0[1-9]|1[0-2])\d\d(\d{3})\d*", lambda x: "RH" + str(int(x.group(1))), str(s))
    return re.sub(r"\d{9,}", "<N>", s)


def saetze_mit(text, wort):
    out = []
    for s in re.split(r"(?<=[.!?])\s+|\n", text or ""):
        if wort.lower() in s.lower():
            out.append(m(s.strip())[:220])
    return out


def ist_nummer(nr):
    nr = str(nr or "")
    return nr.startswith(tag) and len(nr) >= 11 and int(nr[8:11]) == rh


dateien = []
for laeufe in (r"X:\KaiScribe\Daten\laeufe", r"X:\RaKScribe\Daten\laeufe"):
    if os.path.isdir(laeufe):
        dateien += sorted(glob.glob(os.path.join(laeufe, f"*_{tag}-*.json")))
print("LAEUFE des Tages", len(dateien))
nummern = set()
for p in dateien:
    try:
        d = json.load(open(p, encoding="utf-8-sig"))
    except Exception as e:      # noqa: BLE001
        continue
    if not ist_nummer(d.get("nr")) and f"{tag}{rh:03d}" not in os.path.basename(p):
        continue
    nummern.add(str(d.get("nr") or ""))
    print("\n=====", m(os.path.basename(p)), "benutzer", d.get("benutzer"), "v", d.get("kaiscribe"), "modell",
          d.get("modell"), "vorlagen", d.get("vorlagen"), "ibl", d.get("ibl_module"), "zeit", d.get("zeit"),
          "keys", sorted(d))
    for feld in ("stt_roh", "diktat", "ergebnis_vorschlag"):
        t = d.get(feld) or ""
        print(f"  [{feld}] {len(t)} Zeichen; angeklebt: {[m(x) for x in KLEBE.findall(t)]}")
        for w in muster:
            for s in saetze_mit(t, w):
                print(f"     {w}: {s}")

print("\n----- SENF-Ablage")
for f in sorted(glob.glob(r"C:\RaK\opus_senf\senf\%s*.json" % tag)):
    try:
        if int(f[-8:-5]) != rh:
            continue
        d = json.load(open(f, encoding="utf-8-sig"))
    except Exception:           # noqa: BLE001
        continue
    s = json.dumps(d, ensure_ascii=False)
    print("SENF", m(os.path.basename(f)), "befund", d.get("befund"))
    for w in muster:
        for x in re.finditer(re.escape(w), s, re.I):
            print(f"   {w}: …{m(s[max(0, x.start() - 120):x.end() + 120])}…")

lp = r"X:\KaiScribe\Programm\rakscribe.log"
try:
    zeilen = [z.rstrip() for z in open(lp, encoding="utf-8", errors="replace") if z.startswith("[" + iso)]
except Exception as e:          # noqa: BLE001
    zeilen = []
    print("LOG unlesbar", e)
for nr in sorted(n for n in nummern if n):
    print("\n----- LOG", m(nr))
    for z in zeilen:
        if nr in z:
            print(m(z)[:260])
