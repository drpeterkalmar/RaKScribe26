"""kaiscribe-transcribe1-mitlauf-n1: stiller Mitlauf Transcribe 1 neben Chirp – Offline (Fake-Audio, Fake-lernen.db, kein Netz)."""
import array
import contextlib
import datetime as dt
import io
import json
import math
import os
import pathlib
import sqlite3
import struct
import sys
import tempfile
import time
import wave

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "transcribe1"))
sys.path.insert(0, str(ROOT / "tools" / "vm" / "transcribe1"))
import t1_wertung as W  # noqa: E402
import t1_mitlauf as V  # noqa: E402
import mitlauf as M  # noqa: E402

FINAL = ("Titel Kniegelenk rechts\nKein Gelenkerguss. Meniskus medial mit Riss im Hinterhorn. Chondropathie Grad 2 "
         "retropatellar. Keine Baker-Zyste. Spondylose Th 4.\nUnterschrift Dr. Huber 14.12.2026")
CHIRP = "kein gelenkerguss meniskus medial mit riss im hinterhorn chondropathie grad 3 retropatellar keine bakerzyste spondylose t4"
T1 = "Kein Gelenkerguss. Meniskus medial mit Riss im Hinterhorn. Chondropathie Grad 2 retropatellar. Keine Baker-Zyste. Spondylose Th4."


def test_norm_und_eingrenzen():
    assert W.norm("Th 4 und Th4, 9,5 mm") == ["th4", "und", "th4", "9k5", "mm"]
    ref = W.norm(FINAL)
    stueck, n = W.stueck(FINAL, {"chirp": CHIRP, "t1": T1})
    assert stueck[0] == "kein" and stueck[-1] == "th4" and n == len(ref)   # Titel und Unterschrift fallen weg
    assert "huber" not in stueck and "titel" not in stueck
    # Vorlagen-Text mitten im Brief, den keine Hörung trifft, zählt nicht
    mitte = W.stueck("Kein Erguss. Die übrigen Strukturen sind regelrecht dargestellt ohne Auffälligkeiten. Meniskus intakt.",
                     {"chirp": "kein erguss meniskus intakt"})[0]
    assert mitte == ["kein", "erguss", "meniskus", "intakt"]
    assert W.eingrenzen(ref, [["x", "y"]]) is None


def test_befehle_zaehlen_nicht():
    assert W.norm(W.ohne_befehle("Kein Erguss {Punkt} neue Zeile Meniskus intakt Punkt Klammer auf Grad 2 Klammer zu")) == \
        ["kein", "erguss", "meniskus", "intakt", "grad", "2"]
    w = W.fall_werten("Kein Erguss. Meniskus intakt.", {"chirp": "kein Erguss {Punkt} Meniskus intakt {Punkt}",
                                                       "t1": "Kein Erguss. Meniskus intakt."}, [])
    assert w["chirp"]["fehler"] == 0 == w["t1"]["fehler"]


def test_fall_werten_abstand():
    fach = W.liste_norm(["Chondropathie", "Baker-Zyste", "Meniskus"])
    w = W.fall_werten(FINAL, {"chirp": CHIRP, "t1": T1}, fach)
    assert w["t1"]["fehler"] < w["chirp"]["fehler"]
    assert w["t1"]["zahlen"] == [2, 2] and w["chirp"]["zahlen"][0] < 2       # Grad 2, Th4
    assert w["t1"]["fachwort"][0] > w["chirp"]["fachwort"][0]                 # Baker-Zyste
    assert w["t1"]["verneinung"] == w["chirp"]["verneinung"]
    assert W.wortpaare(W.stueck(FINAL, {"chirp": CHIRP, "t1": T1})[0], CHIRP, T1, fach) == [("baker zyste", "t1_besser")]


def test_summe_tabelle_empfehlung():
    f1 = {"tag": "2026-12-14", "ben": "kp", "min": 1.0, "dt": {"t1": 2.0},
          "w": {"chirp": {"n_ref": 10, "fehler": 2, "fachwort": [1, 2], "zahlen": [1, 2], "verneinung": [1, 1], "seite": [1, 1], "seite_falsch": 0},
                "t1": {"n_ref": 10, "fehler": 1, "fachwort": [2, 2], "zahlen": [2, 2], "verneinung": [1, 1], "seite": [1, 1], "seite_falsch": 0}}}
    s = W.summe([f1], "t1")
    assert s["wer"] == 10.0 and s["s_je_min"] == 2.0
    tab = W.tabelle([f1])
    assert "| Transcribe 1 + Chirp-Liste | 1 | 1.0 | 10.0 | -10.0 Pkt | 2/2 | 2/2 | 1/1 (0) | 1/1 | 2.0 |" in tab
    assert W.empfehlung([f1])[0] == "keine Empfehlung"
    assert W.empfehlung([f1] * 30)[0] == "umstellen (mit Fachwortliste)"
    schlecht = json.loads(json.dumps(f1))
    schlecht["w"]["t1"]["fehler"] = 5
    assert W.empfehlung([schlecht] * 30)[0].startswith("nicht umstellen")


# ── VM-Teil mit Fake-lernen.db, Fake-WAVs, Fake-Sender ──
def _pcm_wav(p, sek, rate=16000):
    a = array.array("h", (int(3000 * math.sin(i / 8.0)) for i in range(int(sek * rate))))
    with wave.open(str(p), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(a.tobytes())


def _celp_wav(p):   # SpeechMagic-Format (Tag 288) – darf nie gelesen/gesendet werden
    fmt = struct.pack("<HHIIHHH", 288, 1, 16000, 2400, 24, 0, 2) + b"\0\0"
    data = b"\1" * 2400 * 10
    p.write_bytes(b"RIFF" + struct.pack("<I", 4 + 8 + len(fmt) + 8 + len(data)) + b"WAVE" + b"fmt " + struct.pack("<I", len(fmt))
                  + fmt + b"data" + struct.pack("<I", len(data)) + data)


def _vm_lauf(tmp, argv, senden):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        V.main(argv, senden=senden)
    return out.getvalue()


def test_vm_lauf_fake():
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        dikt, daten = t / "Diktate", t / "daten"
        dikt.mkdir()
        db = sqlite3.connect(t / "lernen.db")
        db.execute("CREATE TABLE faelle (nr TEXT, benutzer TEXT, status TEXT, stt TEXT, final TEXT, laeufe INTEGER, erst_zeit REAL)")
        ez = time.mktime(time.strptime("20261214 10", "%Y%m%d %H"))
        rows = [("20261214001", "kp", "final", CHIRP, FINAL, 1),       # gewertet
                ("20261214002", "rg", "final", CHIRP, FINAL, 1),       # CELP → nie gesendet
                ("20261214003", "kp", "final", CHIRP, FINAL, 1),       # 1-s-Stille
                ("20261214004", "kp", "final", CHIRP, FINAL + " 451898", 1),   # Testpatient
                ("20261214005", "kp", "final", CHIRP, FINAL, 2),       # mehrteilig
                ("20261214006", "kp", "offen", CHIRP, "", 1)]
        db.executemany("INSERT INTO faelle VALUES (?,?,?,?,?,?,?)", [r + (ez,) for r in rows])
        db.commit()
        db.close()
        _pcm_wav(dikt / "20261214001.wav", 6)
        _celp_wav(dikt / "20261214002.wav")
        _pcm_wav(dikt / "20261214003.wav", 1)
        _pcm_wav(dikt / "20261214004.wav", 6)
        _pcm_wav(dikt / "20261214005.wav", 6)
        ph = t / "phrases.json"
        ph.write_text(json.dumps({"chirp": ["Chondropathie", "Baker-Zyste"], "chirp_sm": ["Meniskus", "Hinterhorn"]}))
        tok = t / "tok.json"
        tok.write_text(json.dumps({"projekt": "rakscribe", "token": "x"}))
        os.environ.update(T1_DB=str(t / "lernen.db"), T1_DIKTATE=str(dikt), T1_DATEN=str(daten), T1_PHRASES=str(ph), T1_TOK=str(tok))
        V.DB, V.DATEN = os.environ["T1_DB"], os.environ["T1_DATEN"]
        gesendet = []

        def fake(url, token, audio, vokabel):
            assert "/projects/rakscribe/locations/eu/" in url and "gemini-transcribe-1" in url
            assert audio[:4] == b"RIFF" and struct.unpack("<H", audio[20:22])[0] == 1
            gesendet.append(len(vokabel))
            return T1, 0.5, {"totalTokenCount": 10}
        o = _vm_lauf(t, ["--ab", "20261201", "--max-min", "5"], fake)
        assert not tok.exists()                                   # Token-Datei sofort gelöscht
        assert gesendet == [2, 4]                                 # nur Fall 001, je Variante einmal (Liste / Liste inkl. SM)
        v = M.vm_zeilen(o)
        assert v["ok"] and len(v["faelle"]) == 1
        f = v["faelle"][0]
        assert f["tag"] == "2026-12-14" and f["ben"] == "kp" and set(f["w"]) == {"eingrenzung", "chirp", "t1", "t1_sm"}
        z = v["zaehler"]
        assert z["wav_nicht_pcm"] == 1 and z["wav_stille"] == 1 and z["testpatient"] == 1 and z["mehrteilig"] == 1
        assert ["baker zyste", "t1_besser", 1] in v["paare"]
        assert "20261214" not in o and "Gelenkerguss" not in o   # keine Nummer, kein Text nach außen
        # 2. Lauf: nichts geht ein zweites Mal hinaus, Wertung kommt aus dem Zwischenspeicher
        tok.write_text(json.dumps({"projekt": "rakscribe", "token": "x"}))
        o2 = _vm_lauf(t, ["--ab", "20261201", "--max-min", "5"], fake)
        assert gesendet == [2, 4] and len(M.vm_zeilen(o2)["faelle"]) == 1
        # Deckel: 0 Minuten → nichts senden
        assert "T1_OK" in _vm_lauf(t, ["--ab", "20261201", "--nur-auswerten"], fake)
        # 30-Tage-Löschung: Texte weg, Merke bleibt → wird nicht neu gesendet
        sp = daten / "hyp.jsonl"
        alt = [json.loads(z) for z in sp.read_text().splitlines()]
        sp.write_text("\n".join(json.dumps(dict(d, zeit=time.time() - 31 * 86400)) for d in alt) + "\n")
        tok.write_text(json.dumps({"projekt": "rakscribe", "token": "x"}))
        o3 = _vm_lauf(t, ["--ab", "20261201", "--max-min", "5"], fake)
        assert gesendet == [2, 4] and M.vm_zeilen(o3)["zaehler"]["texte_abgelaufen"] == 2
        assert "Gelenkerguss" not in sp.read_text()
        _vm_lauf(t, ["--loeschen"], fake)
        assert not any(daten.iterdir())


def test_sperre_zeile():
    import collections
    z = collections.Counter()
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        V.aus("T1_FALL", {"x": "Diktat 20261214001"}, z)
        V.aus("T1_FALL", {"x": "am 14.12. diktiert"}, z)
        V.aus("T1_FALL", {"tag": "2026-12-14", "min": 1.25}, z)
    assert z["zeile_gesperrt"] == 2 and out.getvalue().count("T1_FALL") == 1


# ── Hetzner-Läufer ──
def test_laeufer_grenzen():
    assert M.ordi_zeit(dt.datetime(2026, 12, 14, 10, 0)) and not M.ordi_zeit(dt.datetime(2026, 12, 14, 22, 0))
    assert M.ordi_zeit(dt.datetime(2026, 12, 18, 13, 0)) and not M.ordi_zeit(dt.datetime(2026, 12, 18, 14, 0))
    assert not M.ordi_zeit(dt.datetime(2026, 12, 19, 10, 0))
    assert M.max_minuten(3.0) == 120.0 and M.max_minuten(0.02) == 0.0 and 0 < M.max_minuten(0.1) < 25
    with tempfile.TemporaryDirectory() as t:
        p = pathlib.Path(t) / "k.jsonl"
        p.write_text('{"usd": 1.25}\nkaputt\n{"usd": 0.5}\n')
        assert M.kosten_summe(p) == 1.75
    assert M.kosten_aus({"min": {"t1": 2.0, "t1_sm": 2.0}}) == (4.0, 0.016)
    assert M.PROJEKT == "rakscribe" and M.GRENZE_USD == 3.0


def test_bericht_und_abschluss():
    f = {"tag": "2026-12-15", "ben": "kp", "min": 1.0, "dt": {"t1": 2.0},
         "w": {"chirp": {"n_ref": 10, "fehler": 2, "fachwort": [1, 2], "zahlen": [1, 2], "verneinung": [1, 1], "seite": [1, 1], "seite_falsch": 0},
               "t1": {"n_ref": 10, "fehler": 1, "fachwort": [2, 2], "zahlen": [2, 2], "verneinung": [1, 1], "seite": [1, 1], "seite_falsch": 0}}}
    t = M.bericht_text([f], [["baker zyste", "t1_besser", 1]], 0.12, [{"zaehler": {"gewertet": 1}}])
    assert "## Mitlauf-Woche ab 14.12." in t and "nur Transcribe 1" in t and "0.12 $" in t and "keine Empfehlung" in t
    a = M.abschluss_text([f], 0.12)
    assert len(a.splitlines()) <= 10 and "👉" in a and "10.0 %" in a


if __name__ == "__main__":
    fails = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print("OK  ", name)
            except AssertionError as e:
                fails += 1
                print("FAIL", name, e)
    print(f"\n{'OK' if not fails else f'{fails} FEHLER'}")
    sys.exit(1 if fails else 0)
