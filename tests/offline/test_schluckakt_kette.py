"""Gate kaiscribe-schluckakt-frei-n1 – Satz-Bibliothek Schluckakt in der ganzen Kette (Georg Riegler 29.12.2026, Karte #767).

 A  „Nur Befund“ (Übung rg, kp mit Übung rg, Ordi kp): jede der 24 Pathologien → Bibliothekssatz in Befund und Ergebnis, keine KI
 B  Verneintes, Fragliches, Bekanntes, Früheres: Zeichen für Zeichen wie ohne Bibliothek
 C  Mehrere Pathologien, nach und nach diktiert, zurückgenommen, gestrichen, Nachdiktat auf einen Befund
 D  Kombination mit anderen Untersuchungen, andere Regionen, Magen-Duodenum: unverändert
 E  KI-Weg der EXE (Attrappe statt KI): Vorlage ohne KI bzw. KI nur mit dem Rest
Alle Diktate erfunden. Aufruf: python3 tests/offline/test_schluckakt_kette.py"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "uebung"))
sys.path.insert(0, str(ROOT / "tools"))
import befund_kette as BK  # noqa: E402
import test_schluckakt as TS  # noqa: E402

F = BK.fassung(str(ROOT / "source_code"))
with F._eingesetzt():
    import nur_befund as NB  # noqa: E402
    import schluckakt as SK  # noqa: E402
PERSON = {"arzt": "rg", "texte": [], "regeln": [], "hoerfehler": []}
VIDEO, BREI = "videokinematographie_schluckakt", "durchleuchtung:_ösophagus-breischluck"
T = json.loads((ROOT / "templates.json").read_text(encoding="utf-8"))
fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅ " if ok else "❌ ") + name + ("" if ok else f"  → {str(detail)[:900]}"))
    fails += 0 if ok else 1


def ls(*v):
    return [{"kurz": f"x{i}", "text": T[x]["body"].split("\n")[0].rstrip(":"), "appc": "", "modalitaet": "", "seite": None, "vorlage": x,
             "ohne_vorlage": False, "bekannt": True} for i, x in enumerate(v)]


WEGE = {"rg Übung": ("rg", {"texte": PERSON}), "kp mit Übung rg": ("kp", {"texte": PERSON, "uebung": "rg"}), "kp Ordi": ("kp", {})}


def nb(diktate, weg="rg Übung", vorlagen=(VIDEO,), an=True, **k):
    kz, q = WEGE[weg]
    ev = [x if isinstance(x, dict) else {"art": "diktat", "text": x} for x in ([diktate] if isinstance(diktate, str) else diktate)]
    alt = SK.aktiv
    SK.aktiv = alt if an else (lambda d=None: False)
    try:
        return F.nur_befund(ev, ls(*vorlagen), None, kuerzel=kz, **dict(q, **k))
    finally:
        SK.aktiv = alt


def teile(text):
    b, _, e = text.partition("## Ergebnis")
    return b.split("## Befund")[-1].strip(), [re.sub(r"^\d+\.\s+", "", z.strip()) for z in e.strip().split("\n") if z.strip()]


check("Kette kennt die Bibliothek", NB.sk is SK and SK.aktiv())

# ── A ──
for weg in WEGE:
    schlecht = []
    for pid, kern in TS.JE.items():
        for v in (VIDEO, BREI):
            soll = TS.lauf(T[v], kern + ".")
            if soll["treffer"] != [pid]:
                continue
            st = nb(kern + ".", weg, (v,))
            b, e = teile(st["text"])
            satz = SK.befundsatz(SK.lesen([kern + "."])[0]["treffer"][0])
            form = [re.sub(r"^(?:Bild wie bei )?", "", x) for x in e]
            if satz not in b or form != [re.sub(r"^", "", soll["ergebnis"])] or st.get("prompts"):
                schlecht.append((pid, v, satz, b[-300:], e, len(st.get("prompts") or [])))
    check(f"A {weg}: 24 Pathologien × 2 Vorlagen", not schlecht, schlecht)
for d, e in (("Achalasie.", "Bild wie bei Achalasie."), ("Refluxösophagitis.", "Bild wie bei Refluxoesophagitis.")):
    for weg in ("rg Übung", "kp mit Übung rg"):
        x = teile(nb(d, weg)["text"])[1]
        check(f"A {weg}: {d} → {e}", x == [e], x)

# ── B ──
RAHMEN = ["{} nicht nachweisbar.", "Kein Hinweis auf {}.", "Verdacht auf {}.", "V. a. {}.", "DD {}.", "Fraglich {}.", "Mögliche {}.",
          "Zustand nach {}-Operation.", "Bekannte {}, unverändert.", "Früher {}."]
for weg in WEGE:
    schlecht = [d for kern in TS.JE.values() for d in (r.format(kern) for r in RAHMEN)
                if (nb(d, weg)["text"] != nb(d, weg, an=False)["text"])] if weg != "kp mit Übung rg" else \
               [d for d in TS.WOERTLICH if nb(d, weg)["text"] != nb(d, weg, an=False)["text"]]
    check(f"B {weg}: im Zweifel wie ohne Bibliothek", not schlecht, schlecht)

# ── C ──
DREI = ["Kleines Zenker-Divertikel mit 8 mm.", "Geringe postdeglutitive Aspiration ohne Hustenreflex, Rosenbek 8.",
        "Reflux im Wasser-Siphon-Test bis ins proximale Drittel."]
SOLL = ["Geringe postdeglutitive Aspiration ohne adäquaten Hustenreiz (Rosenbek Score 8).", "Kleines Zenker'sches Divertikel mit 8 mm.",
        "Gastrooesophagealer Reflux im Rahmen des Wasser-Siphon-Tests."]
for weg in WEGE:
    a, b = nb(" ".join(DREI), weg)["text"], nb(DREI, weg)["text"]
    check(f"C {weg}: drei Pathologien nach Rang", teile(a)[1] == SOLL, a)
    check(f"C {weg}: in Pausen diktiert = in einem Zug", a == b, b)
    # „Letzten Satz löschen“ kennt nur die Übung; „Streiche <Wort>“ streicht auf der Ordi nur das Wort (beides wie bisher)
    for bef in ("Rückgängig.",) if weg == "kp Ordi" else ("Rückgängig.", "Letzten Satz löschen.", "Streiche Reflux."):
        w = nb([*DREI, bef], weg)["text"]
        check(f"C {weg}: „{bef}“ nimmt den Reflux zurück", teile(w)[1] == SOLL[:2] and "Siphon-Tests kein" in w, w)
    w = nb("Kleine Hiatushernie. Ergebnis: Kleine Hiatushernie.", weg)["text"]
    check(f"C {weg}: auch als Ergebnis diktiert → nicht doppelt", teile(w)[1] == ["Kleine Hiatushernie."] and w.count("iatushernie") == 2, w)
    w = nb("Achalasie.", weg, basis=nb(DREI[0], weg)["text"])["text"]
    check(f"C {weg}: Nachdiktat auf einen fertigen Befund", len(teile(w)[1]) == 2 and SOLL[1] in w and "Bild einer Achalasie." in w, w)
    x = nb([*DREI, "Verdacht auf Achalasie."], weg)["text"]
    check(f"C {weg}: Unsicheres daneben bleibt wörtlich", teile(x)[1] == SOLL + ["Verdacht auf Achalasie."], x)
    x = nb([DREI[0], "Ergebnis: Verdacht auf Zenker-Divertikel."], weg)["text"]
    check(f"C {weg}: im Ergebnis als Verdacht diktiert → nichts verschärft", "Kleines Zenker'sches" not in x.split("## Ergebnis")[-1], x)
    x = nb("Divertikel mit 2 cm.", weg)["text"]
    check(f"C {weg}: Lage unklar → Prüfzeile mit ⚠", [z for z in x.split("\n") if "Lage unklar" in z and z.startswith("⚠")], x)

# ── D ──
for d, v in (("Kleine Hiatushernie.", (VIDEO, "thorax_in_2_ebenen")), ("Spinalkanalstenose C5/C6. Osteophyten C5/C6.", (VIDEO, "hws_und_lws")),
             ("Achalasie.", ("oesophagus_magenduodenum_doppelkontrast",)), ("Kleine Hiatushernie.", ("oesophagus_magenduodenum_doppelkontrast",)),
             ("Unauffällig.", (VIDEO,)), ("Alles unauffällig.", (VIDEO,)), ("", (VIDEO,))):
    v = tuple(x for x in v if x in T)
    if v:
        a, b = nb(d, vorlagen=v)["text"], nb(d, vorlagen=v, an=False)["text"]
        check(f"D {d or '(nichts diktiert)'} / {', '.join(v)}: unverändert", a == b, a)

zwei = (VIDEO, "thorax_in_2_ebenen")
x = nb("Schluckakt: Kleine Hiatushernie. Thorax: Infiltrat rechts.", vorlagen=zwei)["text"]
check("D Kombi, Untersuchung vorangestellt: Bibliothek nur im Schluckakt", "Es zeigt sich eine kleine Hiatushernie." in x.split("## Thorax")[0]
      and "nfiltrat" not in x.split("## Thorax")[0] and x.count("iatushernie") == 2, x)

# ── E ──
import prod_pipeline as pp  # noqa: E402
import pipeline as pl  # noqa: E402
rufe = []


def llm(prompt):
    rufe.append(prompt)
    return ("## Videokinematographie des Schluckaktes\n\n## Befund\n" + "\n".join(T[VIDEO]["body"].split("\n")[1:]).strip()
            + " Verdacht auf Achalasie.\n\n## Ergebnis\n1. Verdacht auf Achalasie.")


def ki(d):
    rufe.clear()
    return pl.befund_aus_diktat(d, pp.exe_kontext(log=[], llm=llm)).report


r = ki("Videokinematographie Schluckakt. " + " ".join(DREI))
check("E drei Pathologien: ohne KI, Sätze und Reihenfolge", not rufe and teile(r)[1] == SOLL, (len(rufe), r))
r = ki("Videokinematographie Schluckakt. " + DREI[0] + " Verdacht auf Achalasie.")
check("E Rest an die KI, Verstandenes nicht", len(rufe) == 1 and "Zenker-Divertikel mit 8 mm" not in rufe[0] and "Verdacht auf Achalasie" in rufe[0], rufe[:1])
check("E Bibliothek und KI-Rest nebeneinander", teile(r)[1] == [SOLL[1], "Verdacht auf Achalasie."], r)
r = ki("Videokinematographie des Schluckaktes unauffällig.")
check("E Normalbefund ohne KI wie bisher", not rufe and "Zenker" not in r and len(teile(r)[1]) == 1, r)

print("\nalle Prüfungen Schluckakt-Kette grün" if not fails else f"\nFEHLER: {fails}")
sys.exit(1 if fails else 0)
