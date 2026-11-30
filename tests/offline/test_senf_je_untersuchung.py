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
                          "RH 102 · bü · unauffällig"], [fall(1, "lws,bü")])
z = M.senf_zeilen(D)
check("zwei Untersuchungen getrennt: eigener Titel je Block, unauffälliger Block als EINE Zeile",
      z == ("fertig", ["[SENF] LWS:", "[SENF] Osteochondrose L5/S1 mit Höhenminderung. (ohne Voraufnahme)",
                       "[SENF] bü: unauffällig"]), z)
z = M.senf_zeilen(D, leistungen=LEISTUNGEN)
check("… mit CAS-Leistungen lesbar: „[SENF] Beckenübersicht: unauffällig“",
      z[1][0] == "[SENF] LWS in 2 Ebenen:" and z[1][2] == "[SENF] Beckenübersicht: unauffällig", z)
f = S.anzeige(D)
check("Senf-Feld: dieselben Blöcke ohne Marken",
      f == ("fertig", "LWS:\nRH 102 · lws · Osteochondrose L5/S1 mit Höhenminderung. (ohne Voraufnahme)\n"
                      "bü: unauffällig"), f)
check("unauffällig-Erkennung: nur „unauffällig“ (+ Klammer), kein Befundtext",
      S.block_status("RH 1 · bü · unauffällig (ohne Voraufnahme)") == "unauffaellig"
      and S.block_status("RH 1 · bü · Ohne Besonderheiten.") == "unauffaellig"
      and S.block_status("RH 1 · bü · unauffällig bis auf Phlebolithen") is None
      and S.block_status("unauffällig") is None)

# ── drei Untersuchungen + Sonstiges, Reihenfolge wie die Kürzel ──
D3 = ablage("auffaellig", ["RH 102 · lws · Osteochondrose L5/S1", "RH 102 · bü · Coxarthrose li. gering",
                           "RH 102 · knie2 · Gonarthrose medial", "RH 102 · Sonstiges · Gefäßverkalkungen"],
            [fall(1, "lws,bü,knie2")])
z = M.senf_zeilen(D3)
check("drei Untersuchungen + Sonstiges: je Block Titel + nur seine Zeilen",
      z == ("fertig", ["[SENF] LWS:", "[SENF] Osteochondrose L5/S1", "[SENF] bü:", "[SENF] Coxarthrose li. gering",
                       "[SENF] Knie:", "[SENF] Gonarthrose medial", "[SENF] Sonstiges:",
                       "[SENF] Gefäßverkalkungen"]), z)

# ── alles unauffällig: je Untersuchung eine Statuszeile ──
U = ablage("unauffaellig", ["RH 102 · lws,bü · unauffällig (ohne Voraufnahme)"], [fall(1, "lws,bü", "unauffaellig")])
check("alles unauffällig (Röntgen, zwei Kürzel) → je Untersuchung „…: unauffällig“",
      M.senf_zeilen(U) == ("fertig", ["[SENF] LWS: unauffällig", "[SENF] bü: unauffällig"])
      and S.anzeige(U) == ("fertig", "LWS: unauffällig\nbü: unauffällig"), (M.senf_zeilen(U), S.anzeige(U)))
UM = ablage("unauffaellig", [], [fall(1, "mams, uso", "unauffaellig", art="Mammo")])
check("Mammo + Sono unauffällig bleibt EIN Status (Sono nicht gesehen, nie einzeln „unauffällig“)",
      M.senf_zeilen(UM) == ("fertig", ["[SENF] mams und uso: unauffällig"]), M.senf_zeilen(UM))

# ── Altformat (VM vor senf-je-untersuchung-n1): ein Kopf für alle Kürzel ──
ALT = ablage("auffaellig", ["RH 102 · lws,bü · Osteochondrose L5/S1. Becken: Coxarthrose re."], [fall(1, "lws,bü")])
check("Altformat: ein Block „LWS und bü:“ wie in 3.33.6",
      M.senf_zeilen(ALT) == ("fertig", ["[SENF] LWS und bü:", "[SENF] Osteochondrose L5/S1. Becken: Coxarthrose re."]),
      M.senf_zeilen(ALT))
check("Altformat ohne Einträge (nur Zeilen) → wie bisher", M.senf_zeilen(ablage("auffaellig", ["Befund ohne Kopf"]))
      == ("fertig", ["[SENF] Befund ohne Kopf"]), M.senf_zeilen(ablage("auffaellig", ["Befund ohne Kopf"])))

# ── Voraufnahme beim richtigen Block ──
V = ablage("auffaellig", ["RH 102 · lws · Osteochondrose L5/S1", "RH 102 · bü · Coxarthrose re. mäßig "
                          "(Vergleich: Voraufnahme vor 2 J)"], [fall(1, "lws,bü")])
z = M.senf_zeilen(V)[1]
check("Vergleich mit der Voraufnahme steht im Block, zu dem sie gehört",
      z[2:] == ["[SENF] bü:", "[SENF] Coxarthrose re. mäßig (Vergleich: Voraufnahme vor 2 J)"]
      and "Vergleich" not in z[1], z)

# ── IB-Lab-/Rho-Zeilen beim passenden Block ──
I = ablage("auffaellig", ["RH 102 · bü · Coxarthrose li. gering", "RH 102 · knie2 · Gonarthrose medial",
                          "RH 102 · lws · Osteochondrose L5/S1"],
           [fall(1, "bü,knie2,lws"), abgl(["Rho: Score 8/10; keine DEXA im Haus."],
                                          ["IB Lab: KL 3 re.", "IB Lab: HIPPO Coxa valga rechts."])])
z = M.senf_zeilen(I)
check("IB Lab KL → Knie, HIPPO → Becken, Rho → LWS (nicht einfach an den letzten Block)",
      z == ("fertig", ["[SENF] bü:", "[SENF] Coxarthrose li. gering", "[SENF] IB Lab: HIPPO Coxa valga rechts.",
                       "[SENF] Knie:", "[SENF] Gonarthrose medial", "[SENF] IB Lab: KL 3 re.",
                       "[SENF] LWS:", "[SENF] Osteochondrose L5/S1", "[SENF] Rho: Score 8/10; keine DEXA im Haus."]), z)
check("… SM_IBL aktiv: „IB Lab:“ weg, Rho bleibt bei LWS",
      M.senf_zeilen(I, True)[1][-2:] == ["[SENF] Osteochondrose L5/S1", "[SENF] Rho: Score 8/10; keine DEXA im Haus."],
      M.senf_zeilen(I, True))
# Vorrang: IB Lab hat den „unauffällig“-Block des Beckens ersetzt → Block entsteht aus der IB-Lab-Zeile
VR = ablage("auffaellig", ["RH 102 · lws · Osteochondrose L5/S1", "(Senf zu HIPPO: unauffällig)"], [fall(1, "lws,bü")],
            zeilen_feld=["RH 102 · lws · Osteochondrose L5/S1", "IB Lab: HIPPO Coxa valga rechts. (Senf: unauffällig)"])
z = M.senf_zeilen(VR)
check("IB Lab ersetzt den Becken-Block → eigener Block „bü:“, nicht unter LWS",
      z == ("fertig", ["[SENF] LWS:", "[SENF] Osteochondrose L5/S1", "[SENF] bü:",
                       "[SENF] (Senf zu HIPPO: unauffällig)"]), z)
N = ablage("auffaellig", ["RH 102 · lws · Osteochondrose L5/S1"], [fall(1, "lws"), abgl([], ["IB Lab: KL 3 re."])])
check("Modul ohne passende Untersuchung → wie bisher beim Block davor",
      M.senf_zeilen(N) == ("fertig", ["[SENF] LWS:", "[SENF] Osteochondrose L5/S1", "[SENF] IB Lab: KL 3 re."]),
      M.senf_zeilen(N))
UI = ablage("unauffaellig", [], [fall(1, "lws,knie2", "unauffaellig"), abgl([], ["IB Lab: KL 2 re."])])
check("alles unauffällig + IB-Lab-Zusatz → Zeile direkt unter „Knie: unauffällig“",
      M.senf_zeilen(UI) == ("fertig", ["[SENF] LWS: unauffällig", "[SENF] Knie: unauffällig",
                                       "[SENF] IB Lab: KL 2 re."]), M.senf_zeilen(UI))

# ── Übernehmen + Wiederöffnen: nichts doppelt ──
txt = "Diktat.\r\n" + "\r\n".join(M.senf_zeilen(D3)[1])
nach = M.ohne_marken(txt)
check("Übernehmen entfernt nur die Marken, Block-Titel bleiben", nach.startswith("Diktat.\r\nLWS:\r\nOsteochondrose"), nach)
check("… erneutes Öffnen: neue_zeilen erkennt alle Blöcke wieder", M.neue_zeilen(M.senf_zeilen(D3)[1], nach) == [])
check("… Statuszeile „[SENF] bü: unauffällig“ gilt als Titel", M.ist_titel("[SENF] bü: unauffällig"))

# ── Nachtrag 1 (Peter 30.11.2026 13:25): je Untersuchung Befund und Ergebnis untereinander ──
BE = ablage("auffaellig", ["RH 102 · lws · Befund: Osteochondrose L5/S1 mit Höhenminderung. (ohne Voraufnahme)",
                           "RH 102 · lws · Ergebnis: Osteochondrosis L5/S1.",
                           "RH 102 · bü · Befund: Coxarthrose re. mäßig.", "RH 102 · bü · Ergebnis: Coxarthrosis dextra.",
                           "RH 102 · knie2 · unauffällig"],
            [fall(1, "lws,bü,knie2"), abgl([], ["IB Lab: HIPPO Coxa valga rechts.", "IB Lab: KL 2 re."])])
z = M.senf_zeilen(BE)
check("Befund + Ergebnis je Block untereinander, unauffälliger Block eine Zeile, IB Lab VOR dem Ergebnis",
      z == ("fertig", ["[SENF] LWS:", "[SENF] Befund: Osteochondrose L5/S1 mit Höhenminderung. (ohne Voraufnahme)",
                       "[SENF] Ergebnis: Osteochondrosis L5/S1.",
                       "[SENF] bü:", "[SENF] Befund: Coxarthrose re. mäßig.", "[SENF] IB Lab: HIPPO Coxa valga rechts.",
                       "[SENF] Ergebnis: Coxarthrosis dextra.",
                       "[SENF] Knie: unauffällig", "[SENF] IB Lab: KL 2 re."]), z)
f = S.anzeige(BE)[1].split("\n")
check("Senf-Feld gleich gegliedert (Ergebnis letzte Zeile des Blocks)",
      f[:3] == ["LWS:", "RH 102 · lws · Befund: Osteochondrose L5/S1 mit Höhenminderung. (ohne Voraufnahme)",
                "RH 102 · lws · Ergebnis: Osteochondrosis L5/S1."]
      and f[6] == "RH 102 · bü · Ergebnis: Coxarthrosis dextra." and f[7] == "Knie: unauffällig", f)
E1 = ablage("auffaellig", ["RH 5 · knie2 · Befund: Gonarthrose medial.", "RH 5 · knie2 · Ergebnis: Gonarthrosis."],
            [fall(1, "knie2")])
check("eine Untersuchung: Titel, Befund, Ergebnis",
      M.senf_zeilen(E1) == ("fertig", ["[SENF] Knie:", "[SENF] Befund: Gonarthrose medial.", "[SENF] Ergebnis: Gonarthrosis."]),
      M.senf_zeilen(E1))
GR = ablage("auffaellig", [f"RH 5 · lws · Befund: B{i}" for i in range(5)] + ["RH 5 · lws · Ergebnis: E",
            "RH 5 · bü · Befund: C", "RH 5 · bü · Ergebnis: F", "RH 5 · knie2 · Befund: K", "RH 5 · knie2 · Ergebnis: G"],
            [fall(1, "lws,bü,knie2")])
z = M.senf_zeilen(GR)[1]
check("Zeilengrenze je Block: ≤ 3 Befund-Zeilen + Ergebnis, die anderen Blöcke bleiben ganz (nicht 6 gesamt)",
      z == ["[SENF] LWS:", "[SENF] Befund: B0", "[SENF] Befund: B1", "[SENF] Befund: B2", "[SENF] Ergebnis: E",
            "[SENF] bü:", "[SENF] Befund: C", "[SENF] Ergebnis: F", "[SENF] Knie:", "[SENF] Befund: K",
            "[SENF] Ergebnis: G"], z)
check("ist_ergebnis nur mit Kopf; „[SENF] Ergebnis: …“/„[SENF] Befund: …“ nie Titel (auch „…: unauffällig“)",
      S.ist_ergebnis("RH 5 · lws · Ergebnis: x") and not S.ist_ergebnis("Ergebnis: x")
      and not M.ist_titel("[SENF] Ergebnis: Gonarthrosis.") and not M.ist_titel("[SENF] Befund: Knie unauffällig")
      and not M.ist_titel("[SENF] Ergebnis: unauffällig"))
txt = "Diktat.\r\n" + "\r\n".join(M.senf_zeilen(BE)[1])
nach = M.ohne_marken(txt)
check("Übernehmen → „Befund: …“/„Ergebnis: …“ bleiben als Text, Wiederöffnen fügt nichts doppelt ein",
      "\r\nBefund: Coxarthrose re. mäßig.\r\n" in nach and M.neue_zeilen(M.senf_zeilen(BE)[1], nach) == [], nach)
check("Altformat ohne Ergebnis: weiter höchstens 6 Zeilen gesamt, kein Ergebnis erfunden",
      M.senf_zeilen(ablage("auffaellig", [f"RH 1 · lws · Befund {i}" for i in range(9)], [fall(1, "lws")]))[1]
      == ["[SENF] LWS:"] + [f"[SENF] Befund {i}" for i in range(6)])

print(f"\n{'ALLE GRÜN' if not fails else f'{fails} FEHLER'}")
sys.exit(1 if fails else 0)
