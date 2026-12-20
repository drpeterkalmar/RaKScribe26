"""Regel rh9-einheit-mm (Georg Riegler 20.12.2026 17:57: „Regeln passen. Wichtig dass im Befund dann immer entweder mm
oder cm stehen.“) – kaiscribe-regeln-festschreiben-2012-n1. mm und cm gemischt → alles mm; sonst unverändert."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "source_code"))
import befund_regeln as br  # noqa: E402
import normalgeruest as ng  # noqa: E402

FAELLE = [
    # RH17
    ("Zyste 14 mm, zweite 1,1 cm.", "Zyste 14 mm, zweite 11 mm."),
    ("Herd 2,35 cm, Lymphknoten 4 mm.", "Herd 23,5 mm, Lymphknoten 4 mm."),
    ("Läsion 1,2 x 0,8 cm, daneben 5 mm.", "Läsion 12 x 8 mm, daneben 5 mm."),
    ("zwischen 1 und 2 cm, 3 mm", "zwischen 10 und 20 mm, 3 mm"),
    ("Zysten 3 und 2 cm, 4 mm", "Zysten 30 und 20 mm, 4 mm"),
    ("0,5 cm neben 7 mm", "5 mm neben 7 mm"),
    ("1,25 cm, 2,0 mm", "12,5 mm, 2,0 mm"),
    # nur eine Einheit → unverändert
    ("Nur 2,35 cm und 3 cm.", None),
    ("Nur 4 mm und 5,5 mm.", None),
    # keine Längeneinheit
    ("Vmax 45 cm/s, Plaque 5 mm.", None),
    ("Fläche 3 cm², 120 mmHg, 120 mm Hg, 4 mm, 20 ml, 30 ccm, 30°, 5 %, 1,2 m/s", None),
    ("Volumen 12 cm³, 3 cm2 neben 5 mm", None),
    ("", None),
]


def test_faelle():
    for ein, soll in FAELLE:
        neu, n = br.einheiten_angleichen(ein)
        assert neu == (ein if soll is None else soll), (ein, neu)
        assert (n > 0) == (soll is not None), (ein, n)
        assert not br.einheiten_gemischt(neu), neu


def test_gate():
    assert br.einheiten_gemischt("14 mm und 1,1 cm")
    assert not br.einheiten_gemischt("45 cm/s und 5 mm")
    assert not br.einheiten_gemischt("1,1 cm und 2 cm")


def test_schlussschritt_rg_kp():
    for k in ("rg", "kp"):
        t, _h = ng.normalsatz_abgleich("## Befund\nZyste 14 mm, zweite 1,1 cm.", k)
        assert "11 mm" in t and "cm" not in t, (k, t)
    t, _h = ng.normalsatz_abgleich("## Befund\nZyste 14 mm, zweite 1,1 cm.", "xx")
    assert "1,1 cm" in t


if __name__ == "__main__":
    test_faelle()
    test_gate()
    test_schlussschritt_rg_kp()
    print("ok")
