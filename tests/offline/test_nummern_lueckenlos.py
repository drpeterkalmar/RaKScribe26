"""Gate kaiscribe-nummern-zeller-n1 (Georg 30.11.2026, Foto KaiScribe 3.31.0 LWS): „Wenn wir Punkte ändern, musst du
direkt die Punkte darunter auch ändern.“ Nach manuellem Löschen stand im rechten Befundfeld 1, 2, 3, 6, 8, 9.
Soll (EXE, echter Code aus RaKScribe.py mit Attrappen):
  - jede Änderung im Befundfeld (<<Modified>>/KeyRelease) plant ~300 ms entprellt EIN Neunummerieren,
  - danach steht das Ergebnis lückenlos 1., 2., 3. …; Cursor und Markierung bleiben an denselben Wörtern,
  - ein Punkt übrig → Nummer weg; Befundtext („L2/L3“, „12 mm“, „5. Lendenwirbelkörper“) bleibt Zeichen für Zeichen,
  - während einer Verarbeitung (Restructure/Diktat läuft) wird nicht umnummeriert, vor Kopieren/EOL aber immer,
  - „Befund kopieren“ und der CAS-Brief (EOL an die Brücke) sind immer lückenlos nummeriert.
Die Regel selbst (Fixtures „lueckenlos“, PY ≡ TS) prüft tests/offline/befund_regeln_test.py. Synthetische Texte.
Aufruf: python tests/offline/test_nummern_lueckenlos.py"""
import pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import exe_stubs as S  # noqa: E402

mod = S.lade_rakscribe()
js = mod._js
fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else detail)
    fails += (not ok)


class TkText:
    """tk.Text-Attrappe mit Zeile.Spalte-Indizes, Marke „insert“ (Rechts-Schwerkraft) und Tag „sel“ wie in Tk."""
    def __init__(self, text=""):
        self.text, self.marks, self.sel = text, {"insert": 0}, None

    def _o(self, i):
        if i in self.marks:
            return self.marks[i]
        if i in ("end", "end-1c"):
            return len(self.text)
        m = re.fullmatch(r"(\d+)\.(\d+)", i)
        z, s = int(m.group(1)), int(m.group(2))
        zeilen = self.text.split("\n")
        return sum(len(x) + 1 for x in zeilen[:z - 1]) + min(s, len(zeilen[z - 1]))

    def get(self, a, b):
        return self.text[self._o(a):self._o(b)]

    def insert(self, i, t):
        p = self._o(i)
        self.text = self.text[:p] + t + self.text[p:]
        for k, v in self.marks.items():
            if v >= p:                 # Rechts-Schwerkraft
                self.marks[k] = v + len(t)
        if self.sel:                   # Tk: Text am Tag-Rand gehört nicht zum Tag
            a, b = self.sel
            self.sel = (a + len(t) if p <= a else a, b + len(t) if p < b else b)

    def delete(self, a, b=None):
        pa, pb = self._o(a), self._o(b) if b else self._o(a) + 1
        self.text = self.text[:pa] + self.text[pb:]
        verschieben = lambda v: v if v <= pa else (pa if v <= pb else v - (pb - pa))  # noqa: E731
        self.marks = {k: verschieben(v) for k, v in self.marks.items()}
        if self.sel:
            self.sel = (verschieben(self.sel[0]), verschieben(self.sel[1]))


class Box:
    """CTkTextbox: get/insert/delete reichen an _textbox durch."""
    def __init__(self, tb):
        self._textbox = tb

    def get(self, a, b=None):
        return self._textbox.get(a, b or "end")

    def insert(self, i, t):
        self._textbox.insert(i, t)

    def delete(self, a, b=None):
        self._textbox.delete(a, b)


def app_mit(text):
    app = S.baue_app(mod)
    app.result_text = Box(TkText(text))
    app._nummern_after = None
    app._abgebrochen = []
    app.after_cancel = lambda h: app._abgebrochen.append(h)
    app._ms = []

    def after(ms, fn=None, *a):        # wie Tk: gibt einen Griff zurück (für after_cancel)
        app._ms.append(ms)
        app._queue.append((fn, a))
        return f"after#{len(app._queue)}"
    app.after = after
    return app


BEFUND = ("## Lendenwirbelsäule in 2 Ebenen\n\n## Befund\nMineralgehalt regelrecht. Spondylophytenbildung L2/L3, mäßig. "
          "Diskusraum L4/L5 um 12 mm höhengemindert.\n5. Lendenwirbelkörper unauffällig.\n\n")
FOTO = BEFUND + ("## Ergebnis\n1. Osteochondrose L4/L5.\n2. Spondylose.\n3. Facettengelenksarthrose L5/S1.\n6. Skoliose.\n"
                 "8. Hyperlordose.\n9. Kein Frakturnachweis.")
SOLL = BEFUND + ("## Ergebnis\n1. Osteochondrose L4/L5.\n2. Spondylose.\n3. Facettengelenksarthrose L5/S1.\n4. Skoliose.\n"
                 "5. Hyperlordose.\n6. Kein Frakturnachweis.")

# 1) Georgs Foto: nach Löschen 1, 2, 3, 6, 8, 9 → Änderung plant entprellt (300 ms), danach 1–6; Cursor/Markierung bleiben
app = app_mit(FOTO)
tb = app.result_text._textbox
cur = FOTO.index("Hyperlordose") + len("Hyper")
tb.marks["insert"] = cur
sel = (FOTO.index("Skoliose"), FOTO.index("Skoliose") + len("Skoliose"))
tb.sel = sel
app._nummern_planen()
app._nummern_planen()   # zweite Änderung innerhalb der 300 ms → vorige Planung abgebrochen
check("Änderung plant das Neunummerieren entprellt (after 300 ms, vorige Planung abgebrochen)",
      len(app._queue) == 2 and app._abgebrochen == ["after#1"] and app._ms == [300, 300], (app._ms, app._abgebrochen))
app._queue[-1][0]()
check("Foto Georg 1,2,3,6,8,9 → lückenlos 1–6", tb.text == SOLL, tb.text[-160:])
check("Befundtext („L2/L3“, „12 mm“, „5. Lendenwirbelkörper“) Zeichen für Zeichen gleich",
      tb.text.split("## Ergebnis")[0] == BEFUND)
check("Cursor bleibt im Wort „Hyperlordose“ an derselben Stelle", tb.text[tb.marks["insert"] - 5:tb.marks["insert"]] == "Hyper"
      and tb.text[tb.marks["insert"]:tb.marks["insert"] + 7] == "lordose", tb.marks)
check("Markierung bleibt auf „Skoliose“", tb.text[tb.sel[0]:tb.sel[1]] == "Skoliose", tb.sel)
check("zweimal = gleich (nichts mehr zu tun)", app._nummern_jetzt() is False and tb.text == SOLL)

# 2) Löschen bis auf einen Punkt → Nummer weg; wieder zwei Punkte → nummeriert
app = app_mit(BEFUND + "## Ergebnis\n3. Osteochondrose L4/L5.")
app._nummern_jetzt()
check("ein Punkt übrig → ohne Nummer (Regel v3.18.3)", app.result_text.get("1.0", "end-1c").endswith("## Ergebnis\nOsteochondrose L4/L5."),
      app.result_text.get("1.0", "end-1c")[-60:])
tb = app.result_text._textbox
tb.insert("end", "\nSpondylose")
tb.marks["insert"] = len(tb.text)
app._nummern_jetzt()
check("wieder zwei Punkte → 1. / 2., Cursor am Ende der getippten Zeile",
      tb.text.endswith("## Ergebnis\n1. Osteochondrose L4/L5.\n2. Spondylose") and tb.marks["insert"] == len(tb.text), tb.text[-60:])

# 2b) wörtlicher Ordi-Baustein (v3.7.2): mehrere Ergebnis-Zeilen ohne Nummer bleiben unnummeriert – auch beim Kopieren
ORDI = "## Schulter rechts\n\n## Befund\nx\n\n## Ergebnis\nRegelrechte Darstellung.\nKein Hinweis auf Fraktur.\nKeine Verkalkungen."
app = app_mit(ORDI)
app._nummern_stand = "## Knie\n\n## Ergebnis\nErguss."   # voriger Befund mit einem Punkt zählt nicht
app._nummern_jetzt()
S.CLIPBOARD.data = {}
app.copy_formatted_report()
check("Ordi-Baustein ohne Nummern bleibt unnummeriert (Feld und Zwischenablage)",
      app.result_text.get("1.0", "end-1c") == ORDI and S.CLIPBOARD.data.get(S.CLIPBOARD.CF_UNICODETEXT) == ORDI,
      app.result_text.get("1.0", "end-1c")[-90:])

# 3) Einfügen in der Mitte (Diktat-Ergänzung/getippt) → folgende rücken nach
app = app_mit(BEFUND + "## Ergebnis\n1. Osteochondrose L4/L5.\nBaastrup-Phänomen L4/L5.\n2. Spondylose.")
app._nummern_jetzt()
check("Punkt in der Mitte eingefügt → 1., 2., 3.", app.result_text.get("1.0", "end-1c").endswith(
    "## Ergebnis\n1. Osteochondrose L4/L5.\n2. Baastrup-Phänomen L4/L5.\n3. Spondylose."), app.result_text.get("1.0", "end-1c")[-90:])

# 4) Während einer Verarbeitung nicht (Restructure prüft „währenddessen geändert“), vor Kopieren/EOL aber immer
for zst in (js.RECORDING, js.PAUSED, js.PROCESSING):   # laufende Ergänzung fügt an gemerkten Stellen ein
    app = app_mit(FOTO)
    app._job.zustand = zst
    check(f"{zst}: entprellter Lauf ändert nichts, versucht es in 1 s erneut", app._nummern_jetzt() is False
          and app.result_text.get("1.0", "end-1c") == FOTO and app._ms == [1000] and app._nummern_after, app._ms)
check("sofort (vor Kopieren/EOL) auch während Verarbeitung", app._nummern_jetzt(sofort=True) is True
      and app.result_text.get("1.0", "end-1c") == SOLL)
app = app_mit(FOTO)
app._job.zustand = js.PROCESSING
app._nummern_jetzt()
app._job.zustand = js.READY
app._queue[-1][0]()
check("… nach der Verarbeitung (READY) holt der erneute Versuch es nach", app.result_text.get("1.0", "end-1c") == SOLL)

# 5) „Befund kopieren“: Zwischenablage lückenlos
app = app_mit(FOTO)
S.CLIPBOARD.gesperrt = False
ok = app.copy_formatted_report(aus_knopf=True)
kopiert = S.CLIPBOARD.data.get(S.CLIPBOARD.CF_UNICODETEXT, "")
check("Befund kopieren → Zwischenablage lückenlos 1–6", ok and "4. Skoliose." in kopiert and "6. Skoliose." not in kopiert
      and "9. Kein" not in kopiert, kopiert[-160:])
check("… und das Befundfeld selbst ist auch lückenlos", app.result_text.get("1.0", "end-1c") == SOLL)
app = app_mit(FOTO)
app._job.zustand = js.PAUSED          # Pause einer Ergänzung: Feld bleibt (gemerkte Einfügestellen), Kopie lückenlos
S.CLIPBOARD.data = {}
app.copy_formatted_report(aus_knopf=True)
check("Kopieren in der Pause: Zwischenablage lückenlos, Feld unverändert (Weiter-Diktieren trifft die Stelle)",
      "4. Skoliose." in S.CLIPBOARD.data.get(S.CLIPBOARD.CF_UNICODETEXT, "")
      and app.result_text.get("1.0", "end-1c") == FOTO)

# 6) EOL an die CAS-Brücke: der Brief ist lückenlos (auch wenn das Feld eben erst geändert wurde, ohne 300 ms Pause)
app = app_mit(FOTO)
geschrieben = []
app._cas = type("A", (), {"nr": "TEST-1", "benutzer": "rg"})()
app._cas_test = True
app._cas_kanal = type("K", (), {"ergebnis_schreiben": lambda self, a, text, *x, **k: geschrieben.append(text)})()
for n in ("_maske_eol_pruefen", "_lektor_eol"):
    setattr(app, n, lambda: True)
for n in ("_ibl_eol_pruefen", "_cas_beenden", "_felder_leeren", "_kurzhinweis", "_bestaetigung_zeigen",
          "_nach_cas_minimieren", "update_status"):
    setattr(app, n, lambda *a, **k: None)
app._cas_pcm = lambda: b""
app._cas_senden()
check("EOL → CAS-Brief lückenlos 1–6", len(geschrieben) == 1 and geschrieben[0].endswith(SOLL.split("## Ergebnis")[1]),
      geschrieben[-1][-160:] if geschrieben else "nichts geschrieben")

# 7) Verdrahtung im echten Fenster: <<Modified>> und KeyRelease am Befundfeld, Sicherung in EOL/Kopieren/Brücke
src = (pathlib.Path(__file__).resolve().parents[2] / "source_code" / "RaKScribe.py").read_text(encoding="utf-8")
check("Befundfeld: <<Modified>> + <KeyRelease> → _nummern_planen (add=\"+\", Formatierung bleibt)",
      'for ev in ("<<Modified>>", "<KeyRelease>"):\n            self.result_text._textbox.bind(ev, self._nummern_planen, add="+")' in src)
check("EOL (_eol_vorbereiten), Kopieren und CAS-Brief nummerieren vorher",
      src.count("self._nummern_jetzt(sofort=True)") >= 1
      and 'text = br.ergebnis_lueckenlos(text, getattr(self, "_nummern_stand", None))' in src
      and "md_text = br.ergebnis_lueckenlos(" in src)

# 8) Web (App.tsx ≡ EXE): gleiche Regel (befundRegeln.ts, Fixtures PY ≡ TS), 300 ms entprellt, Kopieren/EOL lückenlos
app_tsx = (pathlib.Path(__file__).resolve().parents[2] / "web_app" / "src" / "App.tsx").read_text(encoding="utf-8")
check("Web: Befund-Änderung → entprellt (NUMMERN_ENTPRELLEN_MS = 300) nummernEdits mit Stand des letzten Laufs, "
      "Cursor über cursorNachEdits, nicht während der Verarbeitung",
      "const NUMMERN_ENTPRELLEN_MS = 300;" in app_tsx and "}, NUMMERN_ENTPRELLEN_MS);" in app_tsx
      and "setCursorSetzen([cursorNachEdits(ed.selectionStart, e), cursorNachEdits(ed.selectionEnd, e)])" in app_tsx
      and "const e = ueWortgleichRef.current ? [] : nummernEdits(akt, nummernStandRef.current);" in app_tsx
      and "if (beschaeftigt(status)) return;" in app_tsx)
check("Web: alles, was kopiert/per EOL weitergeht, läuft durch ergebnisLueckenlos (copyTextToClipboard)",
      "const brief = sttWoerterBefund(ergebnisLueckenlos(text, nummernStandRef.current));" in app_tsx)

# 9) Abnahme-Werkzeug (kaiscribe-nummern-zeller-n1-abnahme): Selbsttest-Trigger ergebnis_loeschen#/ergebnis_tippen# ändern
#    das Feld wie von Hand (ganze Zeilen, Fortsetzungszeilen mit), danach nummeriert der normale Lauf lückenlos
class TkText2(TkText):
    def _o(self, i):
        m = re.fullmatch(r"(\S+) (linestart|lineend)", i)
        if m:
            p = self._o(m.group(1))
            return self.text.rfind("\n", 0, p) + 1 if m.group(2) == "linestart" else (
                self.text.find("\n", p) if "\n" in self.text[p:] else len(self.text))
        m = re.fullmatch(r"(\d+)\.end", i)
        if m:
            return self._o(f"{m.group(1)}.999999")
        return super()._o(i)

    def mark_set(self, k, i):
        self.marks[k] = self._o(i)

    def index(self, i):
        p = self._o(i)
        return f"{self.text.count(chr(10), 0, p) + 1}.{p - (self.text.rfind(chr(10), 0, p) + 1)}"

    focus_set = lambda self: None   # noqa: E731
    tag_remove = lambda self, *a: None   # noqa: E731


VOLL = BEFUND + ("## Ergebnis\n1. Osteochondrose L4/L5.\n2. Spondylose,\n   mäßig.\n3. Facettengelenksarthrose L5/S1.\n"
                 "4. Skoliose.\n5. Kein Frakturnachweis.")
app = app_mit(VOLL)
app.result_text = Box(TkText2(VOLL))
app._st_ergebnis_edit("ergebnis_loeschen#2,4")
tb = app.result_text._textbox
check("ergebnis_loeschen#2,4: Punkt 2 samt Fortsetzungszeile und Punkt 4 weg, Cursor am Anfang der Löschstelle",
      tb.text.endswith("## Ergebnis\n1. Osteochondrose L4/L5.\n3. Facettengelenksarthrose L5/S1.\n5. Kein Frakturnachweis.")
      and app._st_edit["cursor_nach"] == "3. Facettengelenksarthrose L5/S1." and app._st_cursor()["index"].endswith(".0"),
      (tb.text[-120:], app._st_edit))
app._nummern_jetzt()
check("… danach lückenlos 1., 2., 3., Cursor bleibt in der Zeile", tb.text.endswith(
    "## Ergebnis\n1. Osteochondrose L4/L5.\n2. Facettengelenksarthrose L5/S1.\n3. Kein Frakturnachweis.")
    and app._st_cursor()["zeile"] == "2. Facettengelenksarthrose L5/S1.", (tb.text[-120:], app._st_cursor()))
app._st_ergebnis_edit("ergebnis_loeschen#2,3")
app._nummern_jetzt()
check("bis auf einen Punkt gelöscht (letzte Zeile mit) → Nummer weg", tb.text.endswith("## Ergebnis\nOsteochondrose L4/L5."),
      tb.text[-80:])
app._st_ergebnis_edit("ergebnis_tippen#Spondylose.")
app._nummern_jetzt()
check("ergebnis_tippen → Zeile am Ende, wieder 1./2.", tb.text.endswith("## Ergebnis\n1. Osteochondrose L4/L5.\n2. Spondylose.")
      and app._st_cursor()["zeile"] == "2. Spondylose.", tb.text[-80:])
check("Befundtext bleibt bei allen Trigger-Änderungen gleich", tb.text.split("## Ergebnis")[0] == BEFUND)

print(f"\nFEHLER: {fails}")
sys.exit(1 if fails else 0)
