"""Messung und Gate kaiscribe-zusatzdiktat-n1 Teil A/B (Georg Riegler 31.12.2026): Befund, Angabe, Korrektur, Ergänzung, Neudiktat, Anweisung.
Je Aussageart erfundene Diktate aus Röntgen, Sonographie, Nerven und mehreren Regionen samt Gegenproben, für rg und kp, ganzer Weg der Übung.
Gezählt wird: richtig eingeordnet, verlorene Befundsätze (muss 0 sein), Steuersätze im Befund (muss 0 sein).
Aufruf: python3 tests/offline/test_zusatzdiktat.py"""
import re

import zd_hilfe as H

H.ECHT = True

G, GE, R = "Mäßige Gonarthrose.", "Mäßige Gonarthrose. Kniegelenkserguss.", "Fraktur der 5. Rippe rechts."
KTS, SUL, KH = "Mäßiggradiges Karpaltunnelsyndrom links.", "Mäßiggradige Einengung im Sulcus nervi ulnaris rechts.", "Kniegelenk: Mäßige Gonarthrose. Hüftgelenk: Geringe Coxarthrose."
# (Art, Fall, Diktate, muss stehen, darf nicht stehen, Grund neben dem Befund oder None)
FAELLE = [
    ("Befund", "thorax", ["Die Fraktur betrifft die 5. Rippe rechts."], ["5. Rippe rechts"], [], None),
    ("Befund", "knie", [G, "Ergänzend MRT empfohlen."], ["Ergänzend MRT empfohlen", "Mäßige Gonarthrose"], [], None),
    ("Befund", "knie", ["Es betrifft vor allem das mediale Kompartiment."], ["mediale Kompartiment"], [], None),
    ("Befund", "knie", ["Zustand nach Materialentfernung."], ["Materialentfernung"], [], None),
    ("Befund", "knie", ["Neu aufgetretener Kniegelenkserguss."], ["Neu aufgetretener Kniegelenkserguss"], [], None),
    ("Befund", "schulter", ["Korrektur der Fehlstellung mit Plattenosteosynthese."], ["Plattenosteosynthese"], [], None),
    ("Befund", "abdomen", ["Die Gallenblase ist entfernt."], ["Gallenblase ist entfernt"], [], None),
    ("Befund", "knie", ["Noch einmal deutliche Zunahme des Ergusses."], ["Zunahme des Ergusses"], [], None),
    ("Angabe", "knie", ["Es betrifft links.", G], ["Mäßige Gonarthrose"], ["Es betrifft"], "Angabe"),
    ("Angabe", "schulter", ["Omarthrose.", "Das ist die rechte Seite."], ["Omarthrose"], ["Das ist die"], "Angabe"),
    ("Angabe", "medianus", [KTS, "Es betrifft den Nervus medianus links."], ["Karpaltunnelsyndrom links"], ["Es betrifft"], "Angabe"),
    ("Korrektur", "thorax", [R, "Nein, links."], ["5. Rippe links"], ["Rippe rechts", "Nein"], None),
    ("Korrektur", "thorax", [R + " Korrigiere links."], ["5. Rippe links"], ["Rippe rechts", "Korrigiere"], None),
    ("Korrektur", "thorax", [R, "Korrigiere 6. Rippe."], ["6. Rippe rechts"], ["5. Rippe", "Korrigiere"], None),
    ("Korrektur", "knie", [G, "Korrigiere hochgradig."], ["Hochgradige Gonarthrose"], ["Mäßige Gonarthrose", "Korrigiere"], None),
    ("Korrektur", "medianus", ["Hochgradige Motilitätsstörung des Nervs im Sulcus. Korrigiere im Karpalkanal."], ["Motilitätsstörung des Nervs im Karpalkanal"], ["im Sulcus", "Korrigiere"], None),
    ("Korrektur", "medianus", [KTS, "Korrigiere im Karpalkanal: hochgradig."], ["ochgradiges Karpaltunnelsyndrom"], ["äßiggradiges Karpaltunnelsyndrom", "Korrigiere"], None),
    ("Korrektur", "ulnaris", [SUL, "Nein, hochgradig."], ["ochgradige Einengung"], ["äßiggradige Einengung", "Nein"], None),
    ("Korrektur", "thorax", ["Fraktur der 5. Rippe rechts und Fraktur der 6. Rippe rechts. Korrigiere links."], ["Fraktur der 5. Rippe rechts und Fraktur der 6. Rippe rechts"], ["Korrigiere", "links"], "nicht eindeutig"),
    ("Korrektur", "knie", [G, "Korrigiere im Sprunggelenk: hochgradig."], ["Mäßige Gonarthrose"], ["Korrigiere", "Sprunggelenk"], "nichts geändert"),
    ("Ergänzung", "knie", [G, "Ergänze Bakerzyste."], ["Bakerzyste", "Mäßige Gonarthrose"], ["Ergänze"], None),
    ("Ergänzung", "kniehuefte", [KH, "Beim Kniegelenk noch ein Erguss."], ["Mäßige Gonarthrose", "Geringe Coxarthrose", "Erguss|Kniegelenk"], ["noch ein"], None),
    ("Ergänzung", "thoraxknie", ["Thorax: Kleiner Pleuraerguss rechts. Kniegelenk: Mäßige Gonarthrose. Beim Thorax noch eine Plattenatelektase links."],
     ["Plattenatelektase links|Thorax", "Pleuraerguss rechts", "Mäßige Gonarthrose"], ["Beim Thorax"], None),
    ("Neudiktat", "kniehuefte", [KH, "Das Kniegelenk noch einmal: Hochgradige Gonarthrose."], ["Hochgradige Gonarthrose", "Geringe Coxarthrose"], ["Mäßige Gonarthrose", "noch einmal"], None),
    ("Neudiktat", "kniehuefte", [KH, "Das Kniegelenk noch einmal.", "Hochgradige Gonarthrose."], ["Hochgradige Gonarthrose", "Geringe Coxarthrose"], ["Mäßige Gonarthrose", "noch einmal"], None),
    ("Anweisung", "knie", [GE, "Den Erguss bitte streichen."], ["Mäßige Gonarthrose"], ["Kniegelenkserguss", "streichen"], None),
    ("Anweisung", "knie", [GE, "Streiche Kniegelenkserguss."], ["Mäßige Gonarthrose"], ["Kniegelenkserguss", "Streiche"], None),
    ("Anweisung", "knie", [G, "Streiche Meniskusriss."], ["Mäßige Gonarthrose"], ["Streiche", "Meniskusriss"], "nichts geändert"),
    ("Anweisung", "knie", [G, "Ins Ergebnis kommt Kontrolle in 6 Wochen."], ["Mäßige Gonarthrose", "Kontrolle in 6 Wochen|Ergebnis"], ["Ins Ergebnis"], None),
    ("Anweisung", "knie", [GE, "Rückgängig."], [], ["Kniegelenkserguss", "Rückgängig"], None),
    ("Anweisung", "knie", [G, "Titel Kniegelenk rechts in 3 Ebenen."], ["## Kniegelenk rechts in 3 Ebenen", "Mäßige Gonarthrose"], ["Titel"], None),
    ("Wortrest", "knie", [G, "Bei. Bei."], ["Mäßige Gonarthrose"], ["Bei."], "abgebrochen"),
]
check = H.Pruefer()
zahl, verloren, steuer = {}, 0, 0
for k in ("rg", "kp"):
    for art, fall, dikt, soll, weg, grund in FAELLE:
        st = H.rechne(fall, dikt, k)
        t = " ".join(st["text"].split())
        fehlt = []
        for x in soll:
            x, _, wo = x.partition("|")
            teil = t
            if wo == "Ergebnis":
                teil = t.split("## Ergebnis")[-1]
            elif wo:
                teil = next((a for a in re.split(r"(?=## (?!Befund|Ergebnis))", t) if a.startswith("## " + wo)), "")
            if x not in teil:
                fehlt.append(x)
        zuviel = [x for x in weg if re.search(r"(?<!\w)" + re.escape(x), t)]
        n = st.get("nicht") or []
        gr = grund is None or any(grund in x["grund"] for x in n)
        verloren += bool(fehlt)
        steuer += bool(zuviel)
        a = zahl.setdefault(art, [0, 0])
        a[0] += not fehlt and not zuviel and gr
        a[1] += 1
        check(f"{k} {art}: {' / '.join(dikt)}", not fehlt and not zuviel and gr, (fehlt, zuviel, n, st["text"]))
# ein Klick holt nicht Übernommenes zurück
for k in ("rg", "kp"):
    st = H.rechne("knie", [G, "Es betrifft links.", {"art": "doch", "text": "Es betrifft links."}], k)
    check(f"{k}: doch übernehmen", "Es betrifft links." in st["text"] and not st.get("nicht"), (st.get("nicht"), st["text"]))
# Ordi (ganzes Diktat, gd.ORDI): wie die Übung (ordi-gleichstand-n1); mit der Rückweg-Datei je Funktion wie bisher, Hinweise nie still weg
with H.F._eingesetzt():
    import ganzes_diktat as gd  # noqa: E402
    import nur_befund as nb  # noqa: E402
    check("Ordi-Schalter nur rg", nb.regeln()["saetze_einordnen"]["ordi"] == ["rg"] and nb.regeln()["cursor_nachsatz"]["ordi"] == ["rg"])
m = gd.ORDI.set("rg")
st = H.F.nur_befund([{"art": "diktat", "text": x} for x in (G, "Streiche Meniskusriss.")], H.FALL["knie"], None, kuerzel="rg", texte=H.LEER)
check("Ordi: „Nicht im Befund“ wie in der Übung", any("Meniskusriss" in x["text"] for x in st.get("nicht") or []), st)
gd.funktionen_sperren("rg", ["saetze_einordnen"])
st = H.F.nur_befund([{"art": "diktat", "text": x} for x in (G, "Streiche Meniskusriss.")], H.FALL["knie"], None, kuerzel="rg", texte=H.LEER)
gd.ORDI.reset(m)
gd.funktionen_sperren("rg", [])
check("Ordi mit Rückweg-Datei: Hinweis bleibt im gewohnten Weg", not st.get("nicht") and any("Meniskusriss" in x for x in st["hinweise"] + [st["text"]]), st)
r, s = sum(a[0] for a in zahl.values()), sum(a[1] for a in zahl.values())
print("Richtig eingeordnet:", {a: f"{x}/{y}" for a, (x, y) in zahl.items()}, f"gesamt {r}/{s}; Fälle mit verlorenem Befund {verloren}, mit Steuersatz im Befund {steuer}")
check.ende()
