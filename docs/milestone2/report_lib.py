"""Formatting for the Milestone 2 report, per the framework: A4, Times New Roman 12 pt, 1.5 line spacing, justified;
chapter headings 16 pt bold uppercase centred; main headings 14 pt bold; subheadings 12 pt bold; captions 11 pt."""
import os

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, Image, KeepTogether, PageBreak, PageTemplate, Paragraph, Spacer, Table, TableStyle)
from reportlab.platypus.tableofcontents import TableOfContents

FD = "/System/Library/Fonts/Supplemental/"
for name, f in (("TNR", "Times New Roman.ttf"), ("TNR-B", "Times New Roman Bold.ttf"), ("TNR-I", "Times New Roman Italic.ttf"), ("TNR-BI", "Times New Roman Bold Italic.ttf")):
    pdfmetrics.registerFont(TTFont(name, FD + f))
pdfmetrics.registerFontFamily("TNR", normal="TNR", bold="TNR-B", italic="TNR-I", boldItalic="TNR-BI")

BODY = ParagraphStyle("body", fontName="TNR", fontSize=12, leading=18, alignment=TA_JUSTIFY, spaceAfter=6)
CHAPTER = ParagraphStyle("chapter", fontName="TNR-B", fontSize=16, leading=22, alignment=TA_CENTER, spaceBefore=0, spaceAfter=14)
H1 = ParagraphStyle("h1", fontName="TNR-B", fontSize=14, leading=20, alignment=TA_LEFT, spaceBefore=10, spaceAfter=6, keepWithNext=1)
H2 = ParagraphStyle("h2", fontName="TNR-B", fontSize=12, leading=18, alignment=TA_LEFT, spaceBefore=8, spaceAfter=4, keepWithNext=1)
CAPTION = ParagraphStyle("caption", fontName="TNR", fontSize=11, leading=14, alignment=TA_CENTER, spaceBefore=3, spaceAfter=10)
CAPTION_T = ParagraphStyle("captiont", parent=CAPTION, spaceBefore=8, spaceAfter=3, keepWithNext=1)
CELL = ParagraphStyle("cell", fontName="TNR", fontSize=9.5, leading=11.5, alignment=TA_LEFT)
CELLB = ParagraphStyle("cellb", parent=CELL, fontName="TNR-B")
BULLET = ParagraphStyle("bullet", parent=BODY, leftIndent=18, bulletIndent=4, spaceAfter=2)
MONO = ParagraphStyle("mono", fontName="Courier", fontSize=7.4, leading=8.6, alignment=TA_LEFT)
NOTE = ParagraphStyle("note", parent=BODY, fontName="TNR-I", fontSize=11, leading=15, leftIndent=10, rightIndent=10, textColor=colors.HexColor("#333333"))
TOC0 = ParagraphStyle("toc0", fontName="TNR-B", fontSize=12, leading=18, leftIndent=0)
TOC1 = ParagraphStyle("toc1", fontName="TNR", fontSize=12, leading=16, leftIndent=18)
TITLE = ParagraphStyle("title", fontName="TNR-B", fontSize=22, leading=28, alignment=TA_CENTER, spaceAfter=10)
SUB = ParagraphStyle("sub", fontName="TNR", fontSize=14, leading=20, alignment=TA_CENTER, spaceAfter=6)

PAGE_W, PAGE_H = A4
MARGIN_L, MARGIN_R, MARGIN_T, MARGIN_B = 3.0 * cm, 2.5 * cm, 2.5 * cm, 2.5 * cm
CONTENT_W = PAGE_W - MARGIN_L - MARGIN_R


class Doc(BaseDocTemplate):
    def __init__(self, path, **kw):
        super().__init__(path, pagesize=A4, leftMargin=MARGIN_L, rightMargin=MARGIN_R, topMargin=MARGIN_T, bottomMargin=MARGIN_B,
                         title="SkillSync: Milestone 2 Report", author="SkillSync project team", **kw)
        frame = Frame(MARGIN_L, MARGIN_B, CONTENT_W, PAGE_H - MARGIN_T - MARGIN_B, id="f", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        self.addPageTemplates([PageTemplate(id="p", frames=[frame], onPage=self._decor)])
        self.fig_no = 0
        self.tab_no = 0

    def _decor(self, canvas, doc):
        canvas.saveState()
        canvas.setFont("TNR", 10)
        if doc.page > 1:
            canvas.drawString(MARGIN_L, PAGE_H - 1.6 * cm, "SkillSync: Milestone 2 Report")
            canvas.drawRightString(PAGE_W - MARGIN_R, PAGE_H - 1.6 * cm, "CSET400C Capstone Project")
            canvas.line(MARGIN_L, PAGE_H - 1.75 * cm, PAGE_W - MARGIN_R, PAGE_H - 1.75 * cm)
            canvas.drawCentredString(PAGE_W / 2, 1.4 * cm, "Page %d" % doc.page)
        canvas.restoreState()

    def afterFlowable(self, fl):
        if isinstance(fl, Paragraph) and fl.style.name in ("chapter", "h1"):
            lvl = 0 if fl.style.name == "chapter" else 1
            text = fl.getPlainText()
            key = "h%d" % id(fl)
            self.canv.bookmarkPage(key)
            self.notify("TOCEntry", (lvl, text, self.page, key))


def P(text, style=BODY):
    return Paragraph(text, style)


def bullets(items, style=BULLET):
    return [Paragraph(i, style, bulletText="•") for i in items]


def table(doc, caption, header, rows, widths, font=CELL, zebra=True, repeat=1):
    """A captioned table whose cells wrap. widths are fractions of the content width."""
    doc.tab_no += 1
    data = [[Paragraph(str(h), CELLB) for h in header]] + [[c if not isinstance(c, str) else Paragraph(c, font) for c in r] for r in rows]
    t = Table(data, colWidths=[w * CONTENT_W for w in widths], repeatRows=repeat)
    st = [("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#555555")), ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dfe6f2")),
          ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 3),
          ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]
    if zebra:
        st += [("BACKGROUND", (0, i), (-1, i), colors.HexColor("#f6f6f6")) for i in range(2, len(data), 2)]
    t.setStyle(TableStyle(st))
    return [Paragraph("Table %d: %s" % (doc.tab_no, caption), CAPTION_T), t, Spacer(1, 10)]


def figure(doc, path, caption, width=1.0, max_h=None):
    doc.fig_no += 1
    from PIL import Image as PI
    w, h = PI.open(path).size
    wd = CONTENT_W * width
    hd = wd * h / w
    limit = max_h or (PAGE_H - MARGIN_T - MARGIN_B - 2.4 * cm)
    if hd > limit:
        wd, hd = wd * limit / hd, limit
    return [KeepTogether([Image(path, width=wd, height=hd), Paragraph("Figure %d: %s" % (doc.fig_no, caption), CAPTION)])]


def code(text):
    from reportlab.platypus import Preformatted
    return Preformatted(text, MONO)
