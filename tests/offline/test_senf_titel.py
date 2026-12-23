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


# senf-je-untersuchung-n1 Nachtrag 2: Senf jetzt EIN Rahmen statt „[SENF] “ je Zeile – sm()/feld() prüfen den Rahmen und
# geben den Inhalt dazwischen zurück (die Rahmen-Abläufe selbst prüft test_senf_je_untersuchung.py)
RAHMEN = M.rahmen()   # senf-rahmen-ohne-wort-n1: nur Striche


def sm(*a, **k):
    z, zs = M.senf_zeilen(*a, **k)
    if z == "fertig":
        assert RAHMEN[0] not in zs and zs[-1] == RAHMEN[1] and not any("[SENF" in x for x in zs), zs
        # senf-struktur-aufraeumen-n1: Leerzeilen zwischen den Blöcken prüft test_senf_struktur.py – hier ohne
        return z, [x for x in zs[:-1] if x]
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
z = sm(D1)
check("eine Untersuchung → genau EINE Titelzeile „[SENF] LWS:“, danach der Senf wie bisher",
      z == ("fertig", ["LWS:", "Osteochondrose L4/5", "Spondylarthrose L5/S1"]), z)
check("… Nachtrag 2: der Rahmen trägt die Marke (Sicherheitsnetz + Übernehmen), die Zeilen selbst nicht",
      M.hat_senf("\r\n".join(M.senf_zeilen(D1)[1])) and not any(M.hat_senf(x) for x in z[1]))

# ── zwei Untersuchungen ──
D2 = ablage("auffaellig", ["RH 31 · lws,knie2 · Osteochondrose L4/5", "RH 31 · lws,knie2 · Gonarthrose",
                           "RH 32 · mams, uso · Herdbefund links"],
            [fall(1, "lws,knie2"), fall(2, "mams, uso", art="Mammo")])
z = sm(D2)
check("zwei Untersuchungen → je ein Titel vor ihrem Senf, Reihenfolge bleibt",
      z == ("fertig", ["LWS und Knie:", "Osteochondrose L4/5", "Gonarthrose",
                       "mams und uso:", "Herdbefund links"]), z)
z = sm(D2, leistungen=LEISTUNGEN)
check("… mit CAS-Leistungen lesbar: „[SENF] Mammographie bds. und Mamma (Sono):“",
      z[1][3] == "Mammographie bds. und Mamma (Sono):", z)
f = feld(D2)
check("Senf-Feld: dieselbe Gliederung ohne Marken, ohne RH-Kopf",
      f == ("fertig", "LWS und Knie:\nOsteochondrose L4/5\nGonarthrose\n"
                      "mams und uso:\nHerdbefund links"), f)
check("Feld mit Leistungen (Verfolgung holt sie beim Anzeigen) → lesbarer Titel",
      feld(D2, LEISTUNGEN)[1].split("\n")[3] == "Mammographie bds. und Mamma (Sono):")

# ── unauffällig ──
U = ablage("unauffaellig", ["RH 40 · phlebo2 · unauffällig"], [fall(1, "phlebo2", "unauffaellig")])
check("unauffällig → „[SENF] phlebo2: unauffällig“ (Kürzel roh), mit Leistung „[SENF] Phlebographie bds: unauffällig“",
      sm(U) == ("fertig", ["phlebo2: unauffällig"])
      and sm(U, leistungen=LEISTUNGEN) == ("fertig", ["Phlebographie bds: unauffällig"]),
      (sm(U), sm(U, leistungen=LEISTUNGEN)))
check("Feld unauffällig → „phlebo2: unauffällig“", feld(U) == ("fertig", "phlebo2: unauffällig"), feld(U))
U2 = ablage("unauffaellig", [], [fall(1, "lws", "unauffaellig"), fall(2, "hws", "nicht_beurteilbar")])
check("zwei Untersuchungen, beide ohne Befund → je eine Statuszeile mit eigenem Wort",
      sm(U2) == ("fertig", ["LWS: unauffällig", "HWS: nicht beurteilbar"]), sm(U2))
check("Untersuchung unbekannt → wie bisher „[SENF] unauffällig“ / „Senf: unauffällig“",
      sm(ablage("unauffaellig", [])) == ("fertig", ["unauffällig"])
      and feld(ablage("unauffaellig", [])) == ("fertig", "Vorschlag: unauffällig"))
NB = ablage("nicht_beurteilbar", ["RH 3 · hws · Bild unscharf"], [fall(1, "hws", "nicht_beurteilbar")])
check("nicht beurteilbar: Status trägt den Titel, kein zweiter Titel davor",
      sm(NB) == ("fertig", ["HWS: nicht beurteilbar", "Bild unscharf"]), sm(NB))

# ── unbekanntes Kürzel, gekürzter Kopf, Zeilen ohne Kopf ──
X = ablage("auffaellig", ["RH 5 · zz9q · Fremdkörper"], [fall(1, "zz9q")])
check("unbekanntes Kürzel → Kürzel selbst als Titel, nie leer", sm(X) == ("fertig", ["zz9q:",
                                                                                                "Fremdkörper"]))
lang = "lws, " + ", ".join(f"x{i}" for i in range(20))
K = ablage("auffaellig", ["RH 6 · " + lang[:59] + "… · Befund"], [fall(1, lang)])
check("Kopf von der VM auf 60 Zeichen gekürzt („…“) → volle Untersuchung aus dem Eintrag",
      sm(K)[1][0].startswith("LWS, x0,") and sm(K)[1][0].endswith("x18 und x19:"),
      sm(K))
A = ablage("auffaellig", ["RH 31 · lws · Osteochondrose", "RH 32 · knie2 · Gonarthrose"],
           [fall(1, "lws"), fall(2, "knie2"),
            {"id": "a_0123456789ab", "zeilen": ["RH 31 · Vara: x"], "abgleich": []}])
z = sm(A)
check("Abgleich-Zeile ohne Kopf (auch mit RH-Nummer) → Sammelblock am Ende (senf-struktur-aufraeumen-n1)",
      z == ("fertig", ["LWS:", "Osteochondrose", "Knie:", "Gonarthrose", "Vara: x"]), z)
V = ablage("auffaellig", ["⚠ Prüfen: Seite", "RH 31 · lws · Osteochondrose"], [fall(1, "lws")])
# senf-sm-ibl-block-doppelt-n1 (Peter 16.12.2026): „⚠-Zeile oben“ – nie unter einer (leeren) Überschrift „IB Lab:“
check("⚠-Zeile ganz vorne (VM ab 1.18 stellt ⚠ zuerst) → bleibt ganz oben, kein Sammelblock, Titel nur einmal",
      sm(V) == ("fertig", ["⚠ Prüfen: Seite", "LWS:", "Osteochondrose"]), sm(V))
VO = ablage("auffaellig", ["Befund ohne Kopf", "RH 31 · lws · Osteochondrose"], [fall(1, "lws")])
check("Senf-Zeile ohne Kopf ganz vorne (keine Abgleich-Zeile), genau eine Untersuchung → derselbe Titel, nur einmal",
      sm(VO) == ("fertig", ["LWS:", "Befund ohne Kopf", "Osteochondrose"]), sm(VO))
check("Pathologie mit „·“ und „:“ im Kopf-Teil wird nicht als Untersuchung gelesen",
      S.zeile_kopf("RH 7 · IB Lab: KL 3 · Vara: x") == ("7", "") and S.zeile_kopf("Vara: x") == ("", "")
      and S.zeile_kopf("RH 7 · LWS · Spondylolisthese · Meyerding I") == ("7", "LWS"))

# ── IB-Lab-Filter, Länge, Zahl der Zeilen unverändert ──
I = ablage("auffaellig", ["RH 31 · lws · Osteochondrose"], [fall(1, "lws"), {"id": "a_0123456789ab", "zeilen": [],
           "abgleich": [{"art": "zusatz", "text": "IB Lab: KL 3 re."}]}])
check("IB-Lab-Filter wie bisher: SM_IBL aktiv → kein „IB Lab:“, sonst dabei",
      sm(I, True) == ("fertig", ["LWS:", "Osteochondrose"])
      and sm(I, False) == ("fertig", ["LWS:", "Osteochondrose", "IB Lab:", "IB Lab: KL 3 re."]))
viele = ablage("auffaellig", [f"RH 31 · lws · Befund {i}" for i in range(9)], [fall(1, "lws")])
check("höchstens 6 Senf-Zeilen wie bisher (Titel kommt dazu)", sm(viele)[1] == ["LWS:"] + [
      f"Befund {i}" for i in range(6)], sm(viele))
check("leere Ablage (auffällig ohne Zeilen) → wie bisher nichts", sm(ablage("auffaellig", [])) == ("nichts", []))

_alt = S._gliederung
S._gliederung = lambda *a: 1 / 0
try:
    check("Gliederung scheitert (unerwartete Daten) → Senf wie bisher ohne Titel, kein Absturz",
          sm(D1) == ("fertig", ["Osteochondrose L4/5", "Spondylarthrose L5/S1"])
          and sm(U) == ("fertig", ["unauffällig"]) and feld(U) == ("fertig", "Vorschlag: unauffällig"))
finally:
    S._gliederung = _alt

# ── Übernehmen + Wiedererkennen ──
txt = "Diktat.\r\n" + "\r\n".join(M.senf_zeilen(D2)[1])
nach = M.ohne_marken(txt)
check("Übernehmen entfernt nur die Marken, Titel bleibt als Zwischenüberschrift",
      nach == "Diktat.\r\nLWS und Knie:\r\nOsteochondrose L4/5\r\nGonarthrose\r\n\r\nmams und uso:\r\nHerdbefund links", nach)   # kaiscribe-sm-becken-n1: keine Leerzeile im SM-Rahmen
check("… erneutes Öffnen: neue_zeilen erkennt alles wieder (kein Doppel-Einfügen)", M.neue_zeilen(sm(D2)[1], nach) == [])
check("ist_titel: Titel/Status ja, Senf-Zeile nein",
      M.ist_titel("LWS:") and M.ist_titel("LWS: unauffällig") and M.ist_titel("unauffällig")
      and not M.ist_titel("Osteochondrose L4/5") and M.ist_titel("[SENF] LWS:") and not M.ist_titel("————Senf————"))

# ── senf-titel-langform-n1 (Peter 30.11.2026): „Verbessere die Senf-Untersuchungstitel, z. B. ‚Röntgen der LWS in 2 Ebenen‘“
# Die VM (ris-mods opus_senf ≥ 1.17, Tabelle aus Peters Befundtitel-Katalog) schreibt je Eintrag „titel“ = {kürzel: Titel};
# KaiScribe nimmt ihn vor CAS-Leistung/Region/Kürzel – SpeechMagic und Senf-Feld gleich.
TL = {"lws": "Röntgen der LWS in 2 Ebenen", "bü": "Röntgen des Beckens", "mams": "Mammographie beidseits – Screening",
      "uso": "Mammasonographie beidseits", "th12": "Röntgen des Thorax p.-a.",
      "phlebor": "Aszendierende Pressphlebographie des rechten Beins"}


def tfall(i, unters, befund="auffaellig", zeilen=(), art="Röntgen"):
    e = fall(i, unters, befund, zeilen, art)
    e["titel"] = {k.strip().lower(): TL[k.strip().lower()] for k in unters.split(",") if k.strip().lower() in TL}
    return e


check("kuerzel_name: Titel der VM vor CAS-Leistung, Region und Kürzel (Groß/Klein egal)",
      CV.kuerzel_name("lws", None, TL) == "Röntgen der LWS in 2 Ebenen"
      and CV.kuerzel_name("MAMS", LEISTUNGEN, TL) == "Mammographie beidseits – Screening"
      and CV.kuerzel_name("knie2", None, TL) == "Knie" and CV.kuerzel_name("xy7", None, TL) == "xy7"
      and CV.kuerzel_name("lws", None, {"lws": "  "}) == "LWS" and CV.kuerzel_name("lws", None, "kaputt") == "LWS")
check("untersuchung_name: Langtitel, Liste mit „und“, Abkürzungspunkt am Ende bleibt (p.-a.)",
      S.untersuchung_name("lws,bü", None, TL) == "Röntgen der LWS in 2 Ebenen und Röntgen des Beckens"
      and S.untersuchung_name("th12", None, TL) == "Röntgen des Thorax p.-a."
      and S.untersuchung_name("lws,xy7", None, TL) == "Röntgen der LWS in 2 Ebenen und xy7")
LT = ablage("auffaellig", ["RH 102 · lws · Befund: Osteochondrose L5/S1.", "RH 102 · lws · Ergebnis: Osteochondrosis L5/S1.",
                           "RH 102 · bü · bü: unauffällig"], [tfall(1, "lws,bü")])
check("zwei Untersuchungen: SpeechMagic mit Langtitel je Block, unauffälliger Block als eine Zeile",
      sm(LT) == ("fertig", ["Röntgen der LWS in 2 Ebenen:", "Befund: Osteochondrose L5/S1.",
                            "Ergebnis: Osteochondrosis L5/S1.", "Röntgen des Beckens: unauffällig"]), sm(LT))
check("Senf-Feld zeigt denselben Titel wie SpeechMagic – auch mit CAS-Leistungen (Titel der VM geht vor)",
      [x for x in feld(LT, leistungen=[{"kurz": "lws", "text": "LWS", "modalitaet": "Röntgen"}])[1].split("\n")
       if not x.startswith("RH ")] == ["Röntgen der LWS in 2 Ebenen:", "Befund: Osteochondrose L5/S1.",
                                      "Ergebnis: Osteochondrosis L5/S1.", "Röntgen des Beckens: unauffällig"],
      feld(LT, leistungen=[{"kurz": "lws", "text": "LWS", "modalitaet": "Röntgen"}]))
LM = ablage("auffaellig", ["RH 31 · mams,uso · Herdbefund links"], [tfall(1, "mams,uso", art="Mammo")])
check("Mammo + Sono: „Mammographie beidseits – Screening und Mammasonographie beidseits:“ statt „mams und uso:“",
      sm(LM)[1][0] == "Mammographie beidseits – Screening und Mammasonographie beidseits:", sm(LM))
LU = ablage("unauffaellig", ["RH 7 · phlebor · unauffällig"], [tfall(1, "phlebor", befund="unauffaellig")])
check("alles unauffällig: „Aszendierende Pressphlebographie des rechten Beins: unauffällig“",
      sm(LU) == ("fertig", ["Aszendierende Pressphlebographie des rechten Beins: unauffällig"]), sm(LU))
LA = ablage("auffaellig", ["RH 9 · lws · Befund: Spondylose."], [fall(1, "lws")])
check("Ablage ohne „titel“ (VM älter als 1.17): wie 3.33.7 („LWS:“)", sm(LA)[1][0] == "LWS:", sm(LA))
LX = ablage("auffaellig", ["RH 9 · xy7 · Befund: Spondylose."], [tfall(1, "xy7")])
check("unbekanntes Kürzel: Kürzel als Titel, nie leer", sm(LX)[1][0] == "xy7:", sm(LX))
nach_lt = M.ohne_marken("Diktat.\r\n" + "\r\n".join(M.senf_zeilen(LT)[1]))
check("Übernehmen + Wiederöffnen mit Langtitel: nichts doppelt", M.neue_zeilen(sm(LT)[1], nach_lt) == [],
      M.neue_zeilen(sm(LT)[1], nach_lt))

print(f"\n{'ALLE GRÜN' if not fails else f'{fails} FEHLER'}")
sys.exit(1 if fails else 0)
