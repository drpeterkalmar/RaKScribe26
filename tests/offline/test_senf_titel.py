"""Gate kaiscribe-senf-titel-n1 (Peter 30.11.2026, RaK Senf): „vor dem Befund-Senf die Art der Untersuchung als kleiner
Titel“. Gemeinsame Gliederung senf_anzeige.gliederung für BEIDE Wege: SpeechMagic-Einfügen (sm_einfuegen.senf_zeilen,
„[SENF] LWS und Knie:“) und Senf-Feld im KaiScribe-Fenster (senf_anzeige.anzeige, „LWS und Knie:“). Namen über
cas_vorlagen.kuerzel_name (CAS-Leistung → label, sonst eindeutige Region, sonst das Kürzel roh).
Den Wächter-Ablauf (Einfügen, Übernehmen, Wiederöffnen ohne Doppelung) prüft tests/offline/test_sm_einfuegen.py.
Synthetische Texte, keine Patientendaten.  Aufruf: python3 tests/offline/test_senf_titel.py"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "source_code"))
import cas_vorlagen as CV  # noqa: E402
import senf_anzeige as S  # noqa: E402
import sm_einfuegen as M  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else detail)
    fails += (not ok)


def fall(i, unters, befund="auffaellig", zeilen=(), art="Röntgen"):
    return {"id": f"f_00000000000{i}", "status": "fertig", "art": art, "untersuchung": unters, "befund": befund,
            "zeilen": list(zeilen)}


def ablage(befund, zeilen, eintraege=(), **mehr):
    return {"v": 1, "nr": "20261130031", "status": "fertig", "zeit": "2026-11-30T10:00:00", "befund": befund,
            "zeilen": list(zeilen), "weitere_laufen": False, "eintraege": list(eintraege), **mehr}


LEISTUNGEN = [{"kurz": "mams", "text": "Mammographie bds.", "modalitaet": "Röntgen"},
              {"kurz": "uso", "text": "Sonographie der Mamma", "modalitaet": "Sono"},
              {"kurz": "phlebo2", "text": "Phlebographie bds.", "modalitaet": "Röntgen"},
              {"kurz": "abr1", "text": "Zuschlag", "modalitaet": "", "ohne_vorlage": True}]

# ── Namen ──
check("kuerzel_name: Region eindeutig → LWS/Knie, Seite nie geraten (kniel → Knie)",
      CV.kuerzel_name("lws") == "LWS" and CV.kuerzel_name("knie2") == "Knie" and CV.kuerzel_name("kniel") == "Knie")
check("kuerzel_name: nicht auflösbar → Kürzel roh (hü2, mams, uso, phlebo2), Becken/Hüfte nicht geraten",
      [CV.kuerzel_name(k) for k in ("hü2", "mams", "uso", "phlebo2", "becken")] == ["hü2", "mams", "uso", "phlebo2", "becken"])
check("kuerzel_name: CAS-Leistung vorhanden → label wie im Band (Sono-Zusatz, Groß/Klein egal)",
      CV.kuerzel_name("MAMS", LEISTUNGEN) == "Mammographie bds." and CV.kuerzel_name("uso", LEISTUNGEN) == "Mamma (Sono)")
check("_region_name unverändert (Hinweis-Texte der Vorlagenwahl)",
      CV._region_name({"becken", "huefte"}) == "Becken/Hüfte" and CV._region_name({"lws", "knie"}) == "Knie/LWS")
check("untersuchung_name: Liste → „A und B“ / „A, B und C“, nie leer, Punkt am Ende weg",
      S.untersuchung_name("lws,knie2") == "LWS und Knie" and S.untersuchung_name("lws, hws ,bws") == "LWS, HWS und BWS"
      and S.untersuchung_name("mams, uso", LEISTUNGEN) == "Mammographie bds. und Mamma (Sono)"
      and S.untersuchung_name("lws,lws") == "LWS" and S.untersuchung_name("") == "" and S.untersuchung_name("x7") == "x7")

# ── SpeechMagic: eine Untersuchung ──
D1 = ablage("auffaellig", ["RH 31 · lws · Osteochondrose L4/5", "RH 31 · lws · Spondylarthrose L5/S1"],
            [fall(1, "lws", zeilen=["x"])])
z = M.senf_zeilen(D1)
check("eine Untersuchung → genau EINE Titelzeile „[SENF] LWS:“, danach der Senf wie bisher",
      z == ("fertig", ["[SENF] LWS:", "[SENF] Osteochondrose L4/5", "[SENF] Spondylarthrose L5/S1"]), z)
check("… Titel trägt die Marke (Sicherheitsnetz + Übernehmen)", all(M.hat_senf(x) for x in z[1]))

# ── zwei Untersuchungen ──
D2 = ablage("auffaellig", ["RH 31 · lws,knie2 · Osteochondrose L4/5", "RH 31 · lws,knie2 · Gonarthrose",
                           "RH 32 · mams, uso · Herdbefund links"],
            [fall(1, "lws,knie2"), fall(2, "mams, uso", art="Mammo")])
z = M.senf_zeilen(D2)
check("zwei Untersuchungen → je ein Titel vor ihrem Senf, Reihenfolge bleibt",
      z == ("fertig", ["[SENF] LWS und Knie:", "[SENF] Osteochondrose L4/5", "[SENF] Gonarthrose",
                       "[SENF] mams und uso:", "[SENF] Herdbefund links"]), z)
z = M.senf_zeilen(D2, leistungen=LEISTUNGEN)
check("… mit CAS-Leistungen lesbar: „[SENF] Mammographie bds. und Mamma (Sono):“",
      z[1][3] == "[SENF] Mammographie bds. und Mamma (Sono):", z)
f = S.anzeige(D2)
check("Senf-Feld: dieselbe Gliederung ohne Marken, Zeilen wie in der Ablage",
      f == ("fertig", "LWS und Knie:\nRH 31 · lws,knie2 · Osteochondrose L4/5\nRH 31 · lws,knie2 · Gonarthrose\n"
                      "mams und uso:\nRH 32 · mams, uso · Herdbefund links"), f)
check("Feld mit Leistungen (Verfolgung holt sie beim Anzeigen) → lesbarer Titel",
      S.anzeige(D2, LEISTUNGEN)[1].split("\n")[3] == "Mammographie bds. und Mamma (Sono):")

# ── unauffällig ──
U = ablage("unauffaellig", ["RH 40 · phlebo2 · unauffällig"], [fall(1, "phlebo2", "unauffaellig")])
check("unauffällig → „[SENF] phlebo2: unauffällig“ (Kürzel roh), mit Leistung „[SENF] Phlebographie bds: unauffällig“",
      M.senf_zeilen(U) == ("fertig", ["[SENF] phlebo2: unauffällig"])
      and M.senf_zeilen(U, leistungen=LEISTUNGEN) == ("fertig", ["[SENF] Phlebographie bds: unauffällig"]),
      (M.senf_zeilen(U), M.senf_zeilen(U, leistungen=LEISTUNGEN)))
check("Feld unauffällig → „phlebo2: unauffällig“", S.anzeige(U) == ("fertig", "phlebo2: unauffällig"), S.anzeige(U))
U2 = ablage("unauffaellig", [], [fall(1, "lws", "unauffaellig"), fall(2, "hws", "nicht_beurteilbar")])
check("zwei Untersuchungen, beide ohne Befund → je eine Statuszeile mit eigenem Wort",
      M.senf_zeilen(U2) == ("fertig", ["[SENF] LWS: unauffällig", "[SENF] HWS: nicht beurteilbar"]), M.senf_zeilen(U2))
check("Untersuchung unbekannt → wie bisher „[SENF] unauffällig“ / „Senf: unauffällig“",
      M.senf_zeilen(ablage("unauffaellig", [])) == ("fertig", ["[SENF] unauffällig"])
      and S.anzeige(ablage("unauffaellig", [])) == ("fertig", "Senf: unauffällig"))
NB = ablage("nicht_beurteilbar", ["RH 3 · hws · Bild unscharf"], [fall(1, "hws", "nicht_beurteilbar")])
check("nicht beurteilbar: Status trägt den Titel, kein zweiter Titel davor",
      M.senf_zeilen(NB) == ("fertig", ["[SENF] HWS: nicht beurteilbar", "[SENF] Bild unscharf"]), M.senf_zeilen(NB))

# ── unbekanntes Kürzel, gekürzter Kopf, Zeilen ohne Kopf ──
X = ablage("auffaellig", ["RH 5 · zz9q · Fremdkörper"], [fall(1, "zz9q")])
check("unbekanntes Kürzel → Kürzel selbst als Titel, nie leer", M.senf_zeilen(X) == ("fertig", ["[SENF] zz9q:",
                                                                                                "[SENF] Fremdkörper"]))
lang = "lws, " + ", ".join(f"x{i}" for i in range(20))
K = ablage("auffaellig", ["RH 6 · " + lang[:59] + "… · Befund"], [fall(1, lang)])
check("Kopf von der VM auf 60 Zeichen gekürzt („…“) → volle Untersuchung aus dem Eintrag",
      M.senf_zeilen(K)[1][0].startswith("[SENF] LWS, x0,") and M.senf_zeilen(K)[1][0].endswith("x18 und x19:"),
      M.senf_zeilen(K))
A = ablage("auffaellig", ["RH 31 · lws · Osteochondrose", "RH 32 · knie2 · Gonarthrose"],
           [fall(1, "lws"), fall(2, "knie2"),
            {"id": "a_0123456789ab", "zeilen": ["RH 31 · Vara: x"], "abgleich": []}])
z = M.senf_zeilen(A)
check("Zeile ohne Kopf mit RH-Nummer gehört zur Untersuchung mit dieser Nummer (nicht zur letzten)",
      z == ("fertig", ["[SENF] LWS:", "[SENF] Osteochondrose", "[SENF] Vara: x", "[SENF] Knie:", "[SENF] Gonarthrose"]), z)
V = ablage("auffaellig", ["⚠ Prüfen: Seite", "RH 31 · lws · Osteochondrose"], [fall(1, "lws")])
check("Zeile ohne Kopf ganz vorne, genau eine Untersuchung → derselbe Titel, nur einmal",
      M.senf_zeilen(V) == ("fertig", ["[SENF] LWS:", "[SENF] ⚠ Prüfen: Seite", "[SENF] Osteochondrose"]), M.senf_zeilen(V))
check("Pathologie mit „·“ und „:“ im Kopf-Teil wird nicht als Untersuchung gelesen",
      S.zeile_kopf("RH 7 · IB Lab: KL 3 · Vara: x") == ("7", "") and S.zeile_kopf("Vara: x") == ("", "")
      and S.zeile_kopf("RH 7 · LWS · Spondylolisthese · Meyerding I") == ("7", "LWS"))

# ── IB-Lab-Filter, Länge, Zahl der Zeilen unverändert ──
I = ablage("auffaellig", ["RH 31 · lws · Osteochondrose"], [fall(1, "lws"), {"id": "a_0123456789ab", "zeilen": [],
           "abgleich": [{"art": "zusatz", "text": "IB Lab: KL 3 re."}]}])
check("IB-Lab-Filter wie bisher: SM_IBL aktiv → kein „IB Lab:“, sonst dabei",
      M.senf_zeilen(I, True) == ("fertig", ["[SENF] LWS:", "[SENF] Osteochondrose"])
      and M.senf_zeilen(I, False) == ("fertig", ["[SENF] LWS:", "[SENF] Osteochondrose", "[SENF] IB Lab: KL 3 re."]))
viele = ablage("auffaellig", [f"RH 31 · lws · Befund {i}" for i in range(9)], [fall(1, "lws")])
check("höchstens 6 Senf-Zeilen wie bisher (Titel kommt dazu)", M.senf_zeilen(viele)[1] == ["[SENF] LWS:"] + [
      f"[SENF] Befund {i}" for i in range(6)], M.senf_zeilen(viele))
check("leere Ablage (auffällig ohne Zeilen) → wie bisher nichts", M.senf_zeilen(ablage("auffaellig", [])) == ("nichts", []))

_alt = S._gliederung
S._gliederung = lambda *a: 1 / 0
try:
    check("Gliederung scheitert (unerwartete Daten) → Senf wie bisher ohne Titel, kein Absturz",
          M.senf_zeilen(D1) == ("fertig", ["[SENF] Osteochondrose L4/5", "[SENF] Spondylarthrose L5/S1"])
          and M.senf_zeilen(U) == ("fertig", ["[SENF] unauffällig"]) and S.anzeige(U) == ("fertig", "Senf: unauffällig"))
finally:
    S._gliederung = _alt

# ── Übernehmen + Wiedererkennen ──
txt = "Diktat.\r\n" + "\r\n".join(M.senf_zeilen(D2)[1])
nach = M.ohne_marken(txt)
check("Übernehmen entfernt nur die Marken, Titel bleibt als Zwischenüberschrift",
      nach == "Diktat.\r\nLWS und Knie:\r\nOsteochondrose L4/5\r\nGonarthrose\r\nmams und uso:\r\nHerdbefund links", nach)
check("… erneutes Öffnen: neue_zeilen erkennt alles wieder (kein Doppel-Einfügen)", M.neue_zeilen(M.senf_zeilen(D2)[1], nach) == [])
check("ist_titel: Titel/Status ja, Senf-Zeile nein",
      M.ist_titel("[SENF] LWS:") and M.ist_titel("[SENF] LWS: unauffällig") and M.ist_titel("[SENF] unauffällig")
      and not M.ist_titel("[SENF] Osteochondrose L4/5") and not M.ist_titel("LWS:"))

print(f"\n{'ALLE GRÜN' if not fails else f'{fails} FEHLER'}")
sys.exit(1 if fails else 0)
