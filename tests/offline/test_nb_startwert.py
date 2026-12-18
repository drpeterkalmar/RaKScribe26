"""kaiscribe-tausch-1812-frueh: RaKScribeApp braucht einen Startwert für _nb (Klassen-Attribut None).

Windows-UI-Test 3.35.55 war in allen Fällen rot: Selbsttest-Zustand → _nb_selbsttest → _druck_zustand → _druck_an las
self._nb vor dem ersten CAS-Fall; Tk.__getattr__ meldet dann „'_tkinter.tkapp' object has no attribute '_nb'“. Dasselbe
hätte den Notausgang „Alte Ansicht“ vor dem ersten Fall getroffen.
"""
import ast
import os
import sys

QUELLE = os.path.join(os.path.dirname(__file__), "..", "..", "source_code", "RaKScribe.py")


def _klasse():
    baum = ast.parse(open(QUELLE, encoding="utf-8").read())
    return next(n for n in baum.body if isinstance(n, ast.ClassDef) and n.name == "RaKScribeApp")


def test_nb_klassen_startwert_none():
    k = _klasse()
    werte = [n for n in k.body if isinstance(n, ast.Assign)
             and any(isinstance(t, ast.Name) and t.id == "_nb" for t in n.targets)]
    assert werte, "RaKScribeApp._nb fehlt als Klassen-Attribut"
    assert isinstance(werte[0].value, ast.Constant) and werte[0].value.value is None


def test_druck_an_ohne_fall_false():
    """_druck_an wie in der Klasse, auf einem Objekt ohne Fall: False statt AttributeError."""
    k = _klasse()
    fn = next(n for n in k.body if isinstance(n, ast.FunctionDef) and n.name == "_druck_an")
    mod = ast.Module(body=[ast.ClassDef(name="A", bases=[], keywords=[], body=[ast.Assign(
        targets=[ast.Name(id="_nb", ctx=ast.Store())], value=ast.Constant(value=None), lineno=1), fn],
        decorator_list=[], type_params=[])] if sys.version_info >= (3, 12) else [], type_ignores=[])
    if not mod.body:
        return
    ast.fix_missing_locations(mod)
    ns = {}
    exec(compile(mod, "druck_an", "exec"), ns)
    assert ns["A"]()._druck_an() is False


if __name__ == "__main__":
    test_nb_klassen_startwert_none()
    test_druck_an_ohne_fall_false()
    print("OK test_nb_startwert 2/2")
