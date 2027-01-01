"""Gemeinsame Fälle für test_handbuch.py, test_nachsatz.py und test_zusatzdiktat.py (kaiscribe-zusatzdiktat-n1): ganzer Weg der Übung, kein Modell."""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/uebung"))
import befund_kette as BK  # noqa: E402

F = BK.fassung(str(ROOT / "source_code"))
LEER = {"arzt": "rg", "texte": [], "regeln": [], "hoerfehler": []}
ECHT = False    # True = wie die laufende Übung: eine Textquelle hat nur rg


def _l(vorlage, seite=None, mod="CR", text=None):
    return {"kurz": "x", "text": text or vorlage.replace("_", " "), "appc": "", "modalitaet": mod, "seite": seite, "vorlage": vorlage,
            "ohne_vorlage": False, "bekannt": True}


KNIE, HUEFTE = _l("kniegelenk_in_2_ebenen", "links"), _l("hüftgelenk_in_2_ebenen", "rechts")
FALL = {"knie": [KNIE], "thorax": [_l("thorax_in_2_ebenen")], "schulter": [_l("schultergelenk_in_2_ebenen", "rechts")], "kniehuefte": [KNIE, HUEFTE],
        "thoraxknie": [_l("thorax_in_2_ebenen"), KNIE], "abdomen": [_l("sonografie_abdomen_weiblich", None, "Sono")],
        "medianus": [_l("sonografie_nerv_medianus", "links", "Sono")], "ulnaris": [_l("sonografie_nerv_ulnaris", "rechts", "Sono")]}


def rechne(fall, texte, k="rg", basis="", senf=None):
    """texte = Diktate (Text) oder fertige Ereignisse."""
    ls = FALL.get(fall) or vorschlag()[0]
    ev = [{"art": "diktat", "text": t} if isinstance(t, str) else t for t in ([texte] if isinstance(texte, str) else texte)]
    kw = {"senf": senf or vorschlag()[1]} if fall == "vorschlag" else {}
    return F.nur_befund(ev, ls, None, kuerzel=k, texte=None if ECHT and k != "rg" else LEER, uebung=k, basis=basis, **kw)


def vorschlag():
    """Leistung und Vorschlagsliste eines bestehenden (erfundenen) Soll-Falls."""
    f = next(f for f in json.loads((ROOT / "tests/regel_register/soll_faelle.json").read_text(encoding="utf-8"))["faelle"] if f["id"] == "NB-SENF-NUMMER")
    return f["leistungen"], f["senf"]


def am_cursor(fall, vorher, wo, sagen, k="rg", danach=(), hand=lambda t: t, vorne=False):
    """Text steht da, Cursor hinter (vorne: vor) „wo“, nachdiktiert → (Text vorher, Stand danach)."""
    t = hand(rechne(fall, vorher, k)["text"])
    assert wo in t, (wo, t)
    pos = t.index(wo) + (0 if vorne else len(wo))
    ev = [{"art": "cursor", "text": sagen, "pos": pos, "gesehen": t}] + [{"art": "diktat", "text": x} for x in danach]
    return t, rechne(fall, ev, k, basis=t)


class Pruefer:
    fails = 0

    def __call__(self, name, ok, detail=""):
        print("✅" if ok else "❌", name, "" if ok else str(detail)[:1500])
        self.fails += not ok

    def ende(self):
        print("FEHLER", self.fails)
        sys.exit(bool(self.fails))
