"""Gate kaiscribe-grundgeruest-bau-a – „Nur Befund“ (Georg Riegler 12.12.2026, Bau-Go; Konzept §1–6, 7, 11).

source_code/nur_befund.py rechnet den Befund rechts aus Gerüst + Ereignissen (ohne Modell, 0 $), gleich für EXE und Übung:
 A  Sprachbefehle nur als eigener Satz, STT-tolerant (korrigiere/statt/ersetze, streiche, rückgängig, Seite, Notiz,
    zur Korrektur / direkt vidieren, fertig) – ein Befehl kommt nie in den Befund
 B  Live-Einarbeitung: Satz ersetzt den passenden Normalsatz, jeder ergebnisrelevante Satz = Ergebnis-Punkt
 C  Korrigieren/Streichen/Rückgängig ziehen Beschreibung UND Ergebnis mit
 D  Kopplung Beschreibung↔Ergebnis: zuletzt diktiert gewinnt (Grad), im selben Diktat widersprüchlich → rote Zeile
 E  Seite überall (Titel, Befund, Ergebnis), Becken/WS ohne Seite bleiben
 F  Markierung überdiktieren (genau die markierte Stelle, auch wenn der Text zweimal vorkommt)
 G  EOL vormerken, Ziel je Arzt zentral (immer die letzte Einstellung), Ziel-Datei je Befund für den Roboter
 H  Übungsdienst /api/nurbefund + /api/nbziel + Abgabe mit Ziel/Notizen; Schalter je Kürzel (rg an, kp aus)
Aufruf: python3 tests/offline/test_nur_befund.py"""
import json
import pathlib
import sys
import tempfile
import threading
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "uebung"))
import befund_kette as BK  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅ " if ok else "❌ ") + name + ("" if ok else f"  → {str(detail)[:900]}"))
    fails += 0 if ok else 1


def L(kurz, text, vorlage, seite=None):
    return {"kurz": kurz, "text": text, "appc": "", "modalitaet": "Röntgen", "seite": seite, "vorlage": vorlage,
            "ohne_vorlage": False, "bekannt": True}


KNIE = [L("knie2r", "Kniegelenk re. 2 Ebenen", "kniegelenk_in_2_ebenen", "rechts")]
F = BK.fassung(str(ROOT / "source_code"))


def nb(evs, leist=KNIE, vorbefund=None, **kw):
    return F.nur_befund([{"art": "diktat", "text": e} if isinstance(e, str) else e for e in evs], leist, None, vorbefund, "rg", **kw)


def bef(text):
    return text.split("## Befund", 1)[1].split("## Ergebnis")[0]


def erg(text):
    return text.rsplit("## Ergebnis", 1)[1].strip()


with F._eingesetzt():
    import nur_befund as M  # noqa: E402

    # ── A Sprachbefehle ──
    B = M.befehl
    check("A1 korrigiere X statt Y", (B("Korrigiere mäßige statt geringe.").art, B("Korrigiere mäßige statt geringe.").alt,
                                     B("Korrigiere mäßige statt geringe.").neu) == ("ersetzen", "geringe", "mäßige"))
    check("A2 STT-Varianten: korrigier / anstelle von / ersetze … durch", B("korrigier hochgradige anstelle von mäßige").alt == "mäßige"
          and B("Ersetze Erguss durch Zyste").neu == "Zyste" and B("ersetze lateral mit medial").alt == "lateral")
    check("A3 „statt Y X“ (Trennstelle später)", B("Statt geringe mäßige.").art == "statt" and B("Statt geringe mäßige.").roh == "geringe mäßige")
    check("A4 streiche den letzten Satz / streiche Erguss-Satz / den Satz mit Erguss",
          B("Streiche den letzten Satz.").art == "streiche_letzten" and B("Streiche Erguss-Satz.").wort == "Erguss"
          and B("Lösche den Satz mit dem Erguss").wort == "Erguss")
    check("A5 Rückgängig / Seite links / Seite wechseln", B("Rückgängig.").art == "rueckgaengig" and B("Seite links.").seite == "links"
          and B("Seite wechseln").art == "seite_wechseln")
    check("A6 Notiz (auch „Notiz Doppelpunkt“)", B("Notiz: bitte Vorbefund anfordern.").text == "Bitte Vorbefund anfordern"
          and M.befehl(M.saetze("Notiz Doppelpunkt Patientin ruft an")[0]).text == "Patientin ruft an")
    check("A7 zur Korrektur / direkt vidieren / fertig", B("Zur Korrektur.").art == "zur_korrektur"
          and B("Direkt vidieren.").art == "direkt_vidieren" and B("Fertig.").art == "fertig")
    check("A8 Befundsätze sind keine Befehle", all(B(s) is None for s in (
        "Kein Hinweis auf eine Fraktur.", "Seitengleiche Gelenkspalten.", "Statthafte Stellung.", "Fertigteil nicht erkennbar.",
        "Hinweis auf geringen Erguss.", "Streifige Verdichtung.", "Notwendige Kontrolle in 6 Wochen.")))
    check("A9 Befehl nach Abkürzung bekommt eigenen Satz („… li. Notiz: …“)",
          M.saetze("Seite li. Notiz: bitte anrufen.") == ["Seite li.", "Notiz: bitte anrufen."], M.saetze("Seite li. Notiz: bitte anrufen."))
    check("A10 „Ergebnis: …“ wird erkannt", M.ergebnis_kopf("Ergebnis: mäßige Gonarthrose.") == "Mäßige Gonarthrose.")
    check("A11 Grad-Wörter in der Form des alten Worts", (M.grad_form(2, "Geringgradige"), M.grad_form(3, "geringe"),
                                                       M.grad_form(1, "mäßig")) == ("Mäßiggradige", "hochgradige", "gering"))

# ── B Live-Einarbeitung ──
s = nb(["Gelenkspalt medial gering verschmälert. Kein Gelenkerguss."])
check("B1 Satz ersetzt den Normalsatz an seiner Stelle", "Die Gelenkflächen sind normal geformt und kongruent. Gelenkspalt medial gering "
      "verschmälert. Kein Hinweis auf freie Gelenkkörper." in s["text"] and "Der Gelenkspalt ist allseits normal weit" not in s["text"], s["text"])
check("B2 nicht-pathologischer Satz ohne Ergebnis-Punkt, Normal-Ergebnis ersetzt", erg(s["text"]) == "Gelenkspalt medial gering verschmälert.",
      erg(s["text"]))
s = nb(["Geringgradige Gonarthrose medial. Kleiner Gelenkerguss."])
check("B3 jeder ergebnisrelevante Satz = eigener Punkt (ab 2 Punkten nummeriert wie das Befundfeld)",
      erg(s["text"]) == "1. Geringgradige Gonarthrose rechts medial (Arthrose Grad 2 nach Kellgren & Lawrence).\n2. Kleiner Gelenkerguss.",
      erg(s["text"]))   # K&L-Klammer + Seite: feste Regel des klassischen Wegs (diagnose-beschreibung-n1, Parität)
check("B4 Marken: diktiert farbig, Rest grau", s["diktiert"] and s["grau"] and s["saetze"] == 2)

# ── C Korrektur zieht Beschreibung und Ergebnis mit ──
s = nb(["Geringgradige Gonarthrose medial.", "Korrigiere mäßiggradige statt geringgradige."])
# diagnose-beschreibung-n1 (Georg 16.12.2026): Befund = Beschreibung (K&L-Standardsatz), Ergebnis = Diagnose + Seite + K&L
KL3 = "Medial mäßiggradige Gelenksspaltverschmälerung mit mäßigen Osteophyten und subchondraler Sklerosierung."
ERG3 = "Mäßiggradige Gonarthrose rechts medial (Arthrose Grad 3 nach Kellgren & Lawrence)."
check("C1 korrigiere → Befund UND Ergebnis", KL3 in bef(s["text"]) and erg(s["text"]) == ERG3
      and "Korrigiere" not in s["text"], s["text"])
s = nb(["Geringgradige Gonarthrose medial.", "Statt geringe mäßige."])
check("C2 „statt geringe mäßige“ (Stamm + Grad-Form)", erg(s["text"]) == ERG3 and KL3 in bef(s["text"]), s["text"])
s = nb(["Kleiner Gelenkerguss.", "Streiche den letzten Satz."])
check("C3 streiche den letzten Satz → Normalbefund + Normal-Ergebnis zurück", erg(s["text"]) == "Regelrechte Darstellung des Kniegelenkes rechts."
      and "Erguss" not in s["text"], s["text"])
s = nb(["Kleiner Gelenkerguss. Geringgradige Gonarthrose medial.", "Streiche Erguss-Satz."])
check("C4 streiche <Stichwort>-Satz", "Erguss" not in s["text"] and "Gonarthrose" in erg(s["text"]), s["text"])
s = nb(["Streiche Weichteile-Satz."])
check("C5 streiche einen Normalsatz (Stichwort)", "Unauffällige Weichteile" not in s["text"], s["text"])
s = nb(["Kleiner Gelenkerguss. Geringgradige Gonarthrose medial. Rückgängig."])
check("C6 Rückgängig nimmt den letzten Schritt zurück", "Gonarthrose" not in s["text"] and "Kleiner Gelenkerguss." in erg(s["text"]), s["text"])
s = nb(["Geringgradige Gonarthrose medial.", "Korrigiere Zyste statt Erguss."])
check("C7 Korrektur ohne Treffer → rote Zeile, nichts geraten", s["rot"] and "⚠ Prüfen: Korrigiert „Erguss“ → „Zyste“ nicht gefunden" in s["text"], s["text"])

# ── D Kopplung ──
s = nb(["Gelenkspalt medial geringgradig verschmälert.", "Ergebnis: mäßiggradige Gonarthrose medial."])
check("D1 Ergebnis später diktiert → Beschreibung zieht nach (nachgezogen markiert)",
      "Gelenkspalt medial mäßiggradig verschmälert." in bef(s["text"]) and erg(s["text"]) == ERG3
      and "Osteophyten" not in bef(s["text"])   # eigene Beschreibung gewinnt: kein K&L-Satz dazu
      and s["gekoppelt"] and not s["rot"], s["text"])
s = nb(["Ergebnis: geringgradige Gonarthrose medial. Gelenkspalt medial geringgradig verschmälert.", "Korrigiere hochgradig statt geringgradig."])
check("D2 Beschreibung später geändert → Ergebnis zieht nach", erg(s["text"]) == "Hochgradige Gonarthrose medial."
      and "hochgradig verschmälert" in s["text"], s["text"])
s = nb(["Gelenkspalt medial geringgradig verschmälert. Ergebnis: mäßiggradige Gonarthrose medial."])
check("D3 im selben Diktat widersprüchlich → rote Zeile (Schreibkraft), nichts angeglichen",
      "⚠ Prüfen: Ergebnis und Beschreibung widersprechen sich im Grad" in bef(s["text"]) and "geringgradig verschmälert" in s["text"], s["text"])
s = nb(["Ergebnis: mäßiggradige Gonarthrose medial."])
check("D4 Ergebnis ohne passende Beschreibung → Beschreibung (K&L-Standardsatz) im Befund ergänzt", KL3 in bef(s["text"])
      and erg(s["text"]) == ERG3 and "Gonarthrose" not in bef(s["text"]), s["text"])

# ── E Seite ──
s = nb(["Geringgradige Gonarthrose medial. Seite links."])
check("E1 Seite links: Titel + Normal-Ergebnis", s["text"].startswith("## Kniegelenk links in 2 Ebenen") and "rechts" not in s["text"], s["text"])
s = nb(["Seite wechseln."])
check("E2 Seite wechseln (⇄)", "Kniegelenk links" in s["text"] and "Kniegelenkes links" in s["text"], s["text"])
s = nb(["Seite wechseln.", "Rückgängig."])
check("E3 Seite rückgängig", "Kniegelenk rechts" in s["text"], s["text"])
BECKEN_KNIE = [L("bue", "Beckenübersicht", "beckenuebersicht"), L("knie2r", "Kniegelenk re. 2 Ebenen", "kniegelenk_in_2_ebenen", "rechts")]
with F._eingesetzt():
    import nur_befund as M  # noqa: E402,F811
    i2 = "## Beckenübersicht\n\n## Befund\nBeckenschiefstand 7 mm rechts tieferstehend.\n\n## Ergebnis\nBeckenschiefstand rechts.\n\n\n## Kniegelenk rechts in 2 Ebenen\n\n## Befund\nNormal.\n\n## Ergebnis\nRegelrechte Darstellung des Kniegelenkes rechts."
    t2 = M.seite_setzen(i2, "links")
    check("E4 Abschnitt ohne Seite (Becken) bleibt", "rechts tieferstehend" in t2 and "Beckenschiefstand rechts." in t2
          and "Kniegelenk links" in t2 and "Kniegelenkes links" in t2, t2)

# ── F Markierung überdiktieren ──
s0 = nb([])
t0 = s0["text"]
s = nb([{"art": "ersetzen", "alt": "Unauffällige Weichteile.", "text": "Weichteilschwellung prätibial.", "nr": 0}])
check("F1 markierter Normalsatz ersetzt (wörtlich das Diktat)", "Weichteilschwellung prätibial." in s["text"]
      and "Unauffällige Weichteile" not in s["text"] and any("Ersetzt markierten Text" in m for m in s["meldungen"]), s["text"])
s = nb(["Kleiner Gelenkerguss.", {"art": "ersetzen", "alt": "Kleiner", "text": "Mäßiger", "nr": 0}])
check("F2 Markierung in diktiertem Satz → Befund und Ergebnis", "Mäßiger Gelenkerguss." in bef(s["text"]) and erg(s["text"]) == "Mäßiger Gelenkerguss.", s["text"])
s = nb([{"art": "ersetzen", "alt": "regelrecht", "text": "vermindert", "nr": 1}])
check("F3 mehrfach vorhandener Text: genau die markierte (2.) Stelle", "Mineralgehalt und Knochenstruktur sind vermindert." in s["text"]
      and "Patella in regelrechter Position" in s["text"]
      and s["text"].count("regelrecht") == t0.count("regelrecht") - 1, s["text"])

# ── G EOL, Ziel ──
with F._eingesetzt():
    import nur_befund as M  # noqa: E402,F811
    e = M.EolVormerkung()
    check("G1 EOL während Einarbeitung vorgemerkt, danach automatisch", e.eol(2) == "vorgemerkt" and not e.eingearbeitet(1)
          and e.eingearbeitet(0) and not e.eingearbeitet(0) and e.eol(0) == "jetzt")
    with tempfile.TemporaryDirectory() as td:
        p = str(pathlib.Path(td) / "Daten" / "nur_befund_ziel.json")
        check("G2 Ziel fehlt → Vidierliste", M.ziel_lesen(p, "rg") == "vidierliste")
        M.ziel_schreiben(p, "rg", "schreibraum")
        M.ziel_schreiben(p, "kp", "vidierliste")
        check("G3 Ziel je Arzt zentral gemerkt (letzte Einstellung)", M.ziel_lesen(p, "RG") == "schreibraum" and M.ziel_lesen(p, "kp") == "vidierliste")
        q = M.ziel_datei_befund(td, "451898001", "schreibraum", ["Bitte Vorbefund anfordern"])
        check("G4 Ziel-Datei je Befund für den Roboter", json.load(open(q, encoding="utf-8")) == {"ziel": "schreibraum", "notizen": ["Bitte Vorbefund anfordern"]})
    check("G5 Schalter: rg an, kp aus; config NUR_BEFUND übersteuert", M.aktiv("rg") and not M.aktiv("kp") and M.aktiv("kp", "rg,kp")
          and not M.aktiv("rg", "aus"))
s = nb(["Geringgradige Gonarthrose medial. Notiz: bitte Vorbefund anfordern. Zur Korrektur."])
check("G6 Notiz nur Hinweisleiste, Ziel Schreibraum", s["notizen"] == ["Bitte Vorbefund anfordern"] and "Notiz" not in s["text"]
      and "Vorbefund" not in s["text"] and s["ziel"] == "schreibraum", s)
s = nb(["Direkt vidieren.", "Rückgängig."], ziel="schreibraum")
check("G7 Ziel-Befehl rückgängig → gemerkte Einstellung", s["ziel"] == "schreibraum", s["ziel"])
s = nb(["Fertig."])
check("G8 „Fertig“ = EOL-Wunsch, nie Text", s["fertig"] and "Fertig" not in s["text"])

# ── B/C Befund von Hand geändert → weiter ──
with F._eingesetzt():
    import nur_befund as M  # noqa: E402,F811
    zwei = ("## Beckenübersicht\n\n## Befund\nNormal.\n\n\n## Kniegelenk rechts in 2 Ebenen\n\n## Befund\nNormal.\n\n## Ergebnis\n"
            "1. Regelrechte Darstellung des Beckens.\n2. Regelrechte Darstellung des Kniegelenkes rechts.")
    it = M.intern_aus_text(zwei)
    check("H0 Ergebnis (b) → je Abschnitt (1:1)", it.count("## Ergebnis") == 2 and "Kniegelenkes rechts." in it.split("## Kniegelenk")[1], it)

# ── H Übungsdienst ──
import uebung_dienst as D  # noqa: E402
import uebung_kern as K  # noqa: E402
import soll_faelle as S  # noqa: E402
# ════════════════════ Teil B (kaiscribe-grundgeruest-bau-b): §8 Senf per Sprache, §9 „unverändert“ ════════════════════
SENF = {"v": 3, "nr": "209912120001", "status": "fertig", "befund": "auffaellig",
        "zeilen": ["RH 5 · knie2r · Gelenkspalt medial ggr. verschmälert.",
                   "RH 5 · knie2r · Kleiner Gelenkerguss im Recessus suprapatellaris.",
                   "RH 5 · knie2r · Fissur am Tibiaplateau lateral fraglich.",
                   "RH 5 · knie2r · Ergebnis: Geringgradige Gonarthrose medial."],
        "eintraege": [{"id": "e1", "status": "fertig", "art": "Röntgen", "untersuchung": "knie2r", "befund": "auffaellig"}]}
VB_KNIE = {"datum": "2023-05-04", "kurz": "knie2r", "text": "Röntgen Kniegelenk re. in 2 Ebenen\n\nNormale Stellung. Gelenkspalt medial "
           "ggr. verschmälert, kleine Osteophyten. Patella o.B. Mineralgehalt und Knochenstruktur regelrecht. Unauffällige Weichteile. "
           "Verglichen mit der Voruntersuchung vom 01.01.2020 keine Änderung.\n\nErgebnis:\n1. Geringgradige Gonarthrose medial.\n"
           "2. Kontrolle in 2 Jahren empfohlen.\n\nIhr Befund ist unauffällig. Your findings are normal.\nDr. Muster"}
with F._eingesetzt():
    B = M.befehl
    check("J1 Senf-Befehle (Ziffer/Zahlwort, zwei Nummern, alle, falsch)", (B("Senf 2 übernehmen.").nummern, B("Senf zwei übernehmen").nummern,
          B("Senf 1 und 3 übernehmen").nummern, B("Senf übernehmen.").art, B("Senf 3 falsch.").nummern) == ((2,), (2,), (1, 3), "senf_alle", (3,)))
    # kaiscribe-senf-befehl-varianten-n1 (Georg 18.12.2026, RH21: „Senfin den Text übernehmen.“ landete als Text)
    check("J1b Senf-Befehl tolerant: in den Text/Befund, rein, einfügen, STT „Senfin/Senff/Semf“, mit/ohne Punkt",
          [B(t) and (B(t).art, B(t).nummern) for t in ("Senf in den Text übernehmen.", "Senfin den Text übernehmen.",
           "Senfin den Text übernehmen", "Senff übernehmen", "Semf in den Befund übernehmen.", "Senf rein übernehmen",
           "Vorschlag einfügen.", "Senf 2 in den Text übernehmen.", "Senf übernehmen in den Text", "Senfgelb.",
           "Der Vorschlag wurde nicht übernommen.")]
          == [("senf_alle", ())] * 7 + [("senf_nr", (2,)), ("senf_alle", ()), None, None])
    check("J1c Senf-Befehl am Abschnitt-Ende ohne Satzpunkt davor = eigener Satz",
          M.saetze("Kein Gelenkerguss Senfin den Text übernehmen") == ["Kein Gelenkerguss.", "Senfin den Text übernehmen"]
          and M.saetze("Kein Erguss, Senf 2 übernehmen.") == ["Kein Erguss.", "Senf 2 übernehmen."]
          and M.saetze("Der Vorschlag wurde nicht übernommen.") == ["Der Vorschlag wurde nicht übernommen."],
          M.saetze("Kein Gelenkerguss Senfin den Text übernehmen"))
    check("J2 „unverändert“: ganz / Region / Befundsatz bleibt Befundsatz", B("Unverändert zur Voruntersuchung.").art == "unveraendert"
          and B("Knie unverändert.").regionen == frozenset({"knie"}) and B("Im Vergleich zur Voruntersuchung unverändert.").art == "unveraendert"
          and B("Gelenkspalt unverändert.") is None and B("Senfgelb.") is None)
    check("J3 Ordi-Wortlaut: Abkürzungen (Satzende bleibt)", M.standardisieren("Patella o.B. Gelenkspalt li. ggr. verschmälert.")[0]
          == "Patella ohne Besonderheiten. Gelenkspalt links geringgradig verschmälert.", M.standardisieren("Patella o.B. Gelenkspalt li. ggr. verschmälert."))
    pk = M.senf_punkte(SENF, KNIE)
    check("J4 Senf-Punkte: je Befundzeile, Ergebnis am passenden Punkt, ⚠/fraglich gesperrt",
          [(p.nr, p.ergebnis, p.sperre) for p in pk] == [(1, "Geringgradige Gonarthrose medial.", ""), (2, "", ""), (3, "", "warnung")]
          and pk[0].befund == "Gelenkspalt medial geringgradig verschmälert.", pk)
    check("J5 Sperre Trauma/Tumor", M._sperre("Distale Radiusfraktur.") == "trauma" and M._sperre("Osteolyse im Femur.") == "tumor"
          and M._sperre("Kleiner Erguss.") == "")
    check("J6 STT-Hinweise: Fachwörter, keine Füllwörter", "Gonarthrose" in M.senf_stt_hinweise(SENF) and "Tibiaplateau" in M.senf_stt_hinweise(SENF)
          and not {"medial", "Kleiner", "Geringgradige"} & set(M.senf_stt_hinweise(SENF)), M.senf_stt_hinweise(SENF))
    bl = M.vorbefund_zerlegen("Röntgen Kniegelenk rechts\nGelenkspalt eng.\n\nGanzbeinaufnahme im Stand\nVarus, HKA 3,5°, MAD 12 mm. "
                              "Regelrechte Artikulation.\n\nErgebnis:\n1. Gonarthrose rechts.\n2. Varusfehlstellung (HKA 3,5°).\nDr. X")
    check("J7 Vorbefund zerlegen: Blöcke je Titel, Ergebnis am Briefende je Region verteilt, Unterschrift weg",
          [b.titel for b in bl] == ["Röntgen Kniegelenk rechts", "Ganzbeinaufnahme im Stand"] and bl[0].ergebnis == ["Gonarthrose rechts."]
          and bl[1].ergebnis == ["Varusfehlstellung (HKA 3,5°)."] and "Regelrechte Artikulation." in bl[1].befund, [b.__dict__ for b in bl])
    check("J8 braucht_vorbefund_voll: nur bei „unverändert“ + großem Brief", M.braucht_vorbefund_voll([{"text": "Knie unverändert."}],
          {"text": "x", "brief_gross": True}) and not M.braucht_vorbefund_voll([{"text": "Kleiner Erguss."}], {"text": "x", "brief_gross": True})
          and not M.braucht_vorbefund_voll([{"text": "Knie unverändert."}], VB_KNIE))
    import json as _j  # noqa: PLC0415
    T = _j.loads((ROOT / "templates.json").read_text(encoding="utf-8"))
    vbm = {"nr": "1", "datum": "2024-12-05", "untersuchung": "Mammographie Screening", "mammo": True, "werte": {"acr": "B", "birads": "2"},
           "text": "Mammographie beidseits – Screening\n\nInspektion und Palpation: Unauffällig.\n\nMammographie: Involutiver Drüsenkörper.\n\n"
                   "Sonographie: Keine suspekten Veränderungen.\n\nErgebnis:\nMastopathie.\nACR: B\nBIRADS: 2"}
    mi = "## Mammographie beidseits – Screening\n\n## Befund\n" + T["mammographie_beidseits"]["body"] + "\n\n## Ergebnis\n" + (T["mammographie_beidseits"].get("ergebnis") or "")
    mo, mf = M.unveraendert_anwenden(mi, vbm, None, [], (), T, [])
    check("J9 Mammo: eigene Regel (Felder aus dem Vorbefund, ACR/BI-RADS mit Prüfzeile)", "Involutiver Drüsenkörper" in mo and "BIRADS: 2" in mo
          and any("Mammographie: Vorbefund vom 05.12.2024 übernommen" in x for x in mf["pruef"]), (mo, mf))

s = nb(["Senf 1 übernehmen."], senf=SENF)
check("K1 Senf 1: Ordi-Wortlaut im Befund (Normalsatz ersetzt), Senf-Ergebnis gekoppelt, Herkunft Standard (nicht diktiert)",
      "Gelenkspalt medial geringgradig verschmälert." in bef(s["text"]) and "Der Gelenkspalt ist allseits normal weit" not in s["text"]
      and erg(s["text"]) == "Geringgradige Gonarthrose medial." and s["standard"] and not s["diktiert"], s)
s = nb(["Senf übernehmen."], senf=SENF)
check("K2 „Senf übernehmen“: alle außer ⚠/Trauma/Tumor", "Kleiner Gelenkerguss im Recessus suprapatellaris." in s["text"]
      and "Fissur" not in s["text"] and any("nicht dabei: 3" in m for m in s["meldungen"]), s["meldungen"])
s = nb(["Senf 3 übernehmen."], senf=SENF)
check("K3 gesperrter Punkt einzeln per Nummer", "Fissur am Tibiaplateau lateral fraglich." in erg(s["text"]), s["text"])
s = nb(["Senf 2 falsch.", "Senf 1 übernehmen.", "Rückgängig."], senf=SENF)
check("K4 „Senf 2 falsch“ gesammelt (nie im Befund), Rückgängig nimmt Senf-Übernahme zurück", [x["nr"] for x in s["senf_falsch"]] == [2]
      and "Gonarthrose" not in s["text"] and s["senf"][1]["falsch"] and not s["senf"][0]["uebernommen"], s)
s = nb(["Senf 9 übernehmen."], senf=SENF)
check("K5 Nummer gibt es nicht → Meldung, Befund unverändert", any("gibt es nicht" in m for m in s["meldungen"]) and "Gonarthrose" not in s["text"])
s = nb(["Senf übernehmen."], senf=None)
check("K6 ohne Senf → Meldung", any("nicht da" in m for m in s["meldungen"]))
# ════════════ kaiscribe-senf-korrigieren-pruefzeile-n1 (Georg 20.12.2026, Übung 18.12. Hand) ════════════
with F._eingesetzt():
    import nur_befund as M  # noqa: E402,F811

    def BA(t):
        return [(b.art, b.nummern, b.neu or b.alt or b.wort) if b else None for b in (M.befehl(x) for x in M.saetze(t))]
    check("L1 STT-tolerant: „beim Senf.2 …“, „korrigiere.3 …“, „Senf Punkt 2: …“, „Korrigiere Punkt zwei: …“",
          BA("beim Senf.2 Gelenkspalt erhalten") == [("punkt_korrigieren", (2,), "Gelenkspalt erhalten")]
          and BA("korrigiere.3 pankarpale Gelenkspaltverschmälerung") == [("punkt_korrigieren", (3,), "Pankarpale Gelenkspaltverschmälerung")]
          and BA("Senf Punkt 2: Erguss") == [("punkt_korrigieren", (2,), "Erguss")]
          and BA("Korrigiere Punkt zwei: Erguss") == [("punkt_korrigieren", (2,), "Erguss")], BA("beim Senf.2 Gelenkspalt erhalten"))
    check("L2 „… und schreibe X“ → X; zwei Befehle in einem Satz getrennt",
          BA("Korrigiere Senf 2: MCP-Köpfchen und schreibe gering arthrotisch. korrigiere 3 Sklerose")
          == [("punkt_korrigieren", (2,), "Gering arthrotisch"), ("punkt_korrigieren", (3,), "Sklerose")]
          and len(M.saetze("Korrigiere Senf 2 Erguss korrigiere 3 Sklerose")) == 2, M.saetze("Korrigiere Senf 2 Erguss korrigiere 3 Sklerose"))
    RH21 = ("Korrigiere beim Senf.2 MCP-Köpfchen und schreibe gering arthrotische Gelenksveränderungen am MCP mit subchondralen Zysten "
            "und korrigiere.3 pancarpale Gelenkspaltverschmälerung mit Sklerose.")
    check("L2b RH21 (Übung 18.12., echter STT-Wortlaut): zwei Befehle, Ersatztext nach „schreibe“", BA(RH21) == [
        ("punkt_korrigieren", (2,), "Gering arthrotische Gelenksveränderungen am MCP mit subchondralen Zysten"),
        ("punkt_korrigieren", (3,), "Pancarpale Gelenkspaltverschmälerung mit Sklerose")], BA(RH21))
    check("L3 Streichen/Weg/Außer/Ohne/Wortgruppe/Prüfzeile",
          BA("Streiche Punkt 2") == [("punkt_streichen", (2,), "punkt")] and BA("Punkt 2 weg") == [("punkt_streichen", (2,), "punkt")]
          and BA("Senf außer 2 übernehmen") == [("senf_ausser", (2,), "")] and BA("Senf übernehmen außer 3") == [("senf_ausser", (3,), "")]
          and BA("Senf 2 ohne Zysten übernehmen") == [("senf_ohne_teil", (2,), "Zysten")]
          and BA("Streiche im Recessus") == [("streiche_text", (), "im Recessus")]
          and all(BA(t)[0][0] == "pruef_weg" for t in ("Prüfzeile weg", "Prüfung erledigt", "Passt so", "Rote Zeile weg")))
    check("L4 keine Fehlgriffe: Maße, statt, Satz-Befehle, Befundsätze bleiben wie bisher",
          BA("Ersetze 5 mm durch 6 mm")[0][0] == "ersetzen" and BA("Korrigiere 5 mm statt 6 mm")[0][0] == "ersetzen"
          and BA("Streiche den letzten Satz")[0][0] == "streiche_letzten" and BA("Streiche Erguss-Satz")[0][0] == "streiche_wort"
          and BA("Streiche 5 mm")[0][0] == "streiche_text" and BA("Korrigiere 2 Ebenen") == [None]
          and BA("Kein Hinweis auf eine Fraktur.") == [None] and BA("Senf 1 und 3 übernehmen")[0][:2] == ("senf_nr", (1, 3)))
    check("L5 Teil/Wortgruppe sauber heraus", M._teil_weg("Gelenkspalt verschmälert mit kleinen subchondralen Zysten.", "Zysten")
          == "Gelenkspalt verschmälert." and M._teil_weg("Arthrose, Zysten und Erguss.", "Zysten") == "Arthrose und Erguss."
          and M._teil_weg("Subchondrale Zyste im MCP-Köpfchen II.", "Zyste") == ""
          and M._wort_weg("Kleiner Gelenkerguss im Recessus suprapatellaris.", "im Recessus suprapatellaris") == "Kleiner Gelenkerguss.")
    check("L6 EOL: Prüfzeilen nie im CAS-Text, als Liste/Notiz", M.ohne_pruefzeilen("## T\n\n## Befund\nA.\n⚠ Prüfen: x\n\n## Ergebnis\nB.")
          == "## T\n\n## Befund\nA.\n\n## Ergebnis\nB." and M.pruefzeilen("A\n⚠ Prüfen: x") == ["⚠ Prüfen: x"]
          and M.pruef_notiz("⚠ Prüfen: Punkt 2 nicht gefunden") == "Prüfen: Punkt 2 nicht gefunden")
s = nb(["Senf übernehmen.", "Korrigiere Senf 2: Mäßiger Gelenkerguss."], senf=SENF)
check("L7 Korrigiere Vorschlag 2 → Punkt + Befundsatz ersetzt", erg(s["text"]).split("\n") == ["1. Geringgradige Gonarthrose medial.",
      "2. Mäßiger Gelenkerguss."] and "Recessus" not in s["text"], s["text"])
s = nb(["Senf übernehmen.", "Punkt 1 weg."], senf=SENF)
check("L8 Punkt 1 weg → Punkt + Befundsatz raus, neu nummeriert", erg(s["text"]) == "Kleiner Gelenkerguss im Recessus suprapatellaris."
      and "Gelenkspalt medial geringgradig" not in s["text"], s["text"])
s = nb(["Senf übernehmen.", "Punkt 1 weg.", "Rückgängig."], senf=SENF)
check("L9 Rückgängig holt den gestrichenen Punkt zurück", "Gonarthrose" in erg(s["text"]), s["text"])
s = nb(["Senf 1 übernehmen.", "Korrigiere Senf 4: Erguss."], senf=SENF)
check("L10 nicht da → Prüfzeile mit klarem Text", "⚠ Prüfen: Vorschlag 4 nicht gefunden (Vorschlag hat nur 1–3)" in s["text"], s["text"])
s = nb(["Geringgradige Gonarthrose medial.", "Korrigiere Zyste statt Erguss.", "Prüfzeile weg."])
s2 = nb(["Geringgradige Gonarthrose medial.", "Korrigiere Zyste statt Erguss.", "Prüfzeile weg.", "Rückgängig."])
z = next(x for x in s2["text"].split("\n") if x.startswith("⚠"))
s3 = nb(["Geringgradige Gonarthrose medial.", "Korrigiere Zyste statt Erguss.", {"art": "pruef_weg", "zeile": z, "text": ""}])
check("L11 Prüfzeile weg (Sprache) / Rückgängig / Klick ×", "⚠" not in s["text"] and not s["rot"] and "⚠" in s2["text"]
      and "⚠" not in s3["text"], (s["text"], s3["text"]))
s = nb(["Prüfzeile weg.", "Korrigiere Zyste statt Erguss."])
check("L12 spätere Prüfzeilen bleiben nach „Prüfzeile weg“", "⚠ Prüfen: Korrigiert" in s["text"], s["text"])

s = nb(["Unverändert zur Voruntersuchung."], vorbefund=VB_KNIE)
check("K7 unverändert: Vorbefund in unserem Schema, Titel von heute, Ergebnis 1. Punkt Vergleich + Vorbefund-Ergebnis, ohne Empfehlung",
      s["text"].startswith("## Kniegelenk rechts in 2 Ebenen") and "Patella ohne Besonderheiten." in bef(s["text"])
      and erg(s["text"]).split("\n") == ["Unveränderter Befund im Vergleich zur Voruntersuchung vom 04.05.2023.", "Geringgradige Gonarthrose medial."]  # rh9-n2 (Georg 20.12.2026, RH14): Vergleichssatz unnummeriert
      and "Kontrolle" not in s["text"] and "01.01.2020" not in s["text"] and "Dr." not in s["text"], s["text"])
s2 = nb(["Kleiner Gelenkerguss.", "Unverändert zur Voruntersuchung."], vorbefund=VB_KNIE)
s3 = nb(["Unverändert zur Voruntersuchung.", "Kleiner Gelenkerguss."], vorbefund=VB_KNIE)
check("K8 Diktat gewinnt – egal ob vor oder nach dem Befehl", s2["text"] == s3["text"] and "Kleiner Gelenkerguss." in erg(s2["text"])
      and erg(s2["text"]).startswith("Im Übrigen unveränderter Befund")
      and "\n1. Geringgradige Gonarthrose medial.\n2. Kleiner Gelenkerguss." in erg(s2["text"]), (s2["text"], s3["text"]))  # rh9-n2 Vergleichssatz unnummeriert
s = nb(["Gelenkspalt medial mäßiggradig verschmälert.", "Unverändert zur Voruntersuchung."], vorbefund=VB_KNIE)
check("K9 Diktat-Grad gilt auch im übernommenen Ergebnis (Kopplung)", "Mäßiggradige Gonarthrose medial." in erg(s["text"])
      and "geringgradig" not in s["text"].lower(), s["text"])
s = nb(["Unverändert zur Voruntersuchung."], vorbefund=None)
check("K10 ohne Vorbefund → Prüfzeile, Gerüst bleibt", "⚠ Prüfen: Keine Voruntersuchung vorhanden" in s["text"]
      and erg(s["text"]) == "Regelrechte Darstellung des Kniegelenkes rechts.", s["text"])
s = nb(["Unverändert zur Voruntersuchung."], vorbefund={"datum": "2022-03-03", "text": "Brief sehr groß – Vorbefund bitte in CAS ansehen", "brief_gross": True})
check("K11 großer Brief → nachladen (nichts Halbes übernommen)", s["vorbefund_nachladen"] and "wird nachgeladen" in s["text"]
      and "Unveränderter Befund" not in s["text"], s["text"])
s = nb(["Unverändert zur Voruntersuchung.", "Rückgängig."], vorbefund=VB_KNIE)
check("K12 Rückgängig nimmt „unverändert“ zurück", "Voruntersuchung" not in s["text"], s["text"])
VB_LI = dict(VB_KNIE, text=VB_KNIE["text"].replace("re. in 2", "links in 2"))
s = nb(["Unverändert zur Voruntersuchung."], vorbefund=VB_LI)
check("K13 Vorbefund andere Seite → nicht übernommen, Prüfzeile", "andere Seite" in s["text"] and "Unveränderter Befund" not in s["text"], s["text"])
s = nb(["Unverändert zur Voruntersuchung."], vorbefund=dict(VB_KNIE, text="Röntgen Kniegelenk rechts\nGelenkspalt medial ggr. verschmälert.\n\n"
                                                                         "Ergebnis:\nRegelrechte Darstellung des Kniegelenkes."))
check("K14 Konsistenzprüfung: Beschreibung hat Befunde, Ergebnis nicht → Prüfzeile", "Beschreibung der Voruntersuchung hat Befunde, ihr Ergebnis nicht" in s["text"], s["text"])

with tempfile.TemporaryDirectory() as td:
    basis = pathlib.Path(td) / "basis"
    basis.mkdir()
    (basis / "konten.json").write_text(json.dumps({"rg": K.kennwort_hash("x-rg"), "kp": K.kennwort_hash("x-kp")}))
    fa = [{"id": "NB-T", "kuerzel": "rg", "leistungen": KNIE, "soll": ""},
          {"id": "NB-TB", "kuerzel": "rg", "leistungen": KNIE, "soll": "", "senf": SENF, "vorbefund": VB_KNIE}]   # Teil B
    ids = S.basis_bauen(str(basis), faelle=fa)
    dienst = D.Dienst(str(basis), ablage=str(pathlib.Path(td) / "ablage"))
    dienst.ks_prog = str(ROOT / "source_code")
    srv = D.server(dienst, "127.0.0.1", 0)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_address[1]}"

    def post(pfad, body, token=""):
        r = urllib.request.Request(url + pfad, data=json.dumps(body).encode(), method="POST",
                                   headers={"Content-Type": "application/json", **({"Authorization": "Bearer " + token} if token else {})})
        with urllib.request.urlopen(r, timeout=60) as h:
            return json.loads(h.read())

    def get(pfad, token):
        r = urllib.request.Request(url + pfad, headers={"Authorization": "Bearer " + token})
        with urllib.request.urlopen(r, timeout=60) as h:
            return json.loads(h.read())
    tok = post("/api/anmelden", {"kuerzel": "rg", "kennwort": "x-rg"})["token"]
    rh = ids["NB-T"]
    j = post("/api/nurbefund", {"tag": S.SOLL_TAG, "id": rh, "ereignisse": [{"art": "diktat", "text": "Geringgradige Gonarthrose medial. Notiz: bitte anrufen."}]}, tok)
    import wortlaut_modul as WM  # noqa: E402
    _quelle = WM.befund_quelle(td, "rg")
    direkt = nb(["Geringgradige Gonarthrose medial. Notiz: bitte anrufen."], uebung="rg", texte=_quelle)  # der Dienst rechnet als Übung (Widerspruchssperre)
    check("H1 /api/nurbefund ≡ EXE-Kette (nur_befund der Fassung)", j["text"] == direkt["text"] and j["notizen"] == ["Bitte anrufen"]
          and "intern" not in j, j)
    check("H2 Ziel ohne Wahl = Vidierliste", get("/api/nbziel", tok)["ziel"] == "vidierliste")
    post("/api/nbziel", {"ziel": "schreibraum"}, tok)
    tok2 = post("/api/anmelden", {"kuerzel": "rg", "kennwort": "x-rg"})["token"]
    j2 = post("/api/nurbefund", {"tag": S.SOLL_TAG, "id": rh, "ereignisse": []}, tok2)
    check("H3 Ziel zentral gemerkt (neue Anmeldung/anderes Gerät)", get("/api/nbziel", tok2)["ziel"] == "schreibraum" and j2["ziel"] == "schreibraum")
    tok_kp = post("/api/anmelden", {"kuerzel": "kp", "kennwort": "x-kp"})["token"]
    check("H4 je Kürzel getrennt (kp bleibt Vidierliste)", get("/api/nbziel", tok_kp)["ziel"] == "vidierliste")
    a = post("/api/abgabe", {"tag": S.SOLL_TAG, "id": rh, "befund": j["text"], "diktat": "", "ziel": "schreibraum",
                             "notizen": ["Bitte anrufen"]}, tok)
    zj = list((pathlib.Path(td) / "ablage").rglob("*.ziel.json"))
    check("H5 Abgabe legt Ziel + Notizen neben den Befund (nie im Befund)", a["ok"] and zj
          and json.loads(zj[0].read_text(encoding="utf-8")) == {"ziel": "schreibraum", "notizen": ["Bitte anrufen"]}, zj)
    j3 = post("/api/nurbefund", {"tag": S.SOLL_TAG, "id": rh, "basis": j["text"].replace("medial", "lateral").replace("Medial", "Lateral"),
                                 "ereignisse": [{"art": "diktat", "text": "Kleiner Gelenkerguss."}]}, tok)
    check("H6 nach Änderung von Hand: geänderter Stand ist die Basis", "Lateral" in j3["text"] and "Recessus suprapatellaris mit Verlagerung" in j3["text"]
          and "Kleiner Gelenkerguss im Kniegelenk rechts." in j3["text"], j3["text"])
    # ── Teil B über den Dienst: Senf aus roh.json, Vorbefund aus haus.json, Sammeln je Tag ──
    rb = ids["NB-TB"]
    jb = post("/api/nurbefund", {"tag": S.SOLL_TAG, "id": rb, "ereignisse": []}, tok)
    check("I1 Dienst: Senf-Punkte nummeriert + STT-Hinweise (ohne Befundänderung beim Öffnen)",
          [x["nr"] for x in jb["senf"]] == [1, 2, 3] and "Gonarthrose" in jb["stt_hinweise"] and "Senf" not in jb["text"], jb.get("senf"))
    jb = post("/api/nurbefund", {"tag": S.SOLL_TAG, "id": rb, "ereignisse": [{"art": "diktat", "text": "Senf 1 übernehmen. Senf 2 falsch."}]}, tok)
    direkt = nb(["Senf 1 übernehmen. Senf 2 falsch."], senf=SENF, uebung="rg", texte=_quelle)
    check("I2 Dienst ≡ EXE-Kette (Senf)", jb["text"] == direkt["text"] and jb["senf"][0]["uebernommen"] and jb["senf"][1]["falsch"], jb)
    jb = post("/api/nurbefund", {"tag": S.SOLL_TAG, "id": rb, "ereignisse": [{"art": "diktat", "text": "Unverändert zur Voruntersuchung."}]}, tok)
    check("I3 Dienst: „unverändert“ mit Vorbefund aus haus.json", jb["text"].count("Im Vergleich zur Voruntersuchung vom 04.05.2023 Befundkonstanz.") >= 2
          and jb["standardisiert"], jb["text"])
    import datetime as _dt  # noqa: PLC0415
    sammel = json.loads((basis / "teil_b" / (_dt.date.today().isoformat() + ".json")).read_text(encoding="utf-8"))
    check("I4 Gesammelt je Tag: Senf falsch + alter Wortlaut → Standard (Fall-Kennung, keine Patientendaten)",
          any(x["nr"] == 2 for x in sammel["senf_falsch"].values()) and any(e["alt"] == "o.B." and e["faelle"] for e in sammel["standard"].values()), sammel)
    import tagesliste_vorbefund as TL  # noqa: PLC0415
    tl = TL.text(sammel, _dt.date.today().isoformat())
    check("I5 Tagesliste: nummeriert zum Abhaken, alt → Standard, Häufigkeit, Senf falsch", "1. ☐ „" in tl and "(1×)" in tl
          and "Senf als falsch markiert: 1" in tl, tl)
    srv.shutdown()

print(f"\nFEHLER: {fails}")
sys.exit(1 if fails else 0)
