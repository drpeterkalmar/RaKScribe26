"""Gate kaiscribe-nachbefund-n1 (Georg 16./17.12.2026, Konzept §16 „Nachbefundung / vergessene Leistung“, RH53 + RH75).
Ergänzt die Soll-Fälle NBF-* (tests/regel_register/soll_faelle.json, Regel nachbefund-nur-offene; Befundfeld wörtlich über
die EXE-Kette) um Logik-Prüfungen: Zuordnung Überschrift → Leistung, Kanal liest „befundstand“, ältere Brücke bit-gleich,
IB Lab befundeter Leistungen weg, Senf-Abschnitt befundeter Untersuchung weg, Sprachbefehl-Sperre, EOL-Zusatz, Schalter
NACHBEFUND = aus, Übung (befund_kette.Fassung.leistungen) ≡ EXE (Kanal). Aufruf: python3 tests/offline/test_nachbefund.py"""
import json, os, pathlib, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "source_code"))
sys.path.insert(0, str(ROOT / "tools" / "uebung"))
import cas_auftrag as ca  # noqa: E402
import cas_vorlagen as cv  # noqa: E402
import config  # noqa: E402
import nachbefund as nbf  # noqa: E402
import normalgeruest as ng  # noqa: E402

T = json.loads((ROOT / "templates.json").read_text(encoding="utf-8"))
F = {f["id"]: f for f in json.loads((ROOT / "tests" / "regel_register" / "soll_faelle.json").read_text(encoding="utf-8"))["faelle"]}
fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else f"\n{detail}\n")
    fails += 0 if ok else 1


def L(kurz, text, mod, seite, vorlage, **mehr):
    return dict({"kurz": kurz, "text": text, "appc": "", "modalitaet": mod, "seite": seite, "vorlage": vorlage,
                 "ohne_vorlage": False, "bekannt": True}, **mehr)


HWS = L("hws", "HWS 2 Ebenen", "Röntgen", None, "halswirbelsäule_in_2_ebenen", ziffer=1)
HWSF = L("hwsfo", "HWS Foramina schräg", "Röntgen", None, "schrägaufnahme_der_halswirbelsäule", ziffer=2)
BWS = L("bws", "BWS 2 Ebenen", "Röntgen", None, "brustwirbelsäule_in_2_ebenen", ziffer=3)
ELL = L("ellbr", "Ellbogengelenk in 2 Ebenen", "Röntgen", "rechts", "ellbogengelenk_in_2_ebenen")
ELLS = L("usweich", "Sonographie Ellbogen rechts", "Sono", "rechts", "sonografie_weichteile")
KNIE = L("knier", "Kniegelenk rechts", "Röntgen", "rechts", "kniegelenk_in_2_ebenen", ziffer=1)
HUEFTE = L("hueftr", "Hüftgelenk rechts", "Röntgen", "rechts", "hüftgelenk_in_2_ebenen", ziffer=2)
PAUSCH = L("zusch", "Zuschlag digital", None, None, None, ohne_vorlage=True)


nbf.AN = ["rg"]                       # Standard (config.ini NACHBEFUND = rg): rg an, kp aus


def bs(titel, datum="2026-12-15", kz="kp", text=True):
    return {"pruefbar": True, "befunde": [{"titel": titel, "datum": datum, "kuerzel": kz, "text": text, "quelle": "cas"}]}


def kurz(liste):
    return [l["kurz"] for l in liste]


# ── 1. Zuordnung Überschrift → Leistung ─────────────────────────────────────────────────────────────────────────────
s = nbf.stand([HWS, HWSF, BWS], bs(["Halswirbelsäule in 2 Ebenen", "Schrägaufnahme/Neuroforaminaaufnahmen der Halswirbelsäule"]),
              kuerzel="kp")
check("Schalter je Kürzel: kp aus (Standard) → wie bisher", s.pruefbar is None and kurz(s.offen) == ["hws", "hwsfo", "bws"])
check("Schalter: rg an, „*“ = alle, Liste leer = niemand", nbf.an_fuer("rg") and not nbf.an_fuer("kp")
      and nbf.an_fuer("kp", ["*"]) and not nbf.an_fuer("rg", []) and not nbf.an_fuer("", ["rg"]))
_alt_an = nbf.AN
nbf.AN = ["*"]                        # Zuordnungs-Prüfungen unabhängig vom Kürzel
s = nbf.stand([HWS, HWSF, BWS], bs(["Halswirbelsäule in 2 Ebenen", "Schrägaufnahme/Neuroforaminaaufnahmen der Halswirbelsäule"]))
check("RH53: HWS + Foramina befundet (KaiScribe-Titel), BWS offen", s.aktiv and kurz(s.offen) == ["bws"], s.protokoll())
s = nbf.stand([HWS, HWSF, BWS], bs(["HWS in 2 Ebenen:", "HWS-Foramina:"]))
check("RH53: SpeechMagic-Titel („HWS in 2 Ebenen:“, „HWS-Foramina:“) ebenso", kurz(s.offen) == ["bws"], s.protokoll())
s = nbf.stand([HWS, HWSF, BWS], bs(["Halswirbelsäule in 2 Ebenen"]))
check("Foramina nicht befundet, wenn nur die HWS-Überschrift da ist (Wort „Foramina“ trennt)",
      kurz(s.offen) == ["hwsfo", "bws"], s.protokoll())
s = nbf.stand([ELL, ELLS], bs(["Sonographie des Ellbogengelenkes rechts"], kz="rg"))
check("RH75: Sono befundet, Röntgen gleicher Region bleibt offen (Modalität trennt)", kurz(s.offen) == ["ellbr"], s.protokoll())
s = nbf.stand([ELL, ELLS], bs(["Ellbogengelenk rechts in 2 Ebenen"]))
check("Röntgen-Titel befundet nie die Sono derselben Region", kurz(s.offen) == ["usweich"], s.protokoll())
s = nbf.stand([ELL, ELLS], bs(["Ellbogengelenk links in 2 Ebenen"]))
check("Andere Seite passt nicht → unklar (volles Gerüst + Hinweis)", s.unklar and not s.aktiv
      and s.hinweise() == [nbf.HINWEIS_NICHT_PRUEFBAR], s.protokoll())
s = nbf.stand([HWS, HWSF, BWS], bs([]))
check("Befund ohne Überschrift bei mehreren Untersuchungen → unklar", s.unklar and kurz(s.offen) == ["hws", "hwsfo", "bws"])
s = nbf.stand([KNIE, PAUSCH], bs([]))
check("Befund ohne Überschrift, eine Untersuchung → diese befundet (alles fertig), Abrechnungsposten zählt nicht",
      s.alle_befundet and nbf.HINWEIS_ALLE in s.hinweise(), s.protokoll())
s = nbf.stand([KNIE, PAUSCH], bs(["Befund", "Ergebnis"], text=False))
check("Nur Gliederungs-Überschriften ohne Text → nichts befundet", not s.aktiv and kurz(s.offen) == ["knier", "zusch"])
s = nbf.stand([KNIE, HUEFTE, BWS], bs(["Kniegelenk und Hüftgelenk rechts"]))
check("Titel mit zwei Regionen deckt beide Leistungen", kurz(s.offen) == ["bws"], s.protokoll())
s = nbf.stand([HWS, BWS], {"pruefbar": True, "befunde": []})
check("Nichts befundet → alle offen, kein Hinweis", not s.aktiv and s.hinweise() == [] and kurz(s.offen) == ["hws", "bws"])
s = nbf.stand([HWS, BWS], {"pruefbar": False, "grund": "CAS-Datenbank nicht erreichbar"})
check("CAS-Ausfall → alle offen + „Befundstand nicht prüfbar …“", kurz(s.offen) == ["hws", "bws"]
      and s.hinweise() == ["Befundstand nicht prüfbar – bereits Befundetes bitte löschen"])
s = nbf.stand([HWS, BWS], None)
check("Ältere Brücke (kein Feld) → alle offen, KEIN Hinweis", s.pruefbar is None and s.hinweise() == [] and not s.aktiv)
s = nbf.stand([dict(HWS, befundet={"datum": "2026-12-09", "kuerzel": "rg"}), BWS], None)
check("Leistung direkt als befundet markiert (Brücke kennt die Accession) gewinnt",
      kurz(s.offen) == ["bws"] and s.hinweise() == ["HWS 2 Ebenen bereits befundet am 09.12.2026 (rg)"], s.hinweise())
s = nbf.stand([HWS, HWSF, BWS], bs(["HWS in 2 Ebenen"], kz="rg", datum="2026-12-09 10:31:00"))
check("Hinweis „<Leistung> bereits befundet am TT.MM.JJJJ (<Kürzel>)“ – anderes Arzt-Kürzel",
      s.hinweise() == ["HWS 2 Ebenen bereits befundet am 09.12.2026 (rg)"], s.hinweise())
check("EOL-Zusatz nachbefund {befundet, offen} (nur wenn gefiltert)",
      s.eol_extra() == {"befundet": ["hws"], "offen": ["hwsfo", "bws"]}
      and nbf.stand([HWS], None).eol_extra() is None, s.eol_extra())
s = nbf.stand([HWS, BWS], bs(["Halswirbelsäule in 2 Ebenen"]), an=False)
check("an=False erzwingt aus → wie bisher", s.pruefbar is None and kurz(s.offen) == ["hws", "bws"])

nbf.AN = _alt_an

# ── 2. Kanal (EXE) liest „befundstand“ aus der Brücken-Datei ─────────────────────────────────────────────────────────
with tempfile.TemporaryDirectory() as td:
    k = ca.Kanal(ordner=td, pid=1, version="t")
    a = ca.Auftrag({"auftrag_id": "x1", "nr": "20261215053", "benutzer": "rg"})
    with open(os.path.join(td, "cas_leistungen_x1.json"), "w", encoding="utf-8") as fh:
        json.dump({"auftrag_id": "x1", "nr": "20261215053", "leistungen": [HWS, HWSF, BWS],
                   "befundstand": bs(["Halswirbelsäule in 2 Ebenen", "HWS-Foramina:"])}, fh, ensure_ascii=False)
    liste = k.leistungen_lesen(a)
    check("Kanal: nur offene Leistungen, Befundstand am Auftrag", kurz(liste) == ["bws"] and a.nachbefund.aktiv
          and nbf.stand_von(liste) is a.nachbefund, kurz(liste))
    h = cv.CasHinweis(liste, T)
    check("CasHinweis kennt nur BWS, trägt den Befundstand", [l.kurz for l in h.alle] == ["bws"]
          and nbf.stand_von(h) is a.nachbefund)
    ibl = [{"accno": "202612150531", "ziffer": 1, "modul": "squirrel"}, {"accno": "202612150533", "ziffer": 3, "modul": "squirrel"},
           {"modul": "rho"}]
    with open(os.path.join(td, "cas_ibl_x1.json"), "w", encoding="utf-8") as fh:
        json.dump({"auftrag_id": "x1", "nr": "20261215053", "bausteine": ibl}, fh)
    gelesen = k.ibl_lesen(a)
    check("Kanal: IB-Lab-Baustein der befundeten HWS (Ziffer 1) fällt weg, BWS + Rho bleiben",
          [b.get("ziffer") for b in gelesen] == [3, None], gelesen)
    akp = ca.Auftrag({"auftrag_id": "x1", "nr": "20261215053", "benutzer": "kp"})
    check("Kanal: Auftrag von kp (Schalter aus) → alle Leistungen", kurz(k.leistungen_lesen(akp)) == ["hws", "hwsfo", "bws"])
    a2 = ca.Auftrag({"auftrag_id": "x2", "nr": "20261215054", "benutzer": "rg"})
    with open(os.path.join(td, "cas_leistungen_x2.json"), "w", encoding="utf-8") as fh:
        json.dump({"auftrag_id": "x2", "nr": "20261215054", "leistungen": [HWS, PAUSCH, BWS]}, fh, ensure_ascii=False)
    liste2 = k.leistungen_lesen(a2)
    check("Kanal: ältere Brücke → dieselbe Liste wie vorher (bit-gleich), kein Hinweis",
          list(liste2) == [HWS, PAUSCH, BWS] and a2.nachbefund.hinweise() == [])

# ── 3. Sprachbefehl „<Region> nicht durchgeführt“ auf Befundetes → gesperrt ──────────────────────────────────────────
offen = nbf.offene([HWS, HWSF, BWS], bs(["Halswirbelsäule in 2 Ebenen", "HWS-Foramina:"]), kuerzel="rg")
cas = cv.CasHinweis(offen, T)
b = ng.befehle("HWS nicht durchgeführt. BWS: Geringe Spondylose.", cas, T)
check("„HWS nicht durchgeführt“ (befundet) → gesperrt, kein Storno, Satz nicht im Befundtext",
      b.gesperrt == ["HWS 2 Ebenen: bereits befundet – nicht storniert"] and not b.weg and "HWS" not in b.text, vars(b))
b = ng.befehle("BWS nicht durchgeführt.", cas, T)
check("„BWS nicht durchgeführt“ (offen) → wie bisher Storno-Befehl", [l.kurz for l in b.weg] == ["bws"] and not b.gesperrt)
check("Team-Zeile nur für die offene Leistung", ng.team_zeilen(b) == [ng.STORNO.format(name="BWS 2 Ebenen")])
check("cas_ohne behält den Befundstand", nbf.stand_von(ng.cas_ohne(cas, b.weg)) is offen.nachbefund)

# ── 4. Abschnitte befundeter Untersuchungen (z. B. aus dem Senf) fallen aus dem Vorschlag ────────────────────────────
text = ("## Halswirbelsäule in 2 Ebenen\n\n## Befund\nOsteochondrose C5/6.\n\n## Ergebnis\nOsteochondrose.\n\n"
        "## Brustwirbelsäule in 2 Ebenen\n\n## Befund\nUnauffällig.\n\n## Ergebnis\nRegelrecht.")
neu = nbf.abschnitte_filtern(text, offen.nachbefund)
check("abschnitte_filtern: HWS-Abschnitt weg, BWS bleibt", neu.startswith("## Brustwirbelsäule") and "C5/6" not in neu, neu)
check("abschnitte_filtern ohne Befundstand: unverändert", nbf.abschnitte_filtern(text, None) == text)

# ── 5. Config ────────────────────────────────────────────────────────────────────────────────────────────────────────
with tempfile.TemporaryDirectory() as td:
    p = os.path.join(td, "config.ini")
    with open(p, "w", encoding="utf-8") as fh:
        fh.write("[SETTINGS]\nNACHBEFUND = aus\n")
    cfg = config.load_config(p)
    cfg = cfg[0] if isinstance(cfg, tuple) else cfg
    with open(p, "w", encoding="utf-8") as fh:
        fh.write("[SETTINGS]\nNACHBEFUND = alle\n")
    c2 = config.load_config(p)
    c2 = c2[0] if isinstance(c2, tuple) else c2
    check("config.ini NACHBEFUND: aus → niemand, alle → *, Standard rg (kp aus)",
          cfg.nachbefund == [] and c2.nachbefund == ["*"] and config.Config().nachbefund == ["rg"],
          (cfg.nachbefund, c2.nachbefund))

# ── 6. Übung ≡ EXE: befund_kette.Fassung.leistungen = Kanal ──────────────────────────────────────────────────────────
import befund_kette as BK  # noqa: E402
fa = BK.fassung(str(ROOT / "source_code"))
u = fa.leistungen([HWS, HWSF, BWS], bs(["Halswirbelsäule in 2 Ebenen", "HWS-Foramina:"]), kuerzel="rg")
check("Übung (Fassung.leistungen) = EXE (Kanal): gleiche offene Leistungen + Befundstand",
      kurz(u) == ["bws"] and nbf.stand_von(u).hinweise() == offen.nachbefund.hinweise())
check("Übung: IB Lab wie Kanal.ibl_lesen", [b.get("ziffer") for b in fa.ibl_aufbereiten(ibl, u)] == [3, None])

# ── 7. Soll-Fälle vorhanden (Register) ──────────────────────────────────────────────────────────────────────────────
soll = ["NBF-RH53-WS-TEILBEFUNDET", "NBF-RH53-KP-SCHALTER-AUS", "NBF-RH75-SONO-FERTIG-ROENTGEN-OFFEN", "NBF-ALLES-FERTIG", "NBF-NICHTS-FERTIG",
        "NBF-ANDERER-ARZT", "NBF-NICHT-DURCHGEFUEHRT-GESPERRT", "NBF-CAS-AUSFALL"]
check("Soll-Fälle des Briefs im Register (RH53, RH75, alles/nichts fertig, anderer Arzt, nicht durchgeführt, CAS-Ausfall)",
      all(i in F and "nachbefund-nur-offene" in F[i]["regeln"] for i in soll), [i for i in soll if i not in F])
check("Soll RH53: Gerüst nur BWS", F["NBF-RH53-WS-TEILBEFUNDET"]["soll"].startswith("## Brustwirbelsäule in 2 Ebenen")
      and "Halswirbelsäule" not in F["NBF-RH53-WS-TEILBEFUNDET"]["soll"])
check("Soll alles fertig: kein Gerüst", F["NBF-ALLES-FERTIG"]["soll"].strip() == "")

print(f"\nFEHLER: {fails}")
sys.exit(1 if fails else 0)
