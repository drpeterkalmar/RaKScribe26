"""Wortlaut-Liste als Google Sheet (wortlaut-jahresauswertung-n1). Läuft mit der Hermes-venv (googleapiclient):

  ~/.hermes/hermes-agent/venv/bin/python tools/wortlaut/blatt.py [--nur Region,Region] [--neu]

Ablage: Drive „Hermes/KaiScribe Wortlaut-Liste“ (nur Peter), Freigabe Schreiben an Georg (georg.riegler@gmx.net), ohne
Benachrichtigungs-Mail. Je Region ein Blatt (häufigste zuerst) + Mammo, DEXA, Wörter, Erklärung. Wiederholter Lauf
schreibt die Blätter neu und übernimmt Georgs Spalten (ja/nein/ändern, Kommentar) je Zeile (Region+Struktur+Befund).
Löscht nichts im Drive.
"""
from __future__ import annotations

import collections
import json
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.expanduser("~/.hermes/skills/productivity/google-workspace/scripts"))
import google_api as G  # noqa: E402

DATEN = os.environ.get("WL_DATEN", os.path.expanduser("~/cj/work/wortlaut-jahresauswertung-n1/daten"))
HERMES_ORDNER = "1VkQNJrmu0U1sGxf_8NIGBP7K7K1yzdTX"   # Drive „Hermes“ (nur Peter)
GEORG = "georg.riegler@gmx.net"
TITEL = "KaiScribe Wortlaut-Liste 12/2025–12/2026 (Prüfliste Georg)"
KOPF = ["Nr", "Region", "Struktur", "Befund", "Grad/Seite", "Vorschlag Beschreibung", "Vorschlag Ergebnis", "Häufigkeit",
        "davon Vertreter (Kürzel)", "3 häufigste Original-Varianten (maskiert)", "Georg: ja/nein/ändern", "Kommentar",
        "Hinweis (KI)"]
BREITE = [40, 110, 150, 170, 90, 330, 260, 80, 120, 420, 110, 220, 200]
A = sys.argv[1:]
NUR = set(A[A.index("--nur") + 1].split(",")) if "--nur" in A else None


def laden(n, leer=None):
    try:
        return json.load(open(os.path.join(DATEN, n), encoding="utf-8"))
    except (OSError, ValueError):
        return leer


def _varianten(g):
    v = [("Befund", s, n) for s, n in g["var"][:3]]
    if g.get("var_e"):
        v = v[:2] + [("Ergebnis", s, n) for s, n in g["var_e"][:1]]
    if not v:
        v = [("Vertreter", s, n) for s, n in g.get("var_v", [])[:3]]
    return "\n".join(f"{n}× {s}" + (f"  [{art}]" if art != "Befund" else "") for art, s, n in v)


def _vertreter(g):
    v = g.get("vertr") or {}
    if not v:
        return ""
    return f"{sum(v.values())} Sätze (" + ", ".join(k for k, _ in sorted(v.items(), key=lambda x: -x[1])[:3]) + ")"


def region_zeilen():
    gr = laden("gruppen.json", {})
    vs = laden("vorschlaege.json", {})
    st = laden("statistik.json", {})
    nach = collections.defaultdict(list)
    for k, g in gr.items():
        if g["blatt"] in ("Phlebo", "Schluckakt"):
            continue            # kommen aus den Einzel-Jobs #769/#767
        v = vs.get(k)
        if not v:
            continue
        nach[g["blatt"]].append((g, v))
    out = {}
    for b, liste in nach.items():
        liste.sort(key=lambda x: -x[0]["haeufigkeit"])
        zeilen = []
        for i, (g, v) in enumerate(liste, 1):
            zeilen.append([i, b, v["struktur"], v["befund"] + (" (verneint)" if g["verneint"] else ""), v["grad_seite"],
                           v["beschreibung"], v["ergebnis"], g["haeufigkeit"], _vertreter(g), _varianten(g), "", "",
                           (("⚠ " if v.get("schwierig") else "") + (v.get("hinweis") or "")).strip()])
        out[b] = zeilen
    reihen = sorted(out, key=lambda b: -(st.get("blatt", {}).get(b, {}).get("befunde", 0)))
    return out, reihen


def md_tabelle(pfad, region, quelle):
    """Bibliothek aus Einzel-Job (#767/#769) → Zeilen (schon Georg vorgelegt)."""
    zeilen = []
    try:
        t = open(pfad, encoding="utf-8").read()
    except OSError:
        return zeilen
    for z in t.split("\n"):
        if not z.startswith("| ") or z.startswith("| Pathologie") or z.startswith("|---"):
            continue
        sp = [x.strip() for x in z.strip().strip("|").split("|")]
        if len(sp) < 4:
            continue
        if len(sp) == 5:     # Phlebo: Pathologie | ersetzt/nach | Befund-Satz | Ergebnis | Quelle
            pat, wo, bef, erg, q = sp
            bef = f"{bef}  ({wo})"
        else:                # Schluckakt: Pathologie | Befundsatz (ersetzt/nach) | Ergebnis | Quelle
            pat, bef, erg, q = sp[:4]
        zeilen.append([len(zeilen) + 1, region, "", pat, "laut Diktat", bef, erg, "", "", q, "", "",
                       f"aus Einzel-Job {quelle} (Satz-Bibliothek, Georg schon vorgelegt)"])
    return zeilen


def woerter_zeilen():
    ww = laden("woerter.json", {})
    liste = sorted((w for w in ww.values() if w.get("nehmen")), key=lambda w: -w["n"])
    return [[i, w["wort"], w["art"], w["standard"], w["blatt"], w["n"], w["vertreter"] or "", w["beispiel"], "", "",
             w["kommentar"]] for i, w in enumerate(liste, 1)]


def erklaerung(reihen, regionen):
    st = laden("statistik.json", {})
    k = laden("kosten.json", {})
    usd = round(sum(v["usd"] for v in k.values()), 2)
    z = [["KaiScribe Wortlaut-Liste – Prüfliste für Georg (Go 12.12.2026 „Liste starten“)"], [""],
         ["Was ist das?", "Alle fertigen Befunde der letzten 12 Monate (12.12.2025–11.12.2026) aus CAS, nur gelesen. Jeder Satz "
          "wurde einer Region zugeordnet, Normalsätze (= Normaltexte der KaiScribe-Vorlagen) abgehakt, die übrigen Sätze nach "
          "Struktur und Befund gruppiert und gezählt. Je Gruppe ein Vorschlag für den Standard-Beschreibungssatz und den "
          "Ergebnis-Wortlaut."],
         ["Wie prüfen?", "Spalte „Georg: ja/nein/ändern“ wählen; bei „ändern“ den gewünschten Wortlaut in „Kommentar“. "
          "Nichts davon wirkt automatisch – erst nach deinem „ja“ kommt ein Satz in einem späteren Auftrag in die Satz-Bibliothek."],
         ["Platzhalter", "<Seite>, <Grad>, <Höhe> (z. B. L4/L5), <Strahl> (Finger/Zehe I–V), <Wert>, <K&L-Satz zum Grad>, "
          "<K&L> = werden beim Diktat gefüllt, nie geraten."],
         ["Häufigkeit", "Anzahl Befunde, in denen ein Satz dieser Gruppe vorkommt (nur Formulierungen, die in ≥ 2 Befunden "
          "vorkamen; Gruppen ab 5 Befunden stehen in der Liste)."],
         ["Vertreter", "Befunde anderer Kürzel als kp/rg sind mitgezählt; Spalte „davon Vertreter“ zeigt Anzahl und Kürzel, "
          "die Varianten zeigen zuerst kp/rg."],
         ["Varianten", "Die 3 häufigsten Originalsätze (maskiert: Namen, Daten, Nummern entfernt); [Ergebnis] = aus dem Ergebnisteil."],
         ["Hinweis (KI)", "⚠ = Originale widersprechen sich oder KI unsicher – bitte besonders ansehen."],
         ["Phlebo / Schluckakt", "Dort stehen oben die schon vorgelegten Satz-Bibliotheken der Einzel-Jobs #769/#767 "
          "(nicht doppelt erarbeitet)."],
         ["Datenschutz", "Rohtexte blieben auf der Praxis-VM; nur maskierte Einzelsätze gingen an die KI (Claude Sonnet 5.5, "
          "schwierige Gruppen Opus 5.5)."], [""],
         ["Zahlen", f"Befunde {st.get('befunde', '?')} (kp/rg {st.get('stamm', '?')}, Vertreter {st.get('vertreter', '?')}), "
                    f"Sätze {st.get('saetze', '?')}, KI-Kosten ≈ {usd} $"], [""],
         ["Blatt", "Befunde", "Sätze", "davon Normal (abgehakt)", "Zeilen in der Liste"]]
    for b in reihen + [x for x in ("Mammo", "DEXA") if x not in reihen]:
        s = st.get("blatt", {}).get(b, {})
        z.append([b, s.get("befunde", ""), s.get("saetze", ""), s.get("normal", ""), len(regionen.get(b, []))])
    return z


def main():
    regionen, reihen = region_zeilen()
    for reg, datei, q in (("Phlebo", "ref/phlebo_satzbibliothek_vorschlag.md", "#769"),
                          ("Schluckakt", "ref/schluckakt_pathobausteine_vorschlag.md", "#767")):
        imp = md_tabelle(os.path.join(DATEN, datei), reg, q)
        if imp:
            regionen[reg] = imp
            if reg not in reihen:
                reihen.append(reg)
    reihen = [b for b in reihen if b not in ("Mammo", "DEXA")]
    tabs = ["Erklärung"] + reihen + [b for b in ("Mammo", "DEXA") if b in regionen] + ["Wörter"]
    if NUR:
        tabs = [t for t in tabs if t in NUR or t == "Erklärung"]
    sh = G.build_service("sheets", "v4")
    dr = G.build_service("drive", "v3")
    meta = laden("sheet.json", {})
    sid = meta.get("id")
    if not sid or "--neu" in A:
        ordner = meta.get("ordner")
        if not ordner:
            f = dr.files().create(body={"name": "KaiScribe Wortlaut-Liste", "mimeType": "application/vnd.google-apps.folder",
                                        "parents": [HERMES_ORDNER]}, fields="id").execute()
            ordner = f["id"]
        f = dr.files().create(body={"name": TITEL, "mimeType": "application/vnd.google-apps.spreadsheet",
                                    "parents": [ordner]}, fields="id,webViewLink").execute()
        sid = f["id"]
        meta = {"id": sid, "url": f"https://docs.google.com/spreadsheets/d/{sid}/edit", "ordner": ordner, "freigabe": False}
        json.dump(meta, open(os.path.join(DATEN, "sheet.json"), "w"))     # sofort: nie ein zweites Sheet anlegen
    info = sh.spreadsheets().get(spreadsheetId=sid, fields="properties.locale,sheets.properties").execute()
    vorhanden = {x["properties"]["title"]: x["properties"]["sheetId"] for x in info["sheets"]}
    erste = [r for r in vorhanden if r not in tabs]
    vorab = []
    if info["properties"].get("locale") != "de_DE":
        vorab.append({"updateSpreadsheetProperties": {"properties": {"locale": "de_DE"}, "fields": "locale"}})
    if tabs[0] not in vorhanden and erste:      # Standard-Blatt (Tabellenblatt1/Sheet1) wird „Erklärung“
        vorab.append({"updateSheetProperties": {"properties": {"sheetId": vorhanden[erste[0]], "title": tabs[0]},
                                                "fields": "title"}})
        vorhanden[tabs[0]] = vorhanden.pop(erste[0])
    if vorab:
        sh.spreadsheets().batchUpdate(spreadsheetId=sid, body={"requests": vorab}).execute()
    if not meta.get("freigabe"):
        dr.permissions().create(fileId=sid, body={"type": "user", "role": "writer", "emailAddress": GEORG},
                                sendNotificationEmail=False).execute()
        meta["freigabe"] = True
        json.dump(meta, open(os.path.join(DATEN, "sheet.json"), "w"))
    neu = [t for t in tabs if t not in vorhanden]
    if neu:
        r = sh.spreadsheets().batchUpdate(spreadsheetId=sid, body={"requests": [
            {"addSheet": {"properties": {"title": t}}} for t in neu]}).execute()
        for rep in r["replies"]:
            pr = rep["addSheet"]["properties"]
            vorhanden[pr["title"]] = pr["sheetId"]
    # Georgs Eingaben sichern (Region|Struktur|Befund → [Georg, Kommentar])
    alt = {}
    for t in tabs:
        if t in ("Erklärung",) or t not in vorhanden or t in neu:
            continue
        try:
            werte = sh.spreadsheets().values().get(spreadsheetId=sid, range=f"'{t}'!A1:M2000").execute().get("values", [])
        except Exception:  # noqa: BLE001
            continue
        for w in werte[1:]:
            w = w + [""] * 13
            if (w[10] or w[11]) and t != "Wörter":
                alt[f"{w[1]}|{w[2]}|{w[3]}"] = (w[10], w[11])
            elif (w[8] or w[9]) and t == "Wörter":
                alt[f"Wörter|{w[1]}"] = (w[8], w[9])
    daten = []
    fmt = []
    for t in tabs:
        gid = vorhanden[t]
        if t == "Erklärung":
            werte = erklaerung(reihen, regionen)
            fmt += [{"updateSheetProperties": {"properties": {"sheetId": gid, "index": 0}, "fields": "index"}},
                    {"updateDimensionProperties": {"range": {"sheetId": gid, "dimension": "COLUMNS", "startIndex": 0, "endIndex": 1},
                                                   "properties": {"pixelSize": 180}, "fields": "pixelSize"}},
                    {"updateDimensionProperties": {"range": {"sheetId": gid, "dimension": "COLUMNS", "startIndex": 1, "endIndex": 2},
                                                   "properties": {"pixelSize": 760}, "fields": "pixelSize"}},
                    {"repeatCell": {"range": {"sheetId": gid, "startColumnIndex": 1, "endColumnIndex": 2},
                                    "cell": {"userEnteredFormat": {"wrapStrategy": "WRAP", "verticalAlignment": "TOP"}},
                                    "fields": "userEnteredFormat(wrapStrategy,verticalAlignment)"}},
                    {"repeatCell": {"range": {"sheetId": gid, "startRowIndex": 0, "endRowIndex": 1},
                                    "cell": {"userEnteredFormat": {"textFormat": {"bold": True, "fontSize": 13}}},
                                    "fields": "userEnteredFormat.textFormat"}}]
        elif t == "Wörter":
            kopf = ["Nr", "Wort", "Art", "übliche Schreibweise", "Region", "in Befunden", "davon Vertreter",
                    "Beispiel (maskiert)", "Georg: ja/nein/ändern", "Kommentar", "Hinweis (KI)"]
            zeilen = woerter_zeilen()
            for z in zeilen:
                if f"Wörter|{z[1]}" in alt:
                    z[8], z[9] = alt[f"Wörter|{z[1]}"]
            werte = [kopf] + zeilen
            fmt += _format(gid, len(werte), [40, 170, 110, 150, 110, 80, 80, 520, 110, 220, 220], georg_spalte=8)
        else:
            zeilen = regionen.get(t, [])
            for z in zeilen:
                k = f"{z[1]}|{z[2]}|{z[3]}"
                if k in alt:
                    z[10], z[11] = alt[k]
            werte = [KOPF] + zeilen
            fmt += _format(gid, len(werte), BREITE, georg_spalte=10)
        sh.spreadsheets().values().clear(spreadsheetId=sid, range=f"'{t}'!A1:Z5000").execute()
        daten.append({"range": f"'{t}'!A1", "values": werte})
    for i in range(0, len(daten), 8):
        sh.spreadsheets().values().batchUpdate(spreadsheetId=sid, body={"valueInputOption": "RAW", "data": daten[i:i + 8]}).execute()
    # Tab-Reihenfolge
    for i, t in enumerate(tabs):
        fmt.append({"updateSheetProperties": {"properties": {"sheetId": vorhanden[t], "index": i}, "fields": "index"}})
    if "Sheet1" in vorhanden and "Sheet1" not in tabs and len(vorhanden) > 1:
        pass   # Hermes löscht nichts
    sh.spreadsheets().batchUpdate(spreadsheetId=sid, body={"requests": fmt}).execute()
    print(json.dumps({"url": meta.get("url"), "tabs": {t: len(regionen.get(t, [])) for t in tabs}}, ensure_ascii=False))


def _format(gid, n, breiten, georg_spalte):
    r = [{"updateSheetProperties": {"properties": {"sheetId": gid, "gridProperties": {"frozenRowCount": 1}},
                                    "fields": "gridProperties.frozenRowCount"}},
         {"repeatCell": {"range": {"sheetId": gid, "startRowIndex": 0, "endRowIndex": 1},
                         "cell": {"userEnteredFormat": {"textFormat": {"bold": True}, "backgroundColor": {"red": 0.88, "green": 0.92, "blue": 0.97},
                                                        "wrapStrategy": "WRAP", "verticalAlignment": "MIDDLE"}},
                         "fields": "userEnteredFormat(textFormat,backgroundColor,wrapStrategy,verticalAlignment)"}},
         {"repeatCell": {"range": {"sheetId": gid, "startRowIndex": 1, "endRowIndex": max(n, 2)},
                         "cell": {"userEnteredFormat": {"wrapStrategy": "WRAP", "verticalAlignment": "TOP"}},
                         "fields": "userEnteredFormat(wrapStrategy,verticalAlignment)"}},
         {"setDataValidation": {"range": {"sheetId": gid, "startRowIndex": 1, "endRowIndex": max(n, 2),
                                          "startColumnIndex": georg_spalte, "endColumnIndex": georg_spalte + 1},
                                "rule": {"condition": {"type": "ONE_OF_LIST", "values": [{"userEnteredValue": x} for x in ("ja", "nein", "ändern")]},
                                         "showCustomUi": True, "strict": True}}},
         {"repeatCell": {"range": {"sheetId": gid, "startRowIndex": 1, "endRowIndex": max(n, 2),
                                   "startColumnIndex": georg_spalte, "endColumnIndex": georg_spalte + 2},
                         "cell": {"userEnteredFormat": {"backgroundColor": {"red": 1, "green": 0.97, "blue": 0.85}}},
                         "fields": "userEnteredFormat.backgroundColor"}}]
    for i, b in enumerate(breiten):
        r.append({"updateDimensionProperties": {"range": {"sheetId": gid, "dimension": "COLUMNS", "startIndex": i, "endIndex": i + 1},
                                                "properties": {"pixelSize": b}, "fields": "pixelSize"}})
    return r


if __name__ == "__main__":
    main()
