"""senf-ibl-bestaetigung-n1 (#889, Peter 22.12.2026, RH 125): „IB Lab unauffällig: KOALA KL 1, …“ als Hinweis im Senf-Feld,
in der Hinweisleiste und im SpeechMagic-Vorschlag – nie im Befund. Synthetisch, ohne Windows/Tk.
Aufruf: python3 tests/offline/test_senf_ibl_hinweis.py"""
import contextlib
import io
import pathlib
import re
import sys

HIER = pathlib.Path(__file__).resolve().parent
quelle = (HIER / "test_senf_gliederung.py").read_text(encoding="utf-8")
i = quelle.index("class Fenster:")
kopf = quelle[:quelle.index("\n\n\n", i)]                  # nur Attrappen (Api, Fenster), nicht die Prüfungen dort
g = {"__file__": str(HIER / "test_senf_gliederung.py"), "__name__": "attrappe"}
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(kopf, "attrappe", "exec"), g)             # noqa: S102
S, M, Fenster, ablage, ENDE = g["S"], g["M"], g["Fenster"], g["ablage"], g["ENDE"]
fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else f"\n{detail}\n")
    fails += (not ok)


def echt_entfernen(self, edit, marken):
    """Wie Fenster.marken_entfernen: erste passende Marke gewinnt, an_zeilengrenze, Absatz = \\r."""
    rt = self.texte[edit].replace("\r\n", "\r").replace("\n", "\r")
    out, p, n = "", 0, 0
    while p < len(rt):
        for mk in marken:
            if rt.startswith(mk, p) and M.an_zeilengrenze(rt, p, mk):
                p, n = p + len(mk), n + 1
                break
        else:
            out, p = out + rt[p], p + 1
    self.texte[edit] = out.replace("\r", "\n")
    return True, n, ""


g["Api"].marken_entfernen = echt_entfernen
NR = "20261222125"
KNIE = "Röntgen beider Kniegelenke"
GUT = "IB Lab unauffällig: KOALA KL 1, RBfracture keine Fraktur"
OFFEN = "IB Lab: noch kein Ergebnis"
ZEILE = f"[nur Hinweis: {GUT}]"
AUFF = [f"RH 125 · kniepatl · Befund: Patellasporn links.", f"RH 125 · kniepatl · Ergebnis: Patellasporn links."]


def fall(hin=None, v=1, befund="unauffaellig", zeilen=(), unters="kniepatl", titel=None, extra_z=()):
    d = ablage(NR, unters, titel or {"kniepatl": KNIE}, zeilen, v=v, befund=befund)
    if hin or extra_z:
        d["zeilen"] = list(d["zeilen"]) + list(extra_z)
        d["eintraege"].append({"id": "a_1", "status": "fertig", "art": "Abgleich", "zeilen": list(extra_z),
                               "abgleich": [{"art": "hinweis", "modul": "ibl", "text": hin}] if hin else []})
    return d


# ── Senf-Feld ──
ohne, mit = S.anzeige(fall())[1], S.anzeige(fall(GUT))[1]
check("Feld RH 125: alter Text + eine Zeile", mit == ohne + "\n" + GUT, mit)
check("Feld: noch kein Ergebnis", S.anzeige(fall(OFFEN))[1] == ohne + "\n" + OFFEN)
check("Feld auffällig: nur eine Zeile mehr", S.anzeige(fall("IB Lab: KOALA KL 1", befund="auffaellig", zeilen=AUFF))[1]
      == S.anzeige(fall(befund="auffaellig", zeilen=AUFF))[1] + "\nIB Lab: KOALA KL 1")
check("Bausteine für den Befund kennen den Hinweis nicht", S.abgleich_extras(fall(GUT)) == ([], []))

# ── SpeechMagic kp + rg ──
for wer in ("kp", "rg"):
    f = Fenster(fall(GUT), text="Diktat vom Arzt.", wer=wer)
    f.takte(20)
    z = f.text.split("\n")
    check(f"{wer}: Hinweis letzte Zeile vor dem Strich, einmal", z[-2:] == [ZEILE, ENDE] and z.count(ZEILE) == 1, f.text)
    f.takte(60, 1.0)
    check(f"{wer}: weitere Takte ändern nichts", f.text.split("\n") == z, f.text)
    f.w.uebernehmen_anfordern()
    f.takte(4)
    a = Fenster(fall(), text="Diktat vom Arzt.", wer=wer)
    a.takte(20)
    a.w.uebernehmen_anfordern()
    a.takte(4)
    check(f"{wer}: Übernehmen → genau der Text ohne Hinweis", f.text == a.text and "IB Lab" not in f.text, repr(f.text))

# ── später ──
f = Fenster(fall(OFFEN), text="Diktat.")
f.takte(20)
check("noch kein Ergebnis steht nie im Diktat", "IB Lab" not in f.text and ENDE in f.text, f.text)
vor = f.text
f.box["d"] = fall(GUT, v=2)
f.takte(60, 1.0)
check("Ergebnis später: nur der Hinweis dazu, vor dem Strich", f.text == vor.replace(ENDE, ZEILE + "\n" + ENDE), f.text)
check("… keine ⚠-Zeile, kein zweiter Strich", "⚠" not in f.text and f.text.count(ENDE) == 1)
f.box["d"] = fall(GUT + ", HIPPO Hüftwinkel", v=3)
f.takte(60, 1.0)
check("noch eine Fassung: kein zweiter Hinweis", f.text.count("[nur Hinweis") == 1, f.text)

f = Fenster(fall(), text="Diktat.")
f.takte(20)
f.w.uebernehmen_anfordern()
f.takte(4)
vor = f.text
f.box["d"] = fall(GUT, v=2)
f.takte(60, 1.0)
check("nach Übernehmen kommt kein Hinweis mehr in den Befund", f.text == vor, f.text)

VARA = "⚠ Prüfen: RBfracture meldet Fraktur Patella links"
f = Fenster(fall(GUT, befund="auffaellig", zeilen=AUFF + ["RH 125 · Vergleich: keine Voraufnahme"]), text="Diktat.")
f.takte(20)
check("auffällig mit Vergleich: Hinweis nach dem Vergleich", f.text.split("\n")[-2:] == [ZEILE, ENDE], f.text)
f.box["d"] = fall(GUT, v=2, befund="auffaellig", zeilen=AUFF + ["RH 125 · Vergleich: keine Voraufnahme"], extra_z=[VARA])
f.takte(60, 1.0)
z = f.text.split("\n")
check("später ⚠: steht drin, Hinweis bleibt letzte Zeile", z[-2:] == [ZEILE, ENDE] and VARA in f.text, f.text)

# ── mehrere Untersuchungen ──
T2 = {"kniepatl": KNIE, "fuß": "Röntgen des linken Fußes"}
Z2 = AUFF + ["RH 125 · fuß · Befund: Hallux valgus.", "RH 125 · fuß · Ergebnis: Hallux valgus links."]
f = Fenster(fall(GUT, befund="auffaellig", zeilen=Z2, unters="kniepatl,fuß", titel=T2), text="Diktat.")
f.takte(20)
a = Fenster(fall(befund="auffaellig", zeilen=Z2, unters="kniepatl,fuß", titel=T2), text="Diktat.")
a.takte(20)
check("mehrere: gleicher Aufbau, nur die Zeile dazu", f.text == a.text.replace(ENDE, ZEILE + "\n" + ENDE), f.text)
a.box["d"] = fall(GUT, v=2, befund="auffaellig", zeilen=Z2, unters="kniepatl,fuß", titel=T2)
a.takte(60, 1.0)
check("mehrere, später: gleiches Ergebnis", a.text == f.text, a.text)
a.w.uebernehmen_anfordern()
a.takte(4)
check("mehrere: Übernehmen räumt ab", "Hinweis" not in a.text and ENDE not in a.text and "Hallux valgus links" in a.text, a.text)

# ── Löschen im Fenster ──
t = f"Text.\r{ZEILE} Diktiert dahinter.\r{ENDE}\r"
api = types_api = type("X", (), {"texte": {"E": t}})()
echt_entfernen(api, "E", M.hinweis_marken(t) + M.uebernehmen_marken())
check("Diktat hinter der Klammer bleibt", "Diktiert dahinter." in api.texte["E"] and "Hinweis" not in api.texte["E"]
      and api.texte["E"].startswith("Text.\n"), repr(api.texte["E"]))
check("Rest-Hinweis ohne Strich löst die Warnung aus", M.hat_senf(ZEILE) and not M.hat_senf("Nur Hinweis: nichts"))
check("Klammern in Werten stören nicht", M.ist_hinweis(M.hinweis_zeile(fall("IB Lab: X [1]"))))

# ── Kompakt ──
kq = (HIER / "test_kompakt_lws_becken.py").read_text(encoding="utf-8")
kg = {"__file__": str(HIER / "test_kompakt_lws_becken.py"), "__name__": "attrappe"}
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(kq[:re.search(r"(?m)^v = K\.vorschlag", kq).start()], "kompakt", "exec"), kg)   # noqa: S102
K, sen = kg["K"], kg["SENF"]
sh = dict(sen, eintraege=list(sen.get("eintraege") or []) + [
    {"id": "a_9", "zeilen": [], "abgleich": [{"art": "hinweis", "modul": "ibl", "text": GUT}]}])
arg = dict(ctx=kg["ctx"]([kg["LWSMF"], kg["BUE"]]), ibl_bausteine=[])
v0 = K.vorschlag([kg["LWSMF"], kg["BUE"]], kg["T"], senf=sen, **arg)
v1 = K.vorschlag([kg["LWSMF"], kg["BUE"]], kg["T"], senf=sh, **arg)
check("Kompakt: Befundtext gleich, Hinweis nur in der Leiste", v0.text == v1.text and v1.senf_hinweise == v0.senf_hinweise + [GUT],
      v1.senf_hinweise)

print(f"\n{'ALLE GRÜN' if not fails else f'{fails} FEHLER'}")
sys.exit(1 if fails else 0)
