"""kaiscribe-senf-befehl-varianten-n1, nur lesen: kurze Sätze (≤ 6 Wörter) aus dem STT-Rohtext der Lauf-Dateien eines Kürzels
ab <JJJJMMTT> (Befehls-Kandidaten), Ziffernfolgen maskiert, je Satz: steht er wörtlich im Ergebnis-Vorschlag?"""
import collections, glob, json, os, re, sys
ab = sys.argv[1] if len(sys.argv) > 1 else "20261204"
kz = (sys.argv[2] if len(sys.argv) > 2 else "rg").lower()
z = collections.Counter(); masken = collections.Counter()
for pfad in sorted(glob.glob(r"X:\KaiScribe\Daten\laeufe\*.json")):
    if os.path.basename(pfad)[:8] < ab:
        continue
    try:
        d = json.load(open(pfad, encoding="utf-8"))
    except Exception:
        continue
    if str(d.get("benutzer") or "").lower() != kz:
        continue
    masken[(str(d.get("maske")), str(d.get("stt_art")))] += 1
    stt = re.sub(r"\d{5,}", "<N>", d.get("stt_roh") or "")
    erg = d.get("ergebnis_vorschlag") or ""
    erg = erg if isinstance(erg, str) else json.dumps(erg, ensure_ascii=False)
    for s in re.split(r"(?<=[.!?])\s+|\n+", stt):
        s = s.strip()
        if s and len(s.split()) <= 6:
            z[(s, s.rstrip(".").lower() in erg.lower())] += 1
print("MASKEN", sorted(masken.items()))
for (s, im), n in z.most_common():
    print("KURZ " + json.dumps({"s": s, "erg": im, "n": n}, ensure_ascii=False))
