"""Beispielfälle „kommt aus der Vidierliste“ für die Übung (kaiscribe-nachdiktat-vidierliste-n1, Georg Riegler 29.12.2026).

Legt EINEN eigenen Übungstag mit fünf erfundenen Befunden an (Soll-Fälle ND-…, tests/regel_register/soll_faelle.json): einen Satz
ersetzen, einen Satz dazu, einen Satz streichen, Befund neu, vergessene Untersuchung. Der Text steht in roh.json („bestand“), wird
nie überschrieben und lässt sich beliebig oft neu öffnen. Vorhandene Tage werden nie angefasst (Abbruch, außer der Tag trägt die
Marke dieses Werkzeugs).
Aufruf (Mac): python3 tools/uebung/nachdiktat_beispiele.py --ziel <Ordner> --tag JJJJMMTT   → <Ordner>/daten/<tag>/…, danach auf die
VM kopieren; das Gerüst rechnet dort geruest.py je Version aus roh.json neu."""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import soll_faelle as S  # noqa: E402

MARKE = "nachdiktat_beispiele.txt"
FAELLE = (("ND-ERSETZEN", "einen Satz ersetzen"), ("ND-SATZ-DAZU", "einen Satz dazu diktieren"), ("ND-STREICHEN", "einen Satz streichen"),
          ("ND-NEU", "„Befund neu“ sagen"), ("ND-VERGESSEN", "vergessene Untersuchung nachholen"))


def bauen(ziel, tag, quelle=None):
    """→ {RH-Kennung: Übung}. Wirft FileExistsError, wenn der Tag schon anderen Inhalt hat."""
    ordner = os.path.join(ziel, "daten", tag)
    if os.path.isdir(ordner) and os.listdir(ordner) and not os.path.isfile(os.path.join(ordner, MARKE)):
        raise FileExistsError(f"Tag {tag} hat schon Fälle – nichts geändert")
    soll = {f["id"]: f for f in S.faelle_lesen()}
    faelle = [dict(soll[i], vidierliste=t) for i, t in FAELLE]
    ids = S.basis_bauen(ziel, quelle, faelle, tag)
    with open(os.path.join(ordner, MARKE), "w", encoding="utf-8") as f:
        f.write("Erfundene Beispielfälle, angelegt von nachdiktat_beispiele.py\n")
    return {ids[i]: t for i, t in FAELLE}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--ziel", required=True)
    p.add_argument("--tag", required=True)
    p.add_argument("--quelle")
    a = p.parse_args()
    for rh, t in bauen(a.ziel, a.tag, a.quelle).items():
        print(rh, t)


if __name__ == "__main__":
    main()
