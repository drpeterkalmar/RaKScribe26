"""Gate senf-je-untersuchung-n1 (Peter 30.11.2026, RaK Senf, Antwort auf 3.33.6): „Bitte beim Senf die Untersuchungen
voneinander trennen und nicht zusammen mischen.“ Die VM (ris-mods opus_senf, senf-je-untersuchung-n1) schreibt je Untersuchung eine eigene
Zeile mit eigenem Kopf; KaiScribe zeigt je Block Titel + Zeilen (SpeechMagic + Senf-Feld), unauffälliger Block als EINE
Zeile, IB-Lab-/Rho-/Vara-Zeilen beim Block ihres Moduls. Alte Ablagen (ein Kopf „lws,bü“) wie in 3.33.6.
Synthetische Texte, keine Patientendaten.  Aufruf: python3 tests/offline/test_senf_je_untersuchung.py"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "source_code"))
import senf_anzeige as S  # noqa: E402
import sm_einfuegen as M  # noqa: E402


# senf-je-untersuchung-n1 Nachtrag 2: Senf jetzt EIN Rahmen statt „[SENF] “ je Zeile – sm()/feld() prüfen den Rahmen und
# geben den Inhalt dazwischen zurück (die Rahmen-Abläufe selbst prüft test_senf_je_untersuchung.py)
RAHMEN = M.rahmen()   # senf-rahmen-ohne-wort-n1: nur Striche


def sm(*a, **k):
    z, zs = M.senf_zeilen(*a, **k)
    if z == "fertig":
        assert zs[0] == RAHMEN[0] and zs[-1] == RAHMEN[1] and not any("[SENF" in x for x in zs), zs
        # senf-struktur-aufraeumen-n1: Leerzeilen zwischen den Blöcken prüft test_senf_struktur.py – hier ohne
        return z, [x for x in zs[1:-1] if x]
    return z, zs


def feld(*a, **k):
    z, t = S.anzeige(*a, **k)
    assert "Senf————" not in t and "[SENF" not in t, t      # Feld: gleiche Gliederung, nie Rahmen/Marke
    return z, t.replace("\n\n", "\n")                       # Leerzeilen: test_senf_struktur.py

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else detail)
    fails += (not ok)


def fall(i, unters, befund="auffaellig", art="Röntgen"):
    return {"id": f"f_00000000000{i}", "status": "fertig", "art": art, "untersuchung": unters, "befund": befund,
            "zeilen": ["x"]}


def abgl(zeilen=(), zusatz=()):
    return {"id": "a_0123456789ab", "zeilen": list(zeilen),
            "abgleich": [{"art": "zusatz", "text": t} for t in zusatz]}


def ablage(befund, zeilen, eintraege=(), **mehr):
    return {"v": 1, "nr": "20261130102", "status": "fertig", "zeit": "2026-11-30T10:00:00", "befund": befund,
            "zeilen": list(zeilen), "weitere_laufen": False, "eintraege": list(eintraege), **mehr}


LEISTUNGEN = [{"kurz": "lws", "text": "LWS in 2 Ebenen", "modalitaet": "Röntgen"},
              {"kurz": "bü", "text": "Beckenübersicht", "modalitaet": "Röntgen"}]

# ── zwei Untersuchungen: eine auffällig, eine unauffällig ──
D = ablage("auffaellig", ["RH 102 · lws · Osteochondrose L5/S1 mit Höhenminderung. (ohne Voraufnahme)",
                          "RH 102 · bü · bü: unauffällig"], [fall(1, "lws,bü")])
z = sm(D)
check("zwei Untersuchungen getrennt: eigener Titel je Block, unauffälliger Block als EINE Zeile",
      z == ("fertig", ["LWS:", "Osteochondrose L5/S1 mit Höhenminderung. (ohne Voraufnahme)",
                       "bü: unauffällig"]), z)
z = sm(D, leistungen=LEISTUNGEN)
check("… mit CAS-Leistungen lesbar: „[SENF] Beckenübersicht: unauffällig“",
      z[1][0] == "LWS in 2 Ebenen:" and z[1][2] == "Beckenübersicht: unauffällig", z)
f = feld(D)
check("Senf-Feld: dieselben Blöcke ohne Marken",
      f == ("fertig", "LWS:\nRH 102 · lws · Osteochondrose L5/S1 mit Höhenminderung. (ohne Voraufnahme)\n"
                      "bü: unauffällig"), f)
check("unauffällig-Erkennung: nur „unauffällig“ (+ Klammer), kein Befundtext",
      S.block_status("RH 1 · bü · unauffällig (ohne Voraufnahme)") == "unauffaellig"
      and S.block_status("RH 1 · bü · Ohne Besonderheiten.") == "unauffaellig"
      and S.block_status("RH 1 · bü · unauffällig bis auf Phlebolithen") is None
      and S.block_status("unauffällig") is None
      and S.block_status("RH 1 · bü · bü: unauffällig") == "unauffaellig"
      and S.block_status("RH 1 · bü · lws: unauffällig") is None)

# ── drei Untersuchungen + Sonstiges, Reihenfolge wie die Kürzel ──
D3 = ablage("auffaellig", ["RH 102 · lws · Osteochondrose L5/S1", "RH 102 · bü · Coxarthrose li. gering",
                           "RH 102 · knie2 · Gonarthrose medial", "RH 102 · Sonstiges · Gefäßverkalkungen"],
            [fall(1, "lws,bü,knie2")])
z = sm(D3)
check("drei Untersuchungen + Sonstiges: je Block Titel + nur seine Zeilen",
      z == ("fertig", ["LWS:", "Osteochondrose L5/S1", "bü:", "Coxarthrose li. gering",
                       "Knie:", "Gonarthrose medial", "Sonstiges:",
                       "Gefäßverkalkungen"]), z)

# ── alles unauffällig: je Untersuchung eine Statuszeile ──
U = ablage("unauffaellig", ["RH 102 · lws,bü · unauffällig (ohne Voraufnahme)"], [fall(1, "lws,bü", "unauffaellig")])
check("alles unauffällig (Röntgen, zwei Kürzel) → je Untersuchung „…: unauffällig“",
      sm(U) == ("fertig", ["LWS: unauffällig", "bü: unauffällig"])
      and feld(U) == ("fertig", "LWS: unauffällig\nbü: unauffällig"), (sm(U), feld(U)))
UM = ablage("unauffaellig", [], [fall(1, "mams, uso", "unauffaellig", art="Mammo")])
check("Mammo + Sono unauffällig bleibt EIN Status (Sono nicht gesehen, nie einzeln „unauffällig“)",
      sm(UM) == ("fertig", ["mams und uso: unauffällig"]), sm(UM))

# ── Altformat (VM vor senf-je-untersuchung-n1): ein Kopf für alle Kürzel ──
ALT = ablage("auffaellig", ["RH 102 · lws,bü · Osteochondrose L5/S1. Becken: Coxarthrose re."], [fall(1, "lws,bü")])
check("Altformat: ein Block „LWS und bü:“ wie in 3.33.6",
      sm(ALT) == ("fertig", ["LWS und bü:", "Osteochondrose L5/S1. Becken: Coxarthrose re."]),
      sm(ALT))
check("Altformat ohne Einträge (nur Zeilen) → wie bisher", sm(ablage("auffaellig", ["Befund ohne Kopf"]))
      == ("fertig", ["Befund ohne Kopf"]), sm(ablage("auffaellig", ["Befund ohne Kopf"])))

# ── Voraufnahme beim richtigen Block ──
V = ablage("auffaellig", ["RH 102 · lws · Osteochondrose L5/S1", "RH 102 · bü · Coxarthrose re. mäßig "
                          "(Vergleich: Voraufnahme vor 2 J)"], [fall(1, "lws,bü")])
z = sm(V)[1]
check("Vergleich mit der Voraufnahme steht im Block, zu dem sie gehört",
      z[2:] == ["bü:", "Coxarthrose re. mäßig (Vergleich: Voraufnahme vor 2 J)"]
      and "Vergleich" not in z[1], z)

# ── IB-Lab-/Rho-Zeilen beim passenden Block ──
I = ablage("auffaellig", ["RH 102 · bü · Coxarthrose li. gering", "RH 102 · knie2 · Gonarthrose medial",
                          "RH 102 · lws · Osteochondrose L5/S1"],
           [fall(1, "bü,knie2,lws"), abgl(["Rho: Score 8/10; keine DEXA im Haus."],
                                          ["IB Lab: KL 3 re.", "IB Lab: HIPPO Coxa valga rechts."])])
z = sm(I)
# senf-struktur-aufraeumen-n1 (Peter 01.12.2026, Soll-Bild RH 109): Abgleich-Zusätze im Sammelblock „IB Lab / Rho:“ am Ende
check("IB Lab/Rho → Sammelblock „IB Lab / Rho:“ nach allen Untersuchungen (Soll-Bild RH 109)",
      z == ("fertig", ["bü:", "Coxarthrose li. gering", "Knie:", "Gonarthrose medial",
                       "LWS:", "Osteochondrose L5/S1", "IB Lab / Rho:", "Rho: Score 8/10; keine DEXA im Haus.",
                       "IB Lab: KL 3 re.", "IB Lab: HIPPO Coxa valga rechts."]), z)
check("… SM_IBL aktiv: „IB Lab:“ weg, Sammelblock heißt nur „Rho:“",
      sm(I, True)[1][-2:] == ["Rho:", "Rho: Score 8/10; keine DEXA im Haus."],
      sm(I, True))
# Vorrang: IB Lab hat den „unauffällig“-Block des Beckens ersetzt → Block entsteht aus der IB-Lab-Zeile
VR = ablage("auffaellig", ["RH 102 · lws · Osteochondrose L5/S1", "(Senf zu HIPPO: unauffällig)"], [fall(1, "lws,bü")],
            zeilen_feld=["RH 102 · lws · Osteochondrose L5/S1", "IB Lab: HIPPO Coxa valga rechts. (Senf: unauffällig)"])
z = sm(VR)
# kaiscribe-sm-becken-n1 (Peter 15.12.2026, RH 65): statt „(Senf zu HIPPO: unauffällig)“ eine klare ⚠-Prüfzeile
# senf-sm-ibl-block-doppelt-n1 (Peter 16.12.2026): ⚠ ganz oben, nie unter LWS, keine Überschrift „IB Lab:“ darüber
check("IB Lab ersetzt den Becken-Block → ⚠-Prüfzeile ganz oben, nicht unter LWS",
      z == ("fertig", ["⚠ Prüfen: Vorschlag unauffällig – HIPPO Coxa valga rechts", "LWS:", "Osteochondrose L5/S1"]), z)
N = ablage("auffaellig", ["RH 102 · lws · Osteochondrose L5/S1"], [fall(1, "lws"), abgl([], ["IB Lab: KL 3 re."])])
check("Modul ohne passende Untersuchung → Sammelblock",
      sm(N) == ("fertig", ["LWS:", "Osteochondrose L5/S1", "IB Lab:", "IB Lab: KL 3 re."]),
      sm(N))
UI = ablage("unauffaellig", [], [fall(1, "lws,knie2", "unauffaellig"), abgl([], ["IB Lab: KL 2 re."])])
check("alles unauffällig + IB-Lab-Zusatz → Sammelblock nach den Statuszeilen",
      sm(UI) == ("fertig", ["LWS: unauffällig", "Knie: unauffällig",
                                       "IB Lab:", "IB Lab: KL 2 re."]), sm(UI))

# ── Übernehmen + Wiederöffnen: nichts doppelt ──
txt = "Diktat.\r\n" + "\r\n".join(sm(D3)[1])
nach = M.ohne_marken(txt)
check("Übernehmen entfernt nur die Marken, Block-Titel bleiben", nach.startswith("Diktat.\r\nLWS:\r\nOsteochondrose"), nach)
check("… erneutes Öffnen: neue_zeilen erkennt alle Blöcke wieder", M.neue_zeilen(sm(D3)[1], nach) == [])
check("… Statuszeile „[SENF] bü: unauffällig“ gilt als Titel", M.ist_titel("bü: unauffällig"))

# ── Nachtrag 1 (Peter 30.11.2026 13:25): je Untersuchung Befund und Ergebnis untereinander ──
BE = ablage("auffaellig", ["RH 102 · lws · Befund: Osteochondrose L5/S1 mit Höhenminderung. (ohne Voraufnahme)",
                           "RH 102 · lws · Ergebnis: Osteochondrosis L5/S1.",
                           "RH 102 · bü · Befund: Coxarthrose re. mäßig.", "RH 102 · bü · Ergebnis: Coxarthrosis dextra.",
                           "RH 102 · knie2 · knie2: unauffällig"],
            [fall(1, "lws,bü,knie2"), abgl([], ["IB Lab: HIPPO Coxa valga rechts.", "IB Lab: KL 2 re."])])
z = sm(BE)
check("Befund + Ergebnis je Block untereinander, unauffälliger Block eine Zeile, IB Lab im Sammelblock",
      z == ("fertig", ["LWS:", "Befund: Osteochondrose L5/S1 mit Höhenminderung. (ohne Voraufnahme)",
                       "Ergebnis: Osteochondrosis L5/S1.",
                       "bü:", "Befund: Coxarthrose re. mäßig.", "Ergebnis: Coxarthrosis dextra.",
                       "Knie: unauffällig", "IB Lab:", "IB Lab: HIPPO Coxa valga rechts.", "IB Lab: KL 2 re."]), z)
f = feld(BE)[1].split("\n")
check("Senf-Feld gleich gegliedert (Ergebnis letzte Zeile des Blocks)",
      f[:3] == ["LWS:", "RH 102 · lws · Befund: Osteochondrose L5/S1 mit Höhenminderung. (ohne Voraufnahme)",
                "RH 102 · lws · Ergebnis: Osteochondrosis L5/S1."]
      and f[5] == "RH 102 · bü · Ergebnis: Coxarthrosis dextra." and f[6] == "Knie: unauffällig", f)
E1 = ablage("auffaellig", ["RH 5 · knie2 · Befund: Gonarthrose medial.", "RH 5 · knie2 · Ergebnis: Gonarthrosis."],
            [fall(1, "knie2")])
check("eine Untersuchung: Titel, Befund, Ergebnis",
      sm(E1) == ("fertig", ["Knie:", "Befund: Gonarthrose medial.", "Ergebnis: Gonarthrosis."]),
      sm(E1))
GR = ablage("auffaellig", [f"RH 5 · lws · Befund: B{i}" for i in range(5)] + ["RH 5 · lws · Ergebnis: E",
            "RH 5 · bü · Befund: C", "RH 5 · bü · Ergebnis: F", "RH 5 · knie2 · Befund: K", "RH 5 · knie2 · Ergebnis: G"],
            [fall(1, "lws,bü,knie2")])
z = sm(GR)[1]
check("Zeilengrenze je Block: ≤ 3 Befund-Zeilen + Ergebnis, die anderen Blöcke bleiben ganz (nicht 6 gesamt)",
      z == ["LWS:", "Befund: B0", "Befund: B1", "Befund: B2", "Ergebnis: E",
            "bü:", "Befund: C", "Ergebnis: F", "Knie:", "Befund: K",
            "Ergebnis: G"], z)
check("ist_ergebnis nur mit Kopf; „[SENF] Ergebnis: …“/„[SENF] Befund: …“ nie Titel (auch „…: unauffällig“)",
      S.ist_ergebnis("RH 5 · lws · Ergebnis: x") and not S.ist_ergebnis("Ergebnis: x")
      and not M.ist_titel("Ergebnis: Gonarthrosis.") and not M.ist_titel("Befund: Knie unauffällig")
      and not M.ist_titel("Ergebnis: unauffällig"))
txt = "Diktat.\r\n" + "\r\n".join(sm(BE)[1])
nach = M.ohne_marken(txt)
check("Übernehmen → „Befund: …“/„Ergebnis: …“ bleiben als Text, Wiederöffnen fügt nichts doppelt ein",
      "\r\nBefund: Coxarthrose re. mäßig.\r\n" in nach and M.neue_zeilen(sm(BE)[1], nach) == [], nach)
check("Altformat ohne Ergebnis: weiter höchstens 6 Zeilen gesamt, kein Ergebnis erfunden",
      sm(ablage("auffaellig", [f"RH 1 · lws · Befund {i}" for i in range(9)], [fall(1, "lws")]))[1]
      == ["LWS:"] + [f"Befund {i}" for i in range(6)])

print(f"\n{'ALLE GRÜN' if not fails else f'{fails} FEHLER'}")
sys.exit(1 if fails else 0)
