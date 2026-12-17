"""#834 (Cron dca0d148f07b „KaiScribe-Übung auffrischen“, 17.12.2026): Paritäts-Gate ROT mit „oeffnen_abweichend=1“, aber die
Zeile mit dem Fall (RH102/rg) fehlte in der Cron-Ausgabe. Die Cron-Ausgabe behält nur das ENDE; davor standen ~90 Lücken-
Hinweise, und je Block wurde nach 40 Zeilen abgeschnitten.

SYNTHETISCH (keine Praxisdaten). Geprüft:
  - paritaet.py: Abweichung/fehlt/Fehler je Block ZUERST und UNGEKÜRZT (auch > 40), Lücken danach; am Ende ein vollständiger
    „PARITAET GRUND“-Block direkt vor „PARITAET GESAMT“; Wort-Unterschiede (--zeige) zählen nicht als Abweichung.
  - vm_uebung.paritaet_zeilen (Mac, zeigt die VM-Ausgabe im Cron): Lücken-Hinweise nach vorn, GRUND-Block vor GESAMT – auch
    für ein älteres eingespieltes Gate ohne eigenen GRUND-Block; die Ursache steht in den letzten 2000 Zeichen.
Aufruf: python3 tests/offline/test_uebung_paritaet_ausgabe.py
"""
import contextlib
import io
import json
import os
import pathlib
import sys
import tempfile
import types

ROOT = pathlib.Path(__file__).resolve().parents[2]
UE = ROOT / "tools" / "uebung"
sys.path.insert(0, str(UE))
fails = 0


def check(name, ok, info=""):
    global fails
    print(("OK   " if ok else "FAIL ") + name + ("" if ok else f"\n     {str(info)[:1500]}"))
    fails += 0 if ok else 1


# ── vm_uebung.paritaet_zeilen (Mac-Seite; abholer_vm gibt es nur am Mac → Attrappe) ──
sys.modules.setdefault("abholer_vm", types.ModuleType("abholer_vm"))
import vm_uebung as V  # noqa: E402

TAG = "20261214"
alt = ([f"PARITAET OEFFNEN {TAG} faelle=300 gleich=299 abweichend=1 luecken=0 fehlt=0",
        "PARITAET   oeffnen: RH102/rg: Text",
        f"PARITAET {TAG} faelle=150 gleich=150 abweichend=0 luecken=27 alt=0 fehler=0"]
       + [f"PARITAET   luecken: RH{i}: b\x1abeckenuebersicht_stehend" for i in range(100, 127)]
       + [f"PARITAET OEFFNEN 20261123 faelle=348 gleich=348 abweichend=0 luecken=0 fehlt=0",
          "PARITAET 20261123 faelle=174 gleich=174 abweichend=0 luecken=70 alt=0 fehler=0"]
       + [f"PARITAET   luecken: RH{i}: hueftgelenk_in_2_ebenen" for i in range(1, 71)]
       + ["PARITAET GERUEST faelle=3 gleich=3 abweichend=0 fehler=0", "PARITAET SOLL faelle=56 gruen=56 rot=[]",
          'PARITAET OHNE_VORLAGE {"usob": 12}',
          'PARITAET GESAMT {"tage": 9, "oeffnen_abweichend": 1, "luecken": 97} ROT', "PY_RC=1",
          "irgendwas 123456789012 anderes"])
z = V.paritaet_zeilen("\n".join(alt))
txt = "\n".join(z)
i_ges = next(i for i, x in enumerate(z) if x.startswith("PARITAET GESAMT"))
check("altes Gate (ohne GRUND): GRUND-Block direkt vor GESAMT mit RH102/rg",
      z[i_ges - 2].startswith("PARITAET GRUND 1") and z[i_ges - 1] == "PARITAET   grund: oeffnen: RH102/rg: Text", z[i_ges - 3:i_ges + 1])
check("altes Gate: Ursache steht in den letzten 2000 Zeichen (Cron behält nur das Ende)", "RH102/rg" in txt[-2000:], txt[-2000:])
check("Lücken-Hinweise stehen vor allem anderen", all(x.startswith("PARITAET   luecken:") for x in z[:97]) and
      not any(x.startswith("PARITAET   luecken:") for x in z[97:]), z[95:100])
check("nichts gekürzt: alle 97 Lücken + alle Zähler-Zeilen + PY_RC da",
      sum(x.startswith("PARITAET   luecken:") for x in z) == 97 and "PY_RC=1" in z and len(z) == len(alt) - 1 + 2, len(z))
check("Fremdzeilen weg, lange Nummern maskiert", "irgendwas" not in txt and "123456789012" not in txt)

neu = ["PARITAET   oeffnen: RH102/rg: Text", "PARITAET   oeffnen-luecke: RH5/rg: 2 Untersuchung(en), Übung zeigt 1 Abschnitt(e)",
       "PARITAET GRUND 2 (Abweichung/fehlt/Fehler, ungekürzt):", "PARITAET   grund: oeffnen 20261214 RH102/rg: Text",
       "PARITAET   grund: oeffnen-luecke 20261214 RH5/rg: 2 Untersuchung(en), Übung zeigt 1 Abschnitt(e)",
       'PARITAET GESAMT {} ROT']
z = V.paritaet_zeilen("\n".join(neu))
check("neues Gate mit eigenem GRUND-Block: kein zweiter Block", sum(x.startswith("PARITAET GRUND") for x in z) == 1, z)
check("Öffnen-Lücke zählt als Lücken-Zeile (vorn), GRUND bleibt vor GESAMT",
      z[0].startswith("PARITAET   oeffnen-luecke") and z[-2].startswith("PARITAET   grund: oeffnen-luecke"), z)
z = V.paritaet_zeilen("PARITAET X 1\nPARITAET GESAMT {} GRUEN\nPY_RC=0")
check("GRÜN: „PARITAET GRUND keiner“ vor GESAMT", z == ["PARITAET X 1", "PARITAET GRUND keiner", "PARITAET GESAMT {} GRUEN",
                                                         "PY_RC=0"], z)

# ── paritaet.main: Reihenfolge, ungekürzt, GRUND-Block (Prüfwege durch Attrappen ersetzt) ──
import paritaet as P  # noqa: E402
import uebung_kern as K  # noqa: E402

sys.modules["geruest"] = types.SimpleNamespace(Ks=lambda q: object())
sys.modules["soll_faelle"] = types.SimpleNamespace(SOLL="/gibt/es/nicht.json")
ab = [f"RH{i}/rg: Text" for i in range(1, 46)]                       # 45 > 40: früher abgeschnitten
P.oeffnen_pruefen = lambda *a, **k: {"faelle": 300, "gleich": 255, "abweichend": list(ab), "fehlt": ["geruest/prog.json fehlt"],
                                     "luecken": [f"RH{i}/rg: 2 Untersuchung(en), Übung zeigt 1 Abschnitt(e)" for i in range(50)],
                                     "zeige": ["RH1/rg: [-a-|+b+] @3"]}
P.tag_pruefen = lambda *a, **k: {"tag": TAG, "faelle": 150, "gleich": 149, "abweichend": ["RH77: Text"],
                                 "luecken": [f"RH{i}: x→y" for i in range(60)], "ohne_vorlage": {}, "alt": [],
                                 "fehler": ["RH78: KeyError: 'x' @ a.py:1"]}
P.geruest_pruefen = lambda q: None
with tempfile.TemporaryDirectory() as td:
    os.makedirs(os.path.join(td, "daten", TAG))
    with open(os.path.join(td, "daten", TAG, "roh.json"), "w", encoding="utf-8") as f:
        json.dump({"faelle": []}, f)
    K.tage = lambda _d: [TAG]
    sys.argv = ["paritaet.py", "--basis", td, "--quelle", td]
    buf, rc = io.StringIO(), None
    with contextlib.redirect_stdout(buf):
        try:
            P.main()
        except SystemExit as ex:
            rc = ex.code
out = buf.getvalue().splitlines()
pos = {x: i for i, x in reversed(list(enumerate(out)))}


def erste(prefix):
    return next((i for i, x in enumerate(out) if x.startswith(prefix)), 10 ** 6)


check("main: rc 1 (ROT)", rc == 1, rc)
check("main: alle 45 Öffnen-Abweichungen + fehlt ausgegeben (kein 40er-Schnitt)",
      sum(x.startswith("PARITAET   oeffnen: RH") for x in out) == 45
      and "PARITAET   oeffnen: geruest/prog.json fehlt" in out, len(out))
check("main: Öffnen-Abweichung/fehlt VOR den Öffnen-Lücken, Wort-Unterschied eigene Zeile",
      erste("PARITAET   oeffnen: ") < erste("PARITAET   oeffnen-zeige: ") < erste("PARITAET   oeffnen-luecke: "))
check("main: Diktat-Abweichung + Fehler VOR den Lücken", erste("PARITAET   abweichend: RH77") < erste("PARITAET   luecken: ")
      and erste("PARITAET   fehler: RH78") < erste("PARITAET   luecken: "))
check("main: Zähler „abweichend“ ohne Wort-Unterschied-Zeilen (45 + 1 fehlt)",
      any(f"abweichend={45}" in x for x in out if x.startswith("PARITAET OEFFNEN")) and '"oeffnen_abweichend": 46' in out[-1],
      [x for x in out if x.startswith(("PARITAET OEFFNEN", "PARITAET GESAMT"))])
g = erste("PARITAET GRUND")
gr = [x for x in out[g + 1:] if x.startswith("PARITAET   grund: ")]
check("main: GRUND-Block direkt vor GESAMT, vollständig (45 + fehlt + 50 Öffnen-Lücken (rot) + Abweichung + Fehler)",
      out[-1].startswith("PARITAET GESAMT") and len(gr) == 45 + 1 + 50 + 2 and g + 1 + len(gr) == len(out) - 1
      and out[g - 1].startswith("PARITAET OHNE_VORLAGE"), (g, len(gr), len(out), out[g - 1:g + 1]))
check("main: Diktat-Lücken (nur Hinweis) NICHT im GRUND-Block", not any("x→y" in x for x in gr))
check("main: Ursache in den letzten 2000 Zeichen", "RH77: Text" in "\n".join(out)[-2000:]
      or "RH78" in "\n".join(out)[-2000:], "\n".join(out)[-600:])
check("grund_block leer → „PARITAET GRUND keiner“", P.grund_block([]) == "PARITAET GRUND keiner")

print("\nOK" if not fails else f"\n{fails} FEHLER")
sys.exit(1 if fails else 0)
