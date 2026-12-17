"""SM-Fehler-Melder – Leseteil auf der Automaten-VM (rakauto mit X:, nur lesen). sm-runtimeerror-rg-n1 (17.12.2026).

Aufruf vom Hetzner über tools/vm/x_lauf_hetzner.py (verbindet X: nur für diese Sitzung):
  py -3.12 -X utf8 sm_fehler_melder_vm.py [--tag JJJJMMTT]
Liest nur die Kopfzeilen der Fehler-Dateien des SM-Wächters (X:\\KaiScribe\\Programm\\fehler\\<PC>.log + .1, seit 3.35.40):
  === 2026-12-17 13:08:18 · RAKCLIENT04/plaza · 3.35.40 · pid 2520 · Fehler in Folge 3 · RuntimeError ===
Ausgabe: genau eine Zeile „SMFEHLER_JSON {…}“ – je Kopf nur PC, Benutzer, Version, Uhrzeit, Folge, Fehlertyp. Nie Meldung,
Traceback, Diktatnummer oder Text.
"""
import argparse
import datetime as dt
import glob
import json
import os
import re

ORDNER = r"X:\KaiScribe\Programm\fehler"
KOPF = re.compile(r"^=== (?P<tag>\d{4}-\d\d-\d\d) (?P<zeit>\d\d:\d\d:\d\d) · (?P<host>[A-Za-z0-9_-]{1,40})/"
                  r"(?P<benutzer>[A-Za-z0-9_.-]{1,40}) · (?P<ver>[0-9A-Za-z._-]{1,20}) · pid \d+ · Fehler in Folge "
                  r"(?P<folge>\d{1,6}) · (?P<art>[A-Za-z_][A-Za-z0-9_]{0,60}) ===$")


def koepfe(ordner, tag_iso):
    aus = []
    for p in sorted(glob.glob(os.path.join(ordner, "*.log")) + glob.glob(os.path.join(ordner, "*.log.1"))):
        try:
            with open(p, encoding="utf-8", errors="replace") as f:
                for z in f:
                    if not z.startswith("=== "):
                        continue
                    m = KOPF.match(z.rstrip("\r\n"))
                    if m and m.group("tag") == tag_iso:
                        aus.append({"host": m.group("host").upper(), "benutzer": m.group("benutzer"),
                                    "version": m.group("ver"), "zeit": m.group("zeit"), "folge": int(m.group("folge")),
                                    "art": m.group("art")})
        except OSError:
            continue
    aus.sort(key=lambda k: (k["host"], k["zeit"]))
    return aus


def main(argv=None):
    a = argparse.ArgumentParser()
    a.add_argument("--tag", default=dt.date.today().strftime("%Y%m%d"))
    a.add_argument("--ordner", default=ORDNER)
    x = a.parse_args(argv)
    tag = dt.datetime.strptime(x.tag, "%Y%m%d").date().isoformat()
    print("SMFEHLER_JSON " + json.dumps({"tag": tag, "ordner_da": os.path.isdir(x.ordner),
                                         "koepfe": koepfe(x.ordner, tag)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
