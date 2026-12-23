"""Rebuild the Milestone 1 report in the original IEEE-style layout (G277_M1_REPORT.pdf)
using the wording of m1toformat.docx unchanged.
Run from the project root: .venv/bin/python docs/final/build_m1.py"""
import re
from pathlib import Path

import docx
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (BaseDocTemplate, Frame, KeepTogether, PageTemplate, Paragraph,
                                Spacer, Table, TableStyle)

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "m1toformat.docx"
OUT = ROOT / "G277_M1_REPORT (humanized).pdf"

P = [p.text.strip() for p in docx.Document(SRC).paragraphs]


def g(a, b=None):
    """Text of docx paragraphs a..b (1-based, inclusive), joined with a space."""
    b = b or a
    return " ".join(P[a - 1:b])


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


F, FB, FI = "Times-Roman", "Times-Bold", "Times-Italic"
BODY = ParagraphStyle("body", fontName=F, fontSize=10, leading=12, alignment=TA_JUSTIFY, spaceAfter=3)
TITLE = ParagraphStyle("title", parent=BODY, fontSize=23.9, leading=29, alignment=TA_CENTER, spaceAfter=0)
AUTH = ParagraphStyle("auth", parent=BODY, fontSize=11, leading=14, alignment=TA_CENTER, spaceAfter=0)
SEC = ParagraphStyle("sec", parent=BODY, alignment=TA_CENTER, spaceBefore=11, spaceAfter=5, keepWithNext=1)
SUB = ParagraphStyle("sub", parent=BODY, fontName=FI, spaceBefore=7, spaceAfter=3, keepWithNext=1, alignment=TA_LEFT)
RUN = ParagraphStyle("run", parent=BODY, fontName=FB, spaceBefore=3, spaceAfter=1, keepWithNext=1, alignment=TA_LEFT)
BUL = ParagraphStyle("bul", parent=BODY, leftIndent=19, bulletIndent=10, spaceAfter=1.5)
CONT = ParagraphStyle("cont", parent=BODY, leftIndent=19, spaceAfter=2)
NUM = ParagraphStyle("num", parent=BODY, leftIndent=24, bulletIndent=8, spaceAfter=1.5)
CAP = ParagraphStyle("cap", parent=BODY, fontSize=8, leading=10, alignment=TA_CENTER, spaceBefore=3, spaceAfter=4, keepWithNext=1)
CELL = ParagraphStyle("cell", parent=BODY, fontSize=8, leading=9.6, alignment=TA_LEFT, spaceAfter=0)
CELLH = ParagraphStyle("cellh", parent=CELL, fontName=FB)
REF = ParagraphStyle("ref", parent=BODY, fontSize=8, leading=9.6, leftIndent=18, firstLineIndent=-18, spaceAfter=2)

story = []


def sec(text):
    """Small-caps centred section heading: first letters 10 pt, rest 8 pt capitals."""
    num, _, title = text.partition(". ")
    words = []
    for w in title.split(" "):
        if w == "&":
            words.append("&amp;")
        else:
            words.append(esc(w[0]) + '<font size="8">' + esc(w[1:].upper()) + "</font>")
    story.append(Paragraph(f"{num}. " + " ".join(words) if title else esc(text), SEC))


def sec_plain(num_title):
    story.append(Paragraph(esc(num_title), SEC))


def sub(text):
    story.append(Paragraph(esc(text), SUB))


def para(text, style=BODY):
    story.append(Paragraph(esc(text), style))


def bullet(text, head=None):
    t = (f"{esc(head)}: " if head else "") + esc(text)
    story.append(Paragraph(t, BUL, bulletText="•"))


def pairs(a, b):
    """docx paragraphs a..b alternate head / text -> 'Head: text' bullets."""
    for i in range(a, b + 1, 2):
        bullet(P[i - 1], head=P[i - 2])


def grid(data, widths, header=True):
    rows = [[Paragraph(c, CELLH if (header and r == 0) else CELL) for c in row] for r, row in enumerate(data)]
    t = Table(rows, colWidths=widths, repeatRows=1 if header else 0)
    t.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 3),
        ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
    ]))
    story.append(t)
    story.append(Spacer(1, 5))


W = letter[0] - 2 * 49

# ---- title block (docx 1-6) ----
story.append(Spacer(1, 4))
story.append(Paragraph(esc(P[0]), TITLE))
story.append(Paragraph(esc(P[1]), TITLE))
story.append(Spacer(1, 8))
for i in (2, 3, 4, 5):
    story.append(Paragraph(esc(P[i]), AUTH))
story.append(Spacer(1, 6))

# ---- I. problem and motivation ----
sec(P[6])
story.append(Paragraph(esc(P[7]), RUN))
for i in (9, 10, 11):
    para(g(i))
story.append(Paragraph(esc(P[11]), RUN))
for i in (13, 14, 15, 16):
    bullet(g(i))

# ---- II. SDG ----
sec(P[16])
for a in (18, 20, 22):
    bullet(g(a))
    story.append(Paragraph(esc(g(a + 1)), CONT))

# ---- III. background ----
sec(P[23])
for a in range(25, 36, 2):
    story.append(Paragraph(esc(P[a - 1]) + ". " + esc(P[a]), BUL, bulletText="•"))

# ---- IV. literature review ----
sec(P[36])
story.append(Paragraph(esc(P[37]), CAP))
rows = [
    (40, "Bertrand & Mullainathan", 40, 42, 43, 45, 46, 48),
    (49, "Raghavan et al", 49, 51, 52, 53, 54, 57),
    (58, "Caliskan et al", 58, 60, 61, 62, 63, 66),
    (67, "Bird et al.", 67, 68, 69, 70, 71, 72),
    (73, "Reimers & Gurevych", 73, 75, 76, 78, 79, 82),
    (83, "Nogueira & Cho", 83, 83, 84, 86, 87, 88),
    (89, "Lundberg & Lee", 89, 90, 91, 92, 93, 94),
    (95, "Zhu et at.", 95, 98, 99, 103, 104, 107),
]
lit = [["No.", "Author(s)", "Paper Title", "Methodology", "Key Findings"]]
tail = None
for n, (first, author, ta, tb, ma, mb, fa, fb) in enumerate(rows, 1):
    title = g(ta, tb)
    title = re.sub(r"^\[\d\]\s+" + re.escape(author) + r"\s+", "", title)
    find = g(fa, fb)
    if n == 8:
        find, tail = find.split(" Although individual", 1)
        tail = "Although individual" + tail
    lit.append([str(n), esc(author), esc(title), esc(g(ma, mb)), esc(find)])
grid(lit, [22, 76, 118, 146, 151])
para(tail + " " + P[107])
story.append(Paragraph(esc(P[108]), CAP))
sol = [["Solution", "Typically focuses on", "Limitation"]]
sol.append([esc("Applicant tracking (Workday, Greenhouse)"), esc(g(111, 114).split("Greenhouse) ", 1)[1]), esc(g(115, 118))])
sol.append([esc(g(119, 120)), esc(g(121, 122)), esc(g(123, 125))])
a, b = g(126).split(" Identification", 1)
sol.append([esc(a), esc("Identification" + b + " " + g(127)), esc(g(128, 130))])
a, b = g(131).split(" Mass", 1)
sol.append([esc(a), esc("Mass" + b), esc(g(132, 134))])
grid(sol, [130, 160, 223])

# ---- V. gap ----
sec(P[134])
para(g(136))
para(g(137))

# ---- VI. requirements ----
sec(P[137])
sub(P[138])
pairs(141, 151)
sub(P[151])
for i in range(153, 160):
    bullet(g(i))
sub(P[159])
para(g(161))
pairs(163, 181)
sub(P[181])
pairs(184, 196)

# ---- VII. technology ----
sec(P[196])
para(g(198))
pairs(200, 222)

# ---- VIII. feasibility ----
sec(P[222])
sub(P[223])
para(g(225))
para(g(226))
sub(P[226])
para(g(228))
sub(P[228])
para(g(230))
sub(P[230])
for i in (232, 233, 234, 235):
    bullet(g(i))

# ---- IX. scope and limitations ----
sec(P[235])
sub(P[236])
for i in (238, 239, 240):
    head, rest = P[i - 1].split(" ", 1)
    bullet(rest, head=head)
sub(P[240])
for i in range(242, 247):
    bullet(g(i))

# ---- X. risk and mitigation ----
sec(P[246])
risk = [["Risk", "Likelihood / impact", "Mitigation strategy"]]
for i in range(249, 257):
    m = re.match(r"^(.*?)\s+((?:High|Medium|Low)/(?:high|medium|low))\s+(.*)$", P[i - 1])
    risk.append([esc(m.group(1)), esc(m.group(2)), esc(m.group(3))])
grid(risk, [130, 70, 313])

# ---- XI. solution and approach ----
sec_plain("XI.  " + P[256].split(". ", 1)[1])
para(g(258))
para(g(259))
sub(P[259])
para(g(261))
para(g(262))
story.append(Paragraph(esc(P[262]) + ". " + esc(g(264)), BODY))
para(g(265))
sub(P[265])
para(g(267))
sub(P[267])
para(g(269))
steps = [(270, 271), (272, 273), (274, 275), (276, 277), (278, 279), (280, 282), (283, 284), (285, 287), (288, 289)]
for n, (h, t) in enumerate(steps, 1):
    story.append(Paragraph(f"{n}) " + esc(re.sub(r"^\d\)\s*", "", P[h - 1])) + ": " + esc(g(h + 1, t)), NUM))
sub(P[289])
para(g(291))
for i in range(292, 297):
    story.append(Paragraph(esc(re.sub(r"^\d\)\s*", "", P[i - 1])), NUM, bulletText=f"{i - 291})"))
para(g(297))
para(g(298))
para(g(299))
sub(P[299])
para(g(301))
para(g(302))

# ---- XII. expected outputs ----
sec(P[302])
pairs(305, 317)
para(g(318))

# ---- references ----
sec_plain(P[318].split(" [1]")[0] if False else "REFERENCES")
refs = re.split(r"\s(?=\[\d\]\s)", P[318].replace("REFERENCES ", "", 1))
for r in refs:
    story.append(Paragraph(esc(r), REF))


def on_page(c, d):
    c.setFont(F, 7)
    c.drawRightString(letter[0] - 49, letter[1] - 30, str(d.page))


doc = BaseDocTemplate(str(OUT), pagesize=letter, leftMargin=49, rightMargin=49, topMargin=48, bottomMargin=48,
                      title="SkillSync: An Auditable Candidate Ranking Assistant (Milestone 1)",
                      author="Mehak, Aditi Srivastava, Siddhanth Chauhan")
doc.addPageTemplates([PageTemplate(id="p", frames=[Frame(49, 48, W, letter[1] - 96, 0, 0, 0, 0)], onPage=on_page)])
doc.build(story)
print("saved", OUT)
