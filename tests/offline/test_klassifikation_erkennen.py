"""Gate kaiscribe-klassifikation-erkennen-n1 (Georg Riegler 26.12.2026 17:02–20:21): Grad aus der Beschreibung + Vorschlagszeile.

A Daten: jede Merkmalsliste vollständig, alle Muster gültig, keine AO/OTA-Codes, kein BI-RADS/ACR.
B Schalter: Übung nur rg, Ordi leer (aus), kp aus.
C Hörvarianten und „ohne <Name>“: nur im eindeutigen Zusammenhang.
D Klick, Rücknahme, Handänderung an der echten Kette.
Soll-Texte und Grenzwerte: tests/regel_register/soll_faelle.json (KE-*). Synthetische Daten."""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "source_code"), str(ROOT / "tools" / "uebung")]
import befund_kette as bk  # noqa: E402
import klassifikation_erkennen as ke  # noqa: E402
import soll_faelle as sf  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else str(detail)[:1500])
    fails += (not ok)


# ── A ──
D = json.loads((ROOT / "satz_bibliothek.json").read_text(encoding="utf-8"))
E, V = D["einteilungen"], D["beschreibung_vorschlag"]
check("A: Einteilungen und Beschreibungen eindeutig", len({e["id"] for e in E}) == len(E) >= 18 and len({v["id"] for v in V}) == len(V) >= 22)
kaputt = []
for e in E:
    for rx in [e["titel"], e["name"], e.get("kontext"), e.get("und"), e.get("nie"), e.get("zeile")] + [x.lstrip("§") for s in e["stufen"] for x in s[1] + s[2]]:
        try:
            re.compile(rx or "")
        except re.error as x:
            kaputt.append((e["id"], rx, str(x)))
check("A: alle Muster gültig", not kaputt, kaputt)
TXT = " ".join(e["form"] for e in E) + " ".join(v["befund"] + " " + v["ergebnis"] for v in V)
check("A: nie AO/OTA, BI-RADS, ACR als Vorschlag", not re.search(r"\bAO\b|\bOTA\b|\b31-?A|bi-?rads|\bACR\b", TXT, re.I), TXT)
check("A: Scheuermann wörtlich (Georg 26.12.2026 19:58)", any(
    v["befund"] == "Vermehrte Kyphose mit Keilform sowie vermehrter Zuschärfung der Abschlussplatten von zumindest 3 Wirbelkörpern." for v in V))

# ── B ──
S = json.loads((ROOT / "nur_befund_regeln.json").read_text(encoding="utf-8"))["klassifikation_erkennen"]
check("B Schalter: Übung und Ordi nur rg (ordi-gleichstand-n1)", S["uebung"] == ["rg"] and S["ordi"] == ["rg"], S)


# ── C ──
def vorb(*t):
    ev, lauf = ke.vorbereiten([{"art": "diktat", "text": x} for x in t])
    return " | ".join(e["text"] for e in ev), lauf.ohne


for a, b in (("Schenant 2 L1.", "Genant 2"), ("Meierding 1 L4.", "Meyerding 1"), ("Kastellwi 2a.", "Castellvi 2a"), ("Humerusfraktur Nier 3.", "Neer 3"), ("Rockwutt 5.", "Rockwood 5")):
    check(f"C Hörvariante „{a}“", b in vorb(a)[0], vorb(a))
for a in ("Der oben genannte Wirbel L1.", "Zyste an der Niere 3 cm.", "Zyste der rechten Nier 3 cm.", "Unauffällige Weichteile."):
    check(f"C bleibt: „{a}“", vorb(a)[0] == a, vorb(a))
check("C „ohne Genant“ steht nie im Diktat und schaltet ab", "enant" not in vorb("Fraktur L1, ohne Genant.")[0] and "genant" in vorb("Fraktur L1, ohne Genant.")[1], vorb("Fraktur L1, ohne Genant."))
check("C „ohne Garten“ ist keine Einteilung", not vorb("Ohne Garten.")[1])

# ── D ──
F = bk.fassung(str(ROOT / "source_code"))


def rechne(evs, vorlage, seite, basis=""):
    leist = [{"kurz": "x", "text": vorlage.replace("_", " ") + (" " + seite if seite else ""), "appc": "", "modalitaet": "Röntgen", "seite": seite or None,
              "vorlage": vorlage, "ohne_vorlage": False, "bekannt": True}]
    ant = {}
    for _ in range(6):
        st = F.nur_befund([dict(e) for e in evs], [dict(x) for x in leist], None, kuerzel="rg", antworten=ant, basis=basis, uebung="rg", alter=60)
        off = [p for p in st.get("prompts") or [] if p["id"] not in ant]
        if not off:
            return st
        for p in off:
            ant[p["id"]] = sf.attrappe(p["prompt"])
    return st


def klick(v, an, fest=False):
    e = {"art": "klass", "id": v["id"], "an": an, "text": ""}
    if fest:
        e.update(fest=True, rueck=v["rueck"], v={k: v[k] for k in ("text", "grund", "gruppe", "titel")})
    return e


HU = ("hüftgelenk_in_2_ebenen", "rechts")
DK = [{"art": "diktat", "text": "Querverlaufende Fraktur des Femurhalses mit Abkippung nach medial."}]
s1 = rechne(DK, *HU)
v1 = s1["klass_vorschlag"][0]
s2 = rechne(DK + [klick(v1, True)], *HU)
v2 = s2["klass_vorschlag"][0]
check("D ohne Klick steht Garden nirgends im Text", "Garden" not in s1["text"] and v1["text"] == "Garden III", s1["text"])
check("D Klick → nur das Ergebnis ändert sich", s2["text"].count("Garden III") == 1 and s2["text"].split("## Ergebnis")[0] == s1["text"].split("## Ergebnis")[0], s2["text"])
check("D zweiter Klick → Text wie vorher", rechne(DK + [klick(v1, True), klick(v1, False)], *HU)["text"] == s1["text"])
hand = s2["text"].replace("Der CCD-Winkel ist im Normbereich.", "Der CCD-Winkel beträgt 140 Grad.")
s3 = rechne([klick(v2, False, True)], *HU, basis=hand)
check("D Rücknahme nach Handänderung: Garden weg, Handtext bleibt", hand != s2["text"] and "Garden" not in s3["text"] and "Der CCD-Winkel beträgt 140 Grad." in s3["text"], s3["text"])
s4 = rechne([klick(v2, True, True)] + [{"art": "diktat", "text": "Verkalkung am Trochanter major."}], *HU, basis=hand)
check("D weiter diktiert nach Handänderung: Garden und Handtext bleiben", "Garden III" in s4["text"] and "Der CCD-Winkel beträgt 140 Grad." in s4["text"], s4["text"])

print("\nALLES GRÜN" if not fails else f"\n{fails} ROT")
sys.exit(1 if fails else 0)
