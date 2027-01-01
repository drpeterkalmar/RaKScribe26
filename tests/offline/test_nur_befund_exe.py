"""Gate kaiscribe-nur-befund-exe-n1 – Nur-Befund-Ansicht in der Ordi-EXE ≡ Übung „Heute live“ (Georg 15.12.2026).

Georg 15.12.2026: „Ich will in der Ordi aber auch jene Version sehen die ich bei mir zuhause in der Übung habe“ –
Nachtrag: „Schau bitte dass es morgen bei mir sicher funktioniert.“

 P  Paritäts-Gate EXE ≡ Übung: ALLE Soll-Fälle „nurbefund“ (NB-*) laufen durch den EXE-Ablauf (nb_sitzung.Sitzung,
    Ereignis für Ereignis wie nach jeder Pause) und durch den Übungsdienst-Weg (befund_kette.Fassung.nur_befund):
    Text, Marken, Notizen, Ziel, Fertig gleich – und wörtlich = Soll. Dazu Hand-Änderung (basis) und Leisten-Klicks.
 T  Testdiktat des Auftrags „Mäßige medial betonte Femoropatellararthrose rechts. Rest unauffällig.“ wörtlich in
    Beschreibung UND Ergebnis; ✓ / ↶ / ⇄ über die Leiste.
 S  Notausgang „Ansicht alt“ je Arzt (zentrale Datei, „aus“ gewinnt), Sprachbefehl „alte Ansicht“ nie im Befund.
 U  Oberflächen-Helfer ≡ web_app/src/nurBefund.ts (Leisten-Text, Titel am Cursor, Markierung, Statuszeile, Tooltip).
Synthetische Texte, keine Patientendaten.  Aufruf: python3 tests/offline/test_nur_befund_exe.py"""
import json
import os
import pathlib
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "uebung"))
import befund_kette as BK  # noqa: E402
import soll_faelle as S  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅ " if ok else "❌ ") + name + ("" if ok else f"  → {str(detail)[:1200]}"))
    fails += 0 if ok else 1


F = BK.fassung(str(ROOT / "source_code"))


def L(kurz, text, vorlage, seite=None):
    return {"kurz": kurz, "text": text, "appc": "", "modalitaet": "Röntgen", "seite": seite, "vorlage": vorlage,
            "ohne_vorlage": False, "bekannt": True}


KNIE = [L("knie2r", "Kniegelenk re. 2 Ebenen", "kniegelenk_in_2_ebenen", "rechts")]
FELDER = ("text", "diktiert", "grau", "gekoppelt", "rot", "standard", "notizen", "meldungen", "hinweise", "ziel",
          "fertig", "saetze", "befehle")


def sitzung(nbs, leist, ibl=None, vb=None, kz="rg", senf=None, ziel=None):
    """EXE-Weg: Gerüst wie beim Fall-Öffnen (_normalgeruest_pruefen → _nb_geruest) → nb_sitzung.Sitzung."""
    n = F._normal(leist, ibl, vb, kz, nur_befund=True)   # §14: Nur-Befund-Fall (_nb_fall_an) → auch Mammo
    if n is None:
        return None                                       # kein Gerüst → alte Ansicht (z. B. kp + Mammo)
    _ng, g, _i = n
    ctx = F.kontext(leist, ibl, lambda _p: "", vb, kz)
    ibl_saetze = [z for zs in (g.ibl.eingesetzt.values() if g.ibl is not None else []) for z in zs]
    s = nbs.Sitzung(g.intern, F.templates, ctx.cas, ibl_saetze, ziel=ziel, senf=senf, vorbefund=vb,
                    leistungen=list(leist or []), kuerzel=kz)
    s.start()
    return s


def gleich(a, b):
    return {k: a.get(k) for k in FELDER} == {k: b.get(k) for k in FELDER}


def unterschied(a, b):
    return {k: (a.get(k), b.get(k)) for k in FELDER if a.get(k) != b.get(k)}


with F._eingesetzt():
    import nb_sitzung as NBS  # noqa: E402
    import nur_befund as NB  # noqa: E402
    import befund_regeln as br  # noqa: E402
    import befund_texte as BT  # noqa: E402
    import seitenregel as SR  # noqa: E402
    # kaiscribe-ganzes-diktat-ordi-n1: dieses Gate prüft den regelbasierten Weg (kp und Rückweg: Kürzel aus ganzes_diktat.ordi
    # bzw. ganzes_diktat.json „aus“); die Ordi MIT ganzem Diktat prüft test_ganzes_diktat_ordi.py
    NB.gd.ordi_sperren("rg", True)

    # ── P Paritäts-Gate über alle NB-Soll-Fälle ──
    faelle = [f for f in S.faelle_lesen() if f.get("art") == "nurbefund"]
    ok_n, rot = 0, []
    for f in faelle:
        leist = [dict(x) for x in f.get("leistungen") or []]
        ibl = [dict(x) for x in f.get("ibl") or []] or None
        vb, kz, senf = f.get("vorbefund"), f.get("kuerzel") or "rg", f.get("senf")
        if f.get("uebung") and F.mammo_sicht(leist, f["uebung"]):
            kz = f["uebung"]                      # mamma-geruest-oeffnen-n1: Brustfall eines anderen Arztes, wie soll_faelle.exe_ist
        evs = [dict(e) for e in f.get("ereignisse") or []]
        # kaiscribe-ursula-1812-rh23-rh30-text-n1: Seiten-Regel-Fälle (kaiscribe-seitenregel-n1) rechnen mit ihrer Stufe –
        # EXE-Sitzung und Übung gleich (wie soll_faelle.exe_ist); ohne Angabe = Regeldatei
        S._seitenregel_modus(F, f.get("seitenregel_modus"))
        os.environ.pop("KAISCRIBE_GEORG_WORTLAUTE", None)
        if f.get("wortlaut_regeln"):              # kaiscribe-wortlaut-antippen-n1: bestätigte Wahl des Falls, für EXE und Übung
            _wl = os.path.join(tempfile.mkdtemp(), "georg_wortlaute.json")
            with open(_wl, "w", encoding="utf-8") as _g:
                json.dump({"eintraege": f["wortlaut_regeln"]}, _g, ensure_ascii=False)
            os.environ["KAISCRIBE_GEORG_WORTLAUTE"] = _wl
        SR.TEST_MODUS = f.get("seitenregel_modus")   # dieselbe Stufe auch für die hier geladene EXE-Sitzung
        try:
            s = sitzung(NBS, leist, ibl, vb, kz, senf)
            if s is None and f.get("bestand"):    # Knochendichte allein aus der Vidierliste: die EXE öffnet trotzdem Nur Befund (RaKScribe._cas_leistungen_holen,
                gut, grund = S.vergleichen(f, S.exe_ist(F, f))[:2]   # leeres Gerüst + bestehender Befund) → dieselbe Sitzung wie die Übung
                ok_n += bool(gut)
                if not gut:
                    rot.append((f["id"], str(grund)[:200], False))
                continue
            if s is None:                         # EXE: keine Sitzung (alte Ansicht) ≡ Übung: kein Nur-Befund
                ueb = F.nur_befund([dict(e) for e in evs], leist, ibl, vorbefund=vb, kuerzel=kz, senf=senf, antworten={})   # wie der Browser
                if ueb is None and not (f.get("soll") or "").strip():
                    ok_n += 1
                elif leist and all(x.get("ohne_vorlage") for x in leist):
                    ok_n += 1     # nur Leistungen ohne Vorlage: kein Normal-Gerüst → EXE und Übung (nbAn) ohne NB-Sitzung; Soll gilt der Nur-Befund-Funktion (Dienst)
                elif f.get("browser") is False and f.get("browser_grund"):
                    ok_n += 1     # dokumentierter offener Punkt (z. B. Einzel-DEXA ohne Normalgerüst, Bericht 21.12.2026): Soll gilt der EXE-Kette
                else:
                    rot.append((f["id"], "EXE ohne Gerüst, Übung/Soll mit", False))
                continue
            for ev in evs:                       # wie die EXE: nach jeder Pause ein Ereignis, Feld = letzter Stand
                st = s.ereignis(dict(ev), s.letzter)
            exe = (s.stand if evs else s.start()).als_dict()
            ueb = F.nur_befund([dict(e) for e in evs], leist, ibl, vorbefund=vb, kuerzel=kz, senf=senf, antworten={})   # wie der Browser
            soll_ok = S.norm(br.ergebnis_nummerieren(exe["text"])) == S.norm(f.get("soll"))
            if f.get("soll_mit_ki") or f.get("uebung") or f.get("texte"):   # TX-*: Soll gilt mit den bestätigten Texten (nur Übung); GANZ-*: Soll gilt mit ganzem Diktat (nur Übung) –
                # RH43: Soll enthält die Diagnose→Beschreibung (Attrappe) – Soll über
                soll_ok = S.vergleichen(f, S.exe_ist(F, f))[0]   # die EXE-Kette mit Antworten, Parität ohne KI wie oben
                BT.QUELLE.set(None)              # nächster Fall: EXE wieder ohne Übungs-Texte
            if gleich(exe, ueb) and soll_ok:
                ok_n += 1
            else:
                rot.append((f["id"], unterschied(exe, ueb), soll_ok))
        except Exception as e:  # noqa: BLE001
            rot.append((f["id"], repr(e), False))
    S._seitenregel_modus(F, None)
    SR.TEST_MODUS = None
    os.environ.pop("KAISCRIBE_GEORG_WORTLAUTE", None)
    check(f"P1 Paritäts-Gate EXE ≡ Übung ≡ Soll: {ok_n}/{len(faelle)} NB-Fälle", not rot and len(faelle) >= 20, rot[:3])

    # Hand-Änderung: Feld von Hand geändert → ab jetzt Grundlage (wie App.tsx nbRechnen / Dienst basis)
    s = sitzung(NBS, KNIE)
    st1 = s.ereignis({"art": "diktat", "text": "Geringgradige Gonarthrose medial."}, s.letzter)
    hand = st1.text.replace("Unauffällige Weichteile.", "Unauffällige Weichteile. Eigener Satz von Hand.")
    st2 = s.ereignis({"art": "diktat", "text": "Kein Gelenkerguss."}, hand)
    ueb = F.nur_befund([{"art": "diktat", "text": "Kein Gelenkerguss."}], KNIE, None, None, "rg", basis=hand)
    check("P2 von Hand geändert → Grundlage, EXE ≡ Übung (basis)", s.basis == hand and gleich(st2.als_dict(), ueb)
          and "Eigener Satz von Hand." in st2.text, unterschied(st2.als_dict(), ueb))
    check("P3 Vorschau (laufender Abschnitt) ändert den Stand nicht", (lambda v: v is not None and s.ereignisse
          and len(s.ereignisse) == 1)(s.vorschau("Mäßiger Gelenkerguss", s.letzter)))

    # Leisten-Klicks = derselbe Sprachbefehl → EXE ≡ Übung
    s = sitzung(NBS, KNIE)
    folge = ["Gelenkspalt medial gering verschmälert.",
             NBS.leisten_text("unauffaellig", 1, ""), NBS.leisten_text("seite_wechseln"), NBS.leisten_text("rueckgaengig")]
    for t in folge:
        s.ereignis(NBS.ereignis_aus(t), s.letzter)
    ueb = F.nur_befund([{"art": "diktat", "text": t} for t in folge], KNIE, None, None, "rg")
    check("P4 Leiste ✓ ⇄ ↶ (als Sprachbefehl) EXE ≡ Übung", gleich(s.stand.als_dict(), ueb),
          unterschied(s.stand.als_dict(), ueb))
    # Markierung überdiktieren
    s = sitzung(NBS, KNIE)
    st = s.ereignis(NBS.ereignis_aus("Geringgradige Gonarthrose medial."), s.letzter)
    m = NBS.marke_aus(st.text, st.text.index("Geringgradige"), st.text.index("Geringgradige") + len("Geringgradige"))
    st = s.ereignis(NBS.ereignis_aus("Mäßige", m), s.letzter)
    ueb = F.nur_befund([{"art": "diktat", "text": "Geringgradige Gonarthrose medial."},
                        {"art": "ersetzen", "alt": m["alt"], "nr": m["nr"], "text": "Mäßige"}], KNIE, None, None, "rg")
    # diagnose-beschreibung-n1 (Georg 16.12.2026 „Wir sagen diagnose und du beschreibst“): im Befund steht die Beschreibung
    # (K&L-Standardsatz des Grades), die Diagnose steht im Ergebnis
    check("P5 Markierung überdiktiert EXE ≡ Übung, Beschreibung UND Ergebnis", gleich(st.als_dict(), ueb)
          and "Mäßiggradige Gonarthrose" in st.text.split("## Ergebnis")[1]
          and "mäßiggradige Gelenksspaltverschmälerung" in st.text.split("## Ergebnis")[0] and s.marke is None,
          unterschied(st.als_dict(), ueb) or st.text)

    # ── T Testdiktat des Auftrags ──
    TD = "Mäßige medial betonte Femoropatellararthrose rechts. Rest unauffällig."
    s = sitzung(NBS, KNIE)
    st = s.ereignis(NBS.ereignis_aus(TD), s.letzter)
    bef, erg = st.text.split("## Befund", 1)[1].split("## Ergebnis")[0], st.text.rsplit("## Ergebnis", 1)[1]
    satz = "Mäßige medial betonte Femoropatellararthrose rechts"
    kl3 = "Femoropatellar mäßiggradige Gelenksspaltverschmälerung mit mäßigen Osteophyten und subchondraler Sklerosierung."
    check("T1 Testdiktat: Beschreibung (K&L Grad 3, femoropatellar) im Befund, Diagnose wörtlich + K&L im Ergebnis, nicht rot",
          kl3 in bef and "arthrose" not in bef.lower() and erg.strip().startswith(satz + " (Arthrose Grad 3 nach Kellgren")
          and not st.rot, st.text)
    st = s.ereignis(NBS.ereignis_aus(NBS.leisten_text("seite_wechseln")), s.letzter)
    check("T2 ⇄ Seite wechseln: Titel/Befund/Ergebnis links", "Kniegelenk links" in st.text
          and "Femoropatellararthrose links" in st.text and "rechts" not in st.text, st.text)
    st = s.ereignis(NBS.ereignis_aus(NBS.leisten_text("rueckgaengig")), s.letzter)
    check("T3 ↶ Rückgängig: wieder rechts", "Kniegelenk rechts" in st.text and satz in st.text, st.text)
    s2 = sitzung(NBS, KNIE)
    st = s2.ereignis(NBS.ereignis_aus(NBS.leisten_text("unauffaellig", 0)), s2.letzter)
    check("T4 ✓ ohne Diktat = „Alles unauffällig.“ (Gerüst bleibt, nichts rot)", not st.rot and "## Ergebnis" in st.text
          and NBS.leisten_text("unauffaellig", 0) == "Alles unauffällig.")
    st = s.ereignis(NBS.ereignis_aus("Fertig."), s.letzter)
    check("T5 „Fertig“ diktiert → EOL vormerken (einmal), nie im Befund", s.fertig_neu(st) and s.eol.vorgemerkt
          and not s.fertig_neu(st) and "Fertig" not in st.text)
    st = s.ereignis(NBS.ereignis_aus("Zur Korrektur."), s.letzter)
    check("T6 „Zur Korrektur“ → Ziel Schreibraum (einmal gemeldet)", s.ziel_aus_stand(st) == NB.ZIEL_SCHREIBRAUM
          and s.ziel_aus_stand(st) is None and s.ziel == NB.ZIEL_SCHREIBRAUM)
    check("T7 Ziel-Knopf schaltet um", s.ziel_umschalten() == NB.ZIEL_VIDIERLISTE and s.ziel == NB.ZIEL_VIDIERLISTE)
    s.eol = NB.EolVormerkung()
    check("T8 EOL während Einarbeitung vorgemerkt, danach genau einmal", s.eol.eol(1) == "vorgemerkt"
          and not s.eol.eingearbeitet(1) and s.eol.eingearbeitet(0) and not s.eol.eingearbeitet(0))

    # ── S Notausgang „Ansicht alt“ ──
    with tempfile.TemporaryDirectory() as td:
        p = str(pathlib.Path(td) / "Daten" / "nur_befund.json")
        check("S1 ohne Datei: rg an, kp aus (Standard wie Übung)", NBS.ansicht_an("rg", None, NBS.schalter_lesen(p))
              and not NBS.ansicht_an("kp", None, NBS.schalter_lesen(p)))
        NBS.schalter_schreiben(p, "RG", "aus", wer="TEST")
        d = NBS.schalter_lesen(p)
        check("S2 rg=aus zentral → alte Ansicht (gewinnt auch gegen config NUR_BEFUND)", not NBS.ansicht_an("rg", None, d)
              and not NBS.ansicht_an("rg", "rg,kp", d) and d["_protokoll"][-1]["wer"] == "TEST")
        NBS.schalter_schreiben(p, "rg", "an")
        check("S3 rg=an → wieder Nur Befund, kp unberührt", NBS.ansicht_an("rg", None, NBS.schalter_lesen(p))
              and not NBS.ansicht_an("kp", None, NBS.schalter_lesen(p)))
        pathlib.Path(p).write_text("{kaputt", encoding="utf-8")
        check("S4 kaputte Datei → Standard (rg an)", NBS.ansicht_an("rg", None, NBS.schalter_lesen(p)))
        check("S5 Formen: {befunder:{rg:aus}}, {rg:{ansicht:aus}}, true/false, „alt“",
              NBS.schalter_wert({"befunder": {"RG": "aus"}}, "rg") == "aus"
              and NBS.schalter_wert({"rg": {"ansicht": "aus"}}, "rg") == "aus"
              and NBS.schalter_wert({"rg": True}, "rg") == "an" and NBS.schalter_wert({"rg": "alt"}, "rg") == "aus"
              and NBS.schalter_wert({}, "rg") == "")
        check("S6 config NUR_BEFUND = aus → niemand; Pfad „aus“ → keine Datei",
              not NBS.ansicht_an("rg", "aus", {}) and NBS.schalter_lesen("aus") == {})
    for t, rest, gef in (("Alte Ansicht.", "", True), ("Gelenkspalt medial gering verschmälert. Alte Ansicht.",
                                                       "Gelenkspalt medial gering verschmälert.", True),
                         ("Zurück zur alten Ansicht.", "", True), ("Die alte Ansicht der Aufnahme.", None, False)):
        r, g = NBS.alte_ansicht_heraus(t)
        check(f"S7 Sprachbefehl „alte Ansicht“: {t!r}", g == gef and (rest is None or r.strip() == rest), (r, g))

    # ── U Oberfläche ≡ nurBefund.ts ──
    check("U1 Leiste aus nur_befund_regeln.json: ✓ ≡ ⊘ S S✎ ⇄ ↶ ⚠✕ ⏎", [z["zeichen"] for z in NBS.leiste()]
          == ["✓", "≡", "⊘", "S", "S✎", "⇄", "↶", "⚠✕", "⏎"])
    check("U2 Tooltip: Name, Wirkung, Sprache, Taste", all(x in NBS.tooltip(NBS.leiste()[6]) for x in
                                                           ("Rückgängig", "Sprache:", "Taste: Strg+Z")))
    T = "## Kniegelenk rechts in 2 Ebenen\n\n## Befund\nSatz.\n\n## Ergebnis\nPunkt."
    check("U3 Titel am Cursor (Befund → Titel, Ergebnis → keiner)", NBS.titel_am_cursor(T, T.index("Satz"))
          == "Kniegelenk rechts in 2 Ebenen" and NBS.titel_am_cursor(T, len(T)) == "")
    check("U4 ⊘ ohne Abschnitt am Cursor nicht anwendbar, mit Titel = „<Titel> nicht durchgeführt.“",
          NBS.leisten_text("nicht_durchgefuehrt", 0, "") is None
          and NBS.leisten_text("nicht_durchgefuehrt", 0, "Knie") == "Knie nicht durchgeführt.")
    t2 = "abc Satz abc"
    check("U5 Markierung: zweites Vorkommen nr=1, leer → None", NBS.marke_aus(t2, 9, 12) == {"alt": "abc", "nr": 1,
          "von": 9, "bis": 12} and NBS.marke_aus(t2, 3, 4) is None and NBS.marke_aus(t2, 5, 5) is None)
    check("U6 Statuszeile wie Übung", NBS.status_text(True, False, 0, False) == "● Aufnahme"
          and NBS.status_text(True, True, 2, False) == "⟳ wird eingearbeitet (2)"
          and NBS.status_text(False, False, 0, True) == "⟳ wird eingearbeitet (1) · EOL vorgemerkt"
          and NBS.status_text(False, False, 0, False) == "✓ fertig")
    ts = (ROOT / "web_app" / "src" / "nurBefund.ts").read_text(encoding="utf-8")
    check("U7 Leisten-Texte wörtlich wie nurBefund.ts", all(f"'{NBS.leisten_text(e, n)}'" in ts for e, n in
          (("unauffaellig", 1), ("unauffaellig", 0), ("seite_wechseln", 0), ("rueckgaengig", 0), ("senf_alle", 0), ("senf_einarbeiten", 0),
           ("unveraendert", 0), ("pruef_weg", 0))))
    mk = NBS.marken(NB.Stand(text="abcdef", grau=[[0, 3]], diktiert=[[2, 4]], rot=[[4, 6]], gekoppelt=[[9, 12]]),
                    "abcdef")
    check("U8 Marken: Vorrang rot > diktiert > grau (Überlappung → höhere), ungültige weg",
          mk == {"nb_rot": [(4, 6)], "nb_diktiert": [(2, 4)]}, mk)
    check("U9 Hinweis für Georg steht im Code", "⋯ → Alte Ansicht" in NBS.FALLS_ES_KLEMMT)

    # Übungsdienst nutzt denselben Aufruf (fall_rendern)
    kette = (ROOT / "tools" / "uebung" / "befund_kette.py").read_text(encoding="utf-8")
    check("P6 Übungsdienst rechnet mit nur_befund.fall_rendern (ein Weg)", "nb.fall_rendern(" in kette
          and "nb.fall_rendern(" in (ROOT / "source_code" / "nb_sitzung.py").read_text(encoding="utf-8"))

print(f"\n{'ALLES GRÜN' if not fails else f'FEHLER: {fails}'}")
sys.exit(1 if fails else 0)
