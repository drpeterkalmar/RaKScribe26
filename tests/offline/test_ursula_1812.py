"""Gate kaiscribe-ursula-1812-rh23-rh30-text-n1 (Ursula 18.12.2026, Kuli-Anmerkungen RH 23 / RH 30, Peter 21.12.2026):
 1  STT im Nur-Befund-Weg: „Keine Nachweis/Hinweis/Anhalt“ → „Kein …“ („keine Hinweise“ bleibt), „Lockerungszeichen und als
    Materialbruch“ → „… und eines Materialbruchs“ (nur hinter „Lockerungszeichen“)
 2  KI-Beschreibung: Grad-Wort wie diktiert (Synonym derselben Stufe vor demselben Hauptwort zurück), echte Beschreibung bleibt
 3  Kette (nur_befund.rendern über befund_kette): kein diktierter Satz verloren, TEP-Status nicht doppelt, Seite nicht doppelt
 4  Soll-Fälle 1812-023-* / 1812-030-* stehen im Register (tests/regel_register/soll_faelle.json)
Aufruf: python3 tests/offline/test_ursula_1812.py"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "source_code"))
import beschreibung as bs  # noqa: E402
import nur_befund as nb  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅ " if ok else "❌ ") + name + ("" if ok else f"  → {str(detail)[:600]}"))
    fails += 0 if ok else 1


# 1 STT
for roh, soll in (("Keine Nachweis einer periprothetischen Fraktur.", "Kein Nachweis einer periprothetischen Fraktur."),
                  ("keine Hinweis auf Erguss.", "kein Hinweis auf Erguss."),
                  ("Keine Anhaltspunkt für eine Fraktur.", "Kein Anhaltspunkt für eine Fraktur."),
                  ("Keine Hinweise auf Erguss.", "Keine Hinweise auf Erguss."),
                  ("Keine Nachweise von Verkalkungen.", "Keine Nachweise von Verkalkungen."),
                  ("kein Nachweis von Lockerungszeichen und als Materialbruch.",
                   "kein Nachweis von Lockerungszeichen und eines Materialbruchs."),
                  ("Kein Nachweis von Lockerungszeichen oder als Materialbruchs.",
                   "Kein Nachweis von Lockerungszeichen oder eines Materialbruchs."),
                  ("Er wirkt als Materialbruch.", "Er wirkt als Materialbruch.")):
    check(f"1 stt_nb „{roh[:45]}“", nb.stt_nb(roh) == soll, nb.stt_nb(roh))

# 2 Grad-Wort
for alt, neu, soll in (("Mittelgradige SI-Gelenksarthrose.", "Mäßiggradige SI-Gelenksarthrose.", "Mittelgradige SI-Gelenksarthrose."),
                       ("Geringe Omarthrose.", "Geringgradige Omarthrose.", "Geringe Omarthrose."),
                       ("Mittelgradige Coxarthrose.", "Mäßiggradige Gelenkspaltverschmälerung mit Osteophyten.",
                        "Mäßiggradige Gelenkspaltverschmälerung mit Osteophyten."),
                       ("Mittelgradige Coxarthrose.", "Hochgradige Coxarthrose.", "Hochgradige Coxarthrose."),
                       ("Die Gelenkspalten sind normal weit.", "Geringe Gelenkspaltverschmälerung.",
                        "Geringe Gelenkspaltverschmälerung.")):
    check(f"2 grad_wie_diktiert „{alt[:30]}“ → „{neu[:30]}“", bs.grad_wie_diktiert(alt, neu) == soll,
          bs.grad_wie_diktiert(alt, neu))

# 3 Kette
sys.path.insert(0, str(ROOT / "tools" / "uebung"))
sys.path.insert(0, str(ROOT / "tools"))
import befund_kette as BK  # noqa: E402

f = BK.fassung(str(ROOT / "source_code"))
HUEOP = {"kurz": "hüop", "text": "Hüftgelenk bei Endoprothese", "appc": "", "modalitaet": "Röntgen", "seite": None,
         "vorlage": "hüftprothese", "ohne_vorlage": False, "bekannt": True}


def befund(diktat):
    st = f.nur_befund([{"art": "diktat", "text": diktat}], [HUEOP], None, vorbefund=None, kuerzel="rg", senf=None,
                      antworten={}) or {}
    return st.get("text", "")


t = befund("Hüfte rechts. kein Nachweis von Lockerungszeichen und als Materialbruch. Keine Nachweis einer periprothetischen Fraktur.")
check("3 diktierter Lockerungs-Satz bleibt neben dem Fraktur-Satz",
      "Kein Nachweis von Lockerungszeichen und eines Materialbruchs." in t
      and "Kein Nachweis einer periprothetischen Fraktur." in t, t)
check("3 verneinte Fraktur: Vorlage „Knochenstrukturen …“ bleibt", "Knochenstrukturen des Beckens" in t, t)
t = befund("Hüfte rechts Status post Hüfttotalendoprothese.")
check("3 Titel mit diktierter Seite", "## Hüftgelenk rechts in 2 Ebenen" in t, t)
check("3 kein „Rechts Status post“ (Seite steht im Titel)", "Rechts Status" not in t, t)
check("3 TEP-Status einmal (Vorlagensatz ersetzt, Marke „Hüftgelenk:“ weg)",
      "Zustand nach Hüft-Totalendoprothese" not in t and t.count("Status post Hüfttotalendoprothese.") == 2
      and "Hüftgelenk: " not in t and t.split("## Befund\n")[1].startswith("Status post Hüfttotalendoprothese."), t)
t = befund("Hüfte rechts. Kein Status post Hüfttotalendoprothese erkennbar.")
check("3 verneinter Status ersetzt die Vorlage nicht", "Hüftgelenk: Zustand nach Hüft-Totalendoprothese" in t, t)

# 4 Soll-Fälle
ids = {x["id"] for x in json.loads((ROOT / "tests/regel_register/soll_faelle.json").read_text(encoding="utf-8"))["faelle"]}
for i in ("1812-023-THORAX-HUEFT-TEP", "1812-023-HUEFT-TEP-DIKTAT-NIE-WEG", "1812-023-HUEFT-TEP-KP",
          "1812-030-HWS-FUNKTION-OHNE-DIKTAT"):
    check(f"4 Soll-Fall {i}", i in ids)

print(f"\nERGEBNIS: {'GRÜN' if not fails else f'{fails} ROT'}")
sys.exit(1 if fails else 0)
