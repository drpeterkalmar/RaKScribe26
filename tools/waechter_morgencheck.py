#!/usr/bin/env python3
"""Morgen-Check SM-Wächter (kaiscribe-autostart-ueberall-n1, Georg 02.12.2026: „es soll immer überall alles laufen, wenn
wir in der Früh starten“). No-agent-Skript am Hetzner (crontab Mo–Fr 07:45 + 08:15), kein Agent, kein Büro-PC.

  python3 tools/waechter_morgencheck.py [--senden] [--jetzt 2026-12-03T07:45] [--vm-datei aus.txt]

Ablauf:
  1. Ordi-Tag? Sa/So und Tage aus dem Ordi-Kalender (ORDIFREI … ZU=… in ~/.hermes/work/ordifreie_tage/*/ergebnis.md)
     → still, Exit 0.
  2. Leseteil auf der Automaten-VM (tools/vm/waechter_morgencheck_vm.py über tools/vm/x_lauf_hetzner.py, nur lesen).
  3. Jeder PC mit Anmeldung/Nutzung seit 06:00 (Wächter-Starter, Brücke, KaiScribe-Befund, rakscribe.log) braucht ein
     frisches Lebenszeichen (≤ FRISCH_S, Zustand „laeuft“) irgendeines Benutzers an diesem PC.
  4. Fehlt es → EINE kurze Meldung in „RaK Senf“ (Ziel = SENF_GRUPPE aus ~/cj/work/opus-senf/einstellungen.conf, wie die
     übrigen Senf-Meldungen): „Senf-Programm läuft nicht auf <PC> – bitte KaiScribe.exe einmal starten“. Je PC und Tag
     höchstens einmal (Zustand in ZUSTAND). Alles grün = still.
  Solange es noch gar kein Lebenszeichen gibt (EXE ohne Lebenszeichen noch live) → still („noch nicht live“).
Selbstheilung: keine – ein Prozess in der Sitzung eines anderen PCs lässt sich ohne Admin-Fernzugriff nicht sicher
starten (Admin-Freigaben der Befund-PCs sind zu). Darum nur die Meldung; der Wächter-Starter selbst startet bis zu 3× neu.
Zusatz ordi-fehlerliste-0712 (07.12.2026): Titel-Regression der VM (titel_regression/daten/nacht_status.json,
  nur Zähler/Fall-Kennungen) – neu rote Fälle, Nachtlauf ohne Live-Stand oder älter als 26 h → EINE Kanban-Karte (tun,
  betrieb) je Tag, nie eine Meldung an Peter/Senf. Fehler dabei stören den SM-Wächter-Check nie.
Zusatz kaiscribe-arzt-pc-selbstupdate-n1 (12.12.2026): Brücken-Stand je Arzt-PC. RaK-Start 1.9 zieht die KaiScribe-Brücke
  beim CAS-Start selbst nach (Zeile „kaiscribe=…“ im RaK-Start-Protokoll, Probestart schreibt „[start] v…“ ins
  bruecke_<PC>.log). Hier nur: hinkt ein PC nach, warum? Technik (gesperrt/zurück/Fehler/X: fehlt) → EINE Kanban-Karte
  (tun, betrieb) je PC und Tag, Hermes behebt still. Handgriff vor Ort nötig (Brücke heute benutzt, aber alt, und CAS
  heute nicht neu gestartet) → EINE Senf-Meldung je PC und Tag „bitte CAS einmal neu öffnen“. Vor RaK-Start 1.9 still.
Exit: 0 = gelaufen (auch mit Meldung/still), 3 = VM nicht lesbar (keine Meldung), 4 = Meldung nicht zugestellt.
Ausgabe/Log: nur PC-Namen, Zähler, Uhrzeiten – nie Namen, Nummern oder Senf-Inhalte.
"""
import argparse
import datetime as dt
import glob
import json
import os
import re
import subprocess
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.expanduser("~")
WORK = os.environ.get("MORGENCHECK_WORK", os.path.join(HOME, "cj", "work", "kaiscribe-morgencheck"))
ZUSTAND = os.path.join(WORK, "zustand.json")
LOG = os.path.join(WORK, "lauf.log")
ORDIFREI_GLOB = os.path.join(HOME, ".hermes", "work", "ordifreie_tage", "*", "ergebnis.md")
SENF_EINSTELLUNGEN = os.path.join(HOME, "cj", "work", "opus-senf", "einstellungen.conf")
HERMES = os.path.join(HOME, ".local", "bin", "hermes")
VM_SKRIPT = r"C:\RaK\einrichtung\frogdiag\waechter_morgencheck_vm.py"
FRISCH_S = 10 * 60          # Lebenszeichen jede Minute → 10 min Spielraum (Uhren, X: kurz weg)
LIVE_TAGE = 7               # irgendein Lebenszeichen in den letzten 7 Tagen = Funktion ist live
AB = "06:00"
NAME = re.compile(r"^[A-Za-z0-9_-]{1,40}$")
ZU_ZEILE = re.compile(r"ORDIFREI=\S*\s+ZU=([0-9,\- ]+)")


def log(text, jetzt=None):
    os.makedirs(WORK, exist_ok=True)
    t = (jetzt or dt.datetime.now()).strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(f"{t} {text}\n")
    print(text)


def ordifreie_tage(muster=ORDIFREI_GLOB):
    """Alle ZU=-Tage aus den monatlichen Ordi-Kalender-Antworten (letzte Zeile je Datei gewinnt nicht – alle zählen)."""
    tage = set()
    for p in sorted(glob.glob(muster)):
        try:
            text = open(p, encoding="utf-8", errors="replace").read()
        except OSError:
            continue
        for m in ZU_ZEILE.finditer(text):
            for t in m.group(1).replace(" ", "").split(","):
                try:
                    tage.add(dt.date.fromisoformat(t))
                except ValueError:
                    pass
    return tage


def ordi_tag(tag, frei):
    """→ (ja/nein, Grund)."""
    if tag.weekday() >= 5:
        return False, "Wochenende"
    if tag in frei:
        return False, "ordifrei laut Ordi-Kalender"
    return True, ""


def vm_json(text):
    for z in (text or "").splitlines():
        if z.startswith("MORGENCHECK_JSON "):
            try:
                return json.loads(z[len("MORGENCHECK_JSON "):])
            except ValueError:
                return None
    return None


def vm_lesen(tag, timeout=420):
    r = subprocess.run([sys.executable, os.path.join(HIER, "vm", "x_lauf_hetzner.py"), VM_SKRIPT, "--ab", AB,
                        "--tag", tag.strftime("%Y%m%d")], capture_output=True, text=True, timeout=timeout)
    return vm_json(r.stdout), r.returncode


def auswerten(d, jetzt_ts, frisch_s=FRISCH_S, live_tage=LIVE_TAGE, ignorieren=()):
    """VM-Daten → {"live": bool, "fehlt": [PC…], "gruen": [PC…], "aktiv": {PC: [Quellen]}}. Ein PC ist grün, wenn
    IRGENDEIN Benutzer an ihm ein frisches Lebenszeichen mit Zustand „laeuft“ hat (das Alter rechnet die VM selbst)."""
    lz = [x for x in d.get("lebenszeichen", []) if x.get("host")]
    live = any(jetzt_ts - float(x.get("zeit") or 0) <= live_tage * 86400 for x in lz)
    frisch = {x["host"].upper() for x in lz
              if x.get("zustand") == "laeuft" and 0 <= int(x.get("alter_s", 10 ** 9)) <= frisch_s}
    ign = {h.upper() for h in ignorieren}
    aktiv = {h.upper(): sorted(q) for h, q in (d.get("aktiv") or {}).items() if NAME.match(h) and h.upper() not in ign}
    fehlt = sorted(h for h in aktiv if h not in frisch)
    gruen = sorted(h for h in aktiv if h in frisch)
    return {"live": live, "fehlt": fehlt, "gruen": gruen, "aktiv": aktiv}


def meldung(pcs):
    return f"Senf-Programm läuft nicht auf {', '.join(pcs)} – bitte KaiScribe.exe einmal starten"


def zustand_lesen(pfad=ZUSTAND):
    try:
        return json.load(open(pfad, encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def zustand_schreiben(z, pfad=ZUSTAND):
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    tmp = pfad + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(z, f, ensure_ascii=False, indent=1)
    os.replace(tmp, pfad)


def neu_zu_melden(fehlt, z, tag_iso):
    schon = set(z.get(tag_iso, {}).get("gemeldet", [])) if isinstance(z.get(tag_iso), dict) else set()
    return [h for h in fehlt if h not in schon]


def senf_ziel(pfad=SENF_EINSTELLUNGEN):
    """SENF_GRUPPE (wie opus-senf server_senf.senf_gruppe) → „telegram:<id>[:<thread>]“ oder ''."""
    try:
        for z in open(pfad, encoding="utf-8").read().splitlines():
            z = z.split("#", 1)[0].strip()
            if z.upper().startswith("SENF_GRUPPE="):
                roh = z.split("=", 1)[1].strip().strip('"').strip("'")
                m = re.match(r"^(?:telegram:)?(-?\d{5,20})(?::(\d{1,12}))?$", roh)
                if m:
                    return f"telegram:{m.group(1)}" + (f":{m.group(2)}" if m.group(2) else "")
    except OSError:
        pass
    return ""


def senden(ziel, text):
    try:
        r = subprocess.run([HERMES, "send", "-t", ziel, "-q"], input=text, text=True, capture_output=True, timeout=90)
        return r.returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


TITEL_STATUS = r"C:\RaK\titel_regression\daten\nacht_status.json"
KANBAN = os.path.join(HOME, ".hermes", "scripts", "kanban.py")


def titel_lesen(timeout=60):
    r = subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=15", "dexa-rakauto", "type " + TITEL_STATUS],
                       capture_output=True, text=True, timeout=timeout)
    return json.loads(r.stdout) if r.returncode == 0 and r.stdout.strip().startswith("{") else None


def titel_bewerten(st, vorher_rot, jetzt):
    """nacht_status.json → (Grund für eine Karte oder "", Kurztext). Karte nur bei NEU roten Fällen (gegenüber dem
    letzten gesehenen Lauf), Lauf ohne Live-Stand oder Lauf älter als 26 h."""
    if not st:
        return "Titel-Regression: Status nicht lesbar", "titel ?"
    try:
        alter_h = (jetzt - dt.datetime.fromisoformat(str(st.get("zeit")))).total_seconds() / 3600
    except ValueError:
        alter_h = 999
    kurz = f"titel grün {st.get('gruen')} rot {st.get('rot')} fmt {st.get('formatierer')} ({alter_h:.0f} h)"
    if alter_h > 26:
        return f"Titel-Regression: letzter Nachtlauf {st.get('zeit')} (älter als 26 h)", kurz
    if not st.get("aktualisiert"):
        return f"Titel-Regression ohne Live-Stand: {st.get('grund') or '?'}", kurz
    neu = sorted(set(st.get("rot_faelle") or []) - set(vorher_rot or []))
    if neu and vorher_rot is not None:
        return f"Titel-Regression: neu rot {', '.join(neu)} (Formatierer {st.get('formatierer')})", kurz
    return "", kurz


def titel_karte(text):
    try:
        r = subprocess.run([sys.executable, KANBAN, "neu", text[:150], "--tun", "--betrieb", "true", "--notiz",
                            "Morgen-Check (ordi-fehlerliste-0712): VM C:\\RaK\\titel_regression\\daten\\nacht.log ansehen "
                            "(maskiert), echte Formatierer-Fehler als KaiScribe-/Formatierer-Fix vormerken, nicht live."],
                           capture_output=True, text=True, timeout=60)
        return r.returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def titel_check(jetzt, z, mit_karte, lesen=titel_lesen, karte=titel_karte):
    """Einmal je Tag: Titel-Regression prüfen; z (Zustand) wird ergänzt. → Kurztext fürs Log."""
    tag_iso = jetzt.date().isoformat()
    tz = z.get("titel") if isinstance(z.get("titel"), dict) else {}
    if tz.get("tag") == tag_iso:
        return f"titel schon geprüft ({tz.get('kurz', '')})"
    try:
        st = lesen()
    except (OSError, subprocess.SubprocessError, ValueError) as e:
        st = None
        tz["fehler"] = type(e).__name__
    grund, kurz = titel_bewerten(st, tz.get("rot_faelle"), jetzt)
    karte_ok = None
    if grund and mit_karte:
        karte_ok = karte(grund)
    z["titel"] = {"tag": tag_iso, "kurz": kurz, "grund": grund,
                  "rot_faelle": (st or {}).get("rot_faelle", tz.get("rot_faelle")) if st else tz.get("rot_faelle"),
                  "karte": karte_ok}
    return kurz + (f" – KARTE {'ok' if karte_ok else ('PROBE' if karte_ok is None else 'FEHLER')}: {grund}" if grund else "")


BRUECKE_NIE = ("CASWS14",)     # Büro-PC: Brücke kommt dort mit dem Einspielen (wie RaK-Start kaiscribe_nie_pcs.txt)
KS_ZIEL = re.compile(r"^(?:schon (?P<s>\S+)|aktualisiert \S+->(?P<a>\S+))")
KS_TECHNIK = ("gesperrt", "zurueck", "fehler", "x fehlt")
KS_OHNE = ("nicht eingerichtet", "nicht vorgesehen", "aus")


def bruecke_bewerten(ks, tag_iso, nie=BRUECKE_NIE):
    """VM-„kaiscribe“ → {"live", "x", "pcs": {PC: (status, kurz)}} mit status ok|unterwegs|technik|vorort.
    live = irgendein PC hat schon eine RaK-Start-Zeile mit „kaiscribe=“ (RaK-Start 1.9)."""
    ks = ks or {}
    x = ks.get("x_version")
    pcs = {h.upper(): v for h, v in (ks.get("pcs") or {}).items() if NAME.match(h) and h.upper() not in nie}
    live = any(v.get("ks") for v in pcs.values())
    aus = {}
    for h, v in sorted(pcs.items()):
        text = str(v.get("ks") or "")
        if text.startswith(KS_OHNE) or not (text or v.get("bruecke_version")):
            continue
        bv = v.get("bruecke_version")
        m = KS_ZIEL.match(text)
        ziel = (m.group("s") or m.group("a")) if m else None
        heute_benutzt = bool(v.get("bruecke_zeit")) and dt.datetime.fromtimestamp(v["bruecke_zeit"]).date().isoformat() == tag_iso
        kurz = f"{h} {bv or '?'}" + (f" [{text[:60]}]" if text else "")
        if x and (bv == x or (ziel == x and not (heute_benutzt and bv and bv != x))):
            aus[h] = ("ok", kurz)
        elif text.startswith(KS_TECHNIK):
            aus[h] = ("technik", kurz)
        elif heute_benutzt and bv != x and not v.get("cas_heute"):
            aus[h] = ("vorort", kurz)
        else:
            aus[h] = ("unterwegs", kurz)
    return {"live": live, "x": x, "pcs": aus}


def bruecke_meldung(pcs, b):
    teile = [f"{h} ({b['pcs'][h][1].split(' ')[1]} statt {b['x']})" for h in pcs]
    return (f"KaiScribe-Brücke veraltet an {', '.join(teile)} – bitte dort CAS einmal schließen und neu öffnen, "
            "dann holt sie sich die neue Fassung selbst")


def kanban_karte(text, notiz):
    try:
        r = subprocess.run([sys.executable, KANBAN, "neu", text[:150], "--tun", "--betrieb", "true", "--notiz", notiz],
                           capture_output=True, text=True, timeout=60)
        return r.returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def bruecke_check(d, jetzt, z, mit_aktion, sender=None, ziel=None, karte=kanban_karte):
    """Brücken-Stand prüfen (stört den Wächter-Check nie); z (Zustand) wird ergänzt. → Kurztext fürs Log."""
    tag_iso = jetzt.date().isoformat()
    b = bruecke_bewerten(d.get("kaiscribe"), tag_iso)
    kurz = f"bruecke X {b['x'] or '?'}: " + (", ".join(f"{kz} {st}" for st, kz in b["pcs"].values()) or "-")
    if not b["live"]:
        return "bruecke noch nicht live (keine RaK-Start-1.9-Zeile) – " + kurz
    bz = z.get("bruecke") if isinstance(z.get("bruecke"), dict) and z["bruecke"].get("tag") == tag_iso else {"tag": tag_iso}
    technik = [h for h, (st, _) in b["pcs"].items() if st == "technik" and h not in bz.get("karte", [])]
    vorort = [h for h, (st, _) in b["pcs"].items() if st == "vorort" and h not in bz.get("gemeldet", [])]
    zusatz = []
    if technik:
        if mit_aktion:
            ok = karte(f"KaiScribe-Brücke nicht nachgezogen: {'; '.join(b['pcs'][h][1] for h in technik)}"[:150],
                       "Morgen-Check (kaiscribe-arzt-pc-selbstupdate-n1): X:\\RaK-Start\\protokoll\\<PC>.txt Zeile kaiscribe=… "
                       "lesen; gesperrt = C:\\KaiScribe\\Py\\gescheitert-*.txt am PC (Probestart der neuen Fassung scheiterte) – "
                       "Ursache in bruecke_<PC>.log suchen, Ablage X:\\KaiScribe\\Py reparieren (neue Fassung = neuer Abdruck, "
                       "wird wieder versucht). Kein Handgriff von Peter/Georg nötig.")
            if ok:
                bz["karte"] = sorted(set(bz.get("karte", [])) | set(technik))
            zusatz.append(f"KARTE {'ok' if ok else 'FEHLER'} {','.join(technik)}")
        else:
            zusatz.append(f"PROBE würde Karte {','.join(technik)}")
    if vorort:
        text = bruecke_meldung(vorort, b)
        if mit_aktion and sender and ziel:
            ok = sender(ziel, text)
            if ok:
                bz["gemeldet"] = sorted(set(bz.get("gemeldet", [])) | set(vorort))
            zusatz.append(f"{'GEMELDET' if ok else 'FEHLER Meldung'} „{text}“")
        else:
            zusatz.append(f"PROBE würde melden „{text}“")
    z["bruecke"] = bz
    return kurz + ("; " + "; ".join(zusatz) if zusatz else "")


def lauf(a, vm=vm_lesen, sender=senden, frei=None, zustand_pfad=ZUSTAND, ziel=None, karte=kanban_karte):
    jetzt = dt.datetime.fromisoformat(a.jetzt) if a.jetzt else dt.datetime.now()
    tag = jetzt.date()
    ja, grund = ordi_tag(tag, ordifreie_tage() if frei is None else frei)
    if not ja:
        log(f"still: {tag} {grund}", jetzt)
        return 0
    if a.vm_datei:
        d, rc = vm_json(open(a.vm_datei, encoding="utf-8").read()), 0
    else:
        try:
            d, rc = vm(tag)
        except (OSError, subprocess.SubprocessError) as e:
            d, rc = None, f"{type(e).__name__}"
    if not a.vm_datei and not getattr(a, "ohne_titel", False):
        try:                                      # ordi-fehlerliste-0712: Titel-Regression, stört den Check nie
            zt = zustand_lesen(zustand_pfad)
            log(titel_check(jetzt, zt, bool(a.senden)), jetzt)
            zustand_schreiben(zt, zustand_pfad)
        except Exception as e:  # noqa: BLE001
            log(f"titel-check Fehler {type(e).__name__}", jetzt)
    if not d:
        log(f"FEHLER: VM nicht lesbar (Rückgabe {rc}) – keine Meldung", jetzt)
        return 3
    try:                                          # kaiscribe-arzt-pc-selbstupdate-n1: Brücken-Stand, stört nie
        zb = zustand_lesen(zustand_pfad)
        bz_ziel = ziel if ziel is not None else (senf_ziel() if a.senden else "")
        log(bruecke_check(d, jetzt, zb, bool(a.senden), sender=sender, ziel=bz_ziel, karte=karte), jetzt)
        zustand_schreiben(zb, zustand_pfad)
    except Exception as e:  # noqa: BLE001
        log(f"bruecke-check Fehler {type(e).__name__}", jetzt)
    jetzt_ts = float(d.get("jetzt") or jetzt.timestamp())
    e = auswerten(d, jetzt_ts, ignorieren=a.ignorieren or ())
    starts = ", ".join(f"{s['host']}/{s['benutzer']} {dt.datetime.fromtimestamp(s['zeit']).strftime('%H:%M')}"
                       for s in d.get("starts", [])[:12])
    quellen = ", ".join(h + ":" + "+".join(q) for h, q in e["aktiv"].items()) or "-"
    kurz = (f"aktiv {len(e['aktiv'])} ({quellen}), "
            f"grün {','.join(e['gruen']) or '-'}, fehlt {','.join(e['fehlt']) or '-'}, Starts heute: {starts or '-'}"
            + (f", VM-Fehler {d.get('fehler')}" if d.get("fehler") else ""))
    if not e["live"]:
        log(f"still: Lebenszeichen noch nicht live (kein Lebenszeichen seit {LIVE_TAGE} Tagen) – {kurz}", jetzt)
        return 0
    z = zustand_lesen(zustand_pfad)
    tag_iso = tag.isoformat()
    neu = neu_zu_melden(e["fehlt"], z, tag_iso)
    if not neu:
        log(f"still: {'alles grün' if not e['fehlt'] else 'schon gemeldet'} – {kurz}", jetzt)
        return 0
    text = meldung(neu)
    if not a.senden:
        log(f"PROBE (ohne --senden): würde melden „{text}“ – {kurz}", jetzt)
        return 0
    ziel = ziel if ziel is not None else senf_ziel()
    if not ziel or not sender(ziel, text):
        log(f"FEHLER: Meldung nicht zugestellt (Ziel {'fehlt' if not ziel else 'gesetzt'}): „{text}“ – {kurz}", jetzt)
        return 4
    eintrag = z.get(tag_iso) if isinstance(z.get(tag_iso), dict) else {}
    eintrag["gemeldet"] = sorted(set(eintrag.get("gemeldet", [])) | set(neu))
    z = {k: v for k, v in z.items() if k >= (tag - dt.timedelta(days=14)).isoformat()}
    z[tag_iso] = eintrag
    zustand_schreiben(z, zustand_pfad)
    log(f"GEMELDET: „{text}“ – {kurz}", jetzt)
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--senden", action="store_true", help="Meldung wirklich in RaK Senf senden (Cron)")
    ap.add_argument("--jetzt", help="Uhrzeit für Proben, z. B. 2026-12-03T07:45")
    ap.add_argument("--vm-datei", help="VM-Ausgabe aus einer Datei statt live lesen (Probe)")
    ap.add_argument("--ignorieren", nargs="*", help="PC-Namen, die nie gemeldet werden (z. B. Test-VMs)")
    ap.add_argument("--ohne-titel", action="store_true", help="Titel-Regression nicht prüfen")
    return lauf(ap.parse_args(argv))


if __name__ == "__main__":
    sys.exit(main())
