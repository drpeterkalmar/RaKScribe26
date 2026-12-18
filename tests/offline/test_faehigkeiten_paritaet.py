"""Gate Fähigkeiten-Parität (kaiscribe-diagnose-beschreibung-n1, Georg Riegler 16.12.2026: „Das darf auch nie wieder
raus!!! Ansonst hats keinen Sinn. Wir wollen dich besser machen. Nicht schlechter.“).

Jede Fähigkeit des klassischen Wegs (KI + feste Regeln, Okt/Nov) steht in tests/regel_register/faehigkeiten_paritaet.json
mit einem Diktat. Es läuft durch denselben Weg wie EXE und Übung (befund_kette.Fassung.nur_befund → nur_befund.fall_rendern,
ohne KI = was immer gilt). Rot, wenn
  - eine Fähigkeit mit status „da“ nicht mehr hält (Rückschritt),
  - eine Pflicht-Fähigkeit (Liste unten) fehlt oder nicht auf „da“ steht,
  - ein „offen“-Fall plötzlich hält (dann auf „da“ stellen – die offen-Liste darf nur schrumpfen).
Aufruf: python3 tests/offline/test_faehigkeiten_paritaet.py"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "uebung"))
import befund_kette as BK  # noqa: E402

PFLICHT = ["kl-befund-standardsatz", "kl-ergebnis-klammer", "kl-seite-ergebnis", "kl-femoropatellar",
           "kl-eigene-beschreibung-gewinnt", "ws-ohne-kl", "fuss-winkel-streichen", "kurze-diagnose-ergebnis",
           "schulter-reihenfolge", "nie-im-uebrigen-am-anfang", "ergebnis-nummeriert", "th-wirbel", "prozent",
           "si-gelenksarthrose", "pleuraerguss-sinus", "humeruskopfhochstand", "skoliose-achse", "erguss-normalsatz-weg",
           "rest-unauffaellig",
           # kaiscribe-diagnose-beschreibung-n2 Stufe 3 (17.12.2026): Regelprüfung im Nur-Befund-Weg
           "ergebnis-nie-unauffaellig-sono", "ergebnis-nie-unauffaellig-plaque", "ergebnis-nie-unauffaellig-nof",
           "ergebnis-nie-unauffaellig-aerobilie", "beschreibung-nicht-im-ergebnis", "ordinal-kein-satzende",
           "neue-zeile-steuerwort", "unauffaellig-kein-befundsatz", "weichteil-am-ende", "erguss-ansonsten-weichteile",
           "verlauf-oben-und-erster-punkt", "ergebnis-zweitens", "sprachkorrektur-durch", "mtp-am-fuss", "tvt-nie-dvt",
           "enthesiopathie-befund", "nerv-unauffaellig", "trochantaer", "csa-patho-ergebnis",
           # Georg 18.12.2026 (Rückfragen C1/C2 beantwortet)
           "fraktur-dislokation-ein-punkt", "tvt-normalsatz-weg"]
fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅ " if ok else "❌ ") + name + ("" if ok else f"  → {str(detail)[:700]}"))
    fails += 0 if ok else 1


def teile(t):
    b = t.split("## Befund", 1)[1].split("## Ergebnis")[0] if "## Befund" in t else t
    e = t.rsplit("## Ergebnis", 1)[1].strip() if "## Ergebnis" in t else ""
    return b, e


def hat(text, x):
    b, e = teile(text)
    if x.startswith("B0:"):
        return b.strip().startswith(x[3:])
    if x.startswith("E1:"):
        erste = e.split("\n")[0]
        return erste.split(". ", 1)[-1].startswith(x[3:]) if erste[:1].isdigit() else erste.startswith(x[3:])
    if x.startswith("B:"):
        return x[2:] in b
    if x.startswith("E:"):
        return x[2:] in e
    return x in text


D = json.loads((ROOT / "tests" / "regel_register" / "faehigkeiten_paritaet.json").read_text(encoding="utf-8"))
F = BK.fassung(str(ROOT / "source_code"))
ids = {f["id"]: f for f in D["faehigkeiten"]}
check("Pflicht-Fähigkeiten vollständig und „da“", all(ids.get(p, {}).get("status") == "da" for p in PFLICHT),
      [p for p in PFLICHT if ids.get(p, {}).get("status") != "da"])
for f in D["faehigkeiten"]:
    st = F.nur_befund([{"art": "diktat", "text": d} for d in f["diktat"]], D["untersuchungen"][f["untersuchung"]], None,
                      None, "rg") or {}
    t = st.get("text", "")
    fehler = [f"fehlt {m}" for m in f["muss"] if not hat(t, m)] + [f"steht drin {m}" for m in f["nicht"] if hat(t, m)]
    if f["status"] == "da":
        check(f"da: {f['id']} ({f['regel']})", not fehler, "; ".join(fehler) + "\n" + t)
    else:
        check(f"offen: {f['id']} ({f['regel']}) – noch offen (hält es jetzt, auf „da“ stellen)", bool(fehler), t)
offen = [f["id"] for f in D["faehigkeiten"] if f["status"] != "da"]
print(f"\n{len(D['faehigkeiten']) - len(offen)} Fähigkeiten da, {len(offen)} offen: {', '.join(offen) or '–'}")
print(f"FEHLER: {fails}")
sys.exit(1 if fails else 0)
