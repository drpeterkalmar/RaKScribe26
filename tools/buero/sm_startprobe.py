"""SM-Startprobe (ordifrei-0508-kaiscribe-699, Kanban #699): protokolliert CASSpeechMagic-Prozesse und die sichtbaren
Diktatfenster „CASOnline Diktat … User: <kz>“ in kurzem Takt – NUR LESEN (Toolhelp, Befehlszeile, Fenstertitel).

Zweck: belegen, wie lange der kurze Startprozess beim residenten CASSpeechMagic lebt und ob beim Wechsel von einem offenen
Diktat direkt ins nächste (Live 04.12.: „Diktatnummer unklar“ immer 0–1 s nach „Diktat geschlossen“) überhaupt ein
Startprozess mit -d/-n entsteht.

Aufruf (Büro-PC, Quelle von RaKScribe26 entpackt):
  py -3.12 tools\\buero\\sm_startprobe.py <ausgabe.txt> <sekunden> [--takt 0.01]
Ausgabe je Zeile: <Unix-Zeit> START/ENDE/FENSTER/FENSTER_ZU … – PatId (-p) und der Teil des Titels zwischen „Diktat -“ und
„User:“ sind maskiert. Am Ende eine Zusammenfassung (Lebensdauer je Startprozess in ms, Fensterwechsel).
"""
import argparse
import os
import re
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "source_code"))
import sm_einfuegen as M  # noqa: E402


def maske_cmd(s):
    s = re.sub(r"(-p\s+)\"?[^\s\"]+\"?", r"\1<PAT>", str(s or ""), flags=re.I)
    return s[-200:]


def maske_titel(t):
    return re.sub(r"(Diktat\s*-).*?(User:)", r"\1 *** \2", str(t or ""), flags=re.I)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("ausgabe")
    ap.add_argument("sekunden", type=float)
    ap.add_argument("--takt", type=float, default=0.01)
    a = ap.parse_args(argv)
    w = M.Win32()
    erst = {}          # pid → (erstellt, gesehen, cmd)
    weg = {}           # pid → Ende gesehen
    fenster = {}       # hwnd → (pid, titel)
    n = 0
    ende = time.time() + a.sekunden
    with open(a.ausgabe, "a", encoding="utf-8") as out:
        def schreib(z):
            out.write(z + "\n")
            out.flush()
        schreib(f"{time.time():.3f} PROBE start takt={a.takt} sekunden={a.sekunden}")
        while time.time() < ende:
            t = time.time()
            pids = set(w.sm_pids())
            for p in pids - set(erst):
                info = w.prozess_info(p)
                erst[p] = (info[0] if info else None, t, info[1] if info else "")
                k = M.kommandozeile(info[1]) if info else None
                schreib(f"{t:.3f} START pid={p} erstellt={erst[p][0] if erst[p][0] else 0:.3f} "
                        f"nr={k['nr'] if k else '-'} kz={k['benutzer'] if k else '-'} cmd={maske_cmd(erst[p][2])}")
            for p in [p for p in erst if p not in pids and p not in weg]:
                weg[p] = t
                e = erst[p][0] or erst[p][1]
                schreib(f"{t:.3f} ENDE pid={p} lebte_ms={(t - e) * 1000:.0f}")
            n += 1
            if n % 5 == 0:                       # Fenster alle ~50 ms (SendMessageTimeout kann kurz warten)
                jetzt = {}
                for h, p, titel in w.fenster():
                    if M.diktat_titel(titel):
                        jetzt[h] = (p, titel)
                for h, (p, titel) in jetzt.items():
                    if fenster.get(h) != (p, titel):
                        schreib(f"{time.time():.3f} FENSTER hwnd={h} pid={p} titel={maske_titel(titel)}"
                                f"{' (Titelwechsel)' if h in fenster else ''}")
                for h in [h for h in fenster if h not in jetzt]:
                    schreib(f"{time.time():.3f} FENSTER_ZU hwnd={h}")
                fenster = jetzt
            time.sleep(a.takt)
        schreib(f"{time.time():.3f} PROBE ende")
        for p, (e, g, cmd) in sorted(erst.items(), key=lambda x: x[1][1]):
            k = M.kommandozeile(cmd)
            leb = f"{(weg[p] - (e or g)) * 1000:.0f} ms" if p in weg else "lebt noch"
            schreib(f"ZUSAMMENFASSUNG pid={p} nr={k['nr'] if k else '-'} lebte={leb}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
