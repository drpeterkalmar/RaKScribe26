"""kaiscribe-grundgeruest-bau-c §13: reine Funktionen des stillen KI-Mitlaufs (tools/mithoeren/kern.py)."""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "mithoeren"))
import kern as K  # noqa: E402


def test_unterschiede_hoerfehler_und_stoppwoerter():
    a = "Die Galle ist unauffällig. Keine Konkremente in der Zelle."
    b = "Die Galle ist unauffällig. Keine Konkremente in der Galle."
    u = K.unterschiede(a, b)
    assert len(u) == 1 and u[0]["alt"] == "Zelle" and u[0]["neu"] == "Galle"
    assert u[0]["art"] == "hoerfehler" and "⟪ Zelle ⟫" in u[0]["ka"]
    # nur eingefügtes Füllwort → keine Abweichung
    assert K.unterschiede("Galle unauffällig", "Die Galle ist unauffällig") == []
    # langer Umbau (> MAX_WORTE) zählt nicht
    assert K.unterschiede("a " * 3, "x y z u v w q r s t") == []


def test_korrekturen_ohne_titelformat():
    eol = "## Knie rechts\n1. Kein Erguss links."
    fin = "Knie rechts\nKein Erguss rechts."
    k = K.korrekturen(eol, fin)
    assert [(x["alt"], x["neu"]) for x in k] == [("links", "rechts")]


def test_zuordnen_gefunden_und_richtig():
    korr = K.korrekturen("Kein Erguss links. Meniskus intakt.", "Kein Erguss rechts. Meniskus intakt.")
    abw_richtig = K.unterschiede("Kein Erguss links. Meniskus intakt.", "Kein Erguss rechts. Meniskus intakt.")
    abw_falsch = K.unterschiede("Kein Erguss links. Meniskus intakt.", "Kein Erguss beidseits. Meniskus intakt.")
    assert K.zuordnen(korr, abw_richtig) == [{"gefunden": True, "richtig": True, "abw": 0}]
    assert K.zuordnen(korr, abw_falsch) == [{"gefunden": True, "richtig": False, "abw": 0}]
    assert K.zuordnen(korr, []) == [{"gefunden": False, "richtig": False, "abw": None}]


def test_maskieren_und_kennung():
    t = K.maskieren("Frau Huber, geb. 03.04.1950, Nr 451898", namen=["Huber"])
    assert "Huber" not in t and "1950" not in t and "451898" not in t
    assert "⟦N⟧" in t and "⟦D⟧" in t and "⟦Z⟧" in t
    assert K.kennung(451898) == K.kennung("451898") and "451898" not in K.kennung(451898)


def test_lektor_prompt_und_lesen():
    a = K.unterschiede("Erguss links", "Erguss rechts")[0]
    p = K.lektor_prompt([(1, a)])
    assert p.startswith("Stelle 1:") and "A: " in p and "B: " in p
    r = K.lektor_lesen('Text {"stellen": [{"nr": 1, "urteil": "sinnrelevant", "besser": "B"},'
                       ' {"nr": "x"}, {"nr": 2, "urteil": "egal", "besser": "Z"}]}')
    assert r == {1: {"urteil": "sinnrelevant", "besser": "B"}, 2: {"urteil": "harmlos", "besser": "?"}}
    assert K.lektor_lesen("kaputt") == {}
    assert K.lektor_schluessel(a) == K.lektor_schluessel(dict(a))


def test_kennzahl():
    korr = [{"art": "hoerfehler"}, {"art": "inhalt"}]
    abw = [{"urteil": "sinnrelevant"}, {"urteil": "sinnrelevant"}, {"urteil": "harmlos"}]
    zu = [{"gefunden": True, "richtig": True, "abw": 0}, {"gefunden": False, "richtig": False, "abw": None}]
    s = K.kennzahl([{"dauer_s": 60, "chirp_usd": 0.016, "lektor_usd": 0.013, "korr": korr, "abw": abw, "zuordnung": zu}])
    assert s["korrekturen"] == 2 and s["gefunden"] == 1 and s["gefunden_sinn"] == 1 and s["richtig"] == 1
    assert s["anteil_gefunden"] == 50.0 and s["fehlalarm"] == 1 and s["usd_je_diktat"] == 0.029
    assert K.kennzahl([])["anteil_gefunden"] is None



# ── Läufer (tools/mithoeren/lauf.py, kaiscribe-grundgeruest-bau-c-mitlauf) ──
import lauf as L  # noqa: E402


def _vm_fall(k, tag, abw_ka=("A ⟪ x ⟫", "")):
    return {"k": k, "tag": tag, "dauer_s": 60, "chirp_usd": 0.016,
            "korr": [{"art": "hoerfehler"}], "zu": [{"gefunden": True, "richtig": True, "abw": 0}],
            "abw": [{"art": "hoerfehler", "ka": ka, "kb": ka.replace("x", "y")} for ka in abw_ka]}


def test_vm_zeilen_und_stapel():
    aus = ("rauschen\nMITLAUF_FALL " + __import__("json").dumps(_vm_fall("a1", "20261214")) +
           "\nMITLAUF_FALL {kaputt\nMITLAUF_ZAEHLER {\"neu\": 1}\nMINUTEN_GESENDET 1.50\nPY_RC=0")
    faelle, z, m = L.vm_zeilen(aus)
    assert [f["k"] for f in faelle] == ["a1"] and z == {"neu": 1} and m == 1.5
    # nur Abweichungen MIT Kontext gehen zum Lektor (ausgeblendete nie)
    st = L.stapel(faelle * 3, max_stellen=2)
    assert [len(s) for s in st] == [2, 1] and st[0][0] == (1, 0, 0) and st[1][0] == (1, 2, 0)


def test_buch_satz_ohne_text_und_bericht():
    f = _vm_fall("a1", "20261214")
    s = L.buch_satz(f, {0: {"urteil": "sinnrelevant", "besser": "B"}}, 0.004, "x")
    assert "ka" not in __import__("json").dumps(s)          # kein Kontexttext im Buch
    assert [a["urteil"] for a in s["abw"]] == ["sinnrelevant", "nicht_geprueft"]
    vor = L.buch_satz(_vm_fall("b2", "20261123"), {}, 0.0, "x")
    t = L.bericht([s, vor], start="20261212")
    assert "14.12.2026: 1 Diktate" in t and "KI gefunden 1 (100 %)" in t
    assert "SUMME Mitlauf ab 12.12.2026: 1 Diktate" in t and "Vorlauf" in t
    assert "Fehlalarme 0" in t


def test_monat_lektor_usd():
    assert L.monat_lektor_usd([{"zeit": "2026-12-13T22:30", "lektor_usd": 0.5},
                               {"zeit": "2027-01-01T22:30", "lektor_usd": 9}], "2026-12") == 0.5


if __name__ == "__main__":
    fails = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print("OK  ", name)
            except AssertionError as e:
                fails += 1
                print("FAIL", name, e)
    print(f"\n{'OK' if not fails else f'{fails} FEHLER'}")
    sys.exit(1 if fails else 0)
