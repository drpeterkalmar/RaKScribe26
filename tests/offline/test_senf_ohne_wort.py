"""Gate senf-rahmen-ohne-wort-n1 (Peter 17.12.2026, RaK Senf: „Bitte zukünftig im Befund das Wort Senf nicht mehr verwenden,
die Bindestriche reichen.“ + Korrektur 11:15: auch Hinweis-/Fußleiste und überall, wo Text in SpeechMagic oder KaiScribe
übernommen werden kann – Ersatz neutral „Vorschlag“).
 A  Rahmen im SpeechMagic-Diktat nur Strichzeilen (Anfang durchgezogen, Ende gestrichelt), keine steckt in der anderen
 B  Sicherheitsnetz: neuer UND alter Rahmen („————Senf————“, „Senf Ende“, „- Senf -“, „(Nachtrag)“, „[SENF“) erkannt,
    übernehmbar (Win32.marken_entfernen), Nachzügler vor die Endzeile (einfuegen_vor)
 C  keine Fehlsperre: gewöhnliche Gedanken-/Bindestriche, längere/kürzere Strichzeilen, Striche mitten in der Zeile
 D  sichtbarer Text ohne „Senf“: SM-Block (auch Texte der VM), Senf-Feld, Kompakt-Feld/Hinweis-/Fußleiste (alle
    Soll-Fälle mit Senf), Nur-Befund-Meldungen + Leiste, Warnungen; „senfkorngroß“ bleibt
 E  statisch: kein String-Literal mit „Senf“ in source_code/, außer Log, Schlüssel, Erkennung alter Formate (Liste unten)
Synthetische Texte, keine Patientendaten. Aufruf: python3 tests/offline/test_senf_ohne_wort.py"""
import ast
import json
import pathlib
import re
import sys
import types

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "source_code"))
sys.path.insert(0, str(ROOT / "tools" / "uebung"))
import cas_vorlagen as cv  # noqa: E402
import ibl_bausteine as I  # noqa: E402
import kompakt as K  # noqa: E402
import pipeline as pl  # noqa: E402
import senf_anzeige as S  # noqa: E402
import sm_einfuegen as M  # noqa: E402

fails = 0
SENF = re.compile(r"senf(?!korn)", re.I)


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else f"\n{detail}\n")
    fails += 0 if ok else 1


def ohne(t):
    return not SENF.search(t if isinstance(t, str) else json.dumps(t, ensure_ascii=False))


# ───────────────────────────── A: Rahmen ─────────────────────────────
R0, R1 = M.rahmen()
M0, M1 = M.rahmen("minus")
check("A1 Rahmen ohne Wort: Anfang „————————————“, Ende „——— ——— ———“; minus „------------“ / „--- --- ---“",
      (R0, R1, M0, M1) == ("—" * 12, "——— ——— ———", "-" * 12, "--- --- ---"), (R0, R1, M0, M1))
check("A2 Anfang ≠ Ende, keine Zeile steckt in einer anderen (Suche im Fenster/in der Datenbank eindeutig)",
      all(a == b or (a not in b and b not in a) for a in (R0, R1) for b in (R0, R1))
      and all(a == b or (a not in b and b not in a) for a in (M0, M1) for b in (M0, M1)))
check("A3 Nachtrag-Block beginnt mit derselben Anfangszeile (kein Wort „(Nachtrag)“)",
      M.RAHMEN_NACHTRAG == {"strich": R0, "minus": M0})
D_VM = {"v": 2, "nr": "20991217001", "status": "fertig", "befund": "auffaellig",
        "zeilen": ["RH 1 · bü · Befund: Coxarthrose rechts.", "RH 1 · bü · Ergebnis: Coxarthrosis dextra.",
                   "RH 1 · bü · (Senf zu HIPPO: unauffällig)"],
        "eintraege": [{"id": "f_1", "status": "fertig", "art": "Röntgen", "untersuchung": "bü", "befund": "auffaellig",
                       "zeilen": ["x"]},
                      {"id": "a_1", "zeilen": [], "abgleich": [
                          {"art": "zusatz", "text": "⚠ Senf unauffällig – IB Lab FROG Hallux valgus – bitte prüfen"},
                          {"art": "vara", "modul": "vara", "text": "Vara: neutral (Score 20/100) (Senf: unauffällig)"}]}]}
st, z = M.senf_zeilen(D_VM)
check("A4 SM-Block: Rahmen + Inhalt ohne „Senf“, auch Texte der VM („(Senf zu …)“, „⚠ Senf …“, „(Senf: …)“)",
      st == "fertig" and R0 not in z and z[-1] == R1 and ohne(z) and any("Vorschlag" in x for x in z), z)
st, zm = M.senf_zeilen(D_VM, rahmen_art="minus")
check("A5 … Rückfall minus genauso", M0 not in zm and zm[-1] == M1 and ohne(zm), zm)
check("A6 Warnzeilen der Nachträge ohne „Senf“",
      M.nachtrag_warnung(["Vara: suspekt (Score 84/100), Herd re."], "unauffaellig", {"befund": "auffaellig"})
      == "⚠ Vara suspekt 84/100 re. – Nachtrag"
      and M.nachtrag_warnung(["Rho: Score 8/10"], "unauffaellig", {"befund": "auffaellig"})
      == "⚠ Nachtrag: jetzt auffällig – Rho: Score 8/10"
      and ohne(M.WARNUNG) and ohne(M.WARNUNG_NACHTRAG))

# ───────────────────────────── B: Sicherheitsnetz neu + alt ─────────────────────────────
ALT = ["————Senf————", "————Senf Ende————", "----- Senf -----", "----- Senf Ende -----", "————Senf (Nachtrag)————",
       "----- Senf (Nachtrag) -----"]
check("B1 hat_senf: neue Anfangs-/Endzeile (beide Arten) als eigene Zeile",
      all(M.hat_senf(f"Diktat.\n{r}\nText") and M.hat_senf(r) and M.hat_senf(f"Diktat.\r\n  {r} \r\n") for r in (R0, R1, M0, M1)))
check("B2 hat_senf: alle Altformate weiter (bestehende Diktate) + „[SENF“-Marke",
      all(M.hat_senf(f"x\n{a}\ny") for a in ALT) and M.hat_senf("x [SENF] y") and M.hat_senf("[SENF"))
check("B3 ist_rahmen / rahmen_ende_im_text: neu und alt, Ende nur als eigene Zeile",
      all(M.ist_rahmen(r) for r in (R0, R1, M0, M1, *ALT))
      and M.rahmen_ende_im_text(f"a\n{R0}\nb\n{R1}\nc") == R1 and M.rahmen_ende_im_text(f"a\n{ALT[1]}") == ALT[1]
      and M.rahmen_ende_im_text(f"a {R1} b") is None)
check("B4 ohne_marken: neue + alte Rahmenzeilen weg, Inhalt bleibt",
      M.ohne_marken(f"A\r\n{R0}\r\nErguss\r\n{R1}") == "A\r\nErguss"
      and M.ohne_marken(f"A\n{ALT[0]}\nErguss\n{ALT[1]}\nB") == "A\nErguss\nB"
      and M.ohne_marken(f"A\n{M0}\nErguss\n{M1}") == "A\nErguss")


class Feld:
    """Attrappe RichEdit (wie test_sm_einfuegen): EM_GETSEL/EM_SETSEL/WM_CLEAR/EM_UNDO/WM_PASTE."""

    def __init__(self, text, sel=(0, 0)):
        self.t, self.sel, self.undo = text.replace("\r\n", "\n").replace("\n", "\r"), sel, []

    def gettext(self):
        return self.t.replace("\r", "\r\n")

    def sende(self, h, msg, wp=0, lp=0, frist=2000):
        if msg == 0x00B0:
            return self.sel[0] | (self.sel[1] << 16)
        if msg == 0x00B1:
            self.sel = (wp, lp)
        if msg == 0x0303:
            a, e = self.sel
            self.undo.append(self.t)
            self.t, self.sel = self.t[:a] + self.t[e:], (a, a)
        if msg == 0x0302:
            a, e = self.sel
            ein = CLIP["t"].replace("\r\n", "\r").rstrip("\r")
            self.undo.append(self.t)
            self.t, self.sel = self.t[:a] + ein + self.t[e:], (a + len(ein),) * 2
        if msg == 0x00C7 and self.undo:
            self.t = self.undo.pop()
        return 0


CLIP = {"t": ""}


def win(f):
    w = object.__new__(M.Win32)
    w._sende, w.text = f.sende, (lambda edit: f.gettext())
    return w


def norm(t):
    return t.replace("\r\n", "\n").replace("\r", "\n")


for name, text, soll, n_soll in (
        ("neu", f"Diktat.\n{R0}\nLWS:\nErguss\n{R1}\nNachdiktat", "Diktat.\nLWS:\nErguss\nNachdiktat", 2),
        ("neu + Nachtrag-Block", f"Diktat.\n{R0}\nA\n{R1}\n{R0}\n⚠ Vara suspekt – Nachtrag\n{R1}",
         "Diktat.\nA\n⚠ Vara suspekt – Nachtrag", 4),
        ("alt", f"Diktat.\n{ALT[0]}\nA\n{ALT[1]}\n{ALT[4]}\nB\n{ALT[1]}", "Diktat.\nA\nB", 4),
        ("minus", f"Diktat.\n{M0}\nA\n{M1}", "Diktat.\nA", 2)):
    f = Feld(text)
    ok, n, grund = win(f).marken_entfernen(1, M.uebernehmen_marken())
    check(f"B5 Übernehmen (Win32, {name}): genau die Rahmenzeilen weg, Inhalt bleibt", ok and n == n_soll
          and norm(f.gettext()) == soll, (ok, n, grund, norm(f.gettext())))
f = Feld(f"Diktat.\n{R0}\nLWS:\nErguss\n{R1}\nNachdiktat", (3, 3))
CLIP["t"] = ""
w = win(f)
w._ablage = lambda: types.SimpleNamespace()
w._ablage_haengt = lambda: ""
w._clip_sichern = lambda cb: []
w._clip_text = lambda cb, t: CLIP.__setitem__("t", t) or True
w._clip_zurueck = lambda cb, alt: None
w._ablage_frei = lambda cb: None
w._abgebrochen = lambda: False
w._schritt = lambda was: None
ok, grund = w.einfuegen_vor(1, "IB Lab: KL 3 re.", R1)
check("B6 einfuegen_vor: Nachzügler vor die gestrichelte Endzeile", ok and norm(f.gettext())
      == f"Diktat.\n{R0}\nLWS:\nErguss\nIB Lab: KL 3 re.\n{R1}\nNachdiktat", (ok, grund, norm(f.gettext())))

# ───────────────────────────── C: keine Fehlsperre ─────────────────────────────
NORMAL = ["Hüftgelenk rechts – regelrecht.", "Z. n. OP — unauffällig.", "Befund – – – siehe oben", "—", "——", "———",
          "—" * 11, "—" * 13, "—" * 20, "——— ———", "——— ——— ——— ———", "-" * 11, "-" * 13, "--- ---", "-----",
          "x " + R0, R0 + " x", "Text " + R1 + " Text", "a—b—c", "Grad 2 –3", "––––––––––––"]
check("C1 hat_senf: gewöhnliche Striche und andere Strichzeilen sperren nie (nur die exakte Rahmenzeile)",
      not any(M.hat_senf("Befund:\n" + t + "\nErgebnis: unauffällig.") for t in NORMAL),
      [t for t in NORMAL if M.hat_senf("Befund:\n" + t)])
check("C2 ist_rahmen: keine dieser Zeilen", not any(M.ist_rahmen(t) for t in NORMAL))
check("C3 ohne_marken lässt gewöhnliche Striche stehen", all(M.ohne_marken("A\n" + t + "\nB") == "A\n" + t + "\nB" for t in NORMAL))
for t in ("—" * 14, "—" * 24, "x\n" + "—" * 13 + "\ny"):
    f = Feld("Diktat.\n" + t + "\nText", (0, 0))
    ok, n, grund = win(f).marken_entfernen(1, M.uebernehmen_marken())
    check(f"C4 Übernehmen (Win32) lässt eine fremde Strichzeile ({len(t)} Zeichen) ganz stehen",
          n == 0 and norm(f.gettext()) == "Diktat.\n" + t + "\nText", (n, norm(f.gettext())))
check("C5 zeile_suchen: Endzeile nur als ganze Zeile", M.zeile_suchen("a ——— ——— ——— b\r", R1) == -1
      and M.zeile_suchen(f"x\r{R1}\r", R1) == 2)

# ───────────────────────────── D: sichtbarer Text ohne „Senf“ ─────────────────────────────
check("D1 Ersetzung: „Senf“ → „Vorschlag“ (Groß/klein), „senfkorngroß“ bleibt",
      S.ohne_senf_wort("(Senf zu HIPPO: unauffällig) – im Senf nicht genannt, SENF, senf") ==
      "(Vorschlag zu HIPPO: unauffällig) – im Vorschlag nicht genannt, VORSCHLAG, vorschlag"
      and S.ohne_senf_wort("senfkorngroße Verkalkung") == "senfkorngroße Verkalkung")
check("D2 Feste Texte des Senf-Felds ohne „Senf“",
      ohne([S.TEXT_LAEUFT, S.TEXT_UNAUFFAELLIG, S.TEXT_KEIN, S.TEXT_NICHT_BEURTEILBAR]))
for d in (D_VM, dict(D_VM, befund="unauffaellig"), dict(D_VM, zeilen=[]), {"status": "laeuft"}, {"status": "fehler"}):
    z, t = S.anzeige(d)
    check(f"D3 Senf-Feld ({d.get('befund') or d.get('status')}): Text ohne „Senf“", ohne(t), t)
check("D4 Kompakt: Lämpchen-Name, Prüf-/Hinweistexte ohne „Senf“",
      ohne([list(K.NAMEN.values()), K.SENF_AUFFAELLIG, K.SENF_UEBERNOMMEN, K.SENF_OHNE_ERGEBNIS, K.SENF_IBL_UEBERNOMMEN]))
T = json.loads((ROOT / "templates.json").read_text(encoding="utf-8"))
FAELLE = [f for f in json.loads((ROOT / "tests" / "regel_register" / "soll_faelle.json").read_text(encoding="utf-8"))
          ["faelle"] if f.get("senf") and f.get("leistungen")]
schlecht = []
for fall in FAELLE:
    leist = [dict(x) for x in fall["leistungen"]]
    bs = I.aus_liste([dict(x) for x in fall.get("ibl") or []])
    ctx = pl.Kontext(templates=T, display_names=[], prompt="", llm=lambda p: "", log=lambda *a: None,
                     cas=cv.CasHinweis(leist, T), ibl=I.IblKontext(bs, cas_leistungen=leist) if bs else None)
    for kw in ({}, {"senf_im_befund": True}):
        v = K.vorschlag(leist, T, senf=json.loads(json.dumps(fall["senf"])), ctx=ctx, ibl_bausteine=bs,
                        ibl_roh=[dict(x) for x in fall.get("ibl") or []], **kw)
        sicht = [v.text] + v.hinweise + v.senf_hinweise + v.senf_zeilen + v.senf_texte
        if not ohne(sicht):
            schlecht.append((fall["id"], kw, [x for x in sicht if SENF.search(x)][:3]))
    einf, _ = K.senf_nachtrag("## Befund\nDiktiert.\n\n## Ergebnis\nx", json.loads(json.dumps(fall["senf"])), leist,
                              nur_pruef=False)
    if not ohne([z for _p, z in einf]):
        schlecht.append((fall["id"], "nachtrag", [z for _p, z in einf if SENF.search(z)][:3]))
check(f"D5 Kompakt-Vorschlag aller {len(FAELLE)} Soll-Fälle mit Senf (Feld, Hinweis-/Fußleiste, Farbzeilen, Nachtrag "
      f"nach Edit): kein „Senf“", FAELLE and not schlecht, schlecht[:5])
lampe = " ".join(K.lampe_text({q: w for q in K.QUELLEN}, {}, {q: "x" for q in K.QUELLEN}) for w in
                 (K.NICHT, K.WARTET, K.DA, K.EINGEBAUT, K.FEHLER))
check("D6 Lämpchen-Text ohne „Senf“", ohne(lampe), lampe)

import befund_kette as BK  # noqa: E402
F = BK.fassung(str(ROOT / "source_code"))
KNIE = [{"kurz": "knie2r", "text": "Kniegelenk re. 2 Ebenen", "appc": "", "modalitaet": "Röntgen", "seite": "rechts",
         "vorlage": "kniegelenk_in_2_ebenen", "ohne_vorlage": False, "bekannt": True}]
NB_SENF = {"v": 3, "nr": "209912170001", "status": "fertig", "befund": "auffaellig",
           "zeilen": ["RH 5 · knie2r · Kleiner Gelenkerguss im Recessus suprapatellaris.",
                      "RH 5 · knie2r · Ergebnis: Geringgradige Gonarthrose medial."],
           "eintraege": [{"id": "e1", "status": "fertig", "art": "Röntgen", "untersuchung": "knie2r", "befund": "auffaellig"}]}


def nb(evs, senf=NB_SENF):
    with F._eingesetzt():
        return F.nur_befund([{"art": "diktat", "text": e} for e in evs], KNIE, None, None, "rg", senf=senf)


s1, s2 = nb(["Vorschlag 1 übernehmen."]), nb(["Senf 1 übernehmen."])
check("D7 Nur Befund: „Vorschlag 1 übernehmen“ wirkt wie „Senf 1 übernehmen“ (alter Befehl bleibt)",
      "Gelenkerguss" in s1["text"] and s1["text"] == s2["text"], (s1["text"], s2["text"]))
alle = [nb(["Vorschlag übernehmen."]), nb(["Vorschlag 9 übernehmen."]), nb(["Vorschlag übernehmen."], senf=None),
        nb(["Vorschlag 1 falsch."]), s1]
check("D8 Nur Befund: Meldungen ohne „Senf“", ohne([m for s in alle for m in s["meldungen"]]),
      [m for s in alle for m in s["meldungen"]])
import nb_sitzung as NS  # noqa: E402
regeln = json.loads((ROOT / "nur_befund_regeln.json").read_text(encoding="utf-8"))
check("D9 Nur Befund: Leisten-Knopf, Leisten-Text und Spickzettel ohne „Senf“",
      ohne(NS.leisten_text("senf_alle")) and ohne([{k: v for k, v in x.items() if k != "ereignis"} for x in regeln["leiste"]])
      and ohne(regeln["spickzettel_sprache"]), regeln.get("leiste"))

# ───────────────────────────── E: statisch – kein „Senf“ in sichtbaren String-Literalen ─────────────────────────────
LOG = {"log", "log_exception", "print", "_log", "warn_log"}
# (Datei, Literal-Anfang): bewusst erlaubt – nie sichtbar bzw. nur zur ERKENNUNG alter Formate/Sprachbefehle
ERLAUBT = {
    ("sm_einfuegen.py", "[SENF"), ("sm_einfuegen.py", "[SENF]"), ("sm_einfuegen.py", "[SENF] "),
    ("sm_einfuegen.py", "[SENF] unauffällig"), ("sm_einfuegen.py", "[SENF] nicht beurteilbar"),
    ("sm_einfuegen.py", "————Senf————"), ("sm_einfuegen.py", "————Senf Ende————"),
    ("sm_einfuegen.py", "----- Senf -----"), ("sm_einfuegen.py", "----- Senf Ende -----"),
    ("sm_einfuegen.py", "————Senf (Nachtrag)————"), ("sm_einfuegen.py", "----- Senf (Nachtrag) -----"),
    ("sm_einfuegen.py", "Senf"),                        # Log-Quelle „(Senf, senf:v1)“
    ("sm_einfuegen.py", "SM_SENF, SM_IBL und SM_BIRADS aus"), # Rückgabegrund → Log
    ("bereitschaft.py", "KaiScribe: Senf/IB Lab ins SpeechMagic-Diktat (unsichtbarer Wächter)"),   # Windows-Aufgabe
    ("kompakt.py", "Senf"),                             # herkunft_text → Log „Senf 5, Gerüst 3“
    ("kompakt.py", "senf-auffaellig|"),                 # interner Schlüssel
    ("RaKScribe.py", "Senf"),                           # Grund für _kp_vorschlag_pruefen → nur Log
    ("sm_einfuegen.py", " (Senf übernommen bzw. gelöscht)"),                         # Log-Zusatz „Diktat geschlossen“
    ("sm_einfuegen.py", ", Senf war noch nicht fertig – beim nächsten Öffnen"),     # Log-Zusatz
    ("sm_einfuegen.py", ", Senf fertig, aber noch nicht eingefügt – beim nächsten Öffnen"),   # Log-Zusatz
    ("sm_einfuegen.py", ", Senf noch nicht eingefügt – kommt beim nächsten Öffnen"),   # Log-Zusatz .srd-Weg (RH044)
    ("sm_einfuegen.py", ", zuletzt mit [SENF]-Marke geschlossen – fehlt der Senf im Text, kommt er erneut"),   # Log
}
# Literal-ANFANG erlaubt (lange, nie sichtbare Texte)
ERLAUBT_ANFANG = {
    ("bereitschaft.py", "' "),                          # VBS-Kommentar in der Startdatei des Wächters
    ("bereitschaft.py", " – angelegt vom KaiScribe-SpeechMagic-Wächter"),   # … derselbe Kommentar (Config-Name SM_SENF)
    ("beschreibung.py", " (Dr. Riegler). Der Arzt diktiert"),   # KI-Auftrag (Regel „feste Texte nie ändern“), nie sichtbar
}


def literale(datei):
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        baum = ast.parse(datei.read_text(encoding="utf-8"))
    eltern = {}
    for n in ast.walk(baum):
        for k in ast.iter_child_nodes(n):
            eltern[k] = n
    doc = set()
    for n in ast.walk(baum):
        if isinstance(n, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.body \
                and isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value, ast.Constant):
            doc.add(n.body[0].value)
    for n in ast.walk(baum):
        if not (isinstance(n, ast.Constant) and isinstance(n.value, str)) or n in doc or not SENF.search(n.value):
            continue
        v = n.value
        if re.fullmatch(r"[A-Za-z0-9_:\\.\- ]*", v) and (v.islower() or v.isupper()) and " " not in v.strip():
            continue                                        # Schlüssel/Bezeichner/Config-Name („senf_offen“, „SM_SENF“)
        if v.lstrip().startswith(("[SM]", "[SENF]", "[KOMPAKT]", "[NURBEFUND]", "[senf]")):
            continue
        p, im_log, ist_rx = n, False, False
        while p in eltern:
            p = eltern[p]
            if isinstance(p, ast.Call):
                fn = p.func.attr if isinstance(p.func, ast.Attribute) else getattr(p.func, "id", "")
                if fn in LOG:
                    im_log = True
                if fn in ("compile", "match", "search", "sub", "fullmatch", "findall", "split"):
                    ist_rx = True
        if im_log or ist_rx or re.search(r"\\[sbwd]|\(\?|\[\^", v):
            continue                                        # Log bzw. Erkennungsmuster (alte Texte/Befehle)
        yield n.lineno, v


rest = []
for datei in sorted((ROOT / "source_code").glob("*.py")):
    for zeile, v in literale(datei):
        if (datei.name, v) in ERLAUBT or any(datei.name == d and v.startswith(a) for d, a in ERLAUBT_ANFANG):
            continue
        rest.append(f"{datei.name}:{zeile}: {v[:90]!r}")
check("E1 kein „Senf“ in sichtbaren String-Literalen von source_code/ (Log/Schlüssel/Erkennung ausgenommen)", not rest,
      "\n".join(rest))

print(f"\n{'ALLE GRÜN' if not fails else f'{fails} FEHLER'}")
sys.exit(1 if fails else 0)
