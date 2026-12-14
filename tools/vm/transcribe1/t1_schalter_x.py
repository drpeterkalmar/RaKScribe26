r"""Transcribe-1-Schalter auf X: (kaiscribe-transcribe1-umstellung-n1, 14.12.2026) – läuft auf der Automaten-VM als
rakauto mit X: (gestartet vom Hetzner über tools/transcribe1/schalter.py → tools/vm/x_lauf_hetzner.py).

  py -3.12 t1_schalter_x.py zeigen                         Schalter-Datei + Felder des Praxis-Schlüssels (nur Namen)
  py -3.12 t1_schalter_x.py schalter kp=transcribe1,rg=chirp   Schalter-Datei schreiben (Sicherung der alten)
  py -3.12 t1_schalter_x.py schluessel <temp-json>         Feld „transcribe1“ (Dienstkonto) in den Praxis-Schlüssel
                                                           (Sicherung vorher; die Temp-Datei wird immer gelöscht)
  py -3.12 t1_schalter_x.py protokoll [JJJJ-MM-TT]         [STT]-Zeilen des Tages aus rakscribe.log zählen (nur Zahlen)

Schalter-Datei X:\KaiScribe\Daten\spracherkennung.json: {"befunder": {"kp": "transcribe1", "rg": "chirp"}}. Die EXE
(ab dem Praxis-Fix 3.35.15 vom 14.12.) liest sie je Diktat (höchstens alle 30 s neu); fehlt sie → chirp_3.
Ausgabe: nie Schlüsselinhalt, nie Befund- oder Diktattext.
"""
import collections
import json
import os
import re
import shutil
import sys
import time

SCHALTER = r"X:\KaiScribe\Daten\spracherkennung.json"
PROGRAMM = r"X:\KaiScribe\Programm"
SCHLUESSEL = [os.path.join(PROGRAMM, "kaiscribe-praxis-key.json"), os.path.join(PROGRAMM, "rakscribe-praxis-key.json")]
ALT = r"X:\KaiScribe\_alt"
LOG = os.path.join(PROGRAMM, "rakscribe.log")
ERLAUBT = {"chirp", "transcribe1"}


def stempel():
    return time.strftime("%Y%m%d-%H%M%S")


def sichern(pfad):
    if os.path.exists(pfad):
        os.makedirs(ALT, exist_ok=True)
        ziel = os.path.join(ALT, os.path.basename(pfad) + ".vor-t1-" + stempel())
        shutil.copy2(pfad, ziel)
        return ziel
    return None


def schreiben(pfad, d):
    tmp = pfad + ".neu"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    with open(tmp, encoding="utf-8") as f:
        if json.load(f) != d:
            raise RuntimeError("Rücklesen ungleich")
    os.replace(tmp, pfad)


def zeigen():
    try:
        d = json.load(open(SCHALTER, encoding="utf-8-sig"))
        print("T1X_SCHALTER " + json.dumps(d, ensure_ascii=False))
    except FileNotFoundError:
        print("T1X_SCHALTER fehlt (= alle chirp)")
    except ValueError:
        print("T1X_SCHALTER unlesbar (= alle chirp)")
    for p in SCHLUESSEL:
        if os.path.exists(p):
            try:
                k = json.load(open(p, encoding="utf-8-sig"))
                t1 = k.get("transcribe1") if isinstance(k.get("transcribe1"), dict) else {}
                print("T1X_SCHLUESSEL %s felder=%s t1_projekt=%s t1_konto=%s" % (
                    os.path.basename(p), ",".join(sorted(k)), t1.get("project_id", "-"),
                    (t1.get("client_email", "-") or "-").split("@")[0]))
            except ValueError:
                print("T1X_SCHLUESSEL %s unlesbar" % os.path.basename(p))


def schalter(text):
    neu = {}
    for teil in text.split(","):
        k, _, v = teil.partition("=")
        k, v = k.strip().lower(), v.strip().lower()
        if not k or v not in ERLAUBT:
            raise SystemExit("T1X_FEHLER Wert %r (erlaubt: %s)" % (v, ", ".join(sorted(ERLAUBT))))
        neu[k] = v
    alt = {}
    try:
        alt = json.load(open(SCHALTER, encoding="utf-8-sig"))
    except (OSError, ValueError):
        pass
    d = dict(alt) if isinstance(alt, dict) else {}
    b = dict(d.get("befunder") or {})
    b.update(neu)
    d["befunder"] = b
    d["_info"] = ("Endtext-Spracherkennung je Befunder: transcribe1 | chirp. Fehlt die Datei → chirp. KaiScribe liest sie "
                  "je Diktat (alle 30 s). Geändert " + time.strftime("%d.%m.%Y %H:%M") + " (kaiscribe-transcribe1-umstellung).")
    s = sichern(SCHALTER)
    schreiben(SCHALTER, d)
    print("T1X_GESICHERT " + (os.path.basename(s) if s else "-"))
    zeigen()


def schluessel(tmp):
    try:
        sa = json.load(open(tmp, encoding="utf-8"))
    finally:
        try:
            os.remove(tmp)
        except OSError:
            pass
    if not (isinstance(sa, dict) and sa.get("private_key") and sa.get("project_id") == "rakscribe"):
        raise SystemExit("T1X_FEHLER Dienstkonto unvollständig oder nicht Praxis-Projekt")
    p = next((x for x in SCHLUESSEL if os.path.exists(x)), None)
    if not p:
        raise SystemExit("T1X_FEHLER Praxis-Schlüssel auf X: nicht gefunden")
    k = json.load(open(p, encoding="utf-8-sig"))
    vorher = {x: k[x] for x in k if x != "transcribe1"}
    s = sichern(p)
    k["transcribe1"] = sa
    schreiben(p, k)
    zurueck = json.load(open(p, encoding="utf-8"))
    ok = {x: zurueck[x] for x in zurueck if x != "transcribe1"} == vorher and zurueck["transcribe1"] == sa
    print("T1X_GESICHERT " + (os.path.basename(s) if s else "-"))
    print("T1X_SCHLUESSEL_OK " + ("ja" if ok else "NEIN"))
    zeigen()


def protokoll(tag=None):
    tag = tag or time.strftime("%Y-%m-%d")
    z = collections.Counter()
    gruende = collections.Counter()
    dauer = []
    pcs = collections.Counter()
    dateien = [x for x in [LOG] + ["%s.%d" % (LOG, i) for i in range(1, 6)] if os.path.exists(x)]
    if not dateien:
        print("T1X_LOG fehlt")
        return
    for pfad in dateien:            # protokoll.py rotiert 5 × 1 MB
      with open(pfad, encoding="utf-8", errors="replace") as f:
        for zeile in f:
            if tag not in zeile[:40]:
                continue
            if "[STT] transcribe1 ok" in zeile:
                z["t1_ok"] += 1
                m = re.search(r"Audio, ([\d.]+) s,", zeile)
                if m:
                    dauer.append(float(m.group(1)))
            elif "[STT] transcribe1→chirp Grund" in zeile:
                z["rueckfall"] += 1
                m = re.search(r"Grund (.+?) \(", zeile) or re.search(r"Grund (\S+)", zeile)
                gruende[re.sub(r"\d{5,}", "#", m.group(1))[:30] if m else "?"] += 1
            elif "[INIT] Endtext-Spracherkennung" in zeile:
                z["start_mit_schalter"] += 1
            elif "[CHIRP3] Volltranskription" in zeile:
                z["volltranskription"] += 1
    d = dict(z)
    if dauer:
        d["t1_dauer_mittel_s"] = round(sum(dauer) / len(dauer), 1)
        d["t1_dauer_max_s"] = max(dauer)
    d["gruende"] = dict(gruende)
    print("T1X_PROTOKOLL " + tag + " " + json.dumps(d, ensure_ascii=False))


def main(a):
    if not a or a[0] == "zeigen":
        zeigen()
    elif a[0] == "schalter":
        schalter(a[1])
    elif a[0] == "schluessel":
        schluessel(a[1])
    elif a[0] == "protokoll":
        protokoll(a[1] if len(a) > 1 else None)
    print("T1X_OK")


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except SystemExit as e:
        print(str(e))
        sys.exit(1)
    except Exception as e:  # noqa: BLE001
        print("T1X_FEHLER " + type(e).__name__ + " " + re.sub(r"\d{5,}", "#", str(e)[:200]))
        sys.exit(1)
