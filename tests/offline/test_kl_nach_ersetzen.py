"""Gate kai-sonntag-kaiscribe-n1 (Kanban #567, Abend-Abnahme 24.11. 451898 diktat_e2e E4b, 3.27.1 + 3.28.1): Markierung im
Ergebnis überdiktiert – „Beginnende Gonarthrose“ markiert, „Mäßige Gonarthrose“ darübergesprochen → Brief „Mäßige
Gonarthrose rechts medial (Arthrose Grad 1 nach Kellgren & Lawrence).“ (Georg Punkt 70: mäßig = Grad 3) und der K&L-
Standardsatz stand danach zweimal im Befund. Nachlauf befundfeld.kl_nach_ersetzen (EXE: _einfuegen_an_ziel und
_erg_einsetzen, nur beim Ersetzen einer Markierung).
Messtexte laut Regel (KOALA KL 2/3/4 = gering/mäßig/hochgradig; beginnend = 1).
Teil 1 Funktion, Teil 2 echter EXE-Weg (Markierung ersetzen mit Attrappen, exe_stubs).
Synthetische Texte, keine Patientendaten.  Aufruf: python3 tests/offline/test_kl_nach_ersetzen.py"""
import pathlib, sys
HIER = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))
sys.path.insert(0, str(HIER.parents[1] / "source_code"))
import befund_regeln as br  # noqa: E402
import befundfeld as bf  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else f"\n{detail}\n")
    fails += (not ok)


K1, K2, K3, K4 = (br.KL_TABELLE[g] for g in (1, 2, 3, 4))
klein = lambda s: s[:1].lower() + s[1:]


def befund(bef, erg, titel="Kniegelenk rechts in 2 Ebenen"):
    return f"## {titel}\n\n## Befund\nRegelrechte Stellung. Medial {klein(K1)} Kein Erguss.{bef}\n\n## Ergebnis\n{erg}"


def ersetzen(text, alt, neu):
    """Wie die EXE: Markierung alt (erstes Vorkommen im Ergebnis) durch neu ersetzen → (Text, von, bis)."""
    i = text.index(alt, text.index("## Ergebnis"))
    t = text[:i] + neu + text[i + len(alt):]
    return t, i, i + len(neu)


# ───────────────────────────── Teil 1: Funktion ─────────────────────────────
ALT = befund("", "Beginnende Gonarthrose rechts medial (Arthrose Grad 1 nach Kellgren & Lawrence).")
for adj, g, satz in (("Geringe", 2, K2), ("Mäßige", 3, K3), ("Hochgradige", 4, K4)):
    t, von, bis = ersetzen(ALT, "Beginnende Gonarthrose", f"{adj} Gonarthrose")
    neu, cur, aend = bf.kl_nach_ersetzen(t, von, bis, ersetzt="Beginnende Gonarthrose")
    erg = neu.split("## Ergebnis")[1]
    bef = neu.split("## Befund")[1].split("## Ergebnis")[0]
    check(f"„Beginnende“ → „{adj} Gonarthrose“: Klammer Grad {g}, Standardsatz Grad {g} (Vorsatz „Medial“ bleibt), "
          "alter Satz weg, nichts doppelt",
          f"{adj} Gonarthrose rechts medial (Arthrose Grad {g} nach Kellgren & Lawrence)." in erg
          and f"Medial {klein(satz)}" in bef and klein(K1)[:-1] not in bef and bef.count("Osteophyt") == 1
          and "Regelrechte Stellung." in bef and "Kein Erguss." in bef, neu + "\n" + str(aend))
    check(f"… Cursor bleibt direkt hinter dem eingesetzten Text („{adj} Gonarthrose|“)",
          neu[:cur].endswith(f"{adj} Gonarthrose"), repr(neu[cur - 25:cur + 5]))

# Fall aus E4b: neuer K&L-Satz kam zusätzlich in den Befund → alter + neuer standen da, der doppelte fällt weg
DOPPELT = befund(f" Medial {klein(K1)}", "Beginnende Gonarthrose rechts medial (Arthrose Grad 1 nach Kellgren & Lawrence).")
t, von, bis = ersetzen(DOPPELT, "Beginnende Gonarthrose", "Mäßige Gonarthrose")
neu, cur, aend = bf.kl_nach_ersetzen(t, von, bis, ersetzt="Beginnende Gonarthrose")
bef = neu.split("## Befund")[1].split("## Ergebnis")[0]
check("E4b: K&L-Standardsatz stand zweimal → einmal, auf Grad 3", bef.count("Osteophyt") == 1 and f"Medial {klein(K3)}" in bef
      and "(Arthrose Grad 3 nach" in neu, neu)

# Abnahme 29.11. (E2E m1): KI schrieb zu „Beginnende“ (Grad 1) zusätzlich den Grad-2-Satz → nach „Mäßige“ bleibt er verwaist
VERWAIST = befund(f" Medial {klein(K2)}", "Beginnende Gonarthrose rechts medial (Arthrose Grad 1 nach Kellgren & Lawrence).")
t, von, bis = ersetzen(VERWAIST, "Beginnende Gonarthrose", "Mäßige Gonarthrose")
neu_t, cur, aend = bf.kl_nach_ersetzen(t, von, bis, ersetzt="Beginnende Gonarthrose")
bef = neu_t.split("## Befund")[1].split("## Ergebnis")[0]
check("E2E m1: Grad-2-Satz der KI neben dem Grad-3-Satz → verwaist, entfernt; genau ein K&L-Standardsatz (Grad 3)",
      bef.count("Osteophyt") == 1 and K2[:-1].lower() not in bef.lower() and f"Medial {klein(K3)}" in bef
      and "(Arthrose Grad 3 nach" in neu_t, neu_t)
GEGEN = befund(f" Medial {klein(K2)}", "Mäßige Gonarthrose rechts medial (Arthrose Grad 3 nach Kellgren & Lawrence).\n"
               "Geringe Coxarthrose links (Arthrose Grad 2 nach Kellgren & Lawrence).")
t, von, bis = ersetzen(GEGEN, "Mäßige Gonarthrose", "Hochgradige Gonarthrose")
check("Grad 2 wird im Ergebnis noch genannt → Grad-2-Satz bleibt",
      K2[:-1].lower() in bf.kl_nach_ersetzen(t, von, bis, ersetzt="Mäßige Gonarthrose")[0].lower())

# kai-sonntag-kaiscribe-n2 (Abnahme 29.11. A1, M1/M3, 3.33.4): Lage HINTER dem Standardsatz („… Gelenksspaltverschmälerung
# medial.“) → wurde nicht umgestellt, Grad-1-Satz blieb neben Klammer Grad 3/4 stehen. Befund wörtlich aus A1 M1 (synthetisch).
A1M1 = ("## Kniegelenk rechts in 2 Ebenen\n\n## Befund\nNormale Stellung der dargestellten Skelettabschnitte. Patella in regelrechter "
        "Position. Mineralgehalt und Knochenstruktur sind regelrecht. Kleine Osteophyten am medialen Tibiaplateau. Ansonsten glatte "
        "und scharfe Kontur der Kortikalis ohne pathologische Konturunterbrechung. Normale Breite der Kompakta. Geringe "
        "Osteophytenbildung, fragliche Gelenksspaltverschmälerung medial. Ansonsten sind die Gelenkflächen normal geformt und "
        "kongruent. Lateral normal weiter Gelenkspalt. Kein Hinweis auf freie Gelenkkörper.\n\n## Ergebnis\n"
        "Beginnende Gonarthrose rechts medial (Arthrose Grad 1 nach Kellgren & Lawrence).")
for adj, g, satz in (("Geringe", 2, K2), ("Mäßige", 3, K3), ("Hochgradige", 4, K4)):
    t, von, bis = ersetzen(A1M1, "Beginnende Gonarthrose", f"{adj} Gonarthrose")
    neu, cur, aend = bf.kl_nach_ersetzen(t, von, bis, ersetzt="Beginnende Gonarthrose")
    bef = neu.split("## Befund")[1].split("## Ergebnis")[0]
    check(f"A1 M1: „… Gelenksspaltverschmälerung medial.“ + „{adj}“ → Standardsatz Grad {g} mit „medial“ hinten, Grad-1-Satz weg",
          satz[:-1] + " medial." in bef and K1[:-1] not in bef and f"(Arthrose Grad {g} nach" in neu
          and "Kleine Osteophyten am medialen Tibiaplateau." in bef and "Lateral normal weiter Gelenkspalt." in bef,
          neu + "\n" + str(aend))
for gegen in ("Geringe Osteophytenbildung, fragliche Gelenksspaltverschmälerung und Erguss.",
              "Geringe Osteophytenbildung, fragliche Gelenksspaltverschmälerung bei Zustand nach Meniskusoperation."):
    check(f"kein Tabellensatz mit Inhalt dahinter: {gegen[:60]}…", bf._kl_tabellensatz(gegen) is None)

# Markierung nahm die Klammer mit („Beginnende Gonarthrose rechts medial (Arthrose Grad 1 …).“ ganz markiert)
GANZ = "Beginnende Gonarthrose rechts medial (Arthrose Grad 1 nach Kellgren & Lawrence)."
t, von, bis = ersetzen(ALT, GANZ, "Mäßige Gonarthrose rechts medial.")
neu, cur, aend = bf.kl_nach_ersetzen(t, von, bis, ersetzt=GANZ)
check("ganze Zeile samt Klammer markiert, „Mäßige Gonarthrose rechts medial.“ diktiert → Klammer Grad 3 wieder dazu, "
      "Standardsatz Grad 3", "Mäßige Gonarthrose rechts medial (Arthrose Grad 3 nach Kellgren & Lawrence)." in neu
      and f"Medial {klein(K3)}" in neu and klein(K1)[:-1] not in neu, neu + "\n" + str(aend))

# Grenzen: nie raten
t, von, bis = ersetzen(ALT, "Beginnende Gonarthrose", "Gonarthrose")
check("ohne Grad-Adjektiv → nichts geändert (Grad wird nie geraten)", bf.kl_nach_ersetzen(t, von, bis)[0] == t)
t, von, bis = ersetzen(ALT, "Beginnende", "Beginnende")
check("gleicher Grad → nichts geändert", bf.kl_nach_ersetzen(t, von, bis, ersetzt="Beginnende")[2] == [])
t, von, bis = ersetzen(ALT, GANZ, "Kein Erguss.")
check("Klammer mitmarkiert, neue Zeile ohne Arthrose → keine Klammer erfunden",
      "Kellgren" not in bf.kl_nach_ersetzen(t, von, bis, ersetzt=GANZ)[0].split("## Ergebnis")[1])
ZWEI = (befund("", "Beginnende Gonarthrose rechts medial (Arthrose Grad 1 nach Kellgren & Lawrence).") + "\n\n\n"
        + f"## Hüftgelenk links in 2 Ebenen\n\n## Befund\n{K1}\n\n## Ergebnis\nBeginnende Coxarthrose links "
          "(Arthrose Grad 1 nach Kellgren & Lawrence).")
t, von, bis = ersetzen(ZWEI, "Beginnende Gonarthrose", "Hochgradige Gonarthrose")
neu = bf.kl_nach_ersetzen(t, von, bis)[0]
hu = neu.split("## Hüftgelenk")[1]
check("nur der Teil mit der Markierung: Knie → Grad 4, Hüfte (anderer Teil) bleibt Grad 1 samt Standardsatz",
      "(Arthrose Grad 4 nach" in neu.split("## Hüftgelenk")[0] and "(Arthrose Grad 1 nach" in hu and K1 in hu, neu)
t, von, bis = ersetzen(ALT, "rechts medial", "rechts medial")
check("Markierung ohne Bezug zu Klammer/Grad (gleiches Adjektiv) → unverändert", bf.kl_nach_ersetzen(t, von, bis)[0] == t)
OHNE = "## Knie\n\nBeginnende Gonarthrose (Arthrose Grad 1 nach Kellgren & Lawrence)."
check("Text ohne Ergebnis-Abschnitt → unverändert", bf.kl_nach_ersetzen(OHNE, 9, 20)[0] == OHNE)

# ───────────────────────────── Teil 2: EXE-Weg ─────────────────────────────
try:
    import exe_stubs as S  # noqa: E402
    mod = S.lade_rakscribe()
except ModuleNotFoundError as e:   # tkinter fehlt (Server ohne Tk) → Teil 2 nur in CI
    mod = None
    print("⚠ Teil 2 übersprungen:", e)
if mod is not None:
    logs = []
    mod.log = lambda m, *a, **k: logs.append(str(m))

    class Feld:
        def __init__(self, t):
            self.t = t

        def get(self, *a):
            return self.t

    class App:
        _kl_nachziehen = mod.RaKScribeApp._kl_nachziehen

    app = App()
    t, von, bis = ersetzen(ALT, "Beginnende Gonarthrose", "Mäßige Gonarthrose")
    neu, cur = app._kl_nachziehen(t, von, bis, "Beginnende Gonarthrose")
    check("EXE _kl_nachziehen: Grad 3 + Protokollzeile „[EINFÜGEN] K&L nachgezogen“ (ohne Befundtext)",
          "(Arthrose Grad 3 nach" in neu and any(x.startswith("[EINFÜGEN] K&L nachgezogen: K&L-Klammer Grad 1 → 3")
                                                 for x in logs), str(logs))
    src = (HIER.parents[1] / "source_code" / "RaKScribe.py").read_text(encoding="utf-8")
    a = src[src.index("    def _einfuegen_an_ziel("):src.index("    def _erg_zuruecksetzen(")]
    b = src[src.index("    def _erg_einsetzen("):]
    b = b[:b.index("\n    def ", 10)]
    check("EXE: beide Ersetz-Wege (INS/F10 und Pause ohne INS) ziehen K&L nach – nur mit Markierung, vor _feld_setzen",
          all(x.index("if gemerkt:   # Kanban #567") < x.index("self._kl_nachziehen(") < x.index("self._feld_setzen(neu, vorher)")
              for x in (a, b)))

print(f"\nFEHLER: {fails}" if fails else "\nALLE GRÜN")
sys.exit(1 if fails else 0)
