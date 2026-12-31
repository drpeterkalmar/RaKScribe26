#!/usr/bin/env python3
"""docs/nerven/nervenkarte_georg.html → PDF (reportlab, ohne Browser). Versteht nur h1/h2/p/ul/li/table."""
import os, sys
from html.parser import HTMLParser
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle as PS
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Table, TableStyle

F = "/usr/share/fonts/truetype/crosextra/Carlito-%s.ttf"
pdfmetrics.registerFont(TTFont("C", F % "Regular")); pdfmetrics.registerFont(TTFont("CB", F % "Bold"))
pdfmetrics.registerFontFamily("C", normal="C", bold="CB", italic="C", boldItalic="CB")
B = HexColor("#17324d")
G = float(sys.argv[3]) if len(sys.argv) > 3 else 9.6
ST = {"p": PS("p", fontName="C", fontSize=G, leading=G * 1.17, spaceAfter=4), "h1": PS("h1", fontName="CB", fontSize=16, leading=19, textColor=B, spaceAfter=3),
      "h2": PS("h2", fontName="CB", fontSize=12, leading=14, textColor=B, spaceBefore=8, spaceAfter=3, keepWithNext=1),
      "li": PS("li", fontName="C", fontSize=G, leading=G * 1.17, leftIndent=10, bulletIndent=1, spaceAfter=1.5), "td": PS("td", fontName="C", fontSize=G, leading=G * 1.14),
      "th": PS("th", fontName="CB", fontSize=G, leading=G * 1.14)}
BREITE = A4[0] - 74


class P(HTMLParser):
    def __init__(s): super().__init__(); s.f, s.t, s.art, s.rows, s.w = [], "", None, None, []
    def handle_starttag(s, t, a):
        a = dict(a)
        if t in ST: s.art, s.t = t, ""
        if t == "th" and a.get("width"): s.w.append(float(a["width"].strip("%")) / 100 * BREITE)
        elif t == "table": s.rows, s.w = [], []
        elif t == "pb": s.f.append(PageBreak())
        elif t == "tr": s.rows.append([])
        elif t == "b": s.t += "<b>"
        elif t == "br": s.t += "<br/>"
    def handle_endtag(s, t):
        if t == "b": s.t += "</b>"
        elif t in ("td", "th"): s.rows[-1].append(Paragraph(s.t, ST[t]))
        elif t in ("p", "h1", "h2"): s.f.append(Paragraph(s.t, ST[t]))
        elif t == "li": s.f.append(Paragraph(s.t, ST["li"], bulletText="•"))
        elif t == "table":
            s.f.append(Table(s.rows, colWidths=s.w, repeatRows=1, style=TableStyle([("GRID", (0, 0), (-1, -1), .5, HexColor("#b5bec8")), ("BACKGROUND", (0, 0), (-1, 0), HexColor("#e4ebf2")),
                       ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5), ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4)])))
    def handle_data(s, d): s.t += d.replace("&", "&amp;").replace("<", "&lt;")


p = P(); p.feed(open(sys.argv[1], encoding="utf-8").read().split("</style>")[1])
SimpleDocTemplate(sys.argv[2], pagesize=A4, leftMargin=37, rightMargin=37, topMargin=32, bottomMargin=30, title="Nervenkarte", author="KaiScribe").build(p.f)
