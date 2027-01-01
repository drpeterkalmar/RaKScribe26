"""Handbuch „KaiScribe – kurze Anleitung“ (kaiscribe-zusatzdiktat-n1, Georg Riegler 31.12.2026): 2 Seiten A4 aus
nur_befund_regeln.json → handbuch, derselben Quelle wie der Spickzettel in der Übung.

  python3 tools/handbuch/bauen.py            baut web_app/public/handbuch.pdf (braucht reportlab, Schriften Liberation Sans + FreeSans)

Die Prüfsumme der Quelle steht in den PDF-Stichwörtern; tests/offline/test_handbuch.py meldet ein veraltetes PDF."""
import hashlib
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
ZIEL = ROOT / "web_app/public/handbuch.pdf"
LIB, FREE = "/usr/share/fonts/truetype/liberation/LiberationSans-", "/usr/share/fonts/truetype/freefont/FreeSans"


def quelle(root=ROOT):
    return json.loads((root / "nur_befund_regeln.json").read_text(encoding="utf-8"))["handbuch"]


def pruefsumme(h):
    return hashlib.sha256(json.dumps({k: v for k, v in h.items() if k != "_doc"}, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:20]


def bauen(ziel=ZIEL):
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    serif = "/usr/share/fonts/truetype/freefont/FreeSerif.ttf"          # ↶ fehlt in FreeSans
    for n, d in (("S", serif), ("L", LIB + "Regular.ttf"), ("LB", LIB + "Bold.ttf"), ("F", FREE + ".ttf"), ("FB", FREE + "Bold.ttf")):
        pdfmetrics.registerFont(TTFont(n, d))
    pdfmetrics.registerFontFamily("L", normal="L", bold="LB", italic="L", boldItalic="LB")
    blau, dunkel, linie = colors.HexColor("#1b5e96"), colors.HexColor("#1d2733"), colors.HexColor("#c8d2dc")
    norm = ParagraphStyle("n", fontName="L", fontSize=11, leading=13.2, textColor=dunkel)
    klein = ParagraphStyle("k", parent=norm, fontSize=10.5, leading=12.8)
    kopf = ParagraphStyle("k2", parent=norm, fontName="LB", fontSize=9.5, leading=11, textColor=colors.HexColor("#55636f"))
    titel = ParagraphStyle("t", parent=norm, fontName="LB", fontSize=18, leading=22)
    h2 = ParagraphStyle("h", parent=norm, fontName="LB", fontSize=13.5, leading=16, textColor=blau, spaceBefore=6, spaceAfter=1.5)
    mitte = ParagraphStyle("m", parent=norm, alignment=TA_CENTER, fontName="LB")
    marke = '<font name="LB" size="8.5" color="#a04a00">[Übung]</font>'

    def t(s):
        s = str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{Ü}", marke)
        return re.sub("[⚠↶⋯]", lambda m: f'<font name="{"S" if m[0] == "↶" else "F"}">{m[0]}</font>', s)

    breite = A4[0] - 28 * mm
    flow = [Paragraph(t(h["titel"]), titel), Paragraph(t(h["einleitung"]), klein)]
    for s, seite in enumerate(h["seiten"]):
        if s:
            flow.append(PageBreak())
        for a in seite:
            block = [Paragraph(t(a["titel"]), h2)]
            if a.get("text"):
                block += [Paragraph(t(a["text"]), klein), Spacer(1, 2.5)]
            if a.get("zeilen"):
                rows = [[Paragraph(x, kopf) for x in ("Vorher", "Du sagst", "Danach")]] if not a.get("breit") else []
                for z in a["zeilen"]:
                    if a.get("breit"):
                        rows.append([Paragraph(f'<b>„{t(z["sagen"])}“</b>', norm), Paragraph(t(z["steht"]), klein)])
                        continue
                    rows.append([Paragraph(t(z.get("vorher_text") or z["vorher"] or "–"), klein),
                                 Paragraph(f'<b>„{t(z["sagen"])}“</b>' + (" " + marke if z.get("uebung") else ""), norm), Paragraph(t(z["steht"]), klein)])
                tab = Table(rows, colWidths=[breite * .6, breite * .4] if a.get("breit") else [breite * .27, breite * .42, breite * .31])
                tab.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, -1), .5, linie), ("TOPPADDING", (0, 0), (-1, -1), 1.6),
                                         ("BOTTOMPADDING", (0, 0), (-1, -1), 2.2), ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                                         ("BACKGROUND", (0, 0) if a.get("breit") else (1, 1), (0 if a.get("breit") else 1, -1), colors.HexColor("#eef5fb"))]))
                block.append(tab)
            if a.get("liste"):
                rows, stil = [], [("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 1.6), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.4),
                                  ("LEFTPADDING", (0, 0), (-1, -1), 3), ("LINEBELOW", (0, 0), (-1, -1), .5, linie)]
                for i, z in enumerate(a["liste"]):
                    art, wort = z[0].split("|", 1)
                    farbe = {"blau": "#1a56b0", "rot": "#c5221f"}.get(art)
                    rows.append([Paragraph((f'<font color="{farbe}">{t(wort)}</font>') if farbe else t(wort), mitte if art == "knopf" else ParagraphStyle("b", parent=norm, fontName="LB")),
                                 Paragraph(t(z[1]) + (" " + marke if len(z) > 2 and z[2] else ""), klein)])
                    grund = {"grau": "#dcdcdc", "gruen": "#cfeccf", "gelb": "#fff176"}.get(art)
                    if grund:
                        stil.append(("BACKGROUND", (0, i), (0, i), colors.HexColor(grund)))
                tab = Table(rows, colWidths=[breite * .27, breite * .73])
                tab.setStyle(TableStyle(stil))
                block.append(tab)
            if a.get("kasten"):
                tab = Table([[[Paragraph(f"{i + 1}. {t(x)}", norm) for i, x in enumerate(a["kasten"])]]], colWidths=[breite])
                tab.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 1, colors.HexColor("#a04a00")), ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#fff6ea"))]))
                block.append(tab)
            flow.append(KeepTogether(block))

    def fuss(c, d):
        c.setFont("L", 9)
        c.setFillColor(colors.HexColor("#55636f"))
        c.drawString(14 * mm, 6 * mm, "KaiScribe · RaK · Beispiele sind erfunden")
        c.drawRightString(A4[0] - 14 * mm, 6 * mm, f"Seite {d.page}")
    doc = SimpleDocTemplate(str(ziel), pagesize=A4, leftMargin=14 * mm, rightMargin=14 * mm, topMargin=9 * mm, bottomMargin=11 * mm,
                            title=h["titel"], author="RaK", keywords="quelle-" + pruefsumme(h), invariant=1)
    doc.build(flow, onFirstPage=fuss, onLaterPages=fuss)
    return doc.page


if __name__ == "__main__":
    h = quelle()
    seiten = bauen()
    print(f"{ZIEL.relative_to(ROOT)}: {seiten} Seiten, Quelle {pruefsumme(h)}")
    sys.exit(seiten > 2)
