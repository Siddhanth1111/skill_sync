"""Final-evaluation deck (10 slides) built from the report figures and screenshots.
Run from the project root: .venv/bin/python docs/milestone2/build_ppt.py"""
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[2]
FIG, SHOTS = ROOT / "docs/milestone2/fig", ROOT / "docs/milestone2/shots"
OUT = ROOT / "SkillSync Final Evaluation.pptx"

NAVY, TEAL, WHITE = RGBColor(0x0B, 0x1F, 0x3A), RGBColor(0x14, 0xB8, 0xA6), RGBColor(0xFF, 0xFF, 0xFF)
INK, MUTED = RGBColor(0x1F, 0x2A, 0x37), RGBColor(0x5B, 0x67, 0x75)
SOFT, LINE = RGBColor(0xF1, 0xF6, 0xF8), RGBColor(0xD5, 0xDE, 0xE5)
PLACE = "[ fill in ]"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]


def box(slide, x, y, w, h, fill=None, line=None, shape=MSO_SHAPE.RECTANGLE):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(0.75)
    s.shadow.inherit = False
    return s


def text(slide, x, y, w, h, lines, size=16, color=INK, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
         bullet=False, space=6):
    """lines: a string or a list of strings / (string, {size,color,bold}) tuples."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.05)
    tf.margin_top = tf.margin_bottom = Inches(0.03)
    for i, ln in enumerate([lines] if isinstance(lines, str) else lines):
        opt = {}
        if isinstance(ln, tuple):
            ln, opt = ln
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(space)
        r = p.add_run()
        r.text = ("•  " + ln) if bullet else ln
        r.font.size = Pt(opt.get("size", size))
        r.font.bold = opt.get("bold", bold)
        r.font.color.rgb = opt.get("color", color)
        r.font.name = "Calibri"
    return tb


def base(title, n, notes, kicker=None):
    s = prs.slides.add_slide(BLANK)
    box(s, 0, 0, 13.333, 0.95, fill=NAVY)
    box(s, 0, 0.95, 13.333, 0.05, fill=TEAL)
    text(s, 0.5, 0.12, 11.3, 0.7, title, size=28, color=WHITE, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    text(s, 12.0, 0.12, 1.0, 0.7, f"{n}/10", size=13, color=TEAL, bold=True, align=PP_ALIGN.RIGHT,
         anchor=MSO_ANCHOR.MIDDLE)
    text(s, 0.5, 7.12, 9, 0.3, "SkillSync  |  Final Evaluation", size=10, color=MUTED)
    s.notes_slide.notes_text_frame.text = notes
    return s


def card(slide, x, y, w, h, head, lines, size=14, accent=TEAL, bullet=True):
    box(slide, x, y, w, h, fill=SOFT, line=LINE)
    box(slide, x, y, 0.07, h, fill=accent)
    text(slide, x + 0.2, y + 0.1, w - 0.3, 0.45, head, size=16, color=NAVY, bold=True)
    text(slide, x + 0.2, y + 0.58, w - 0.35, h - 0.65, lines, size=size, bullet=bullet, space=5)


def pic(slide, path, x, y, w=None, h=None, border=True):
    iw, ih = Image.open(path).size
    if w is not None and h is not None:  # fit inside the box, centred
        r = min(w / iw, h / ih)
        pw, ph = iw * r, ih * r
        x, y = x + (w - pw) / 2, y + (h - ph) / 2
    elif w is not None:
        pw, ph = w, w * ih / iw
    else:
        pw, ph = h * iw / ih, h
    if border:
        box(slide, x - 0.03, y - 0.03, pw + 0.06, ph + 0.06, fill=WHITE, line=LINE)
    slide.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(pw), Inches(ph))


def chip(slide, x, y, w, label, fill=NAVY, color=WHITE, size=12, h=0.36):
    c = box(slide, x, y, w, h, fill=fill, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    tf = c.text_frame
    tf.margin_left = tf.margin_right = Inches(0.05)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text, r.font.size, r.font.bold, r.font.color.rgb, r.font.name = label, Pt(size), True, color, "Calibri"


# 1 ── title
s = prs.slides.add_slide(BLANK)
box(s, 0, 0, 13.333, 7.5, fill=NAVY)
box(s, 0.8, 2.15, 0.1, 1.7, fill=TEAL)
text(s, 1.1, 1.9, 11, 1.0, "SkillSync", size=60, color=WHITE, bold=True)
text(s, 1.1, 3.0, 11, 0.9, "An Auditable Candidate-Ranking Assistant", size=30, color=TEAL)
text(s, 1.1, 4.4, 11, 0.5, f"Group ID: {PLACE}", size=18, color=WHITE)
text(s, 1.1, 4.9, 11, 0.5, f"Team members: {PLACE}, {PLACE}, {PLACE}, {PLACE}", size=18, color=WHITE)
text(s, 1.1, 5.4, 11, 0.5, f"Guide: {PLACE}", size=18, color=WHITE)
text(s, 1.1, 6.3, 11, 0.4, f"Final Evaluation  |  {PLACE} (college, department, date)", size=14, color=RGBColor(0x9F, 0xB3, 0xC8))
s.notes_slide.notes_text_frame.text = ("Introduce the team, guide and project in one sentence: SkillSync ranks candidates for a job "
                                       "and shows the evidence behind every score. Replace the bracketed placeholders first.")

# 2 ── problem, objectives, SDG
s = base("Problem Statement, Objectives and SDG", 2,
         "Recruiters screen hundreds of resumes. Keyword tools miss paraphrases, black-box scores cannot be challenged and "
         "names or schools can bias outcomes. Our objectives answer each of these. The SDG mapping is on the bottom row.")
card(s, 0.5, 1.3, 6.0, 4.1, "The problem", [
    "Recruiters screen hundreds of resumes per job",
    "Keyword tools miss paraphrased skills",
    "Black-box AI scores cannot be challenged",
    "Names and schools can introduce bias"], size=16)
card(s, 6.8, 1.3, 6.0, 4.1, "Our objectives", [
    "Extract requirements from a job description",
    "Match resumes by evidence, not keywords",
    "Show an auditable trace for every score",
    "Reduce bias: blind scoring and fairness checks",
    "Give candidates a skill-gap roadmap"], size=16)
text(s, 0.5, 5.6, 4, 0.4, "SDG alignment", size=16, color=NAVY, bold=True)
for i, (lab, col) in enumerate([("SDG 8  Decent Work and Economic Growth", RGBColor(0xA2, 0x1C, 0x42)),
                                ("SDG 10  Reduced Inequalities", RGBColor(0xDD, 0x13, 0x67)),
                                ("SDG 4  Quality Education", RGBColor(0xC5, 0x19, 0x2D))]):
    chip(s, 0.5 + i * 4.15, 6.1, 4.0, lab, fill=col, size=13, h=0.5)

# 3 ── related work, gap, requirements
s = base("Related Work, Gap and Requirements", 3,
         "The table is an indicative comparison by category, not a benchmark of named products. The gap: existing tools are either "
         "shallow (keywords) or opaque (LLM scores). Replace the categories with the papers and tools from your literature survey.")
rows = [["", "Paraphrase", "Shows evidence", "Bias controls", "Auditable"],
        ["Keyword ATS", "No", "No", "No", "Partly"],
        ["Embedding rankers", "Yes", "No", "No", "No"],
        ["LLM-only scoring", "Yes", "Weak", "No", "No"],
        ["SkillSync", "Yes", "Yes", "Yes", "Yes"]]
tbl = s.shapes.add_table(len(rows), 5, Inches(0.5), Inches(1.35), Inches(7.2), Inches(2.9)).table
for c, wdt in enumerate([2.0, 1.2, 1.5, 1.3, 1.2]):
    tbl.columns[c].width = Inches(wdt)
for r, row in enumerate(rows):
    for c, val in enumerate(row):
        cell = tbl.cell(r, c)
        cell.text = val
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT if c == 0 else PP_ALIGN.CENTER
        f = p.runs[0].font if p.runs else p.font
        f.size, f.name = Pt(14), "Calibri"
        cell.fill.solid()
        if r == 0:
            cell.fill.fore_color.rgb, f.color.rgb, f.bold = NAVY, WHITE, True
        elif r == 4:
            cell.fill.fore_color.rgb, f.color.rgb, f.bold = TEAL, WHITE, True
        else:
            cell.fill.fore_color.rgb, f.color.rgb = (SOFT if r % 2 else WHITE), INK
box(s, 0.5, 4.5, 7.2, 1.3, fill=SOFT, line=LINE)
box(s, 0.5, 4.5, 0.07, 1.3, fill=TEAL)
text(s, 0.75, 4.55, 6.8, 1.2, [("The gap", {"bold": True, "color": NAVY, "size": 16}),
                               "Existing tools are either shallow (keywords) or opaque (LLM scores). "
                               "None gives a verifiable trace per requirement."], size=15)
card(s, 8.0, 1.35, 4.8, 2.6, "Functional requirements", [
    "Upload JD and resumes (PDF, DOCX, scanned + OCR)",
    "Ranking and evidence view",
    "Roles: admin, recruiter, candidate",
    "Skill-gap roadmap"], size=13)
card(s, 8.0, 4.15, 4.8, 2.7, "Non-functional requirements", [
    "Explainability",
    "Fairness",
    "Reproducibility",
    "Privacy: synthetic or consented data only"], size=13)

# 4 ── methodology + architecture
s = base("Methodology and Architecture", 4,
         "Walk left to right through the pipeline: parse, structure, understand requirements, ontology, hybrid retrieval, rerank, "
         "evidence-first scoring, ranking with explanation. Then show the architecture: React frontend, FastAPI backend, SQLite, "
         "and four models. The diagram is the architecture figure from the report.")
steps = ["Parse", "Structure", "Requirements", "Ontology", "Hybrid retrieval", "Rerank", "Evidence scoring", "Rank + explain"]
w, gap = 1.45, 0.12
for i, st in enumerate(steps):
    chip(s, 0.5 + i * (w + gap), 1.25, w, st, fill=(TEAL if i in (4, 6) else NAVY), size=12, h=0.5)
text(s, 0.5, 1.8, 12.3, 0.5,
     "Parse: PyMuPDF, python-docx, Tesseract OCR  |  Structure: Llama 3.1 8B (Ollama)  |  Retrieval: BM25 + dense, RRF top 8",
     size=12, color=MUTED, align=PP_ALIGN.CENTER)
pic(s, FIG / "architecture.png", 0.6, 2.35, w=5.0, h=4.6)
card(s, 6.0, 2.4, 6.8, 2.3, "Architecture", [
    "React 19 + Vite + Tailwind frontend",
    "FastAPI backend: JWT auth, RBAC, worker pool",
    "SQLAlchemy over SQLite"], size=14)
card(s, 6.0, 4.9, 6.8, 2.0, "Models", [
    "Llama 3.1 8B (structuring, narrative)",
    "bge embedder and bge reranker",
    "DeBERTa entailment (claim check)"], size=14, accent=NAVY)

# 5 ── design decisions
s = base("Key Design Decisions", 5,
         "Each decision exists because a QA round exposed a failure: soft skills inflating scores, one summary line proving many skills, "
         "unverifiable claims scoring high. Scores are evidence-weighted, capped when evidence is weak and always traceable.")
cards5 = [("Evidence-first scoring", "Work text 0.85, listed skill 0.5, related 0.35, absent up to 0.45"),
          ("Experience and education", "Years-with-skill and degree level checked, minimums enforced"),
          ("Honest uncertainty", "Weak evidence capped at partial; unprovable claims flagged not verifiable"),
          ("Soft skills and duties", "Shown to the recruiter, weighted 0 in the score"),
          ("Blind scoring by default", "Hub limits stop one line proving many skills"),
          ("Instant re-ranking", "Weights change in the browser, ranking recomputed in about 0.006 ms")]
for i, (h_, b_) in enumerate(cards5):
    x, y = 0.5 + (i % 3) * 4.15, 1.35 + (i // 3) * 2.8
    card(s, x, y, 4.0, 2.6, h_, [b_], size=15, bullet=False, accent=(TEAL if (i % 2 == 0) else NAVY))

# 6 ── implementation
s = base("Implementation", 6,
         "Built in 16 stages. Stack icons on the left, key engineering facts below. The sequence diagram on the right shows one upload "
         "and ranking request across frontend, API, worker, models and database.")
for i, t_ in enumerate(["Python", "FastAPI", "SQLAlchemy", "Pydantic", "React", "Vite", "Tailwind", "Ollama", "PyTorch", "Tesseract"]):
    chip(s, 0.5 + (i % 4) * 1.7, 1.35 + (i // 4) * 0.5, 1.6, t_, fill=(TEAL if i % 2 else NAVY), size=12)
card(s, 0.5, 2.95, 6.9, 3.95, "Key facts", [
    "16-stage build with a CLI (create-admin, export-gold, reclassify)",
    "JWT auth with bcrypt, role-based access, login throttling",
    "3-thread background worker for parsing and scoring",
    "Evaluation harness: paraphrase, benchmark, tuning",
    "Two QA rounds drove the fixes"], size=14)
pic(s, FIG / "sequence.png", 7.9, 1.3, w=4.9, h=5.65)

# 7 ── demo
s = base("Working Demo and Screenshots", 7,
         "Four screens from the real app: login, the requirements extracted from a job description, the ranked candidates, and the "
         "evidence sheet with highlighted quotes. Offer to run the live demo.")
grid = [("login.png", "Login"), ("requirements.png", "Requirements"), ("ranking.png", "Ranked candidates"),
        ("evidence.png", "Evidence sheet")]
for i, (f_, cap) in enumerate(grid):
    x, y = 0.5 + (i % 2) * 4.6, 1.2 + (i // 2) * 2.95
    pic(s, SHOTS / f_, x, y, w=4.4, h=2.55)
    text(s, x, y + 2.57, 4.4, 0.3, cap, size=12, color=MUTED, bold=True, align=PP_ALIGN.CENTER)
card(s, 9.8, 1.2, 3.0, 5.7, "What you see", [
    "Requirements split into skills, experience, education",
    "Score per candidate with a tier",
    "Every score opens to quoted evidence",
    "Sliders re-rank instantly"], size=13)
chip(s, 9.95, 6.25, 2.7, "Live demo available", fill=TEAL, size=13, h=0.45)

# 8 ── tests
s = base("Test Results and Validation", 8,
         "All numbers come from the project's own runs: pytest 203 passed with 93 percent coverage, 19 of 19 browser cases, "
         "and quote verification 100 percent. Timings are on a CPU-only laptop. The WEAT effect size on name groups motivated blind scoring.")
for i, (big, lab) in enumerate([("203", "backend tests passed"), ("93%", "code coverage"),
                                ("19/19", "browser cases"), ("100%", "quotes verified")]):
    x = 0.5 + i * 3.1
    box(s, x, 1.3, 2.95, 1.55, fill=NAVY)
    text(s, x, 1.38, 2.95, 0.9, big, size=40, color=TEAL, bold=True, align=PP_ALIGN.CENTER)
    text(s, x, 2.25, 2.95, 0.5, lab, size=14, color=WHITE, align=PP_ALIGN.CENTER)
card(s, 0.5, 3.1, 6.3, 1.95, "Measured run (CPU)", [
    "Parsing about 7.55 resumes per minute",
    "Scoring 12.6 s first run, 2.1 s cached",
    "Browser re-rank about 0.006 ms"], size=13)
card(s, 0.5, 5.2, 6.3, 1.7, "Ranking and fairness", [
    "Score bands: strong 58–86, mid 34–48, weak 9–22",
    "WEAT on names (Anglo vs Indian) d = 1.91, so blind scoring"], size=13, accent=NAVY)
pic(s, SHOTS / "fairness.png", 7.2, 3.1, w=5.6, h=3.8)

# 9 ── innovation, contributions, limitations
s = base("Innovation, Contributions and Limitations", 9,
         "Innovation first, then each member explains their own contribution (fill the table), then be upfront about the limitations. "
         "Honest limits: thresholds are not yet tuned on a human-labelled gold set and the stakeholder sample is small.")
card(s, 0.5, 1.3, 4.0, 5.6, "Innovation", [
    "Auditable per-requirement trace with verified quotes",
    "Hybrid retrieval + rerank + entailment",
    "Built-in fairness tooling",
    "Reproducible evaluation harness"], size=14)
box(s, 4.7, 1.3, 4.3, 5.6, fill=SOFT, line=LINE)
box(s, 4.7, 1.3, 0.07, 5.6, fill=NAVY)
text(s, 4.9, 1.4, 4.0, 0.45, "Individual contributions", size=16, color=NAVY, bold=True)
t9 = s.shapes.add_table(5, 2, Inches(4.9), Inches(2.0), Inches(3.9), Inches(3.5)).table
t9.columns[0].width, t9.columns[1].width = Inches(1.5), Inches(2.4)
for r in range(5):
    for c, val in enumerate(["Member", "Role and work done"] if r == 0 else [PLACE, PLACE]):
        cell = t9.cell(r, c)
        cell.text = val
        f = cell.text_frame.paragraphs[0].runs[0].font
        f.size, f.name = Pt(12), "Calibri"
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY if r == 0 else WHITE
        f.color.rgb, f.bold = (WHITE if r == 0 else MUTED), r == 0
card(s, 9.2, 1.3, 3.6, 5.6, "Limitations", [
    "Thresholds not tuned on a human gold set",
    "Only 2 stakeholder respondents",
    "SQLite only; Postgres untested",
    "No job queue or password reset",
    "Slow CPU inference"], size=13, accent=RGBColor(0xC2, 0x41, 0x0C))

# 10 ── future + conclusion
s = prs.slides.add_slide(BLANK)
box(s, 0, 0, 13.333, 7.5, fill=NAVY)
box(s, 0, 0, 13.333, 0.95, fill=NAVY)
box(s, 0, 0.95, 13.333, 0.05, fill=TEAL)
text(s, 0.5, 0.12, 11.3, 0.7, "Future Scope and Conclusion", size=28, color=WHITE, bold=True, anchor=MSO_ANCHOR.MIDDLE)
text(s, 12.0, 0.12, 1.0, 0.7, "10/10", size=13, color=TEAL, bold=True, align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)
text(s, 0.7, 1.4, 5.8, 0.5, "Future scope", size=20, color=TEAL, bold=True)
text(s, 0.7, 2.0, 5.8, 3.6, ["Human-labelled gold set and threshold tuning", "Postgres + pgvector",
                             "Docker deployment and job queue", "Hardened authentication",
                             "Larger stakeholder study"], size=18, color=WHITE, bullet=True, space=10)
text(s, 7.0, 1.4, 5.6, 0.5, "Conclusion", size=20, color=TEAL, bold=True)
text(s, 7.0, 2.0, 5.6, 2.6,
     "SkillSync shows candidate ranking can be accurate, explainable and fairer when every score is backed by verifiable evidence.",
     size=20, color=WHITE)
text(s, 0.7, 5.7, 12, 1.0, "Thank you  –  Questions?", size=44, color=TEAL, bold=True, align=PP_ALIGN.CENTER)
s.notes_slide.notes_text_frame.text = ("Close with the one-sentence conclusion, then invite questions. Every member should be ready to "
                                       "explain their own part in the viva.")

prs.save(OUT)
print("saved", OUT)
