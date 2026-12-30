#!/usr/bin/env python3
"""Tägliche Auffrischung der Wortlautliste für die Ordi-EXE (VM-Aufgabe „RaK KaiScribe Wortlautliste“, 06:40, nach dem Nachtlernen 04:00).

Liegt auf der VM neben einer Kopie von befund_texte_export.py in C:\\RaK\\kaiscribe_wortliste (nicht in prog: das Einspielen spiegelt
prog neu) und rechnet mit dem jeweils eingespielten Übungs-Programm. Schreibt, liest gegen (--pruefen), eine Zeile ins Protokoll
(nur Zahlen). Exit = Exit des Schreibers bzw. des Gegenlesens; 3 = Liste geschrumpft, alte bleibt."""
import contextlib
import datetime
import io
import os
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
BASIS = r"C:\RaK\kaiscribe_uebung"
ZIEL = r"X:\KaiScribe\Daten\befund_texte_rg.json"


def lauf(basis=BASIS, ziel=ZIEL, arzt="rg", versuche=5, pause=20):
    prog = os.path.join(basis, "prog")
    sys.path[:0] = [HIER, prog, os.path.join(prog, "ks")]
    import befund_texte_export as E
    arg = ["--basis", basis, "--arzt", arzt, "--ziel", ziel]
    zeilen, rc = [], 9
    for i in range(versuche):
        aus = io.StringIO()
        try:
            with contextlib.redirect_stdout(aus):
                rc = E.main(arg) or E.main(arg + ["--pruefen"])
        except Exception as e:  # noqa: BLE001 – z. B. Ziel gerade offen oder X: noch nicht da
            rc = 9
            aus.write(f"{type(e).__name__}")
        zeilen = aus.getvalue().split("\n")
        if rc in (0, 2, 3) or i == versuche - 1:
            break
        time.sleep(pause)
    return rc, " | ".join(z for z in zeilen if z)


if __name__ == "__main__":
    rc, text = lauf()
    zeile = f"{datetime.datetime.now():%Y-%m-%d %H:%M:%S} rc={rc} {text}"
    with open(os.path.join(HIER, "lauf.log"), "a", encoding="utf-8") as f:
        f.write(zeile + "\n")
    if sys.stdout:
        print(zeile)
    sys.exit(rc)
