"""Ganzes Diktat lesen → vollständiger, richtig gegliederter Befund (kaiscribe-ganzes-diktat-n1, Georg Riegler 25.12.2026).

Georg: „Versetz dich in unsere Lage: wir diktieren und wollen am ende einen sauberen befund. … Wichtig ist primär das die
Struktur steht und immer funktioniert.“

Der regelbasierte Weg (nur_befund/normalgeruest) ordnet Satz für Satz zu – „in einer Wurst“ Diktiertes landete als ein Block
bei der falschen Untersuchung. Hier liest das Modell das GANZE Diktat auf einmal. Damit die Struktur nie vom Modell abhängt:

- Titel, Reihenfolge der Untersuchungen, Nummerierung und „Befund/Ergebnis darunter“ schreibt der CODE (Titel = die des
  regelbasierten Wegs: Seitenregel, Funktionsaufnahmen, gesprochene Titel).
- Das Modell antwortet als JSON je Untersuchung: Nummern der bleibenden Sätze + neue Sätze + Ergebnis-Punkte. Bleibende
  Sätze (Normaltext, IB Lab, übernommener Vorschlag, Handkorrektur) stehen dadurch wörtlich im Befund.
- pruefen() misst danach ohne KI (Struktur a–g). Durchgefallen → EIN Reparatur-Aufruf; bleibt etwas offen → der Stand mit
  weniger Fehlern (neu bzw. regelbasiert) + Prüfzeile für den Schreibraum (nie im Befundtext).

Rein, ohne Netz (wie beschreibung.schritt): fehlende Antworten kommen als „prompts“ zurück; EXE (nb_sitzung) und Übung
(Browser) rufen das Modell. Schalter je Arzt und Ort: nur_befund_regeln.json → ganzes_diktat. Tests:
tests/offline/test_ganzes_diktat.py.
"""
from __future__ import annotations

import contextvars
import difflib
import json
import re

import befund_regeln as br
import beschreibung as bs
import normalgeruest as ng

ANFANG = "Du schreibst aus dem ganzen Diktat eines Radiologen den vollständigen Befund"   # = llm_anbieter/llmAnbieter.ts
SYSTEM = "Du bist ein radiologischer Schreibassistent. Antworte nur mit JSON."
UEBUNG = contextvars.ContextVar("ganzes_diktat_uebung", default=False)     # Übungsdienst: angemeldetes Kürzel (bzw. True)
# kaiscribe-ganzes-diktat-ordi-n1 (Georg 26.12.2026 „Bezüglich Ordi ja“): Kürzel, für das die EXE-Sitzung gerade mit ganzem
# Diktat rechnet (nb_sitzung.Sitzung.ort) – dann gelten dieselben Regeln wie in der Übung; "" = Ordi-Weg wie bisher
ORDI = contextvars.ContextVar("ganzes_diktat_ordi", default="")
_FUNK_AUS = {}                          # Rückweg je Funktion: X:\KaiScribe\Daten\ordi_funktionen.json → {kürzel: {Schaltername}}
_ORDI_AUS = set()                       # Rückweg ohne neue EXE: X:\KaiScribe\Daten\ganzes_diktat.json {"rg": "aus"}

AUFTRAG = ANFANG + """ (österreichische Röntgenordination). Der Arzt \
diktiert nur Diagnosen, oft alles in einem Zug mit Kommas, ohne „Punkt“ und ohne Ansage. Lies zuerst das GANZE Diktat, dann schreib.

## SO GEHÖRT DER BEFUND
1. ZUORDNUNG: Jede Diagnose kommt zur anatomisch richtigen Untersuchung (Coxarthrose → Becken/Hüfte, L4/L5 → LWS, Pneumothorax → \
Thorax bzw. Rippen). Namen von Untersuchungen und Regionen („HWS“, „Beckenübersicht“, „LWS mit Funktionsaufnahmen“, „knöcherner \
Hemithorax“, „Sonographie Abdomen“, „Sono“) sind ANSAGEN: Sie sagen nur, wohin das Folgende gehört, und werden nie geschrieben. \
Eine Ortsangabe, die zur Diagnose gehört (Segment, Seite, Kompartiment, Organ, „am Trochanter major“), bleibt. Passt etwas zu \
keiner Untersuchung, nimm die nächstliegende und nenne es unter "pruefen".
2. BEFUND: An der passenden Stelle steht statt des Normalsatzes die BESCHREIBUNG der Diagnose im Ordi-Wortlaut (Wortlaute und \
Regeln unten), nicht der Diagnosename. Hat der Arzt selbst beschrieben (Maße, Lage, Form), nimm seine Worte. Jede Diagnose hat eine \
Beschreibung.
3. NORMALSÄTZE: Jeder, der einer Diagnose widerspricht, fällt weg; stimmt ein Teil noch, bleibt der gekürzte Satz („Ansonsten …“, \
„Übrige …“). Das gilt auch in zusammengesetzten Untersuchungen und bei Funktionsaufnahmen (eingeschränkte Beweglichkeit → kein \
„Bewegungsdiagramm: Normal.“). Bei Organen fällt nur der widersprechende Teil weg, der Rest der Organbeschreibung bleibt (Steatosis: „Die Leber ansonsten von \
normaler Form und Größe.“). Alle \
übrigen Normalsätze bleiben: nur ihre Nummer nennen, in ihrer Reihenfolge.
4. ERGEBNIS: nur Diagnosen und Folgerungen, je Diagnose ein eigener Punkt, im Wortlaut des Arztes, als Nominalsatz mit Seite bzw. \
Segment; keine Ansage, kein „mit“ am Anfang, keine Beschreibung. JEDE diktierte Diagnose steht genau einmal im Ergebnis der \
richtigen Untersuchung, auch Nebenbefunde und kleine Befunde. Zusammengehöriges bleibt EIN Punkt (nicht rezente Fraktur ohne \
Pseudarthrose; Fraktur + Dislokation; Osteochondrose + Diskopathie desselben Segments). Verschiedene Diagnosen sind verschiedene \
Punkte. Ein Vergleichssatz („Im Vergleich zur Voruntersuchung …“, „Unverändert zu …“) steht zuerst. Untersuchung ohne Diagnose: ihr \
Ergebnis bleibt. Seite wie diktiert; nennt der Arzt eine Seite, die dem Titel der Untersuchung widerspricht, lass sie weg und nenne es \
unter "pruefen". Sehnen: „Tendinosezeichen“ gehört als Beschreibung in den Befund; mit Kalzifikationen heißt der Punkt \
„Tendinosis calcarea“ (mit der Sehne).
5. NICHTS ERFINDEN: keine Seite, Höhe, Zahl, kein Grad, keine Diagnose, die nicht diktiert, in den festen Sätzen oder im \
übernommenen Vorschlag steht. Nie verschärfen, nie abschwächen („Coxarthrosezeichen“ bleibt „Coxarthrosezeichen“ oder \
„Coxarthrose“ mit demselben Grad). Kellgren-Klammern schreibst du nicht – die ergänzt das Programm.
6. WIEDERHOLT: Wird dieselbe Diagnose nochmals diktiert, gilt nur die letzte Fassung. Ergänzt der Arzt einen Satz, kommt er an die \
richtige Stelle, Ergebnis und Normalsätze ziehen mit. Weitere Angaben zur selben Sache (Maß, Seite) verschmelzen mit ihr.
„[Vorschlag einarbeiten]“ behandelst du wie ein Diktat derselben Diagnosen (Beschreibung in den Befund, Diagnosen ins \
Ergebnis); hat der Arzt dazu selbst diktiert, gelten seine Angaben.
7. ANWEISUNGEN des Arztes („Streiche …“, „Korrigiere …“, „Ersetze …“, „statt … “) führst du aus und schreibst sie nie hin. Ein \
Stichwort genügt: „Streiche Erguss“ nimmt den Befundsatz, den Ergebnispunkt und jeden Rest davon weg; der dazu passende Normalsatz \
kommt zurück.
8. SCHREIBWEISE: Segmente „L4/L5“; in einem Befund nur EINE Einheit (mm oder cm, wie zuletzt diktiert); ganze Sätze mit Punkt.
9. HÖRFEHLER der Spracherkennung berichtigst du nur, wenn eindeutig (dann unter "gehoert" [diktiert, richtig]); sonst Wortlaut \
lassen und unter "pruefen" nennen. Zahlen, Seiten und Einheiten berichtigst du nie, auch wenn sie unwahrscheinlich sind – nur unter "pruefen" nennen.

## SATZARTEN
Jeder vorhandene Satz hat eine Nummer und eine Art:
N = Normaltext (darf wegfallen oder gekürzt werden, wenn er widerspricht).
I = Messung/KI-Befund aus IB Lab: bleibt immer (Nummer nennen), außer das Diktat nennt dieselbe Diagnose – dann gilt das Diktat.
V = vom Arzt übernommener Vorschlag: bleibt wörtlich (Nummer nennen), an der richtigen Stelle; sein Ergebnis kommt ins Ergebnis. \
Diktiert der Arzt danach dieselbe Sache mit neuen Angaben, wird daraus EIN Satz mit den neuen Angaben.
H = vom Arzt von Hand geschrieben/korrigiert: bleibt wörtlich (Nummer nennen), außer das neue Diktat sagt zur selben Sache etwas anderes.

## ANTWORT (nur JSON, ohne Erklärung, kompakt)
{"abschnitte": {"A": {"befund": [1, 2, "Neuer Satz.", 5], "ergebnis": ["Punkt 1.", "Punkt 2."]}}, "gehoert": [], "pruefen": []}
- "befund": der ganze Befund dieser Untersuchung der Reihe nach: Zahl = vorhandener Satz bleibt wörtlich, Text = neuer oder \
gekürzter Satz (steht dort, wo der ersetzte Satz stand). Bleibende Sätze NIE abschreiben, nur die Nummer.
- "ergebnis": alle Punkte dieser Untersuchung, ohne Nummerierung. Auch hier Zahl = vorhandener Punkt bleibt.
- Untersuchungen ohne Änderung lässt du weg. Titel schreibst du nie.
- "pruefen": fast immer leer. Höchstens 2 kurze Hinweise, nur wenn eine Angabe unverständlich, widersprüchlich oder nicht zuordenbar \
ist. Keine Erklärung deiner Arbeit, keine medizinischen Ratschläge.

"""

_REPARATUR = """
<pruefung>
Deine erste Antwort war:
{antwort}
Die Prüfung hat gefunden:
{fehler}
Behebe genau diese Punkte und gib die vollständige, verbesserte Antwort im selben JSON-Format aus.
</pruefung>
"""


NEU_ORDNEN = "Befund neu ordnen: Zuordnung, Reihenfolge und Widersprüche noch einmal prüfen, nichts Diktiertes weglassen."
NICHT = re.compile(r"mammogra|mamma|tomosynth|dexa|osteodensito|knochendichte", re.I)     # eigene Regeln – alter Weg
_WEG = ("notiz", "fertig", "pruef_weg", "zur_korrektur", "direkt_vidieren", "senf_falsch", "satz_falsch", "titel", "titel_ersetzen",
        "nur_text", "funktion", "unveraendert")                                  # erledigt der Code, die KI braucht es nicht


class Protokoll:
    """Was der Arzt der Reihe nach gesagt hat: Diktat, Anweisungen, übernommene/einzuarbeitende Vorschläge. Rückgängig nimmt
    denselben Schritt zurück wie im regelbasierten Weg (Tiefe des Rückgängig-Stapels)."""

    def __init__(self, D, rueck, punkte):
        self.D, self.rueck, self.punkte = D, rueck, {p.nr: p for p in punkte or []}
        self.eintraege, self.offen, self.kuerzen, self.korr = [], None, None, None
        self.entfernt, self.dazu_anweisung = [], ""      # zusatzdiktat-n1: „Das Knie noch einmal“, Korrektur im sichtbaren Text

    def _dazu(self, art, text, **kw):
        if len(self.rueck) == self.offen[0]:             # Schritt ohne eigene Wirkung im alten Weg → trotzdem rücknehmbar
            self.rueck.append(lambda: None)
        self.eintraege.append(dict(kw, art=art, text=text, tiefe=len(self.rueck)))

    def korrigiert(self, neu, alt=None):
        self.korr = (neu, alt)

    def _eintrag(self, text=None):
        """Letzter noch geltender Diktat-Eintrag (mit diesem Wortlaut) → Index oder None."""
        weg, n = {x["von"] for x in self.eintraege if x["art"] == "weg"}, lambda t: " ".join((t or "").split()).rstrip(" .").lower()
        return next((i for i in range(len(self.eintraege) - 1, -1, -1) if self.eintraege[i]["art"] == "diktat" and i not in weg
                     and (text is None or n(self.eintraege[i]["text"]) == n(text))), None)

    def markierung(self, alt, neu):
        self.offen = (len(self.rueck), "anweisung", f"Ersetze „{alt.strip()}“ durch „{neu.strip()}“.")

    def abschliessen(self):
        self._dazu(self.offen[1], self.offen[2])

    def saetze(self, liste, befehl, ev):
        for s in liste:
            b = befehl(s)
            vor, tiefe = list(self.D), len(self.rueck)
            self.offen = (tiefe,)
            ziel = self._ziel(b, (ev or {}).get("gesehen") or "")
            yield s
            if self.korr is not None:                    # gesprochene Selbstkorrektur: der berichtigte Satz statt des alten
                (neu, alt), self.korr = self.korr, None
                k = self._eintrag(alt) if neu else None
                if self.dazu_anweisung:
                    self._dazu("anweisung", self.dazu_anweisung)
                    self.dazu_anweisung = ""
                if neu and k is not None:
                    self._dazu("weg", self.eintraege[k]["text"], von=k)
                    self._dazu("diktat", neu if neu.rstrip().endswith((".", "!", "?")) else neu.rstrip() + ".")
            elif b is not None and b.art == "neu_teil":
                for i, t in enumerate(self.entfernt):
                    k = self._eintrag(t)
                    if k is not None:
                        self.eintraege.append({"art": "weg", "text": self.eintraege[k]["text"], "von": k, "tiefe": len(self.rueck) + bool(getattr(self.rueck, "mit", None))})
                self.entfernt = []
            elif b is None:
                self._vorschlag_kuerzen()
                self._dazu("diktat", s if s.rstrip().endswith((".", "!", "?")) else s.rstrip() + ".")
            elif b.art == "rueckgaengig":
                self.eintraege = [x for x in self.eintraege if x["tiefe"] <= len(self.rueck)]
            elif b.art == "neu_ordnen":
                self._dazu("anweisung", NEU_ORDNEN)      # eigene Zeile = neuer Lauf (gleicher Prompt hätte dieselbe Antwort)
            elif b.art in ("senf_alle", "senf_nr", "senf_ausser", "senf_ohne_teil"):
                neu = [x for x in self.D if not any(x is y for y in vor) and x.nr is not None]
                ein, erst = bool(getattr(b, "einarbeiten", False)), True
                for nr in dict.fromkeys(x.nr for x in neu):
                    xs = [x for x in neu if x.nr == nr]
                    p = self.punkte.get(nr)
                    ist_ein = ein and any(x.herkunft == "einarb" for x in xs) and p is not None
                    text, erg = (p.befund, p.ergebnis) if ist_ein else (xs[0].text, xs[0].erg)
                    kopf = xs[0].kopf
                    if ist_ein:                          # ganzer Name – die Einzelsätze tragen bei Sammelnamen nur ihren Teil
                        import nur_befund as nb  # noqa: PLC0415
                        kopf = nb._senf_kopf(p.untersuchung)
                    kw = {"nr": nr, "kopf": kopf, "erg": erg or "", "befund": bool(p.befund) if ist_ein else not xs[0].nur_ergebnis}
                    if erst:
                        self._dazu("einarb" if ist_ein else "senf", text or erg, **kw)
                    else:
                        self.eintraege.append(dict(kw, art="einarb" if ist_ein else "senf", text=text or erg, tiefe=len(self.rueck)))
                    erst = False
            elif b.art == "streiche_letzten":
                k = next((i for i in range(len(self.eintraege) - 1, -1, -1) if self.eintraege[i]["art"] != "anweisung"), None)
                if k is not None:                       # als Anweisung mit Wortlaut, damit Rückgängig den Satz zurückholt
                    self._dazu("weg", self.eintraege[k]["text"], von=k)
            elif b.art == "punkt_streichen" and b.wort == "senf" and any(x["art"] in ("senf", "einarb") and x["nr"] in b.nummern for x in self.eintraege):
                erst = True                              # senf-ansage-prueffaelle-n1: „Vorschlag 2 streichen“ = nie übernommen
                for k in [k for k, x in enumerate(self.eintraege) if x["art"] in ("senf", "einarb") and x["nr"] in b.nummern]:
                    if erst:
                        self._dazu("weg", self.eintraege[k]["text"], von=k)
                    else:
                        self.eintraege.append({"art": "weg", "text": self.eintraege[k]["text"], "von": k, "tiefe": len(self.rueck)})
                    erst = False
            elif b.art not in _WEG:
                bleibt, kw = self._bleibt(vor) if b.art == "streiche_text" else "", {}
                if b.art == "streiche_text":
                    kw = {"streicht": b.alt}
                elif b.art in ("streiche_wort", "punkt_streichen") and (b.wort if b.art == "streiche_wort" else ziel):
                    kw = {"streicht_satz": b.wort if b.art == "streiche_wort" else ziel, "satz_art": b.art}
                self._dazu("anweisung", (s.rstrip(". ") + "." + (f" (gemeint: „{ziel}“)" if ziel else "") + bleibt), **kw)

    def _vorschlag_kuerzen(self):
        """Die im Vorschlag genannte Diagnose ist jetzt diktiert („Standardbeschreibung übernehmen“): dort steht nur noch der Rest."""
        if self.kuerzen is None:
            return
        (nr, f), self.kuerzen = self.kuerzen, None
        weg = {x["von"] for x in self.eintraege if x["art"] == "weg"}
        for k in [k for k, x in enumerate(self.eintraege) if x["art"] in ("senf", "einarb") and x["nr"] == nr and k not in weg]:
            x = self.eintraege[k]
            t, e = f(x["text"]), f(x.get("erg") or "")
            self.eintraege.append({"art": "weg", "text": x["text"], "von": k, "tiefe": len(self.rueck)})
            if t or e:
                self.eintraege.append(dict(x, text=t or e, erg=e if t else "", tiefe=len(self.rueck)))

    def _bleibt(self, vor):
        """Was vom gekürzten Satz stehen bleibt – das entscheidet das Programm, nicht die KI."""
        alt = {id(x) for x in vor}
        neu = [x for x in self.D if id(x) not in alt]
        return f" (es bleibt: „{' '.join(dict.fromkeys(x.text for x in neu))}“)" if neu else ""

    @staticmethod
    def _ziel(b, gesehen):
        """„Korrigiere/Streiche Punkt 3“: Wortlaut des Punkts, wie der Arzt ihn gerade sieht (eindeutig, sonst "")."""
        if b is None or b.art not in ("punkt_korrigieren", "punkt_streichen") or b.wort == "senf" or not gesehen:
            return ""
        out = []
        for n in b.nummern:
            t = re.findall(rf"(?m)^\s*{int(n)}\.\s+(.+)$", gesehen)
            if len(t) != 1:
                return ""
            out.append(t[0].strip())
        return "“, „".join(out)

    def log(self):
        weg = {x["von"] for x in self.eintraege if x["art"] == "weg"}
        ein = {x["nr"] for x in self.eintraege if x["art"] == "einarb"}
        return [x for i, x in enumerate(self.eintraege)
                if i not in weg and x["art"] != "weg" and not (x["art"] == "senf" and x["nr"] in ein)]


# ───────────────────────────── Schalter ─────────────────────────────
def einstellung():
    import nur_befund as nb      # noqa: PLC0415
    return nb.regeln().get("ganzes_diktat") or {}


def an(kuerzel, uebung=None):
    """Schalter je Arzt: „uebung“ gilt nur im Übungsdienst, „ordi“ in der EXE."""
    k = str(kuerzel or "").strip().lower()
    e = einstellung()
    u = UEBUNG.get() if uebung is None else uebung
    if isinstance(u, str) and u:                 # in der Übung zählt, wer angemeldet ist, nicht der Arzt des Falls
        k = u.strip().lower()
    ort = "uebung" if u else "ordi"
    if not u and (k in _ORDI_AUS or uebung is None and not ORDI.get()):    # gerechnet wird in der Ordi nur in der EXE-Sitzung so
        return False
    return bool(k) and k in [str(x).strip().lower() for x in e.get(ort) or []]


def ordi_sperren(kuerzel, aus):
    """Ordi-Schalter dieses Kürzels aus (True) bzw. wieder wie in nur_befund_regeln.json (False). Schaltet nie etwas ein."""
    k = str(kuerzel or "").strip().lower()
    if k:
        (_ORDI_AUS.add if aus else _ORDI_AUS.discard)(k)


def funktionen_sperren(kuerzel, namen):
    """kaiscribe-ordi-gleichstand-n1: Rückweg je Funktion ohne neue EXE (nur in der EXE-Sitzung, schaltet nie etwas ein)."""
    _FUNK_AUS[str(kuerzel or "").strip().lower()] = frozenset(namen or ())


def funktion_aus(kuerzel, name):
    return name in _FUNK_AUS.get(str(kuerzel or "").strip().lower(), ())


def wie_uebung(kuerzel):
    """Rechnet dieser Lauf mit den Regeln der Übung für dieses Kürzel? (Übungsdienst oder EXE mit ganzem Diktat)"""
    return kuerzel in (UEBUNG.get(), ORDI.get())


def ordi_frist():
    """Sekunden, die EOL in der EXE höchstens auf die KI wartet (danach bisheriger Befund + Prüfzeile)."""
    try:
        return max(5.0, min(60.0, float(einstellung().get("ordi_frist_s") or 20)))
    except (TypeError, ValueError):
        return 20.0


def modell():
    e = einstellung()
    return {"modell": str(e.get("modell") or "claude-opus-5-6"), "effort": str(e.get("effort") or "low")}


# ───────────────────────────── Ausgangslage: Untersuchungen + nummerierte Sätze ─────────────────────────────
def kopf():
    if "ganz" not in bs._KOPF:
        roh = ""
        p = bs._prompt_datei()
        if p:
            with open(p, encoding="utf-8") as f:
                roh = f.read()
        bs._KOPF["ganz"] = (AUFTRAG + "## WORTLAUT- UND KONFLIKTREGELN DER ORDINATION (für die Beschreibungen; bei "
                            "Widerspruch gelten die Punkte 1–9 oben)\n" + bs.regeln_aus_prompt(roh) + "\n")
    return bs._KOPF["ganz"]


def _teile(intern):
    """intern → [{titel, befund: [Satz], ergebnis: [Punkt]}] (Zeilen „⚠ …“ zählen nicht)."""
    out, akt, sek = [], None, "b"
    for z in (intern or "").split("\n"):
        s = z.strip()
        if bs._ist_titel(z):
            akt, sek = {"titel": s[3:].strip(), "befund": [], "ergebnis": [], "nl": set()}, "b"
            out.append(akt)
            continue
        kl = s.lower().rstrip(":")
        if kl in ("## befund", "## ergebnis"):
            if akt is None:
                akt = {"titel": "", "befund": [], "ergebnis": [], "nl": set()}
                out.append(akt)
            sek = "b" if kl == "## befund" else "e"
            continue
        if not s or s.startswith("⚠") or akt is None:
            continue
        if sek == "e":
            akt["ergebnis"].append(bs._NUM.sub("", s).strip())
        else:
            akt["nl"].add(len(akt["befund"]))              # hier beginnt eine Zeile („HWS:“, „Symphysenspalt: …“)
            akt["befund"] += [x for a, e in br.saetze_mit_lage(z) for x in ob_saetze(z[a:e])]
    return out


def ob_saetze(satz):
    """„Die Milz o. B. Das Pancreas …“ = zwei Sätze – sonst fällt mit dem Pankreas auch die Milz weg (Georg 27.12.2026)."""
    return [x.strip() for x in re.split(r"(?<=o\.\sB\.|.o\.B\.)\s+(?=[A-ZÄÖÜ])", satz) if x.strip()]


def text_aus(teile):
    out = []
    for t in teile:
        z = ([f"## {t['titel']}", ""] if t["titel"] else [])
        nl = t.get("nl") or set()
        bef = "".join(("" if not i else "\n" if i in nl else " ") + s for i, s in enumerate(t["befund"]))
        z += ["## Befund", bef, "", "## Ergebnis"] + list(t["ergebnis"])
        out.append("\n".join(z))
    return "\n\n".join(out)


def _tw(t):
    return {w for w in re.findall(r"[a-zäöüß]{4,}", (t or "").lower()) if w not in _TITEL_STOPP}


_TITEL_STOPP = {"rechts", "links", "beidseits", "ebenen", "stehend", "liegend", "eine", "zwei", "drei", "inkl"}


def _zuordnen(titel, basis):
    """Titel des fertigen Gerüsts → Abschnitt der Ausgangslage (Reihenfolge, sonst größte Titel-Übereinstimmung)."""
    if len(titel) == len(basis):
        return list(range(len(basis)))
    frei, out = set(range(len(basis))), []
    for t in titel:
        k = max(frei, key=lambda i: (len(_tw(t) & _tw(basis[i]["titel"])), -i), default=None)
        if k is not None and not (_tw(t) & _tw(basis[k]["titel"])):
            k = None
        frei.discard(k)
        out.append(k)
    return out


class Lage:
    """Ausgangslage eines Laufs: Abschnitte (Titel vom regelbasierten Weg), nummerierte Sätze, Diktat."""

    def __init__(self, basis_intern, alt_intern, normal, ibl_saetze=(), log=(), hand=False, fremd="", klang=()):
        self.klass_an, self.klass, self.klass_fehlt = False, set(), []   # Lehrbuch-Beschreibungen (nur_befund.klassifikation_an)
        self.klang = klang                       # Hörfehler-Paare des diktierenden Arztes (misheard.person_regeln)
        self.fremd = fremd                       # Abschnitte mit eigenen Regeln (Mammo …): nicht für die KI, nur für die Prüfung
        self.basis = _teile(basis_intern)
        self.alt = _teile(alt_intern)
        ibl = {_n(x) for x in ibl_saetze or ()}
        self.saetze, self.punkte, self.abschnitte = {}, {}, []
        nr = 0
        for i, k in enumerate(_zuordnen([t["titel"] for t in self.alt], self.basis)):
            b = self.basis[k] if k is not None else {"befund": [s for s in self.alt[i]["befund"] if _n(s) in normal],
                                                     "ergebnis": [], "nl": set()}
            a = {"key": chr(65 + i) if i < 26 else f"A{i}", "titel": self.alt[i]["titel"], "b": [], "e": []}
            for teil, ziel in ((b["befund"], "b"), (b["ergebnis"], "e")):
                for j, s in enumerate(teil):
                    nr += 1
                    if any(x and (x in _n(s) or len(_n(s)) > 12 and _n(s) in x) for x in ibl):
                        art = "I"
                    elif hand and _n(s) not in normal:
                        art = "H"
                    else:
                        art = "N"
                    self.saetze[nr] = {"nr": nr, "text": s, "art": art, "sek": ziel, "key": a["key"],
                                       "nl": ziel == "b" and j > 0 and j in b["nl"]}
                    a[ziel].append(nr)
            self.abschnitte.append(a)
        self.log = [dict(x) for x in log]
        for x in self.log:                         # übernommene Vorschläge = feste Sätze mit Nummer
            if x["art"] == "senf":
                nr += 1
                self.saetze[nr] = {"nr": nr, "text": x["text"], "art": "V", "sek": "b" if x.get("befund", True) else "e",
                                   "key": None}
                x["nr_b"] = nr
                if x.get("erg"):
                    nr += 1
                    self.saetze[nr] = {"nr": nr, "text": x["erg"], "art": "V", "sek": "e", "key": None}
                    x["nr_e"] = nr
        self.normal = normal
        self.gekuerzt = {}                         # von Hand geänderter Satz, aus dem der Arzt etwas streicht → was davon bleibt
        for x in self.log if hand else ():
            if x.get("streicht") and "(es bleibt:" not in x["text"]:
                import nur_befund as nb  # noqa: PLC0415
                alles = self.quelle()
                for n, y in self.saetze.items():
                    if y["art"] in ("H", "N") and not _NEG.search(y["text"]):
                        neu = self.gekuerzt.get(n, y["text"])
                        for w in _ziele(x["streicht"]):
                            neu = nb.streichen_text(neu, w, alles)[0]
                        if neu != " ".join(y["text"].split()):
                            self.gekuerzt[n] = neu
                rest = list(dict.fromkeys(t for t in self.gekuerzt.values() if t))
                if rest:
                    x["text"] += f" (es bleibt: „{' '.join(rest)}“)"

    def unantastbar(self):
        """Normaltext und Messung (Vergleichsform) – ohne die von Hand geänderten Sätze, aus denen gestrichen wird."""
        return ({_n(x["text"]) for x in self.saetze.values() if x["art"] in ("I", "N")} | self.normal) - {_n(self.saetze[n]["text"]) for n in self.gekuerzt}

    def diktat(self):
        return [t for a, f in (("diktat", lambda x: x["text"]), ("einarb", lambda x: x.get("erg") or x["text"]))
                for i, x in enumerate(self.log) if x["art"] == a for t in [self.nach_streichen(i, f(x))] if t]

    def streichungen(self, i=-1):
        """[(Stelle, Gestrichenes)] nach Eintrag i, das danach nicht neu diktiert ist (senf-ansage-prueffaelle-n1)."""
        import nur_befund as nb      # noqa: PLC0415
        return [(j, w) for j, y in enumerate(self.log) if j > i and y.get("streicht") for w in _ziele(y["streicht"])
                if not any(z["art"] == "diktat" and nb.finden(z["text"], w) for z in self.log[j + 1:])]

    def nach_streichen(self, i, text):
        """Text des Eintrags i ohne das, was der Arzt danach gestrichen hat."""
        if not any(y.get("streicht") or y.get("streicht_satz") for y in self.log[i + 1:]):
            return text
        import nur_befund as nb      # noqa: PLC0415
        x = self.log[i]
        for y in self.log[i + 1:]:
            for w in _ziele(y.get("streicht")):
                text = nb.streichen_text(text, w, x["text"] + " " + (x.get("erg") or ""))[0]
            if y.get("streicht_satz"):
                text = " ".join(z for a, e in br.saetze_mit_lage(text) for z in [text[a:e].strip()] if z and not _satz_weg(z, y))
        return text

    def anweisungen(self):
        return [x["text"] for x in self.log if x["art"] == "anweisung"]

    def quelle(self):
        """Alles, woraus der Befund bestehen darf (Diktat, Anweisungen, feste Sätze)."""
        return " ".join([x["text"] + " " + (x.get("erg") or "") for x in self.log if x["art"] != "senf"]
                        + [s["text"] for s in self.saetze.values()])


def _ziele(was):
    import nur_befund as nb      # noqa: PLC0415
    was = nb._ST_ARTIKEL.sub("", (was or "").strip(" .,;:"))
    return [w for w in re.split(r"\s*,\s*|\s+(?:und|sowie)\s+", was) if w.strip()] if re.search(r"\s(?:und|sowie)\s|,", was) else [was] if was else []


def _satz_weg(satz, y):
    """Trifft „Streiche den Satz mit X“ / „Streiche Punkt 2“ (Wortlaut des Punkts) diesen Satz?"""
    if y.get("satz_art") == "streiche_wort":
        import nur_befund as nb      # noqa: PLC0415
        return bool(nb.finden(satz, y["streicht_satz"]))
    d = diagnosen(satz)
    return _fast_gleich(satz, y["streicht_satz"]) or bool(d) and all(_dx_da(k, y["streicht_satz"]) for k, _w in d) \
        and set(_SEGMENT.findall(satz)) == set(_SEGMENT.findall(y["streicht_satz"])) and bs._seiten(satz) <= bs._seiten(y["streicht_satz"])


def _nur_beiwort(w, lage):
    """Betrifft die Streichung nur Eigenschaftswörter? → diese, sonst "". („kantenverbindende Spondylophyten“ neben Spondylose)"""
    import nur_befund as nb      # noqa: PLC0415
    worte = w.split()
    if not any(x[:1].isupper() for x in worte[1:] or worte):
        return w if len(re.sub(r"[^a-zäöüß]", "", w.lower())) >= 6 and not nb.grad_wort(worte[-1]) and not bs._seiten(w) else ""
    if len(worte) > 1 and any(b.search(worte[-1]) and d.search(lage.quelle()) for b, d in nb._ST_BLEIBT):
        return " ".join(worte[:-1])
    return ""


def streichen_durchsetzen(intern, lage, alles=False):
    """Gestrichenes steht nach der KI und nach den hinterlegten Beschreibungen nie im Befund. Eigenschaftswörter nimmt das Programm
    sofort heraus; ganze Befunde (alles=True) erst, wenn auch die Reparatur sie stehen lässt. Normaltext und Messung bleiben."""
    ziele = [z for _j, w in lage.streichungen() for z in [_nur_beiwort(w, lage) or (w if alles else "")] if z]
    if not ziele:
        return intern
    import nur_befund as nb      # noqa: PLC0415
    fest = lage.unantastbar()
    teile, anders = _teile(intern), False
    for t in teile:
        for teil in ("befund", "ergebnis"):
            nl, aus = set(), []
            for j, satz in enumerate(t[teil]):
                neu = satz
                if _n(satz) not in fest and not _NEG.search(satz):
                    for z in ziele:
                        if neu and (alles or not nb.grad_wort(z.split()[-1])) and (_n(satz) not in lage.klass or _nur_beiwort(z, lage)):
                            neu = nb.streichen_satz(neu, z, lage.quelle())[0]
                if neu:
                    if teil == "befund" and j in t["nl"]:
                        nl.add(len(aus))
                    aus.append(neu)
                    if neu != satz and _n(satz) in lage.klass:
                        lage.klass.add(_n(neu))
                anders = anders or neu != satz
            t[teil] = aus
            if teil == "befund":
                t["nl"] = nl
    return text_aus(teile) if anders else intern


def _n(s):
    return bs._n(s)


_KLANG_NIE = re.compile(r"\bk(?:l)?ein|\brechts|\blinks|beidseit|\bbds", re.I)      # Verneinung/Seite entscheidet nie der Klang


def klang_block(paare):
    """kaiscribe-hoerfehler-rg-n1 (Georg 26.12.2026): „so klingt Dr. Riegler“ – seine Hörfehler als Muster für neue. Steht im
    festen Anfang (Cache); ohne Paare byte-gleich wie bisher. paare = misheard.person_regeln()["paare"]."""
    z = []
    for gehoert, gemeint, _sicher in paare or ():
        x = f"„{gehoert}“ = „{gemeint}“"
        if not _KLANG_NIE.search(gehoert + " " + gemeint) and x not in z:
            z.append(x)
    if not z:
        return ""
    return ("\n## SO KLINGT DIESER ARZT (bekannte Hörfehler der Spracherkennung)\n" + "; ".join(z[-60:]) + ".\n"
            "Klingt eine Stelle ähnlich und ergibt wörtlich keinen Sinn, schreib die gemeinte Diagnose mit ihrer richtigen Beschreibung "
            "(unter \"gehoert\" nennen), nicht den falsch gehörten Wortlaut. Bei Zweifel, und bei Seite, Grad, Höhe, Zahl und Verneinung "
            "immer: Wortlaut lassen und unter \"pruefen\" nennen.\n")


def prompt(lage):
    z = [(kopf() + klang_block(lage.klang)).rstrip("\n"), "<abschnitt>"]
    for a in lage.abschnitte:
        z.append(f"[{a['key']}] {a['titel'] or '(ohne Titel)'}")
        z.append("Befund:")
        z += [f"{n} ({lage.saetze[n]['art']}) {lage.saetze[n]['text']}" for n in a["b"]] or ["(leer)"]
        z.append("Ergebnis:")
        z += [f"{n} ({lage.saetze[n]['art']}) {lage.saetze[n]['text']}" for n in a["e"]] or ["(leer)"]
    z.append("</abschnitt>")
    w = []
    for a in lage.abschnitte:
        w += [x for x in bs._ordi_wortlaute(a["titel"]) if x not in w]
    if w:
        z += ["<ordi_wortlaute>"] + w[:120] + ["</ordi_wortlaute>"]
    if lage.fremd:
        z.append("Weitere Untersuchungen dieses Patienten bearbeitet das Programm selbst – was dorthin gehört, lässt du weg: "
                 + "; ".join(x["titel"] for x in _teile(lage.fremd)))
    z.append("<diktat>")
    for x in lage.log:
        if x["art"] == "senf":
            z.append(f"[Vorschlag übernommen{', ' + x['kopf'] if x.get('kopf') else ''}] {x['nr_b']} (V) {x['text']}"
                     + (f" · Ergebnis {x['nr_e']} (V) {x['erg']}" if x.get("nr_e") else ""))
        elif x["art"] == "einarb":
            z.append(f"[Vorschlag einarbeiten{', ' + x['kopf'] if x.get('kopf') else ''}] {x['text']}"
                     + (f" · Ergebnis: {x['erg']}" if x.get("erg") and x["erg"] != x["text"] else ""))
        else:
            z.append(("[Anweisung] " if x["art"] == "anweisung" else "") + x["text"])
    if not lage.log:
        z.append("(kein neues Diktat – nur ordnen und Widersprüche beseitigen)")
    z.append("</diktat>")
    return "\n".join(z) + "\n"


# ───────────────────────────── Teile gleichzeitig (kaiscribe-gross-schnell-n1) ─────────────────────────────
# Karte #949 (Abnahme 26.12.2026): große Untersuchungen (ganze WS, LWS + Becken) brauchten in einem Aufruf bis 35 s. Hat der
# Arzt jede Untersuchung bzw. Region angesagt („LWS. … Becken. …“), steht die Zuordnung fest → je Teil ein eigener Aufruf,
# alle gleichzeitig; die Prüfung läuft danach über den GANZEN Befund, eine Reparatur bleibt ein Aufruf für alles.
_TEIL = """
<nur_teil>
Dieser Aufruf schreibt NUR {was}. Die übrigen Teile werden gleichzeitig getrennt geschrieben.
Vom Diktat gehören genau diese Sätze hierher:
{saetze}
{grenze}Antworte im selben JSON-Format, "abschnitte" enthält nur den Schlüssel "{key}".
</nur_teil>
"""
_WS_NAME = {"hws": "HWS", "bws": "BWS", "lws": "LWS"}
_FUELL = {"der", "die", "das", "des", "und", "in", "im", "mit", "röntgen", "eine", "zwei", "ebenen", "a.p", "seitlich"}


def _ansage_ziel(satz, ziele):
    """„LWS.“ / „Sonographie des Abdomens.“ / „Sprunggelenk, …“ → Index des einzigen passenden Ziels, sonst None.
    ziele = [Titel]. Jedes Wort der Ansage muss Anfang eines Titelworts sein (Thorax ≠ Hemithorax)."""
    m = re.match(r"^\s*([A-ZÄÖÜa-zäöüß.\- ]{2,70}?)\s*(?:[:,]\s|[.:]?\s*$)", satz)
    if not m:
        return None
    kopf_ = m.group(1)
    w = [x for x in re.findall(r"[a-zäöüß]+", kopf_.lower()) if x not in _FUELL]
    if not w or len(w) > 4:
        return None
    treffer = []
    for i, t in enumerate(ziele):
        tw = re.findall(r"[a-zäöüß]+", t.lower()) + [k for k, rx in _WS.items() if re.search(rx, t, re.I)]
        if all(any(y.startswith(x) or (len(x) >= 6 and y.startswith(x.rstrip("esn")) and len(x.rstrip("esn")) >= 5) for y in tw) for x in w):
            treffer.append(i)
    return treffer[0] if len(treffer) == 1 else None


def _nach_ansage(lage, ziele):
    """Diktatsätze je Ziel, wenn die Ansagen alles eindeutig zuordnen, sonst None. Sätze vor der ersten Ansage gehören
    zum ersten Ziel – nur wenn alle anderen angesagt sind."""
    saetze = [x["text"][a:e].strip() for x in lage.log for a, e in br.saetze_mit_lage(x["text"])]
    out, akt, angesagt = [[] for _ in ziele], None, set()
    for s in saetze:
        if not s:
            continue
        k = _ansage_ziel(s, ziele)
        if k is not None:
            akt = k
            angesagt.add(k)
        elif akt is None:
            akt = 0
        out[akt].append(s)
    if not angesagt or (0 not in angesagt and len(angesagt) < len(ziele) - 1):
        return None
    if saetze and out[0] and _ansage_ziel(saetze[0], ziele) is None and len(angesagt - {0}) < len(ziele) - 1:
        return None
    return out


def teile_an():
    """Nur in der Übung bzw. in der EXE-Sitzung mit ganzem Diktat und nur mit Schalter ganzes_diktat.teile."""
    return bool(UEBUNG.get() or ORDI.get()) and bool(einstellung().get("teile"))


def aufteilen(lage):
    """→ [{key, abschnitt, teil, saetze, b, e, was}] mit mindestens zwei diktierten Teilen, sonst None (ein Aufruf)."""
    if lage.fremd or not lage.log or any(x["art"] != "diktat" for x in lage.log):
        return None
    if len(lage.abschnitte) > 1:
        je = _nach_ansage(lage, [a["titel"] for a in lage.abschnitte])
        if je is None:
            return None
        out = [{"key": a["key"], "abschnitt": a["key"], "teil": "", "saetze": s, "b": a["b"], "e": a["e"],
                "was": f"die Untersuchung [{a['key']}] {a['titel']}"} for a, s in zip(lage.abschnitte, je)]
    elif lage.abschnitte:
        a = lage.abschnitte[0]
        kopf_nr = {}                                   # „HWS:“/„BWS:“/„LWS:“ als eigene Zeilen des Gerüsts
        for i, n in enumerate(a["b"]):
            m = re.fullmatch(r"\s*(HWS|BWS|LWS):\s*", lage.saetze[n]["text"])
            if m:
                kopf_nr.setdefault(m.group(1).lower(), i)
        regionen = sorted(kopf_nr, key=kopf_nr.get)
        if len(regionen) < 2:
            return None
        je = _nach_ansage(lage, [_WS_NAME[r] for r in regionen])
        if je is None:
            return None
        vor = a["b"][:kopf_nr[regionen[0]]]
        out = []
        for i, r in enumerate(regionen):
            bis = kopf_nr[regionen[i + 1]] if i + 1 < len(regionen) else len(a["b"])

            def meins(n, r=r):                         # Messung/Ergebnis einer Region (z. B. IB-Lab-Skoliose der BWS)
                da = [k for k, rx in _WS.items() if re.search(rx, lage.saetze[n]["text"], re.I)]
                return da == [r]
            b = [n for n in vor if meins(n)] + a["b"][kopf_nr[r]:bis]
            out.append({"key": f"{a['key']}{i + 1}", "abschnitt": a["key"], "teil": _WS_NAME[r], "saetze": je[i], "b": b,
                        "e": [n for n in a["e"] if meins(n)],
                        "was": f"den Teil {_WS_NAME[r]} der Untersuchung [{a['key']}] {a['titel']}"})
    else:
        return None
    return out if sum(bool(t["saetze"]) for t in out) >= 2 else None


def prompt_teil(p, t):
    grenze = ""
    if t["teil"]:
        grenze = (f"\"befund\": nur die Sätze dieses Teils, beginnend mit der Zeile „{t['teil']}:“ – vorhandene Nummern dieses Teils: "
                  f"{', '.join(map(str, t['b']))}.\n\"ergebnis\": nur die Diagnosen der {t['teil']}"
                  + (f" (vorhandene Nummern: {', '.join(map(str, t['e']))})" if t["e"] else "") + "; nenne im Ergebnis die Region, wenn "
                  "kein Segment dabeisteht.\n")
    return p + _TEIL.format(was=t["was"], saetze=re.sub(r"(\d\.)\n", r"\1 ", "\n".join(t["saetze"])), grenze=grenze, key=t["key"])


def zusammenfuehren(lage, plan, antworten):
    """Antworten der Teile (roh, None = nicht diktierter Teil) → eine Antwort wie aus einem Aufruf (JSON-Text). Unlesbar → None."""
    ges = {"abschnitte": {}, "gehoert": [], "pruefen": []}
    ws = {}
    for t, roh in zip(plan, antworten):
        x = {}
        if roh is not None:
            a = lesen(roh)
            if a is None:
                return None
            if t["teil"] and t["key"] not in a["abschnitte"] and t["abschnitt"] in a["abschnitte"]:
                return roh                             # Antwort für die ganze Untersuchung (Attrappe/gespeicherte Antwort)
            x = a["abschnitte"].get(t["key"]) or {}
            ges["gehoert"] += [y for y in a["gehoert"] if y not in ges["gehoert"]]
            ges["pruefen"] += [y for y in a["pruefen"] if y not in ges["pruefen"]]
        if t["teil"]:
            fremd = {n for u in plan if u is not t for n in u["b"] + u["e"]}
            ws.setdefault(t["abschnitt"], []).append(
                {k: [y for y in x.get(k, t[s]) if not (isinstance(y, int) and y in fremd)] for k, s in (("befund", "b"), ("ergebnis", "e"))})
        elif x:
            ges["abschnitte"][t["key"]] = x
    for key, teile in ws.items():
        a = next(y for y in lage.abschnitte if y["key"] == key)
        alle_b, alle_e = [y for x in teile for y in x["befund"]], [y for x in teile for y in x["ergebnis"]]
        mein_b, mein_e = {n for t in plan for n in t["b"]}, {n for t in plan for n in t["e"]}
        erste = next(i for i, n in enumerate(a["b"]) if re.fullmatch(r"\s*(?:HWS|BWS|LWS):\s*", lage.saetze[n]["text"]))
        vor = [n for n in a["b"][:erste] if n in alle_b or n not in mein_b]        # Sätze vor der ersten Region bleiben vorn
        rest = [n for n in a["e"] if n not in mein_e and lage.saetze[n]["art"] != "N"]   # „Anmerkung: …“ am Schluss
        if not alle_e:
            rest = [n for n in a["e"] if n not in mein_e]
        ges["abschnitte"][key] = {"befund": vor + [y for y in alle_b if y not in vor],
                                  "ergebnis": alle_e + [n for n in rest if n not in alle_e]}
    return json.dumps(ges, ensure_ascii=False)


# ───────────────────────────── Antwort ─────────────────────────────
def lesen(text):
    t = re.sub(r"^```[a-zA-Z]*\s*|\s*```\s*$", "", (text or "").strip())
    i, j = t.find("{"), t.rfind("}")
    try:
        d = json.loads(t[i:j + 1]) if 0 <= i < j else None
    except ValueError:
        return None
    if not isinstance(d, dict) or not isinstance(d.get("abschnitte"), dict):
        return None
    out = {"abschnitte": {}, "gehoert": [], "pruefen": []}
    for k, a in d["abschnitte"].items():
        if not isinstance(a, dict):
            return None
        x = {}
        for teil in ("befund", "ergebnis"):
            if teil not in a:
                continue
            if not isinstance(a[teil], list) or not all(isinstance(y, (int, str)) and not isinstance(y, bool) for y in a[teil]):
                return None
            x[teil] = [int(y) if isinstance(y, str) and re.fullmatch(r"\s*\d+\s*", y) else y for y in a[teil]]
        out["abschnitte"][str(k).strip("[] ")] = x
    out["gehoert"] = [[str(y) for y in x[:2]] for x in d.get("gehoert") or [] if isinstance(x, (list, tuple)) and len(x) >= 2]
    out["pruefen"] = [" ".join(str(x).split())[:200] for x in d.get("pruefen") or [] if str(x).strip()]
    return out


def _punkt(s):
    s = bs._NUM.sub("", " ".join(str(s).replace("#", "").replace("⚠", "").split())).strip()
    if s and not s.endswith((".", "!", "?", ":")):
        s += "."
    return s[:1].upper() + s[1:]


def zusammenbauen(lage, antwort):
    """Antwort → (teile, unbekannte Nummern). Titel/Reihenfolge/Gliederung kommen immer vom Code."""
    teile, unbekannt = [], []
    for a in lage.abschnitte:
        x = antwort["abschnitte"].get(a["key"]) or {}
        t = {"titel": a["titel"]}
        for teil, alt in (("befund", a["b"]), ("ergebnis", a["e"])):
            out, da, umbruch = [], set(), False
            for y in x.get(teil, alt):
                neue_zeile = umbruch
                umbruch = False
                if isinstance(y, int):
                    if y not in lage.saetze:
                        unbekannt.append(y)
                        continue
                    sa = lage.saetze[y]
                    neue_zeile = neue_zeile or bool(sa.get("nl"))
                    umbruch = sa["text"].endswith(":") and bool((lage.saetze.get(y + 1) or {}).get("nl"))
                    y = sa["text"]
                    if sa["art"] == "V" and teil == "ergebnis":            # Vorschlag mit mehreren Diagnosen: je Diagnose ein Punkt
                        *vorn, y = [y[a:e].strip() for a, e in br.saetze_mit_lage(y, ordinal=True)] or [y]
                        for v in vorn:
                            if _n(_punkt(v)) not in da:
                                da.add(_n(_punkt(v)))
                                out.append(_punkt(v))
                y = _punkt(y)
                if y and _n(y) not in da:           # wörtlich doppelt nie
                    da.add(_n(y))
                    if teil == "befund" and neue_zeile and out:
                        t.setdefault("nl", set()).add(len(out))
                    out.append(y)
            t[teil] = out
        t["ergebnis"] = sorted(t["ergebnis"], key=lambda s: 0 if _VERGLEICH.match(s) else 1)   # Vergleichssatz zuerst
        teile.append(t)
    return teile, unbekannt


_VERGLEICH = re.compile(r"^(?:im\s+vergleich|unverändert\w*\s+(?:zu|zur|gegenüber|im)|gegenüber\s+der\s+vor|verglichen\s+mit)", re.I)


# ───────────────────────────── Harte Prüfung (ohne KI), Struktur a–g ─────────────────────────────
_DX = re.compile(
    r"(?:\b(?:os|pes|hallux|tendinosis|spondylosis|spondylolisthesis|steatosis|osteochondrosis|bursitis|chondrokalzinose|"
    r"coxa|genua?|status post)\s+[a-zäöü]{4,})|"
    r"\b[\wäöüß-]*(?:arthrose|chondrose|spondylose|listhese|skoliose|lordose|kyphose|porose|penie|ostose|omatose|"
    r"tendinose|nekrose|stenose|thrombose|fibrose|zirrhose|steatose|ptose|"
    r"itis|pathie|fraktur|infraktion|zyste|zysten|konkrement|konkremente|lithiasis|hernie|erguss|pneumothorax|emphysem|"
    r"sporn|infiltrat|infiltrate|atelektase|hochstand|tiefstand|luxation|ruptur|fibroadenom|adenom|hämangiom|lipom|fibrom|"
    r"myom|karzinom|metastase|metastasen|verkalkung|verkalkungen|kalzifikation|kalzifikationen|kalkdepot|plaque|plaques|"
    r"variante|anomalie|lockerung|pseudarthrose|gelenkkörper|kardiomegalie|struma|varikose|"
    r"insuffizienz|schiefstand|fehlhaltung|fehlstellung|streckhaltung|osteolyse|enostose|exostose|varus|valgus|impingement)"
    r"(?:n|en|s)?(?:zeichen)?\b", re.I)
_DX_MEHR = re.compile(r"\b[\wäöüß-]*(?:riss|läsion|malazie|raumforderung|tumor|rundherd|aneurysma|ödem|hämatom|syndrom|morbus)(?:e|en|s|es)?\b", re.I)
_ERG_NORMAL = re.compile(r"^\s*(?:(?:altersentsprechend\s+)?(?:regelrecht|unauffällig|normal)\w*\b)", re.I)
_NEG = re.compile(r"\b(?:kein\w*|ohne|nicht|nie|ausschluss|unauffällig\w*)\b", re.I)
_ORT = (   # Diagnose/Höhe → Titel der richtigen Untersuchung
    (r"\bcoxarthr|\bacetabul|trochanter|labrum|femurkopf|\bhüft", r"hüft|becken|coxa"),
    (r"gonarthr|femoropatell|retropatell|patella|quadrizeps|menisk|suprapatell|baker", r"knie|unterschenkel|oberschenkel|patella|bein"),
    (r"omarthr|humeruskopf|akromio|acromio|rotatoren|supraspinat|subakrom", r"schulter|oberarm|clavicula|klavikula"),
    (r"rhizarthr|radiokarp|\bmcp\b|heberden|bouchard|skaph|scaph", r"hand|finger|daumen|unterarm"),
    (r"hallux|fersensporn|kalkaneus|calcaneus|großzeh|\bmtp\b", r"fuß|fuss|zehe|ferse|calcaneus|sprunggelenk|vorfuß|bein"),
    (r"\bL[1-5]\s*/|\bLWK|lumbal", r"lws|lend|wirbelsäule"),
    (r"\bC[2-7]\s*/|\bHWK|unkovertebr|uncovertebr|zervikal", r"hws|halsw|wirbelsäule"),
    (r"\bTh?\d+\s*/|\bBWK", r"bws|brustw|wirbelsäule|thorax"),
    (r"pneumothorax|emphysem|lungen|pleura|kardiomeg|\brippen", r"thorax|rippen|lunge|sternum"),
    (r"steatos|gallenbl|chole[cz]yst|\bniere|nephro|\bmilz|pankrea|\bleber", r"abdom|oberbauch|bauch|leber|niere|harn|\bnbh"),
)
_WS = {"hws": r"\bHWS\b|Halswirbelsäule", "bws": r"\bBWS\b|Brustwirbelsäule", "lws": r"\bLWS\b|Lendenwirbelsäule"}
_ANSAGE = re.compile(r"beckenübersicht|funktionsaufnahme|hemithorax|\bsono\b|\bsonogra(?:ph|f)i(?:e|sch)|\bröntgen\b|ultraschall|"
                     r"\bin\s+(?:2|zwei|3|drei)\s+ebenen|doppelpunkt|\bab\s?domen\s*[:,]|^\s*(?:hüfte|knie|schulter|thorax|becken|hand|fuß)"
                     r"\s*(?:rechts|links|beidseits)?\s*[:,]|(?:streiche|korrigiere|ersetze|vorschlag|senf)\b", re.I)
_SEGMENT = re.compile(r"\b(?:HWK|BWK|LWK|C|Th|T|L|S)\s?(\d{1,2})\b")
_ZAHL = re.compile(r"\d+(?:[.,]\d+)?")
_ORDNUNG = re.compile(r"\b\d+(?=\.\s*(?:[A-ZÄÖÜ]|bis\b|und\b|,))|\b[IVX]+\b")      # 9./10. Rippe, Strahl II
_HART = {"titel", "ansage", "wurst", "fehlt", "ort", "doppelt", "erfunden", "widerspruch", "fest", "leer", "form", "seite", "beschreibung", "mass", "gestrichen", "verloren"}


def _stamm(w):
    if " " in (w or "").strip():
        return " ".join(_stamm(x) for x in w.split())
    w = re.sub(r"[^a-zäöüß ]", "", re.sub(r"\b(?:SIG|SI)-?(?=gelenk|arthrose)", "sakroiliakal", w or "", flags=re.I).lower())
    w = w.replace("iliosakral", "sakroiliakal")
    if w in ("os", "pes", "isg"):
        return w
    w = re.sub(r"(?:zeichen)$", "", w)
    for a, b in (("k", "c"), ("z", "c"), ("ph", "f"), ("ä", "a"), ("ö", "o"), ("ü", "u"), ("ß", "ss")):
        w = w.replace(a, b)
    w = re.sub(r"osis\b", "ose", w)
    return re.sub(r"(?:en|e|n|s|es)$", "", w)


def diagnosen(text):
    """Diagnosenamen eines Textes, verneinte nicht → [(Stamm, Wortlaut)]."""
    out = []
    for teil in re.split(r"[,;.:]|\bund\b(?!\s+Diskopathie)|\bsowie\b", text or ""):
        for m in _DX.finditer(teil):
            if not _NEG.search(teil[:m.start()]):
                out.append((_stamm(m.group(0)), m.group(0)))
    return out


_GLEICH = (("calcificati", "tendinos calcare"), ("vercalcung", "tendinos calcare"), ("vercalcung", "calcificati"),   # Stämme wie _stamm
           ("calcdepot", "tendinos calcare"), ("concrement", "lithias"), ("steatos hepatis", "steatos"),
           ("pathi", "chondros"), ("spondylos", "spondylarthros"), ("fibroostos", "enthesiopath"))


def _dx_da(stamm, text):
    ts = _stamm_text(text)
    if all(w in ts.split() for w in stamm.split()):
        return True
    if stamm in ts:
        return True
    kern = stamm.split(" ")[0] if " " in stamm else stamm
    for a, b in _GLEICH:
        if (stamm.startswith(a) or a in stamm) and b in ts or (b in stamm and a in ts):
            return True
    return any(difflib.SequenceMatcher(None, kern, w).ratio() > 0.84 for w in ts.split() if abs(len(w) - len(kern)) < 5)


def _stamm_text(t):
    return " ".join(_stamm(w) for w in re.findall(r"[\wäöüß-]+", t or ""))


_WS_ERLAUBT = re.compile(r"\b(?:der|unteren|oberen|mittleren|gesamten|übrigen|distalen|proximalen|und)\s+$", re.I)   # „… der LWS“ ist Ortsangabe


def _kein_widerspruch(satz, dx, intern):
    """Zwei Fehlalarme des Wächters: Leber „Form und Größe“ neben einer Steatose; Normalsatz einer ANDEREN Region der
    Gesamten Wirbelsäule (Zeile „BWS:“) neben einer Diagnose, die ihre Region nennt."""
    if re.search(r"steatos", dx, re.I) and re.search(r"leber", satz, re.I) and not re.search(r"echogen|struktur|parenchym", satz, re.I):
        return True
    if re.search(r"luxation", dx, re.I) and re.search(r"\bAC-|akromioklav|acromioclav", satz, re.I) and not re.search(r"\bAC-|akromiokl|acromiocl|schultereck", dx, re.I):
        return True                              # AC-Gelenk ≠ Schultergelenk
    nennt = {k for k, rx in _WS.items() if re.search(rx, dx, re.I)}
    if not nennt:
        return False
    akt = {k for k, rx in _WS.items() if re.search(rx, satz, re.I)}
    if not akt:
        for z in intern.split("\n"):
            m = re.match(r"\s*(HWS|BWS|LWS):\s*(.*)$", z)
            if m:
                akt = {m.group(1).lower()}
            elif z.startswith("## "):
                akt = set()
            if satz in z:
                break
    return bool(akt) and not akt & nennt


_BESCHRIEBEN = (   # Diagnose im Ergebnis → davon muss im Befund etwas stehen („Wir sagen diagnose und du beschreibst“)
    (r"steatos", r"leber|echogen"), (r"chole[cz]yst(?!ekt)|gallenblasenk", r"gallenbl|konkrement"),
    (r"nierenzyst", r"zyst"), (r"pneumothorax", r"pneumothorax|pleura|lunge|luft"), (r"emphysem", r"emphysem|zwerchfell|transparen"),
    (r"kardiomeg", r"herz|kardiomeg"), (r"osteochondros|dis[kc]opath|chondrose", r"interverteb|bandscheib|zwischenwirbel|chondros|dis[kc]o|abschlussplat|höhenminder"),
    (r"(?:cox|gon|om|rhiz|femoropatellar|radiokarpal|gelenks?)-?arthros", r"spalt|osteophyt|arthro|randzu|skleros|degenerat"),
    (r"fraktur", r"fraktur|frakt|bruch|dislo|konturunterbr|infrakt"), (r"fibroostos", r"fibroost|enthes|ausziehung|ossifik|sporn|verkalk"),
    (r"(?:\bAC-|akromioklav|acromioclav)[^,;]*arthros", r"(?:\bAC-|akromioklav|acromioclav|schultereck)[^.]*(?:spalt|osteophyt|arthro|skleros|degenerat|randzu)|(?:spalt|osteophyt|arthro|skleros|degenerat|randzu)[^.]*(?:\bAC-|akromioklav|acromioclav|schultereck)"),
    (r"(?:\bSI-|\bISG|\bSIG|sakroilia|iliosakr)[^,;]*arthros", r"\bSI-|\bISG|\bSIG|sakroilia|sacroilia|iliosakr|kreuzdarmbein"),
    (r"listhes", r"listhes|versatz|verschieb|verlager|gleit"), (r"skolio", r"skolio|konvex|krümm|achs"),
)


def _bezug(a, b):
    """Reden zwei Sätze von derselben Sache? (gemeinsamer Wortstamm ≥ 6 Zeichen bzw. beide Arthrose/Gelenkspalt)"""
    wa = {w[:7] for w in _stamm_text(a).split() if len(w) >= 6 and w[:7] not in _ALLERWELT}
    wb = {w[:7] for w in _stamm_text(b).split() if len(w) >= 6 and w[:7] not in _ALLERWELT}
    if wa & wb:
        return True
    ar = re.compile(r"arthros|gelenks?spalt|osteophyt|gelenkfläche|gelenksfläche", re.I)
    return bool(ar.search(a) and ar.search(b))


_ALLERWELT = {"normale", "normal", "unauffa", "unauff", "regelre", "regelr", "beidsei", "geringg", "gering", "massigg", "massig",
              "darstel", "ansonst", "mittelg", "hochgra", "befund", "nachwei"}


def _anhaengen(liste, art, text):
    if (art, text) not in liste:
        liste.append((art, text))


def _seg_n(s):
    """Vergleichsform: „L1 versus L2“ = „L1/L2“ = „L1/2“ (die festen Schreibweisen ändern auch einen Vorschlag 1:1)."""
    s = re.sub(r"\s+versus\s+", "/", s or "", flags=re.I)
    s = re.sub(r"\b(HWK|BWK|LWK|C|Th|T|L)\s?(\d+)\s*/\s*(?=\d)", r"\1\2/\1", s)
    return _n(re.sub(r"\s*\((?:Arthrose|K&L)[^)]*\)", "", s)).rstrip(".")


def _fast_gleich(a, b):
    a, b = _seg_n(a), _seg_n(b)
    return a == b or a in b or difflib.SequenceMatcher(None, a, b).ratio() >= 0.8


def _vorschlag_da(text, saetze):
    """Übernommener Vorschlag Satz für Satz im Befund (bis auf feste Schreibweisen)."""
    return all(any(_fast_gleich(x, y) for y in saetze) for x in (text[a:e].strip() for a, e in br.saetze_mit_lage(text)) if x)


_MASS = re.compile(r"((?:\d+(?:[.,]\d+)?\s*(?:[x×*]|mal|bis|und|zu|-|–)\s*)*\d+(?:[.,]\d+)?)\s*(mm|cm|millimeter\w*|zentimeter\w*)\b", re.I)


def _masse(text):
    """Alle Maße in mm."""
    out = set()
    for m in _MASS.finditer(text or ""):
        k = 10 if m.group(2).lower().startswith(("c", "z")) else 1
        out |= {round(float(x.replace(",", ".")) * k, 2) for x in _ZAHL.findall(m.group(1))}
    return out


_BEIDE_SEITEN = re.compile(r"becken|wirbel|thorax|\b[hbl]ws\b|abdom|schädel|rippen|kreuz|isg|bein|hals|\bnbh\b|niere|lymph", re.I)


def pruefen(intern, lage, gehoert=()):
    """Fertiger Stand (intern) gegen Diktat und Ausgangslage → [(Art, Klartext)]. Gilt für den neuen UND den
    regelbasierten Weg gleich (Messung alt/neu). Klartext ist zugleich der Reparatur-Auftrag."""
    teile, f = _teile(intern), []
    soll = [a["titel"] for a in lage.abschnitte]
    if [t["titel"] for t in teile] != soll:                                                   # a) Titel/Abschnitte
        _anhaengen(f, "titel", "Untersuchungen oder Titel weichen vom Gerüst ab")
    fest = {_n(s["text"]) for s in lage.saetze.values()} | lage.klass
    for _t, x in lage.klass_fehlt:                                                             # Lehrbuch: Typ gehört ins Ergebnis
        _anhaengen(f, "fehlt", f"„{_t}“: diktierte Klassifikation fehlt im Ergebnis: „{x}“")
    quelle = lage.quelle() + " " + " ".join(b for _a, b in gehoert if _aehnlich_genug(_a, b))
    q_l = quelle.lower()
    diktat, anw = lage.diktat(), " ".join(lage.anweisungen())
    zahlen = set(_ZAHL.findall(quelle.replace(",", "."))) | {"0"}
    zahlen |= {_z(float(x) * 10) for x in zahlen if _kommazahl(x)} | {_z(float(x) / 10) for x in zahlen if _kommazahl(x)}
    masse = _masse(quelle)
    v_saetze = [x for s in lage.saetze.values() if s["art"] == "V" for x in (s["text"][a:e].strip() for a, e in br.saetze_mit_lage(s["text"])) if x]
    alle_saetze = [s for t in teile for s in t["befund"] + t["ergebnis"]]
    stufen = bs._stufen(quelle)
    seg = set(_SEGMENT.findall(quelle))
    alle_erg = " ".join(p for t in teile for p in t["ergebnis"]) + " " + lage.fremd
    for t in teile:
        tl = t["titel"].lower()
        if not t["befund"] and t["titel"]:
            _anhaengen(f, "leer", f"„{t['titel']}“: Befund ist leer")
        if not t["ergebnis"] and t["titel"]:
            _anhaengen(f, "leer", f"„{t['titel']}“: Ergebnis fehlt")
        ws_titel = [k for k, rx in _WS.items() if re.search(rx, t["titel"], re.I)]
        seite_ok = bs._seiten(quelle) | bs._seiten(t["titel"])
        if {"rechts", "links"} <= seite_ok:
            seite_ok.add("beidseits")
        if "beidseits" in seite_ok:
            seite_ok |= {"rechts", "links"}
        bib = bs._bib_passend(t["titel"], q_l)
        for teil in ("befund", "ergebnis"):
            for s in t[teil]:
                if _n(s) in fest or _n(s) in lage.normal or any(_fast_gleich(s, v) for v in v_saetze):
                    continue
                if _n(re.sub(r"^\s*(?:HWS|BWS|LWS):\s*", "", s)) in fest | lage.normal:   # Vorlage Funktionsaufnahmen
                    continue
                kl = re.sub(r"\s*\((?:Arthrose|K&L)[^)]*\)", "", s)
                m = _ANSAGE.search(kl)                                                          # b) Ansage geschrieben
                if m:
                    _anhaengen(f, "ansage", f"„{t['titel']}“: Ansage „{m.group(0).strip()}“ steht im Text: „{s}“")
                for k, rx in _WS.items():
                    m = re.search(rx, kl, re.I)
                    if m and (teil == "ergebnis" or m.start() == 0) and ws_titel == [k] and not _WS_ERLAUBT.search(kl[:m.start()]):
                        _anhaengen(f, "ansage", f"„{t['titel']}“: Ansage „{m.group(0)}“ steht im Text: „{s}“")
                if re.match(r"^\s*mit\b", kl, re.I):
                    _anhaengen(f, "form", f"„{t['titel']}“: Satz beginnt mit „mit“: „{s}“")
                fremd = {x for x in _ZAHL.findall(kl.replace(",", ".")) if x not in zahlen}      # nichts erfunden
                if fremd:
                    _anhaengen(f, "erfunden", f"„{t['titel']}“: Zahl {', '.join(sorted(fremd))} ist nicht diktiert: „{s}“")
                ma = {x for x in _masse(kl) - masse if _z(x) in zahlen or _z(x / 10) in zahlen}
                if ma and not fremd:
                    _anhaengen(f, "erfunden", f"„{t['titel']}“: Maß ist anders diktiert (mm/cm): „{s}“")
                ts = bs._seiten(t["titel"])
                if len(ts) == 1 and not _BEIDE_SEITEN.search(t["titel"]) and bs._seiten(kl) in ({"rechts"}, {"links"}) \
                        and ts in ({"rechts"}, {"links"}) and bs._seiten(kl) != ts and not re.search(r"vergleich|gegenseite", kl, re.I):
                    _anhaengen(f, "seite", f"„{t['titel']}“: die Seite im Satz widerspricht der Untersuchung: „{s}“")
                sg = {x for x in _SEGMENT.findall(kl) if x not in seg and x not in zahlen}
                if sg:
                    _anhaengen(f, "erfunden", f"„{t['titel']}“: Höhe ist nicht diktiert: „{s}“")
                st = bs._stufen(kl) - stufen
                if st:
                    _anhaengen(f, "erfunden", f"„{t['titel']}“: Grad ist nicht so diktiert: „{s}“")
                sw = bs._seiten(kl) - seite_ok
                if sw:
                    _anhaengen(f, "erfunden", f"„{t['titel']}“: Seite {', '.join(sorted(sw))} ist nicht diktiert: „{s}“")
                sl = kl.lower()
                for muster, ausl in bs._NEUER_BEFUND:
                    if re.search(muster, sl) and not re.search(muster, q_l + " " + bib) and not re.search(ausl, q_l):
                        _anhaengen(f, "erfunden", f"„{t['titel']}“: nicht diktierter Befund: „{s}“")
                        break
                if teil == "befund":                                                            # d) Beschreibung statt Name
                    for mw in bs._DIAGNOSE_NAME.finditer(sl):
                        w = mw.group(0)
                        if not _NEG.search(re.split(r"[,;.]", sl[:mw.start()])[-1]) and w not in bs._bib_namen() and w not in bib:
                            _anhaengen(f, "name", f"„{t['titel']}“: im Befund steht der Diagnosename statt der Beschreibung: „{s}“")
                else:
                    if len(_diagnosen_getrennt(kl)) > 1:                                         # c/f) Wurst
                        _anhaengen(f, "wurst", f"„{t['titel']}“: mehrere Diagnosen in einem Ergebnispunkt: „{s}“")
        b_neu = " ".join(s for s in t["befund"] if _n(s) not in lage.normal).lower()
        for s in t["ergebnis"]:                                                                 # d) Beschreibung da
            for muster, da in _BESCHRIEBEN:
                if _n(s) not in fest and re.search(muster, s, re.I) and not _NEG.search(s.split(",")[0]) and not re.search(da, b_neu, re.I):
                    _anhaengen(f, "beschreibung", f"„{t['titel']}“: im Befund fehlt die Beschreibung zu „{s}“")
                    break
        gesehen = {}
        for s in t["ergebnis"]:                                                                 # d) keine doppelt
            for d, w in diagnosen(s):
                k = (d, frozenset(bs._seiten(s)), frozenset(_SEGMENT.findall(s)), frozenset(_ORDNUNG.findall(s)), _ort_wort(s, w))
                if k in gesehen and gesehen[k] != s:
                    _anhaengen(f, "doppelt", f"„{t['titel']}“: „{w}“ steht zweimal im Ergebnis")
                gesehen[k] = s
            for muster, ziel in _ORT:                                                           # b) falsche Untersuchung
                if re.search(muster, s, re.I) and any(re.search(z, tl) for _m, z in _ORT) and not re.search(ziel, tl) \
                        and any(re.search(ziel, x["titel"].lower()) for x in teile) and _n(s) not in fest:
                    _anhaengen(f, "ort", f"„{t['titel']}“: gehört zur Untersuchung "
                               f"„{next(x['titel'] for x in teile if re.search(ziel, x['titel'].lower()))}“: „{s}“")
                    break
    for d, w in diagnosen(" . ".join(diktat)):                                                  # d) keine geht verloren
        if anw and (_dx_da(d, anw) or _gestrichen(d, anw)):
            continue
        ersatz = [b for a, b in gehoert if w.lower() in a.lower() or a.lower() in w.lower()]
        if not _dx_da(d, alle_erg) and not any(_dx_da(_stamm(x), alle_erg) for x in ersatz):
            _anhaengen(f, "fehlt", f"diktierte Diagnose „{w}“ steht in keinem Ergebnis")
    erg_s = [s for t in teile for s in t["ergebnis"]]                                           # ganzes-diktat-ordi-n1: Riss diktiert,
    if erg_s and not anw and not lage.fremd.strip() and all(_ERG_NORMAL.match(s) for s in erg_s):   # im Ergebnis steht nur „Regelrechte …“
        for x in re.split(r"[,;.:]|\bsowie\b", " . ".join(diktat)):
            m = _DX_MEHR.search(x)
            if m and not _NEG.search(x):
                _anhaengen(f, "fehlt", f"diktierte Diagnose „{m.group(0)}“ steht in keinem Ergebnis")
    im_text = _masse(" ".join(alle_saetze) + " " + lage.fremd)                                  # diktiertes Maß geht nicht verloren
    for i, d in enumerate(diktat):
        spaeter = [x for x in diktat[i + 1:] if _masse(x) and _bezug(x, d)]                     # neu gemessen: die letzte Angabe gilt
        for m in _MASS.finditer(d):
            if not anw and not spaeter and not _masse(m.group(0)) <= im_text:
                _anhaengen(f, "mass", f"diktiertes Maß „{m.group(0)}“ steht nirgends im Befund")
    _streichung_pruefen(f, teile, lage, alle_saetze, alle_erg)
    neu_n = _n(" ".join(s for t in teile for s in t["befund"] + t["ergebnis"]))
    dikt_alles = " ".join(diktat) + " " + anw                                                   # Festes bleibt
    gestr_v = {x.get(k) for i, x in enumerate(lage.log) if x["art"] == "senf" and lage.nach_streichen(i, x["text"] + " " + (x.get("erg") or ""))
               != x["text"] + " " + (x.get("erg") or "") for k in ("nr_b", "nr_e")}
    for s in lage.saetze.values():
        if s["nr"] in gestr_v or s["nr"] in lage.gekuerzt:                                      # gekürzt: _streichung_pruefen
            continue
        if s["art"] == "V" and _vorschlag_da(s["text"], alle_saetze):
            continue
        if s["art"] in ("I", "V", "H") and _n(s["text"]).rstrip(".") not in neu_n \
                and not _bezug(s["text"], dikt_alles) \
                and not (s["art"] == "V" and any(x["art"] == "senf" and s["nr"] in (x.get("nr_b"), x.get("nr_e"))
                                                 and _bezug(x["text"] + " " + (x.get("erg") or ""), dikt_alles) for x in lage.log)):
            name = {"I": "IB-Lab-Satz", "V": "übernommener Vorschlag", "H": "von Hand korrigierter Satz"}[s["art"]]
            _anhaengen(f, "fest", f"{name} fehlt oder ist verändert: „{s['text']}“")
    for t in teile:                                                                             # e) Fraktur ↔ Kortikalis heil
        if any(re.search(r"fraktur", e, re.I) and not re.search(r"\bkein|ohne|\balt|konsolidiert|verheilt|\bV\.\s?a|verdacht", e, re.I)
               for e in t["ergebnis"]):
            for s in t["befund"]:
                if re.search(r"kortikalis.*ohne hinweis auf pathologische konturunterbrechung", s, re.I) \
                        and not re.search(r"ansonsten|sonst|übrige", s, re.I):
                    _anhaengen(f, "widerspruch", f"Fraktur, aber Normalsatz „{s}“")
    if hasattr(ng, "normalsatz_widersprueche"):                                                 # e) Normalsatz widerspricht
        try:
            for h in ng.normalsatz_widersprueche(intern) or []:
                if not isinstance(h, str) and _kein_widerspruch(*h[:2], intern):
                    continue
                _anhaengen(f, "widerspruch", str(h if isinstance(h, str) else " ".join(map(str, h))).lstrip("⚠ "))
        except Exception:        # noqa: BLE001 – Prüfhilfe, nie ein Befund verloren
            pass
    if br.einheiten_gemischt(" ".join(s for t in teile for s in t["befund"] + t["ergebnis"])):  # g) eine Einheit
        _anhaengen(f, "einheit", "mm und cm gemischt")
    return f


def _streichung_pruefen(f, teile, lage, alle_saetze, alle_erg):
    """senf-ansage-prueffaelle-n1 (Georg 28.12.2026): Genau das Gestrichene ist weg, alles nicht Genannte aus dem Vorschlag bleibt."""
    str_ = lage.streichungen()
    import nur_befund as nb      # noqa: PLC0415
    fest = lage.unantastbar() | lage.klass
    for _j, w in str_:
        z = _nur_beiwort(w, lage) or w
        if nb.grad_wort(z.split()[-1]) or bs._seiten(z) and len(z.split()) == 1:
            continue
        for t in teile:
            for s in t["befund"] + t["ergebnis"]:
                if _n(s) not in fest and not _NEG.search(s) and nb.finden(s, z):
                    _anhaengen(f, "gestrichen", f"„{t['titel']}“: „{z}“ hat der Arzt gestrichen, es steht noch da: „{s}“")
    for t in dict.fromkeys(lage.gekuerzt.values()):
        if t and not any(_fast_gleich(t, y) for y in alle_saetze):
            _anhaengen(f, "verloren", f"von Hand geänderter Satz: es bleibt „{t}“")
    for i, x in enumerate(lage.log):
        if x["art"] not in ("senf", "einarb"):
            continue
        spaeter = " ".join(y["text"] for y in lage.log[i + 1:] if y["art"] == "diktat")
        if x["art"] == "senf" and not str_:                # unverändert übernommen: das prüft „fest“
            continue
        erg = lage.nach_streichen(i, x.get("erg") or "")
        rest = [(r[a:e].strip(), wo) for r, wo in ((lage.nach_streichen(i, x["text"]), alle_saetze), (erg, [alle_erg])) for a, e in br.saetze_mit_lage(r)]
        for s, wo in rest:
            if not s or _bezug(s, spaeter) or any(_fast_gleich(s, y) for y in alle_saetze if wo is alle_saetze or y in alle_erg):
                continue
            if x["art"] == "einarb":                       # darf umformuliert sein: ein Hauptwort jedes Ergebnis-Satzes muss im Ergebnis wiederkommen
                worte = [_stamm(y) for y in re.findall(r"[A-ZÄÖÜ][\wäöüß-]{4,}", s)]
                if wo is alle_saetze or not worte or any(_dx_da(y, alle_erg) for y in worte):
                    continue
            _anhaengen(f, "verloren", f"aus dem Vorschlag fehlt, was der Arzt nicht gestrichen hat: „{s}“")


def _gestrichen(d, anw):
    """„Streiche Erguss“ meint auch den „Gelenkserguss“ (ein Stichwort genügt)."""
    for m in re.finditer(r"\b(?:streich\w*|lösch\w*|entfern\w*)\s+([^.]*)", anw, re.I):
        for w in _stamm_text(m.group(1)).split():
            if len(w) >= 5 and w[:7] not in _ALLERWELT and any(x.endswith(w) or w.endswith(x) for x in d.split() if len(x) >= 5):
                return True
    return False


def _kommazahl(x):
    try:
        return 0 < float(x) < 1000
    except ValueError:
        return False


def _z(x):
    return f"{x:.2f}".rstrip("0").rstrip(".")


def _aehnlich_genug(a, b):
    """Hörfehler-Berichtigung nur bei ähnlichem Klang (nie eine andere Diagnose), Zahlen/Seiten nie."""
    if set(_ZAHL.findall(a)) != set(_ZAHL.findall(b)) or bs._seiten(a) != bs._seiten(b):
        return False
    return difflib.SequenceMatcher(None, _stamm(a), _stamm(b)).ratio() >= 0.5


def _nur_schreibweise(a, b):
    """Beugung, Zusammenschreibung, ein Buchstabe: keine Meldung an die Schreibkraft."""
    x, y = _stamm(a).replace(" ", ""), _stamm(b).replace(" ", "")
    return x == y or (_ZAHL.findall(a) == _ZAHL.findall(b) and bs._seiten(a) == bs._seiten(b)
                      and difflib.SequenceMatcher(None, x, y).ratio() >= 0.85)


def _ort_wort(s, w):
    i = s.find(w)
    rest = [x for x in re.findall(r"[\wäöüß-]{5,}|\b[A-Z]{3}\b", s[:i] + " " + s[i + len(w):])
            if _stamm(x)[:6] not in {y[:6] for y in _ALLERWELT} and not bs._SEITE_RE.fullmatch(x) and not re.search(r"grad", x)]
    return frozenset(_stamm(x) for x in rest)


_VERBUND = re.compile(r"\bmit\b|\bbei\b|\bnach\b|\binfolge\b|\bim\s+sinne\b|\bohne\b|\bDD\b|/|\ban\b", re.I)


def _diagnosen_getrennt(s):
    """Eigenständige Diagnosen eines Ergebnispunkts: durch Komma/„und“/„sowie“ gereiht; Verbundenes (mit, bei, Fraktur …)
    zählt als eine. „Osteochondrose und Diskopathie“ = eine."""
    if re.search(r"fraktur|prothese|\bTEP\b|chondrose(?:zeichen)?\s+und\s+dis[ck]opath|pseudarthrose|listhes.*listhes", s, re.I):
        return s.split("\0")
    stuecke = [x for x in re.split(r",|;|\bund\b|\bsowie\b|\.\s", s) if x.strip()]
    out = []
    for x in stuecke:
        if diagnosen(x) and not re.match(r"\s*(?:mit|bei|ohne|nach|vereinbar|passend|bild\s+wie|wie\s+bei|im\s+sinne|DD|V\.?\s?a\b|verdacht)\b", x, re.I):
            out.append(diagnosen(x)[0][0])
    return sorted(set(out)) if len(set(out)) > 1 else out[:1]


# ───────────────────────────── Schritt (prompts/antworten wie beschreibung.schritt) ─────────────────────────────
HINWEIS_LAEUFT = "Befund wird aus dem ganzen Diktat geordnet …"
HINWEIS_WARTET = "KI-Antwort kam nicht rechtzeitig – Befund nach dem bisherigen Weg, Schreibraum bitte ganz prüfen"
HINWEIS_OHNE = "KI nicht erreichbar – Befund nach dem bisherigen Weg, Schreibraum bitte ganz prüfen"
HINWEIS_REST = "Bitte prüfen: {was}"


class Ergebnis:
    def __init__(self):
        self.intern = None        # neuer Stand (None = regelbasierter Weg bleibt)
        self.prompts = []
        self.pruefen = []         # Prüfzeilen für den Schreibraum (nie im Befundtext)
        self.fehler = []          # [(Art, Text)] des gewählten Stands
        self.neu = []             # neue Sätze (farbig)
        self.weg = ""             # neu | repariert | alt | wartet | ohne_ki


_AC = re.compile(r"^(?P<g>(?:(?:Sehr )?[A-ZÄÖÜ][a-zäöüß]+e )?)AC-Gelenk(?:s)?arthrose(?:zeichen)?(?P<r>(?: (?:rechts|links|beidseits))?)\.$")


def _klassifikationen(intern, lage):
    """kaiscribe-gelerntes-einbauen-n1 (Georg 26.12.2026): diktierter Typ/Grad → Lehrbuch-Beschreibung im Befund, Diagnose
    mit Klassifikation im Ergebnis – derselbe Weg wie am Ordi (satz_bibliothek.klassifikation)."""
    lage.klass, lage.klass_fehlt = set(), []
    if not lage.klass_an:
        return intern
    import satz_bibliothek as sb     # noqa: PLC0415
    intern = sb._bt.gleiche_namen(intern)                        # nur Übung: dieselbe Diagnose, andere Schreibung („uncovertebrale Gelenksarthrose“)
    teile = _teile(intern)
    dikt = [d[a:e].strip() for d in lage.diktat() for a, e in br.saetze_mit_lage(d, ordinal=True)]
    gesetzt, lage.klass_fehlt = sb.klassifikation_ganz(teile, dikt, lage.normal, _n)
    lage.klass = {_n(x) for x in gesetzt}
    intern = text_aus(teile) if gesetzt else intern
    if sb._bt.an():                                              # Rest-Sätze vor der Prüfung, sonst hält sie den Normalsatz für einen Widerspruch
        for fn in (sb._bt.dorn_rest, sb._bt.haltung_rest, sb._bt.listhese_rest):
            intern, neu = fn(intern, dikt, _teile, text_aus)
            lage.klass |= {_n(x) for x in neu}
        intern, neu = sb._bt.durchsicht(intern, dikt, text_aus(lage.basis))
        lage.klass |= {_n(x) for x in neu}
    return intern


def _fester_wortlaut(intern, lage):
    """Georgs feste Beschreibungen (Emphysem 20.12. RH9, Tendinosezeichen 19.12. RH85, Pneumothorax 20.12. RH12, AC-Gelenk)
    gelten immer, auch wenn die KI im Befund nur den Diagnosenamen wiederholt; Maß im Ergebnis wie diktiert (RH2 19.12.)."""
    fest = {_n(x["text"]) for x in lage.saetze.values() if x["art"] in ("I", "V", "H")}
    dikt = " ".join(lage.diktat())
    pos = 0
    for t in _teile(intern):
        i = intern.find("## " + t["titel"], pos) if t["titel"] else pos
        if i < 0:
            continue
        pos = i + 3
        e = re.search(r"(?m)^## (?!Befund|Ergebnis)", intern[pos:])
        ende = pos + e.start() if e else len(intern)
        neu = intern[i:ende]
        for s in t["befund"]:
            if _n(s) in fest or s not in neu:
                continue
            em, te, ac = ng.emphysem_wortlaut(s, t["titel"]), ng.tendinose_roentgen(s, t["titel"]), _AC.match(s)
            if em:
                neu = neu.replace(s, em[0], 1)
                for z in t["befund"]:                       # abgeflacht ≠ Normalsatz zum Zwerchfell
                    if _n(z) in lage.normal and re.search(r"zwerchfell", z, re.I) and not re.search(r"lunge|herz|pleura", z, re.I):
                        neu = re.sub(r" ?" + re.escape(z), "", neu, count=1)
            elif te and te[0] != te[1] and "Sklerosierung" in te[0]:
                neu = neu.replace(s, te[0], 1)
                if "zeichen" in te[1]:
                    neu = re.sub(r"\bTendinose (?=der )", "Tendinosezeichen ", neu, count=1)
            elif ac:
                g = ac.group("g")
                neu = neu.replace(s, f"{g or ''}{'d' if g else 'D'}egenerative Veränderungen des AC-Gelenkes{ac.group('r')}.", 1)
            elif re.match(r"Pneumothorax\b", s):
                neu = neu.replace(s, "Abhebung der Pleura visceralis" + s[len("Pneumothorax"):], 1)
        for s in t["ergebnis"]:                             # „… kompatibel mit …“: Ergebnis = Kurzform + Bewertung (RH10 20.12.)
            b = ng._BEWERTUNG.search(s)
            if b and _n(s) not in fest and ng.ist_thorax(t["titel"]) and ng.ergebnis_kurzform(s[:b.start()]) != s[:b.start()]:
                j = neu.rfind(s)
                neu = neu[:j] + ng.ergebnis_kurzform(s[:b.start()]) + neu[j + b.start():]
                continue
            m = None if re.search(r"\d", s) or _n(s) in fest else re.search(
                r"\b(\d+(?:,\d+)? ?mm messende\w* )" + re.escape(s.rstrip(".")), dikt, re.I)
            if m:
                j = neu.rfind(s)
                neu = neu[:j] + m.group(0) + neu[j + len(s.rstrip(".")):]
        intern = intern[:i] + neu + intern[ende:]
    return intern


_KONSTANZ = re.compile(r"^Im Vergleich zur Voruntersuchung\b(?P<vom>[^:]*?)\s+Befundkonstanz\.$", re.I)
_VERGLEICH_KOPF = re.compile(r"^Vergleich zur Voruntersuchung\b(?P<vom>[^:]*):\s*", re.I)
_UEBRIG = re.compile(r"^(?:im [üu]brigen|ansonsten),?\s+", re.I)
_NORMAL_KERN = re.compile(r"^(?:regelrecht|normal|unauffällig|ordnungsgemäß)", re.I)


def _woerter(s):
    """Wortfolge ohne Beugung („Regelrechte“ = „regelrechter“)."""
    return " " + " ".join(re.sub(r"(?:e[nmrs]?|s)$", "", w) for w in re.findall(r"[\wäöüß]+", s.lower())) + " "


def doppelt_raus(intern, diktat):
    """kaiscribe-ganzes-diktat-ordi-n1-uebung: Aussagen, die im selben Abschnitt schon stehen, nicht noch einmal – Normalsatz
    der KI, der wörtlich in einem anderen Satz steckt; „Vergleich zur Voruntersuchung …:“ und „Regelrechte Darstellung …“
    neben „Im Vergleich zur Voruntersuchung … Befundkonstanz.“. Diktiertes bleibt immer."""
    dikt, pos = _woerter(" ".join(diktat)), 0
    for t in _teile(intern):
        i = intern.find("## " + t["titel"], pos) if t["titel"] else pos
        if i < 0:
            continue
        pos = i + 3
        e = re.search(r"(?m)^## (?!Befund|Ergebnis)", intern[pos:])
        ende = pos + e.start() if e else len(intern)
        bef, sep, erg = intern[i:ende].partition("## Ergebnis")
        for s in t["befund"]:
            kern = _UEBRIG.sub("", s)
            w = _woerter(kern)
            if w.count(" ") >= 6 and _NORMAL_KERN.match(kern) and w not in dikt and any(
                    z != s and w in _woerter(z) and not re.search(r"\b(?:kein\w*|nicht)\b", z, re.I) for z in t["befund"]):
                bef = re.sub(r" ?" + re.escape(s), "", bef, count=1)
                bef = re.sub(r"(?m)^ (?=[A-ZÄÖÜ])", "", bef)
        k = next((m for m in map(_KONSTANZ.match, t["befund"] + t["ergebnis"]) if m), None)
        if k:
            for s in t["befund"]:
                m = _VERGLEICH_KOPF.match(s)
                if m and m.group("vom").strip() == k.group("vom").strip():
                    bef = bef.replace(s, s[m.end():], 1)
            if any(_KONSTANZ.match(s) for s in t["ergebnis"]) and "regelrecht" not in dikt:
                for s in t["ergebnis"]:
                    if s.startswith("Regelrechte Darstellung"):
                        erg = re.sub(r"[ \n]?" + re.escape(s), "", erg, count=1)
        intern = intern[:i] + bef + sep + erg + intern[ende:]
    return intern


def schritt(lage, antworten, nachlauf, alt_intern):
    """lage + antworten → Ergebnis. nachlauf(intern, neue Sätze) = feste Regeln nach der KI (K&L-Klammer, Schreibweisen,
    Normalsatz-Abgleich) – dieselben wie im regelbasierten Weg."""
    res = Ergebnis()
    p = prompt(lage)
    m = modell()

    def holen(text):
        k = bs.schluessel(text)
        if k not in antworten:
            res.prompts.append(dict(m, id=k, prompt=text, ganz=True))
            return None
        return antworten[k]

    def bauen(roh):
        a = lesen(roh)
        if a is None:
            return None, [("form", "Antwort war kein gültiges JSON im verlangten Format")], [], []
        teile, unb = zusammenbauen(lage, a)
        neue = [y for x in a["abschnitte"].values() for teil in x.values() for y in teil if isinstance(y, str)]
        intern = nachlauf(text_aus(teile), [_punkt(y) for y in neue])
        if br.einheiten_gemischt(lage.quelle()):               # RH14 (Georg 20.12.2026): mm und cm erwähnt → immer mm
            intern = br.einheiten_angleichen(intern + "\n1 mm")[0][:-5]
            a["pruefen"] = [x for x in a["pruefen"] if not re.search(r"einheit\w*\s+gemischt|mm und cm", x, re.I)]
        intern = streichen_durchsetzen(_klassifikationen(_fester_wortlaut(intern, lage), lage), lage)
        f = pruefen(intern, lage, a["gehoert"])
        if unb:
            f.append(("form", f"unbekannte Satznummern {unb}"))
        h = [f"Hörfehler berichtigt: „{x}“ → „{y}“" for x, y in a["gehoert"] if not _nur_schreibweise(x, y)]
        return intern, f, a["pruefen"][:2] + h[:3], a

    plan = aufteilen(lage) if teile_an() and bs.schluessel(p) not in antworten else None   # alte Abgabe: ganze Antwort da
    if plan:
        teil = [holen(prompt_teil(p, t)) if t["saetze"] else None for t in plan]
        if res.prompts:
            res.weg = "wartet"
            return res
        aus = next((x for x in teil if isinstance(x, dict)), None)
        r1 = aus if aus is not None else zusammenfuehren(lage, plan, [None if x is None else str(x) for x in teil])
        if r1 is None:                                         # ein Teil unlesbar → ein Aufruf für alles
            r1 = holen(p)
    else:
        r1 = holen(p)
    if r1 is None:
        res.weg = "wartet"
        return res
    if isinstance(r1, dict):
        res.weg, res.pruefen = "ohne_ki", [HINWEIS_OHNE]
        return res
    intern, f, h, _a = bauen(str(r1))
    weg = "neu"
    if f:
        p2 = p + _REPARATUR.format(antwort=str(r1).strip(), fehler="\n".join("- " + x for _k, x in f))
        r2 = holen(p2)
        if r2 is None:
            res.weg = "wartet"
            return res
        if not isinstance(r2, dict):
            i2, f2, h2, _a2 = bauen(str(r2))
            if i2 is not None and (intern is None or gewicht(f2) <= gewicht(f)):
                intern, f, h, weg = i2, f2, h2, "repariert"
    if intern is not None and any(k == "gestrichen" for k, _x in f):       # auch die Reparatur ließ es stehen → das Programm streicht
        i3 = streichen_durchsetzen(intern, lage, alles=True)
        f3 = pruefen(i3, lage)
        if gewicht(f3) < gewicht(f):
            intern, f = i3, f3
    if f:
        _klassifikationen(alt_intern, lage)                    # nur zum Messen: Lehrbuch-Sätze des alten Stands gelten auch
        fa = pruefen(alt_intern, lage)
        if intern is None or gewicht(fa) < gewicht(f):
            res.weg, res.fehler = "alt", fa
            res.pruefen = [HINWEIS_REST.format(was=x) for _k, x in fa]
            return res
    res.intern, res.weg, res.fehler = intern, weg, f
    res.pruefen = [HINWEIS_REST.format(was=x) for _k, x in f] + [HINWEIS_REST.format(was=x) for x in h]
    da = {_n(s["text"]) for s in lage.saetze.values() if s["art"] in ("N", "I", "H")}
    res.neu = [s for t in _teile(intern) for s in t["befund"] + t["ergebnis"] if _n(s) not in da]
    return res


def gewicht(f):
    return sum(3 if k in _HART else 1 for k, _x in f)
