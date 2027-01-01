"""Erfundener Merkmal-Katalog für die BI-RADS-Auswahl (test_birads_auswahl, Ordi-Gates). Die echten Listen sind geschützt
und liegen nur am Übungsserver bzw. auf X: – nie im Repo, auch nicht in Tests."""


def wert(i, text=None, **k):
    return {"id": i, "text": text or i, **(k or {"adj": i})}


FORM = {"id": "form", "name": "Form", "haupt": True, "werte": [wert("wolkig", adj="wolkig", syn=["wölkchenartig"]), wert("kantig")]}
RAND = {"id": "rand", "name": "Rand", "haupt": True, "werte": [wert("zackig", adj="zackig umrandet"), wert("weich", adj="weich umrandet", syn=["zart umrandet"])]}
FARBE = {"id": "farbe", "name": "Farbe", "haupt": True, "werte": [wert("blau"), wert("gruen", "grün", adj="grün")]}
LAGE = {"id": "lage", "name": "Lage", "haupt": True, "werte": [wert("quer", nach="quer zur Haut liegend", syn=["quer zur Haut"]), wert("nquer", nach="nicht quer zur Haut liegend", syn=["nicht quer zur Haut"])]}
SAUM = {"id": "saum", "name": "Saum", "haupt": True, "werte": [wert("glitzer", mit="glitzerndem Saum", syn=["Glitzersaum"]), wert("ohne", nach="ohne Saum"), wert("matt", mit="mattem Saum")]}
DAZU = {"id": "dazu", "name": "Dazu", "mehrfach": True, "werte": [wert("punkte", mit="Pünktchen"), wert("falten", mit="Faltenwurf"), wert("kalk", mit="Verkalkungen", syn=["Mikroverkalkungen"])]}
KORN = {"id": "korn", "name": "Korn", "haupt": True, "statt": ["harmlos"], "werte": [wert("krümelig"), wert("fädig")]}
HARMLOS = {"id": "harmlos", "name": "Harmlos", "haupt": True, "mehrfach": True, "statt": ["korn"], "werte": [
    wert("staub", nach="im Sinne von Staubverkalkungen", syn=["Staubverkalkungen"], nomen=["Staubverkalkungen"]), wert("perlig")]}
GRUPPE = {"id": "gruppe", "name": "Gruppe", "haupt": True, "werte": [wert("verstreut"), wert("gereiht")]}
KAT = {"version": 1, "sono": {"herd": {"name": "Herd", "merkmale": [FORM, LAGE, RAND, FARBE, SAUM, DAZU]},
                              "nonmass": {"name": "x", "merkmale": [GRUPPE]}},
       "mammo": {"herd": {"name": "Herd", "merkmale": [FORM, RAND, DAZU]}, "kalk": {"name": "Kalk", "merkmale": [KORN, GRUPPE, HARMLOS]},
                 "asymmetrie": {"name": "A", "merkmale": [{"id": "art", "name": "Art", "haupt": True, "werte": [wert("schief")]}]},
                 "architektur": {"name": "S", "merkmale": [dict(DAZU, haupt=True)]}}}
