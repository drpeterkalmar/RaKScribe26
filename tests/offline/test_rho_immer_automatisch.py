"""Gate kaiscribe-rho-immer-automatisch-n1 (Georg Riegler 31.12.2026, bis auf Widerruf: „Rho muss immer überall automatisch in
die Diktate rein“): Rho-Schlussbefund ohne Diktat „Rho“ – Nur Befund (EXE-Sitzung), Kompakt, klassischer Weg,
Übungs-Gerüst, SpeechMagic-Fenster. Bedingungen unverändert (Score ≥ 7, LWS/BWS, sicher keine DEXA in 2 Jahren = Rho-Zeile
der Senf-Ablage). Keine Patientendaten.  Aufruf: python3 tests/offline/test_rho_immer_automatisch.py"""
import json
import os
import pathlib
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import exe_stubs  # noqa: E402,F401
import ordi_ganz as O  # noqa: E402

NB, F, BR = O.NB, O.F, O.BR
with F._eingesetzt():
    import kompakt as KP  # noqa: E402
    import pipeline as PL  # noqa: E402
    import rho_auto as RA  # noqa: E402
    import sm_einfuegen as SM  # noqa: E402
fails = 0
TITEL, ERG, OST = BR.RHO_TITEL, BR.RHO_ERGEBNIS, "steopenischer Knochenaspekt"


def check(name, ok, detail=""):
    global fails
    print(("✅ " if ok else "❌ ") + name + ("" if ok else f"  → {str(detail)[:1500]}"))
    fails += 0 if ok else 1


def L(kurz, text, vorlage, seite=None, ziffer=1):
    return {"kurz": kurz, "text": text, "appc": "", "modalitaet": "Röntgen", "seite": seite, "vorlage": vorlage,
            "ohne_vorlage": False, "bekannt": True, "ziffer": ziffer}


LWS = L("lws", "Lendenwirbelsäule in 2 Ebenen", "lendenwirbelsäule_in_2_ebenen")
BWS = L("bws", "Brustwirbelsäule in 2 Ebenen", "brustwirbelsäule_in_2_ebenen")
BUE = L("bü", "Beckenübersicht", "beckenübersicht_stehend", ziffer=2)
HAND = L("handr", "Hand rechts in 2 Ebenen", "hand_in_2_ebenen", "rechts")
for x in (LWS, BWS, BUE, HAND):
    if x["vorlage"] not in F.templates:
        n = x["text"].split()[0].lower()
        x["vorlage"] = next(k for k in F.templates if k.startswith(n))


def senf(score=8, region="LWS", rho=True, bef="unauffaellig"):
    z = [f"Rho: Score {score}/10 an der {region} (61 %); keine DEXA im Haus. Knochendichtemessung (DEXA) empfohlen."] if rho else []
    return {"status": "fertig", "befund": bef, "v": 2, "zeilen": z, "eintraege": {}}


def einmal(t):
    return t.count(TITEL) == 1 and t.count(ERG) == 1 and t.rstrip().endswith(ERG)


def nb(*a, **k):
    with F._eingesetzt():
        return _nb(*a, **k)


def _nb(leist, s, *diktat, kz="rg"):
    x = O.sitzung(leist, senf=s, kz=kz)
    for d in diktat:
        if callable(d):
            x.ereignis({"art": "diktat", "text": "Kein Erguss."}, d(x.letzter))
        else:
            x.ereignis({"art": "diktat", "text": d}, x.letzter)
        O.einarbeiten(x)
    return O.feld(x)


# ── Nur Befund ──
for kz in ("rg", "kp"):
    for leist, r in ((LWS, "LWS"), (BWS, "BWS")):
        t = nb([leist], senf(8, r), kz=kz)
        check(f"{kz} {r} Score 8, nichts diktiert: Text einmal am Ende, osteopen", einmal(t) and OST in t
              and "Der Score von 8" in t, t)
    t = nb([LWS], senf(8), "Osteochondrose L5/S1.", kz=kz)
    check(f"{kz}: nach Diktat einmal am Ende", einmal(t) and "steochondrose" in t, t)
    t = nb([LWS, BUE], senf(8), "Osteochondrose L5/S1.", kz=kz)
    check(f"{kz} LWS + Becken: einmal, ganz am Ende", einmal(t) and "Becken" in t.split(TITEL)[0], t)
    t = nb([LWS], senf(8), "Osteochondrose L5/S1. Rho 8.", kz=kz)
    check(f"{kz}: Rho selbst diktiert → einmal", einmal(t) and "Rho 8" not in t, t)
    t = nb([LWS], senf(8), "Osteochondrose L5/S1.", "Rho 9.", kz=kz)
    check(f"{kz}: eigener Abschnitt „Rho 9.“ → einmal, mit der diktierten Zahl", einmal(t) and "Der Score von 9" in t, t)
    t = nb([LWS], senf(8), "Osteochondrose L5/S1.", "Rho 9.", "Kein Rho.", kz=kz)
    check(f"{kz}: „Rho 9.“ – „Kein Rho.“ → nichts", TITEL not in t and "Rho" not in t, t)
    t = nb([LWS], senf(8), "Osteochondrose L5/S1.", "Kein Rho.", "Spondylose.", kz=kz)
    check(f"{kz}: „Kein Rho“ → weg und bleibt weg", TITEL not in t and ERG not in t and "osteopen" not in t.lower()
          and "Rho" not in t, t)

for name, leist, s in (("Score 6", LWS, senf(6)), ("DEXA < 2 Jahre/unbekannt (keine Rho-Zeile)", LWS, senf(rho=False)),
                       ("Hand", HAND, senf(rho=False)), ("Hand trotz Zeile", HAND, senf(8, "Hand")),
                       ("Becken", BUE, senf(8, "Becken"))):
    for d in ((), ("Keine Fraktur.",)):
        a, b = nb([leist], s, *d), nb([leist], None, *d)
        check(f"{name}{' mit Diktat' if d else ''}: kein Rho-Text, Befund unverändert", TITEL not in a and a == b, a + "\n---\n" + b)


def ohne_rho(t):
    return t.split(TITEL)[0].rstrip()


t = nb([LWS], senf(8), "Osteochondrose L5/S1.", ohne_rho, "Spondylose.")
check("Von Hand gestrichen → kommt nach weiterem Diktat nicht wieder", TITEL not in t and ERG not in t, t)
t = nb([LWS], senf(8), "Osteochondrose L5/S1.", lambda x: x.replace("Osteochondrose", "Schwere Osteochondrose", 1), "Spondylose.")
check("Handänderung daneben → Rho-Text bleibt einmal am Ende", einmal(t), t)

# ── Kompakt-Vorschlag und Übungs-Gerüst = Nur Befund ohne Diktat ──
def kompakt(leist, s, kz):
    with F._eingesetzt():
        return KP.vorschlag(leist, F.templates, senf=s, ctx=F.kontext(leist, None, lambda _p: "", None, kz), ibl_bausteine=[])


for leist in ([LWS], [LWS, BUE]):
    for kz in ("rg", "kp"):
        v = kompakt(leist, senf(8), kz)
        check(f"Kompakt-Vorschlag {kz} ({len(leist)}): Text einmal am Ende, osteopen", einmal(v.text) and OST in v.text, v.text)
v = kompakt([LWS], senf(6), "kp")
check("Kompakt Score 6: nichts", TITEL not in v.text, v.text)
import geruest as G  # noqa: E402
for leist in ([LWS], [LWS, BUE]):
    roh = {"nr": "999001", "leistungen": leist, "senf": senf(8), "ibl_liste": []}
    with F._eingesetzt():
        a = G.Ks(str(O.ROOT / "source_code")).fall(roh, ["rg", "kp"], None, None)
    a = a[0] if isinstance(a, tuple) else a
    check(f"Übungs-Gerüst rg = Nur Befund ohne Diktat ({len(leist)})", einmal(a["rg"]["text"])
          and a["rg"]["text"].strip() == nb(leist, senf(8)).strip(), a["rg"]["text"] + "\n---\n" + nb(leist, senf(8)))
    check(f"Übungs-Gerüst kp: Rho-Text einmal ({len(leist)})", einmal(a["kp"]["text"]), a["kp"])

# ── klassischer Weg ──
def klass(diktat, score):
    tpl = F.templates[LWS["vorlage"]]
    rep = f"## Lendenwirbelsäule in 2 Ebenen\n\n## Befund\n{tpl['body'].split(chr(10), 2)[2]}\n\n## Ergebnis\n{tpl['ergebnis']}"
    k = F.kontext([LWS], None, lambda _p: rep, None, "xx")
    k.rho_auto = score
    with F._eingesetzt():
        return PL.befund_aus_diktat(diktat, k).report


for d, s, n in (("LWS: Osteochondrose L5/S1.", 8, 1), ("LWS: Osteochondrose L5/S1. Rho 8.", 8, 1),
                ("LWS: Osteochondrose L5/S1. Kein Rho.", 8, 0), ("LWS: Osteochondrose L5/S1.", None, 0)):
    t = klass(d, s)
    check(f"klassisch „{d}“ Beleg {s}: {n}×", t.count(TITEL) == n and t.count(ERG) == n, t)

# ── SpeechMagic-Fenster ──
KURZ = "Rho-Score 8/10, Abklärung mittels DEXA empfohlen."
for ibl in (False, True):
    z, zs = SM.senf_zeilen(senf(8), ibl)
    check(f"SM eine Untersuchung (SM_IBL {ibl}): ganzer Text am Ende, keine Kurzangabe, keine Leerzeile",
          z == "fertig" and zs[-4:-1] == RA.sm_block(8) and "" not in zs and sum("Rho:" in x for x in zs) == 0, zs)
zwei = dict(senf(8), befund="auffaellig")
zwei["eintraege"] = {
    "1": {"art": "Röntgen", "untersuchung": "LWS", "befund": "auffaellig", "status": "fertig", "zeilen": []},
    "2": {"art": "Röntgen", "untersuchung": "Knie re", "befund": "auffaellig", "status": "fertig", "zeilen": []}}
zwei["zeilen"] = ["RH 5 · LWS · Befund: Osteochondrose L5/S1.", "RH 5 · LWS · Ergebnis: Osteochondrose L5/S1.",
                  "RH 5 · Knie re · Befund: Gelenkerguss.", "RH 5 · Knie re · Ergebnis: Gelenkerguss."] + zwei["zeilen"]
z, zs = SM.senf_zeilen(zwei)
check("SM mehrere Untersuchungen: einmal, ganz am Ende", z == "fertig" and zs[-4:-1] == RA.sm_block(8)
      and sum(TITEL in x for x in zs) == 1 and not any(KURZ in x or x.startswith("Rho:") for x in zs)
      and any("Gelenkerguss" in x for x in zs) and ("" not in zs or zs[-5] == ""), zs)
ohne = SM.senf_zeilen(senf(6))[1]
check("SM Score 6 und ohne Rho-Zeile: kein Schlussbefund", not any(TITEL in x for x in ohne + SM.senf_zeilen(senf(rho=False))[1]), ohne)
zs = SM.senf_zeilen(senf(8), rho={"text": "LWS: Osteochondrose. Rho 8."})[1]
check("SM: selbst diktiertes Rho gewinnt", not any(TITEL in x for x in zs), zs)
zs = SM.senf_zeilen(senf(8), rho={"weg": True})[1]
check("SM: gestrichen → weder Text noch Kurzangabe", not any("Rho" in x or TITEL in x for x in zs), zs)
voll = SM.senf_zeilen(zwei)[1]
txt = "Diktat.\r\n" + "\r\n".join(voll)
check("SM: steht der Text, gilt er nicht als gestrichen; „Übernehmen“ (Endzeile weg) auch nicht",
      not RA.sm_gestrichen(txt, voll) and not RA.sm_gestrichen(txt.replace(voll[-1], ""), voll))
check("SM: nur der Rho-Text gestrichen → erkannt", RA.sm_gestrichen("Diktat.\r\n" + "\r\n".join(voll[:-4]), voll))
check("SM: ganzer Vorschlag weg → nicht als Rho-Streichung gewertet", not RA.sm_gestrichen("Diktat.", voll))
check("SM: IB-Lab-Block kommt vor den Rho-Text", SM.ibl_stelle(SM.senf_zeilen(senf(8))[1][:-1])
      <= SM.senf_zeilen(senf(8))[1].index(RA.SM_TITEL))
check("SM: steht der Vorschlag im Fenster, ist nichts neu (nie doppelt)", SM.neue_zeilen(voll, txt) == [], SM.neue_zeilen(voll, txt))

# ── Schalter und Merkdatei ──
with tempfile.TemporaryDirectory() as tmp:
    datei, ordner = os.path.join(tmp, "rho_automatisch.json"), os.path.join(tmp, "rho_satz")
    pathlib.Path(datei).write_text(json.dumps({"modus": "aus"}), encoding="utf-8")
    check("Schalter aus gelesen", RA.schalter_lesen(datei) is False)
    alt = SM.senf_zeilen(senf(8))[1]
    check("Schalter aus: überall Stand wie bis 30.12.2026", nb([LWS], senf(8)) == nb([LWS], None) and klass("LWS: Osteochondrose.", RA.score_fuer(senf(8))).count(TITEL) == 0
          and alt == ["unauffällig", alt[-1]], alt)
    pathlib.Path(datei).write_text("{kaputt", encoding="utf-8")
    check("Schalterdatei kaputt/fehlt → an", RA.schalter_lesen(datei) and RA.schalter_lesen(datei + "x"))
    check("Merkdatei geschrieben, nur Nummern", RA.merken("123456", ordner) and RA.merk_da("123456", ordner)
          and not RA.merken("../x", ordner) and os.listdir(ordner) == ["123456.txt"])
    RA.fall_oeffnen("123456", datei, ordner)
    check("Fall mit Merkdatei neu geöffnet: Text kommt nicht wieder", TITEL not in nb([LWS], senf(8), "Osteochondrose."))
    RA.fall_oeffnen("123457", datei, ordner)
    check("nächster Fall: Text kommt wieder", einmal(nb([LWS], senf(8))))

print(f"\n{'OK' if not fails else str(fails) + ' FEHLER'}")
sys.exit(1 if fails else 0)
