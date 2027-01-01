"""Gate kaiscribe-ganzes-diktat-ordi-n1 – das ganze Diktat in der Ordi (EXE) für rg (Georg 26.12.2026 „Bezüglich Ordi ja“).

 A  Schalter: Ordi nur rg, kp nie; außerhalb der EXE-Sitzung rechnet nichts anders; Rückweg-Datei schaltet nur aus.
 P  Parität: jeder rg-Soll-Fall der Übung läuft Ereignis für Ereignis durch die EXE-Sitzung = Soll; auch wenn die KI
    schon nach jeder Pause geantwortet hat (Fertig → weiter diktieren, Streiche, Neu ordnen, Vorschlag, Handkorrektur …).
 F  Frist: der regelbasierte Befund steht sofort da, EOL wartet höchstens ordi_frist_s, danach Prüfzeile; ein spätes
    Ergebnis kommt nur, solange nichts diktiert, nichts von Hand geändert und der Fall offen ist.
 K  KI-Ausfall, Wiederholungen, zweiter Aufruf daneben, derselbe Auftrag nie doppelt.
 R  Rückweg „aus“ = regelbasierter Weg; kp unverändert; nur Mammo/DEXA → wie bisher.
 W  Wortlautliste (befund_texte_rg.json): laden, unverändert = dasselbe Objekt, kaputt/fehlt → letzter guter Stand.
 M  „Muskelfaserriss …“ diktiert: der Befund mit „Regelrechte Darstellung“ im Ergebnis gewinnt nie gegen die KI-Antwort.
 X  Auszug der Wortlautliste aus dem Übungsstand: verlustfrei, nie durch eine leere Liste ersetzt.
Synthetische Texte, keine Patientendaten.  Aufruf: python3 tests/offline/test_ganzes_diktat_ordi.py"""
import json
import multiprocessing as mp
import os
import pathlib
import sys
import tempfile
import threading
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import ordi_ganz as O  # noqa: E402

NBS, NB, S, F = O.NBS, O.NB, O.S, O.F
GD = NB.gd
fails = 0
KNIE = [{"kurz": "knie2r", "text": "Kniegelenk re. 2 Ebenen", "appc": "", "modalitaet": "Röntgen", "seite": "rechts",
         "vorlage": "kniegelenk_in_2_ebenen", "ohne_vorlage": False, "bekannt": True}]


def check(name, ok, detail=""):
    global fails
    print(("✅ " if ok else "❌ ") + name + ("" if ok else f"  → {str(detail)[:1200]}"))
    fails += 0 if ok else 1


def pruefe(x):
    """Ein Soll-Fall (Nummer, KI nach jeder Pause?) → (Kennung, Fehler). Die Schalter klassifikation_erkennen und
    mammo_befundkonstanz sind in der Ordi noch aus; hier an, damit die Texte der Übung vergleichbar sind."""
    f, jede = FAELLE[x[0]], x[1]
    with F._eingesetzt():
        import befund_texte as bt  # noqa: PLC0415
        for k in ("klassifikation_erkennen", "mammo_befundkonstanz", "saetze_einordnen", "cursor_nachsatz", "mammo_herd"):   # in der Ordi aus, hier nur für den Vergleich an
            NB.regeln()[k]["ordi"] = ["rg"]
        if not f.get("texte"):
            bt.leer = lambda _k: None                    # Soll-Fall ohne Wortlautliste geschrieben
        else:
            bt.leer = LEER
        try:
            s, ist = O.durch(f, ki_nach_jedem=jede)
        except Exception as e:  # noqa: BLE001
            return f["id"], repr(e)
        if s is None:
            return f["id"], "kein Gerüst"
        if not s.ganz:
            return f["id"], "" if all(GD.NICHT.search(l["text"]) for l in f["leistungen"]) else "ganzes Diktat aus"
        ok, grund = S.vergleichen({k: ([h for h in v if not h.startswith("Nicht im Befund")] if k == "soll_hinweise" else v)      # zeigt nur die Übung
                                     for k, v in f.items() if k not in OHNE}, ist)
        return f["id"], "" if ok else grund + ": " + S.norm(ist["text"])[-300:]


# Anzeige-Zusätze, die nur soll_faelle.exe_ist berechnet
OHNE = ("soll_vorschlag", "soll_risiko", "soll_schreibplatz", "soll_eol", "soll_senf_falsch", "soll_satz_falsch", "soll_standardisiert")
# Grad aus mm braucht das Alter – die EXE kennt es nicht (und klassifikation_erkennen ist in der Ordi aus)
FAELLE = [f for f in O.faelle() if f.get("alter") is None or "Meyerding" not in (f.get("soll") or "")]
with F._eingesetzt():
    import befund_texte as BT  # noqa: E402
LEER = BT.leer


class Ki:
    """Modell-Attrappe, die erst auf Zuruf antwortet."""

    def __init__(self):
        self.los, self.rufe, self.fehler = threading.Event(), [], None

    def __call__(self, prompt, _system="", _p=None):
        self.rufe.append(prompt)
        self.los.wait(20)
        if self.fehler:
            raise self.fehler
        return S.attrappe(prompt)


class Netz(RuntimeError):
    def __init__(self, grund):
        super().__init__(grund)
        self.grund = grund


def warte(bis, s=5.0):
    ende = time.monotonic() + s
    while time.monotonic() < ende and not bis():
        time.sleep(0.01)
    return bis()


def main():
    # ── A Schalter ──
    e = GD.einstellung()
    check("A Schalter Ordi nur rg, Frist 20 s", e["ordi"] == ["rg"] and e["ordi_frist_s"] == 20 and GD.ordi_frist() == 20, e)
    check("A außerhalb der EXE-Sitzung nie", not GD.an("rg") and not GD.an("kp") and not GD.teile_an())
    check("A Handsatz-Schalter gilt nur zusammen mit dem ganzen Diktat", not NB.handsatz_an("rg"))
    s = O.sitzung(KNIE)
    check("A rg-Sitzung rechnet das ganze Diktat", s.ganz)
    with s.ort():
        check("A in der Sitzung an, Teile gleichzeitig, Handsatz an", GD.an("rg") and GD.teile_an() and NB.handsatz_an("rg"))
    check("A danach wieder aus", GD.ORDI.get() == "" and BT.QUELLE.get() is None and not GD.an("rg"))
    check("A kp nie", not O.sitzung(KNIE, kz="kp").ganz and not GD.an("kp", uebung=False))
    check("A Leiste: ⟲ nur für rg", "neu_ordnen" in [z["ereignis"] for z in NBS.leiste("rg")]
          and "neu_ordnen" not in [z["ereignis"] for z in NBS.leiste("kp")] + [z["ereignis"] for z in NBS.leiste()])

    # ── P Parität über alle rg-Fälle der Übung, KI am Ende bzw. nach jeder Pause ──
    arbeit = [(i, j) for i in range(len(FAELLE)) for j in (False, True) if not j or len(FAELLE[i].get("ereignisse") or []) > 1]
    with mp.get_context("fork").Pool(min(4, os.cpu_count() or 1)) as p:
        rot = [x for x in p.map(pruefe, arbeit, 8) if x[1]]
    check(f"P EXE-Sitzung = Übung: {len(arbeit) - len(rot)}/{len(arbeit)} Läufe, {len(FAELLE)} Fälle", not rot and len(FAELLE) > 200, rot[:4])
    ids = {f["id"] for f in FAELLE}
    for i in ("GANZ-RH3", "GANZ-RH11", "GANZ-RH23", "GANZ-ERGAENZEN-NACH-FERTIG", "GANZ-HANDKORREKTUR", "HW-HAND-1"):
        check(f"P {i} dabei", i in ids)

    # ── F Frist und spätes Ergebnis ──
    fall = next(f for f in FAELLE if f["id"] == "GANZ-RH25-EIN-PUNKT")
    dikt = dict(fall["ereignisse"][0])

    def neu():
        s = O.sitzung(fall["leistungen"])
        s.ereignis(dict(dikt), s.letzter)
        return s
    s, ki = neu(), Ki()
    vorher = s.letzter
    check("F regelbasierter Befund steht sofort da", s.stand.ganzes_diktat["weg"] == "wartet" and "Ergebnis" in vorher and len(vorher) > 500, s.stand.ganzes_diktat)
    check("F Prüfzeile, solange die KI fehlt", s.ganz_pruefen() == [GD.HINWEIS_WARTET])
    lauf, erg = s.ki_beginnt(s.stand), []
    evs = s.ereignisse
    t = threading.Thread(target=lambda: erg.append(s._beschreiben_ganz(s.stand, ki)), daemon=True)
    t.start()
    warte(lambda: ki.rufe)
    check("F EOL wartet in der Frist", s.ki_wartet(vorher) and 15 < s.ki_bis - time.monotonic() <= 20)
    check("F … nicht mehr nach einer Handänderung", not s.ki_wartet(vorher + " Hand."))
    s.ki_bis = time.monotonic() - 1
    check("F nach der Frist wartet EOL nicht, Rechnung läuft weiter", not s.ki_wartet(vorher) and s.ki_laeuft() and "EOL geht" in s.ganz_status(), s.ganz_status())
    ki.los.set()
    t.join(20)
    s.ki_fertig(lauf)
    spaet = s.beschreibung_uebernehmen(erg[0], evs, vorher)
    check("F spätes Ergebnis kommt (nichts geändert)", spaet is not None and spaet.ganzes_diktat["weg"] == "neu" and not s.ganz_pruefen()
          and s.ganz_status() == "✓ Befund geordnet", (erg, s.ganz_status()))
    check("F spätes Ergebnis nie über eine Handänderung", s.beschreibung_uebernehmen(erg[0], evs, s.letzter + " Hand.") is None)
    # weiter diktiert, während die KI rechnet → alter Lauf liefert nichts
    s, ki, erg = neu(), Ki(), []
    st0 = s.stand
    t = threading.Thread(target=lambda: erg.append(s._beschreiben_ganz(st0, ki)), daemon=True)
    t.start()
    warte(lambda: ki.rufe)
    s.ereignis({"art": "diktat", "text": "Kein Gelenkserguss."}, s.letzter)
    ki.los.set()
    t.join(20)
    check("F inzwischen weiter diktiert → alter Lauf liefert nichts", erg == [None], erg)
    # „Fertig“ gleich danach: derselbe Auftrag geht nur einmal hinaus, die Frist läuft weiter
    s, ki = neu(), Ki()
    s.ki_beginnt(s.stand)
    t1 = threading.Thread(target=s._beschreiben_ganz, args=(s.stand, ki), daemon=True)
    t1.start()
    warte(lambda: s._laufend)
    time.sleep(0.3)
    n1, bis1 = len(ki.rufe), s.ki_bis
    s.ereignis({"art": "diktat", "text": "Fertig."}, s.letzter)
    lauf2 = s.ki_beginnt(s.stand)
    erg = []
    t2 = threading.Thread(target=lambda: erg.append(s._beschreiben_ganz(s.stand, ki)), daemon=True)
    t2.start()
    time.sleep(0.2)
    check("F „Fertig“ verlängert die Frist nicht", abs(s.ki_bis - bis1) < 0.3, (s.ki_bis, bis1))
    ki.los.set()
    t2.join(20)
    t1.join(20)
    s.ki_fertig(lauf2)
    check("K derselbe Auftrag nie doppelt", len(ki.rufe) == n1 and erg and erg[0].ganzes_diktat["weg"] == "neu", (n1, len(ki.rufe)))
    # Fall zu → keine weiteren Aufrufe
    s, ki = neu(), Ki()
    s.gilt = lambda: False
    check("F Fall geschlossen → kein Aufruf", s._beschreiben_ganz(s.stand, ki) is None and not ki.rufe)

    # ── K Ausfall ──
    for name, fehler, soll in (("kein Schlüssel", NBS.KeineKI("aus"), 1), ("HTTP 401", Netz("HTTP 401"), 1), ("unbrauchbar", Netz("abgebrochen"), 2),
                               ("Netz weg", Netz("Netz"), 3)):
        s, ki = neu(), Ki()
        alt = s.letzter
        ki.fehler = fehler
        ki.los.set()
        st = s._beschreiben_ganz(s.stand, ki, (0, 0))
        check(f"K {name}: {soll}× versucht, regelbasierter Befund bleibt, Prüfzeile", all(ki.rufe.count(x) == soll for x in ki.rufe) and st.ganzes_diktat["weg"] == "ohne_ki"
              and st.text == alt and st.ganzes_diktat["pruefen"], (len(ki.rufe), st.ganzes_diktat))
        s.stand, s.letzter = st, st.text
        s.ereignis({"art": "diktat", "text": "Befund neu ordnen."}, s.letzter)
        O.einarbeiten(s)
        check(f"K {name}: „Neu ordnen“ versucht es wieder", s.stand.ganzes_diktat["weg"] in ("neu", "repariert", "alt"), s.stand.ganzes_diktat)
    haengt, n = threading.Event(), []

    def ruf():
        n.append(1)
        if len(n) == 1:
            haengt.wait(20)
        return len(n)
    check("K hängender Aufruf: der zweite daneben zählt", NBS.schnellster(ruf, 0.05) == 2)
    haengt.set()

    # ── R Rückweg ohne neue EXE ──
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "ganzes_diktat.json")
        check("R ohne Datei: an wie in den Regeln", NBS.ganz_schalter(p, "rg") and not NBS.ganz_schalter(p, "kp"))
        pathlib.Path(p).write_text('{"rg": "aus", "kp": "an"}', encoding="utf-8")
        check("R Datei „aus“ → aus; „an“ schaltet nie ein", not NBS.ganz_schalter(p, "rg") and not NBS.ganz_schalter(p, "kp"))
        s = O.sitzung(fall["leistungen"])
        s.ereignis(dict(dikt), s.letzter)
        ueb = F.nur_befund([dict(dikt)], [dict(x) for x in fall["leistungen"]], None, kuerzel="rg", antworten={})
        check("R Rückweg = regelbasierter Weg, kein ganzes Diktat", not s.ganz and s.stand.text == ueb["text"]
              and not any(x.get("ganz") for x in s.stand.prompts or []) and not s.ganz_pruefen() and s.ganz_status() == "")
        check("R Leiste ohne ⟲", "neu_ordnen" not in [z["ereignis"] for z in NBS.leiste("rg")])
        pathlib.Path(p).write_text("{kaputt", encoding="utf-8")
        check("R Datei kaputt → Regeln gelten", NBS.ganz_schalter(p, "rg"))
    GD.ordi_sperren("rg", False)
    regeln = GD.einstellung()
    regeln["ordi"] = []
    check("R Kürzel aus der Liste → aus", not O.sitzung(KNIE).ganz)
    regeln["ordi"] = ["rg"]
    mammo = next(f for f in S.faelle_lesen() if f["id"] == "ND-MAMMO-WIE-BISHER")["leistungen"]
    s = O.sitzung(mammo)
    check("R nur Mammographie → wie bisher", s is None or not s.ganz)
    kp, ab = [f for f in S.faelle_lesen() if f.get("art") == "nurbefund" and f.get("kuerzel") == "kp" and not f.get("uebung") and not f.get("bestand")][:25], []
    for f in kp:
        s = O.sitzung(f["leistungen"], f.get("ibl"), f.get("vorbefund"), f.get("senf"), kz="kp")
        if s is not None:
            for ev in f.get("ereignisse") or []:
                s.ereignis(dict(ev), s.letzter)
            u = F.nur_befund([dict(x) for x in f.get("ereignisse") or []], [dict(x) for x in f["leistungen"]], f.get("ibl"), vorbefund=f.get("vorbefund"),
                             kuerzel="kp", senf=f.get("senf"), antworten={})
            if s.ganz or s.stand.text != u["text"]:
                ab.append(f["id"])
    check(f"R kp unverändert ({len(kp)} Fälle)", kp and not ab, ab)

    # ── W Wortlautliste ──
    with tempfile.TemporaryDirectory() as td:
        log = []
        p = os.path.join(td, "befund_texte_{k}.json")
        echt = p.replace("{k}", "rg")
        check("W fehlt → ohne eigene Wortlaute, kein Fehler", NBS.texte_laden(p, "rg", log.append) is None and log)
        q = {"arzt": "rg", "stand": "2026-12-30T10:00", "texte": [], "regeln": [], "hoerfehler": [["Meningus", "Meniskus"]]}
        pathlib.Path(echt).write_text(json.dumps(q), encoding="utf-8")
        a = NBS.texte_laden(p, "rg", log.append)
        check("W geladen; unverändert = dasselbe Objekt", a and a["hoerfehler"] == q["hoerfehler"] and NBS.texte_laden(p, "rg") is a, log)
        time.sleep(0.02)
        pathlib.Path(echt).write_text("{halb", encoding="utf-8")
        check("W kaputt → letzter guter Stand", NBS.texte_laden(p, "rg", log.append) is a and "letzter Stand" in log[-1], log)
        pathlib.Path(echt).write_text(json.dumps(dict(q, arzt="kp")), encoding="utf-8")
        check("W Datei eines anderen Arztes wird nicht genommen", NBS.texte_laden(p, "rg") is a)
        check("W „aus“ → keine", NBS.texte_laden("aus", "rg") is None)

    # ── X Auszug (tools/uebung/befund_texte_export.py): Übungsstand → Datei → EXE, inhaltsgleich ──
    fall = {"leistungen": [{"kurz": "x", "text": "sonografie gastrocnemius medialis rechts", "appc": "", "modalitaet": "Sonographie",
                            "seite": "rechts", "vorlage": "sonografie_gastrocnemius_medialis", "ohne_vorlage": False, "bekannt": True}],
            "ereignisse": [{"art": "diktat", "text": "Muskelfaserriss des Musculus gastrocnemius medialis, Pedret 2b."}]}
    antwort = json.dumps({"abschnitte": {"A": {
        "befund": [1, 2, 3, "Kontinuitätsunterbrechung von Muskelfasern des M. gastrocnemius medialis.",
                   "Die übrigen Muskelanteile mit erhaltener regelrechter Faserausrichtung.", 8, 9, 10, 11],
        "ergebnis": ["Muskelfaserriss des M. gastrocnemius medialis rechts, Typ 2B nach Pedret."]}}, "gehoert": [], "pruefen": []})
    ist = O.durch(fall, lambda *_a: antwort)[1]["text"].split("## Ergebnis")[-1]
    check("M diktierter Riss steht im Ergebnis", "Muskelfaserriss" in ist and "Regelrecht" not in ist, ist)
    import befund_texte_export as BX
    import wortlaut_modul as WM
    import wortlaut_texte as WT
    with tempfile.TemporaryDirectory() as td:
        os.makedirs(os.path.join(td, "wortlaut"))
        WM.liste()
        keys = sorted(WT.daten()["zeilen"])[::7]
        pathlib.Path(td, "wortlaut", "rg.json").write_text(json.dumps({"zeilen": {k: {"ok": True} for k in keys}}), encoding="utf-8")
        q, ziel = WM.befund_quelle(td, "rg"), os.path.join(td, "aus.json")
        rc = BX.schreiben(q, ziel, stand="2026-12-30T10:00:00")
        geladen = NBS.texte_laden(ziel, "rg")
        check("X geladen = Quelle der Übung (nichts verloren)", rc[0] == 0 and q["texte"] and geladen == q, (rc, len(q["texte"])))
        check("X gleicher Inhalt in anderer Reihenfolge → nicht neu geschrieben",
              BX.schreiben(dict(q, texte=q["texte"][::-1]), ziel)[1].startswith("aktuell"))
        check("X --pruefen erkennt Abweichung, schreibt nicht", BX.schreiben(dict(q, texte=q["texte"][1:]), ziel, pruefen=True)[0] == 1
              and NBS.texte_laden(ziel, "rg") is geladen)
        check("X leere/geschrumpfte Liste ersetzt die gute nie", BX.schreiben(dict(q, texte=[]), ziel)[0] == 3
              and BX.schreiben(dict(q, texte=q["texte"][:3]), ziel)[0] == 3 and NBS.texte_laden(ziel, "rg") is geladen)
        try:
            BX.auszug(dict(q, neu=1))
            check("X unbekanntes Feld fällt auf", False)
        except ValueError:
            check("X unbekanntes Feld fällt auf", True)


if __name__ == "__main__":
    with F._eingesetzt():
        main()
    print("\nFEHLER:", fails)
    sys.exit(1 if fails else 0)
