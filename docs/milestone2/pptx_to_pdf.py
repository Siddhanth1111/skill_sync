"""Render the final-evaluation deck to PDF without PowerPoint or LibreOffice.
Reads the shapes from the .pptx and draws them with reportlab (same positions, colours, images).
Run from the project root: .venv/bin/python docs/milestone2/pptx_to_pdf.py"""
import io
from pathlib import Path

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from reportlab.lib.colors import Color
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph
from reportlab.lib.utils import ImageReader

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "SkillSync Final Evaluation.pptx"
OUT = ROOT / "SkillSync Final Evaluation.pdf"
E = 12700.0  # EMU per point
FONT_SCALE = 0.93  # Helvetica is wider than Calibri
ALIGN = {PP_ALIGN.LEFT: TA_LEFT, PP_ALIGN.CENTER: TA_CENTER, PP_ALIGN.RIGHT: TA_RIGHT, None: TA_LEFT}


def col(rgb):
    return Color(rgb[0] / 255, rgb[1] / 255, rgb[2] / 255)


def fill_of(shape):
    try:
        if shape.fill.type == 1:
            return col(shape.fill.fore_color.rgb)
    except Exception:
        pass
    return None


def line_of(shape):
    try:
        if shape.line.fill.type == 1:
            return col(shape.line.color.rgb)
    except Exception:
        pass
    return None


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def paragraphs(tf, width, default_align=None):
    out = []
    for p in tf.paragraphs:
        runs = [r for r in p.runs if r.text]
        if not runs:
            continue
        f = runs[0].font
        size = (f.size.pt if f.size else 14) * FONT_SCALE
        rgb = f.color.rgb if f.color and f.color.type else (0, 0, 0)
        bold = bool(f.bold)
        st = ParagraphStyle("p", fontName="Helvetica-Bold" if bold else "Helvetica", fontSize=size,
                            leading=size * 1.18, textColor=col(rgb), alignment=ALIGN.get(p.alignment, TA_LEFT),
                            spaceAfter=(p.space_after.pt if p.space_after is not None else 0))
        txt = esc("".join(r.text for r in runs))
        if txt.startswith("•  "):
            st.leftIndent, st.firstLineIndent = size * 1.1, -size * 1.1
            txt = "•&nbsp;&nbsp;" + txt[3:]
        para = Paragraph(txt, st)
        w, h = para.wrap(width, 10000)
        out.append((para, h + st.spaceAfter))
    return out


def draw_text(c, tf, x, y, w, h, anchor, ph, pad=(3.6, 2.2)):
    items = paragraphs(tf, w - 2 * pad[0])
    total = sum(hh for _, hh in items)
    top = ph - y  # pdf y of the box top
    if anchor == MSO_ANCHOR.MIDDLE:
        cur = top - max((h - total) / 2, 0)
    elif anchor == MSO_ANCHOR.BOTTOM:
        cur = top - max(h - total, 0)
    else:
        cur = top - pad[1]
    for para, hh in items:
        para.drawOn(c, x + pad[0], cur - (hh - para.style.spaceAfter))
        cur -= hh


def render():
    prs = Presentation(SRC)
    pw, ph = prs.slide_width / E, prs.slide_height / E
    c = canvas.Canvas(str(OUT), pagesize=(pw, ph))
    c.setTitle("SkillSync Final Evaluation")
    c.setAuthor("SkillSync team")
    for slide in prs.slides:
        for sh in slide.shapes:
            x, y, w, h = sh.left / E, sh.top / E, sh.width / E, sh.height / E
            if sh.shape_type == MSO_SHAPE_TYPE.PICTURE:
                c.drawImage(ImageReader(io.BytesIO(sh.image.blob)), x, ph - y - h, w, h, mask="auto")
            elif sh.shape_type == MSO_SHAPE_TYPE.AUTO_SHAPE:
                f, ln = fill_of(sh), line_of(sh)
                if f is not None or ln is not None:
                    c.setFillColor(f or Color(1, 1, 1))
                    c.setStrokeColor(ln or Color(1, 1, 1))
                    c.setLineWidth(0.75)
                    rounded = "ROUNDED" in str(sh.auto_shape_type)
                    if rounded:
                        c.roundRect(x, ph - y - h, w, h, min(h / 2, 12), stroke=int(ln is not None), fill=int(f is not None))
                    else:
                        c.rect(x, ph - y - h, w, h, stroke=int(ln is not None), fill=int(f is not None))
                if sh.has_text_frame and sh.text_frame.text.strip():
                    draw_text(c, sh.text_frame, x, y, w, h, MSO_ANCHOR.MIDDLE, ph)
            elif sh.shape_type == MSO_SHAPE_TYPE.TEXT_BOX:
                draw_text(c, sh.text_frame, x, y, w, h, sh.text_frame.vertical_anchor, ph)
            elif sh.has_table:
                tbl = sh.table
                cy = y
                row_h = h / len(tbl.rows)
                for r in range(len(tbl.rows)):
                    cx = x
                    for k in range(len(tbl.columns)):
                        cw = tbl.columns[k].width / E
                        cell = tbl.cell(r, k)
                        fc = col(cell.fill.fore_color.rgb) if cell.fill.type == 1 else Color(1, 1, 1)
                        c.setFillColor(fc)
                        c.setStrokeColor(Color(0.84, 0.87, 0.9))
                        c.setLineWidth(0.5)
                        c.rect(cx, ph - cy - row_h, cw, row_h, stroke=1, fill=1)
                        draw_text(c, cell.text_frame, cx, cy, cw, row_h, MSO_ANCHOR.MIDDLE, ph, pad=(6, 2))
                        cx += cw
                    cy += row_h
        c.showPage()
    c.save()
    print("saved", OUT)


if __name__ == "__main__":
    render()
