"""Gate kaiscribe-grundgeruest-bau-c – §12 Schreibarbeitsplatz (Georg Riegler 12.12.2026, Bau-Go; Konzept „Nur Befund“).

source_code/schreibplatz.py (EXE + Übung gleich, ohne Modell):
 S1  Diktat-Sätze mit Ton-Zeiten: Wortzeitstempel genau, sonst anteilig im gemessenen Abschnitt
 S2  Sprachbefehle beim Abspielen übersprungen – die Datei bleibt vollständig (Georg (4))
 S3  Herkunft NUR 2 Klassen „diktiert“ / „Standard“ (Senf, Vorbefund, IB Lab, Normaltext, abgeleitetes Ergebnis = Standard)
 S4  Zeile ↔ Ton in beide Richtungen (Klick → Ton, Abspielen → Zeile)
 S5  überdiktierte Markierung / Sprachkorrektur = „ersetzt“ mit Vorher-Text; Umformuliertes mit Original im Tooltip
 S6  rote/unklare Stellen gelb + „Rückfrage an Arzt“; Notizen fürs Sekretariat nie im Befund
 S7  Farben/Marken/Prüfzeilen nie nach CAS
 S8  Sperre/Version bei Nachdiktat nach EOL
 S9  Schalter je Arbeitsplatz, Standard AUS
 SD  Übungsdienst: Abgabe mit Ereignissen → Fassung, Ton hoch/runter, Ansicht, Aktionen (öffnen/Rückfrage/Nachdiktat)
Aufruf: python3 tests/offline/test_schreibplatz.py"""
import json
import pathlib
import struct
import sys
import tempfile
import threading
import urllib.error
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
SP = F.schreibplatz()
check("S0 schreibplatz.py der Fassung geladen", SP is not None and hasattr(SP, "zeilen"))

EV = [{"art": "diktat", "text": "Mäßige Gelenkspaltverschmälerung medial. Notiz: bitte Vorbefund anfordern.", "ton": [0.0, 6.0]},
      {"art": "diktat", "text": "Korrigiere geringe statt mäßige.", "ton": [6.5, 8.5]},
      {"art": "diktat", "text": "Ergebnis: Geringe Gonarthrose.", "ton": [9.0, 11.0]}]

# ── S1 ──
ds = SP.diktat_saetze(EV)
check("S1a Sätze + Befehle erkannt", [(s["text"], s["befehl"]) for s in ds] == [
    ("Mäßige Gelenkspaltverschmälerung medial.", False), ("Notiz: bitte Vorbefund anfordern.", True),
    ("Korrigiere geringe statt mäßige.", True), ("Ergebnis: Geringe Gonarthrose.", False)], ds)
check("S1b anteilig im Abschnitt (Satzgrenze nach Zeichen)", ds[0]["ton"][0] == 0.0 and 3.0 < ds[0]["ton"][1] < 3.6
      and ds[1]["ton"][1] == 6.0, ds[:2])
ww = [{"w": w, "von": a, "bis": b} for w, a, b in (("Mäßige", 0.2, 0.7), ("Gelenkspaltverschmälerung", 0.7, 1.9), ("medial", 1.9, 2.3),
                                                  ("Notiz", 2.9, 3.2), ("bitte", 3.2, 3.4), ("Vorbefund", 3.4, 4.0), ("anfordern", 4.0, 4.6))]
dw = SP.diktat_saetze([dict(EV[0], woerter=ww)])
check("S1c Wortzeitstempel: Satz genau von erstem bis letztem Wort", dw[0]["ton"] == [0.2, 2.3] and dw[1]["ton"] == [2.9, 4.6], dw)
check("S1d ohne Zeit → None (Leisten-Klick)", SP.diktat_saetze([{"art": "diktat", "text": "Rest unauffällig."}])[0]["ton"] is None)

# ── S2 ──
plan = SP.ton_plan(EV, 11.5)
check("S2a Befehle übersprungen (Notiz + Korrektur), Rest wird gespielt", len(plan["befehle"]) == 2 and plan["befehle"][1] == [6.5, 8.5]
      and plan["abspielen"][0][0] == 0.0 and plan["abspielen"][-1] == [8.5, 11.5], plan)
check("S2b Abspielposition im Befehl → springt ans Ende", SP.ueberspringen(7.0, plan) == 8.5 and SP.ueberspringen(1.0, plan) == 1.0)

# ── S3–S6 an einem echten Nur-Befund-Stand ──
st = F.nur_befund(EV, KNIE, None, None, "rg")
Z = SP.zeilen(st["text"], st, EV)
inhalt = [z for z in Z if z["herkunft"] in (SP.DIKTIERT, SP.STANDARD)]
check("S3a nur zwei Klassen (diktiert/Standard) für Befundstellen", {z["herkunft"] for z in inhalt} == {SP.DIKTIERT, SP.STANDARD})
dz = [z for z in Z if z["herkunft"] == SP.DIKTIERT]
check("S3b diktiert = genau die 2 diktierten Sätze (Befund + Ergebnis), Normaltext = Standard",
      [z["text"].strip() for z in dz] == ["Geringe Gelenkspaltverschmälerung medial.",
                                          "Geringe Gonarthrose rechts (Arthrose Grad 2 nach Kellgren & Lawrence)."]
      and any(z["text"].startswith("Patella in regelrechter Position") and z["herkunft"] == SP.STANDARD for z in Z), [z["text"] for z in dz])
check("S3c Zahlen: nur diktierte prüfen", SP.zusammenfassung(Z)["diktiert"] == 2 and SP.zusammenfassung(Z)["standard"] >= 6, SP.zusammenfassung(Z))
check("S4a Zeile → Ton (Klick)", SP.ton_von(Z, dz[0]["nr"]) == 0.0 and SP.ton_von(Z, dz[1]["nr"]) == 9.0)
check("S4b Ton → Zeile (Abspielen)", SP.zeile_bei(Z, 1.0) == dz[0]["nr"] and SP.zeile_bei(Z, 10.0) == dz[1]["nr"]
      and SP.zeile_bei(Z, 7.0) is None)
check("S5a Sprachkorrektur = „ersetzt“ (nicht „umformuliert“), Ergebnis nicht fälschlich ersetzt",
      dz[0]["ersetzt"] and "mäßige" in dz[0]["vorher"] and not dz[0]["umformuliert"] and not dz[1]["ersetzt"], dz)
ev2 = [{"art": "ersetzen", "alt": "Unauffällige Weichteile.", "text": "Weichteilschwellung prätibial.", "nr": 0, "ton": [0, 3]}]
st2 = F.nur_befund(ev2, KNIE, None, None, "rg")
z2 = [z for z in SP.zeilen(st2["text"], st2, ev2) if z["herkunft"] == SP.DIKTIERT]
check("S5b überdiktierte Markierung = ersetzt, Vorher-Text im Tooltip", z2 and z2[0]["ersetzt"] and "Unauffällige Weichteile" in z2[0]["vorher"]
      and "vorher" in SP.tooltip(z2[0]), z2)
ev3 = [{"art": "diktat", "text": "Der Gelenkspalt ist links gering verschmälert.", "ton": [0, 2]}]
st3 = {"diktiert": [[0, 40]]}
z3 = SP.zeilen("Gelenkspalt links geringgradig verschmälert.", st3, ev3)
check("S5c umformuliert (Ordi-Wortlaut) → Original im Tooltip, Regel „nur Sinnfehler“", z3[0]["umformuliert"]
      and z3[0]["original"] == "Der Gelenkspalt ist links gering verschmälert." and "nur Sinnfehler" in SP.tooltip(z3[0]), z3)
ev4 = [{"art": "diktat", "text": "Ergebnis: mäßige Gonarthrose. Gelenkspalt nur gering verschmälert.", "ton": [0, 4]}]
st4 = F.nur_befund(ev4, KNIE, None, None, "rg")
z4 = SP.zeilen(st4["text"], st4, ev4)
check("S6a rote Stelle → gelb + „Rückfrage an Arzt“", (not st4["rot"]) or any(z["gelb"] and z["rueckfrage"] for z in z4),
      (st4["rot"], [z for z in z4 if z["gelb"]]))
z4b = SP.zeilen("## Befund\n⚠ Prüfen: Seite unklar – bitte klären\nKleiner Erguss.", {"diktiert": []}, [])
check("S6b Prüfzeile gelb, Tooltip „nicht raten“", z4b[1]["gelb"] and "Rückfrage" in SP.tooltip(z4b[1]))
check("S6c Notiz fürs Sekretariat nie im Befund, aber in der Ansicht", "Vorbefund anfordern" not in st["text"] and st["notizen"] == ["Bitte Vorbefund anfordern"])

# nerven-diagnose-n3-einspielen: in der Übung steht „nicht gefunden“ NEBEN dem Befund (nie darin) – der Schreibraum zeigt es trotzdem gelb
EV6 = [{"art": "diktat", "text": "Kleiner Gelenkerguss.", "ton": [0, 2]}, {"art": "diktat", "text": "Korrigiere hochgradige statt Zyste.", "ton": [2, 4]}]
UE = {"uebung": "rg", "texte": {"arzt": "rg", "texte": [], "regeln": [], "hoerfehler": []}}
st6 = F.nur_befund(EV6, KNIE, None, None, "rg", **UE)
a6 = SP.ansicht(SP.abgabe(SP.neu(), st6["text"], EV6, st6, jetzt=0))
g6 = [z for z in a6["zeilen"] if z["gelb"]]
check("S6d Übung: nicht ausführbare Korrektur nicht im Text, aber gelb + Rückfrage + rote Kopfzeile, CAS ohne", "⚠" not in st6["text"]
      and len(g6) == 1 and g6[0]["rueckfrage"] and "nicht gefunden" in g6[0]["text"] and a6["zahlen"]["gelb"] == 1
      and len(a6["pruefzeilen"]) == 1 and a6["cas"] == SP.cas_text(st6["text"])[0] and len(a6["tooltips"]) == len(a6["zeilen"]), a6)
st7 = F.nur_befund(EV6 + [{"art": "diktat", "text": "Prüfzeile weg."}], KNIE, None, None, "rg", **UE)
check("S6e „Prüfzeile weg“ erledigt auch den Hinweis neben dem Befund", not st7.get("klaeren"), st7.get("klaeren"))
st8 = F.nur_befund(EV6[:1], KNIE, None, None, "rg", **UE)
check("S6f nichts offen → keine gelbe Stelle", not st8.get("klaeren") and not any(z["gelb"] for z in SP.ansicht(
      SP.abgabe(SP.neu(), st8["text"], EV6[:1], st8, jetzt=0))["zeilen"]))

# ── S7 ──
t, offen = SP.cas_text("## Befund\n\u0002Kleiner Erguss.\u0003\n⚠ Prüfen: Grad unklar – bitte klären\n\n\n## Ergebnis\nErguss.")
check("S7 CAS ohne Marken/Farben und ohne Prüfzeilen (offene gezählt)", t == "## Befund\nKleiner Erguss.\n\n## Ergebnis\nErguss." and offen == 1, (t, offen))

# ── S8 ──
d = SP.abgabe(SP.neu(), st["text"], EV, st, jetzt=0)
check("S8a erste Abgabe = v1, abgegeben", d["version"] == 1 and d["zustand"] == SP.ABGEGEBEN and not d["hinweis"])
d, ok, _m = SP.oeffnen(d, "uh", jetzt=10)
check("S8b Schreibkraft öffnet → in Arbeit", ok and d["zustand"] == SP.IN_ARBEIT and d["schreibkraft"]["wer"] == "uh")
d = SP.nachdiktat(d, jetzt=20)
d2, ok2, m2 = SP.oeffnen(d, "jh")
check("S8c Arzt diktiert nach EOL nach → gesperrt (nur lesen)", d["zustand"] == SP.GESPERRT and not ok2 and "gesperrt" in m2.lower(), m2)
check("S8d gesperrt → „erledigt“ geht nicht", not SP.erledigt(d, "uh")[1])
ALT_E = "Geringe Gonarthrose rechts (Arthrose Grad 2 nach Kellgren & Lawrence)."   # K&L-Klammer (diagnose-beschreibung-n1)
NEU_E = "Mäßige Gonarthrose rechts (Arthrose Grad 3 nach Kellgren & Lawrence)."
neu_text = st["text"].replace(ALT_E, NEU_E)
d = SP.abgabe(d, neu_text, EV, None, jetzt=30)
check("S8e neue Fassung v2 mit Hinweis + Änderungen, Schreibkraft wird gewarnt", d["version"] == 2 and d["zustand"] == SP.ABGEGEBEN
      and "neue Fassung v2" in d["hinweis"] and "geöffnet" in d["hinweis"]
      and ["-", ALT_E] in d["aenderung"] and ["+", NEU_E] in d["aenderung"], d["hinweis"])
check("S8f alte Fassung bleibt lesbar", SP.ansicht(d, 1)["v"] == 1 and SP.ansicht(d)["v"] == 2)
d = SP.rueckfrage(d, 7, "Geringe Gelenkspaltverschmälerung medial.", "Grad?", "uh")
check("S8g Rückfrage gespeichert (offen, mit Fassung)", d["rueckfragen"][0]["offen"] and d["rueckfragen"][0]["v"] == 2)
a = SP.ansicht(d)
check("S8h Ansicht: Zeilen, Tooltips, Plan, Notizen aus der Fassung, CAS-Text", len(a["zeilen"]) == len(a["tooltips"])
      and a["cas"].startswith("## Kniegelenk") and isinstance(a["plan"]["befehle"], list), list(a))

# ── S9 ──
with tempfile.TemporaryDirectory() as td:
    p = pathlib.Path(td) / "schreibplatz.json"
    check("S9a ohne Schalter-Datei → AUS", not SP.aktiv("CASWS04", str(p)))
    p.write_text(json.dumps({"arbeitsplaetze": {"casws04": True, "CASWS15": False}}))
    check("S9b je Arbeitsplatz (Groß/klein egal), sonst AUS", SP.aktiv("CASWS04", str(p)) and not SP.aktiv("CASWS15", str(p))
          and not SP.aktiv("CASWS03", str(p)) and not SP.aktiv("", str(p)))
    check("S9c Regel-Standard = aus, Datei auf X:", SP.regeln().get("standard") is False
          and SP.regeln().get("schalter_datei", "").startswith("X:\\KaiScribe\\Daten"))
    p.write_text("kaputt")
    check("S9d kaputte Datei → AUS", not SP.aktiv("CASWS04", str(p)))

# ── SD Übungsdienst ──
import uebung_dienst as D  # noqa: E402
import uebung_kern as K  # noqa: E402
import soll_faelle as S  # noqa: E402


def wav(sek):
    n = int(16000 * sek)
    return (b"RIFF" + struct.pack("<I", 36 + 2 * n) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, 16000, 32000, 2, 16)
            + b"data" + struct.pack("<I", 2 * n) + b"\0\0" * n)


with tempfile.TemporaryDirectory() as td:
    basis = pathlib.Path(td) / "basis"
    basis.mkdir()
    (basis / "konten.json").write_text(json.dumps({"rg": K.kennwort_hash("x-rg"), "kp": K.kennwort_hash("x-kp")}))
    ids = S.basis_bauen(str(basis), faelle=[{"id": "SP-T", "kuerzel": "rg", "leistungen": KNIE, "soll": ""}])
    dienst = D.Dienst(str(basis), ablage=str(pathlib.Path(td) / "ablage"))
    dienst.ks_prog = str(ROOT / "source_code")
    srv = D.server(dienst, "127.0.0.1", 0)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_address[1]}"

    def post(pfad, body, token="", roh=None):
        r = urllib.request.Request(url + pfad, data=roh if roh is not None else json.dumps(body).encode(), method="POST",
                                   headers={"Content-Type": "audio/wav" if roh is not None else "application/json",
                                            **({"Authorization": "Bearer " + token} if token else {})})
        try:
            with urllib.request.urlopen(r, timeout=60) as h:
                return json.loads(h.read())
        except urllib.error.HTTPError as e:
            return {"_code": e.code}

    def get(pfad, token, roh=False):
        r = urllib.request.Request(url + pfad, headers={"Authorization": "Bearer " + token})
        try:
            with urllib.request.urlopen(r, timeout=60) as h:
                b = h.read()
                return b if roh else json.loads(b)
        except urllib.error.HTTPError as e:
            return {"_code": e.code}
    tok = post("/api/anmelden", {"kuerzel": "rg", "kennwort": "x-rg"})["token"]
    rh = ids["SP-T"]
    T = S.SOLL_TAG
    j = post("/api/nurbefund", {"tag": T, "id": rh, "ereignisse": EV}, tok)
    check("SD1 /api/nurbefund nimmt Ton-Zeiten an (Befund unverändert)", j.get("text") == st["text"], j)
    a = post("/api/abgabe", {"tag": T, "id": rh, "befund": j["text"], "diktat": "", "ziel": "schreibraum",
                             "notizen": j["notizen"], "ereignisse": EV}, tok)
    check("SD2 Abgabe mit Ereignissen → Schreibplatz-Fassung v1", a.get("ok") and a.get("sp_version") == 1, a)
    check("SD3 Ton: falsches Format abgelehnt", post(f"/api/schreibplatz/ton?tag={T}&id={rh}&v=1", None, tok, roh=b"x" * 100).get("_code") == 400)
    t1 = post(f"/api/schreibplatz/ton?tag={T}&id={rh}&v=1", None, tok, roh=wav(11.5))
    check("SD4 Ton zur Fassung v1 abgelegt (Datei vollständig)", t1.get("ok"), t1)
    b = get(f"/api/schreibplatz/ton?tag={T}&id={rh}&v=1", tok, roh=True)
    check("SD5 Ton wieder abrufbar, gleiche Länge", isinstance(b, bytes) and len(b) == len(wav(11.5)))
    av = get(f"/api/schreibplatz?tag={T}&id={rh}", tok)
    check("SD6 Ansicht: diktiert/Standard, Ton-Plan mit Dauer, Notiz, Regeln (Tempo/Tasten)", av.get("ton") is True
          and av["zahlen"]["diktiert"] == 2 and av["plan"]["abspielen"][-1][1] == 11.5 and av["notizen"] == ["Bitte Vorbefund anfordern"]
          and av["regeln"]["tempo_start"] == 1.0 and "F3" in av["regeln"]["tasten"], {k: av.get(k) for k in ("ton", "zahlen", "plan", "notizen")})
    li = get("/api/schreibplatz/liste", tok)
    check("SD7 Liste der eigenen Fälle", [x["id"] for x in li["faelle"]] == [rh] and li["faelle"][0]["ton"], li)
    o = post("/api/schreibplatz/aktion", {"tag": T, "id": rh, "aktion": "oeffnen"}, tok)
    n = post("/api/schreibplatz/aktion", {"tag": T, "id": rh, "aktion": "nachdiktat"}, tok)
    o2 = post("/api/schreibplatz/aktion", {"tag": T, "id": rh, "aktion": "oeffnen"}, tok)
    check("SD8 öffnen → Nachdiktat sperrt → öffnen nur lesen", o["zustand"] == "in_arbeit" and n["zustand"] == "gesperrt"
          and o2["ok"] is False, (o, n, o2))
    a2 = post("/api/abgabe", {"tag": T, "id": rh, "befund": j["text"].replace("Geringe Gonarthrose.", "Mäßige Gonarthrose."),
                              "diktat": "", "ereignisse": EV + [{"art": "diktat", "text": "Korrigiere mäßige statt geringe.", "ton": [12, 14]}]}, tok)
    av2 = get(f"/api/schreibplatz?tag={T}&id={rh}", tok)
    check("SD9 neue Abgabe nach EOL → v2 mit Hinweis, Sperre aufgehoben", a2.get("sp_version") == 2 and av2["version"] == 2
          and av2["zustand"] == "abgegeben" and "neue Fassung v2" in av2["hinweis"] and av2["ton"] is False, av2.get("hinweis"))
    r = post("/api/schreibplatz/aktion", {"tag": T, "id": rh, "aktion": "rueckfrage", "zeile": 7, "text": "x", "frage": "Grad?"}, tok)
    check("SD10 Rückfrage an Arzt", r.get("ok") and get(f"/api/schreibplatz?tag={T}&id={rh}", tok)["rueckfragen"][0]["frage"] == "Grad?", r)
    tok_kp = post("/api/anmelden", {"kuerzel": "kp", "kennwort": "x-kp"})["token"]
    check("SD11 fremdes Kürzel sieht den Fall nicht", get(f"/api/schreibplatz?tag={T}&id={rh}", tok_kp).get("_code") == 404
          and get("/api/schreibplatz/liste", tok_kp)["faelle"] == [])
    a3 = post("/api/abgabe", {"tag": T, "id": rh, "befund": "## Befund\nKleiner Erguss.", "diktat": ""}, tok_kp)
    check("SD12 Abgabe ohne Ereignisse (kp, klassisch) → kein Schreibplatz", a3.get("ok") and "sp_version" not in a3, a3)
    srv.shutdown()

print(f"\n{'FEHLER: ' + str(fails) if fails else 'alles grün'}")
sys.exit(1 if fails else 0)
