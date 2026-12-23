# -*- coding: utf-8 -*-
"""Formats 'm3 humanized text.pdf' as the final report. The wording is read straight from that PDF and is not edited;
this script only adds layout (headings, tables, figures, captions, page numbers, list of contents) in the prescribed format:
A4, Times New Roman, 12 pt body at 1.5 spacing, justified; chapter headings 16 pt bold uppercase centred;
main headings 14 pt bold; subheadings 12 pt bold; captions 11 pt; table text 10 pt.
Run from the project root: .venv/bin/python docs/final/build_m3.py"""
import os
import re
import sys

from PIL import Image as PI
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (BaseDocTemplate, CondPageBreak, Flowable, Frame, Image, KeepTogether, PageBreak,
                                PageTemplate, Paragraph, Spacer, Table, TableStyle)
from reportlab.platypus.tableofcontents import TableOfContents

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "docs", "milestone2"))
os.chdir(ROOT)
import report_lib  # noqa: F401,E402  (registers Times New Roman as TNR, TNR-B, TNR-I, TNR-BI)
from extract_m3 import join, lines  # noqa: E402

FIG = lambda n: os.path.join(ROOT, "docs", "milestone2", "fig", n)
SHOT = lambda n: os.path.join(ROOT, "docs", "milestone2", "shots", n)
OUT = os.path.join(ROOT, "SkillSync Final Report.pdf")
REPO = "https://github.com/Siddhanth1111/skill_sync"

# ------------------------------------------------------------------ styles (prescribed minimum standard)
BODY = ParagraphStyle("body", fontName="TNR", fontSize=12, leading=18, alignment=TA_JUSTIFY, spaceAfter=6)
CHAPTER = ParagraphStyle("chapter", fontName="TNR-B", fontSize=16, leading=22, alignment=TA_CENTER, spaceAfter=14)
FRONT = ParagraphStyle("front", parent=CHAPTER)
H1 = ParagraphStyle("h1", fontName="TNR-B", fontSize=14, leading=20, alignment=TA_LEFT, spaceBefore=10, spaceAfter=6)
H2 = ParagraphStyle("h2", fontName="TNR-B", fontSize=12, leading=18, alignment=TA_LEFT, spaceBefore=6, spaceAfter=3)
CAP = ParagraphStyle("caption", fontName="TNR", fontSize=11, leading=14, alignment=TA_CENTER, spaceBefore=3, spaceAfter=10)
CAPT = ParagraphStyle("captiont", parent=CAP, spaceBefore=8, spaceAfter=3)
CELL = ParagraphStyle("cell", fontName="TNR", fontSize=10, leading=12, alignment=TA_LEFT)
CELLB = ParagraphStyle("cellb", parent=CELL, fontName="TNR-B")
BUL = ParagraphStyle("bul", parent=BODY, leftIndent=20, bulletIndent=6, spaceAfter=3)
REF = ParagraphStyle("ref", parent=BODY, alignment=TA_LEFT, leftIndent=28, firstLineIndent=-28)
SIG = ParagraphStyle("sig", parent=BODY, alignment=TA_LEFT, spaceAfter=2)
TOC0 = ParagraphStyle("toc0", fontName="TNR-B", fontSize=12, leading=17, leftIndent=0)
TOC1 = ParagraphStyle("toc1", fontName="TNR", fontSize=12, leading=16, leftIndent=18)
TOCF = ParagraphStyle("tocf", fontName="TNR", fontSize=11, leading=15, leftIndent=0)
COV = ParagraphStyle("cov", fontName="TNR", fontSize=14, leading=22, alignment=TA_CENTER, spaceAfter=4)
COVB = ParagraphStyle("covb", parent=COV, fontName="TNR-B")
COVT = ParagraphStyle("covt", fontName="TNR-B", fontSize=22, leading=30, alignment=TA_CENTER, spaceAfter=6)

PW, PH = A4
ML, MR, MT, MB = 3.0 * cm, 2.5 * cm, 2.5 * cm, 2.5 * cm
CW = PW - ML - MR


def num(p):
    return int(p) if str(p).isdigit() else 0


def esc(t):
    t = t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return re.sub(r"(\d) (st|nd|rd|th)\b", r"\1<super>\2</super>", t)  # the PDF lost the superscripts of 3rd, 4th ...


def roman(n):
    out = ""
    for v, s in ((10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i")):
        while n >= v:
            out, n = out + s, n - v
    return out


class Marker(Flowable):
    def __init__(self, doc):
        super().__init__()
        self.d = doc

    def wrap(self, aw, ah):
        return 0, 0

    def draw(self):
        if not self.d.offset:
            self.d.offset = self.d.page - 1


class Doc(BaseDocTemplate):
    def __init__(self, path, pagemap):
        super().__init__(path, pagesize=A4, leftMargin=ML, rightMargin=MR, topMargin=MT, bottomMargin=MB,
                         title="SkillSync: Auditable candidate ranker (final report)",
                         author="Mehak, Aditi Srivastava, Siddhanth Chauhan")
        fr = Frame(ML, MB, CW, PH - MT - MB, id="f", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        self.addPageTemplates([PageTemplate(id="p", frames=[fr], onPageEnd=self.decor)])
        self.offset = 0
        self.pagemap = {}
        self.prev = pagemap
        self.heads = {}
        self.caps = {}

    def beforeDocument(self):
        self.offset = 0

    def label(self):
        return str(self.page - self.offset) if self.offset else roman(self.page - 1)

    def decor(self, c, d):
        if d.page == 1:
            return
        c.saveState()
        c.setFont("TNR", 10)
        c.drawString(ML, PH - 1.6 * cm, "SkillSync: An Auditable Candidate-Ranking Assistant")
        c.drawRightString(PW - MR, PH - 1.6 * cm, "Final Report")
        c.line(ML, PH - 1.75 * cm, PW - MR, PH - 1.75 * cm)
        c.drawCentredString(PW / 2, 1.4 * cm, d.label())
        c.restoreState()

    def afterFlowable(self, fl):
        key = getattr(fl, "tockey", None)
        if key:
            self.pagemap[key] = self.label()
            self.canv.bookmarkPage("k_" + key)
            info = getattr(fl, "tocinfo", None)
            if info:
                if info[0] in ("chapter", "h1"):
                    self.heads[key] = (info[0], key, info[1])
                else:
                    self.caps[key] = info[1]


# ------------------------------------------------------------------ read the source text
L = lines()
T = [r["t"] for r in L]


def idx(text, start=0):
    for i in range(start, len(L)):
        if T[i] == text:
            return i
    raise KeyError(text)


i_decl = idx("DECLARATION")
i_abs = idx("ABSTRACT")
i_toc = idx("TABLE OF CONTENTS")
i_lof = idx("LIST OF FIGURES")
i_lot = idx("LIST OF TABLES")
i_body = idx("CHAPTER 1: INTRODUCTION AND PROBLEM STATEMENT", i_lot)


def paras(a, b, gap=19):
    out, cur, py, pp = [], [], None, None
    for r in L[a:b]:
        new = bool(cur) and (r["p"] != pp and not (cur_last["x1"] > 440 and cur[-1][-1:] not in ".:?!") or
                             (r["p"] == pp and r["y"] - py > gap))
        if new:
            out.append(join(cur))
            cur = []
        cur.append(r["t"])
        cur_last = r
        py, pp = r["y"], r["p"]
    if cur:
        out.append(join(cur))
    return out


def entries(a, b):
    """TOC / list lines -> (text, page) pairs; a wrapped entry ends at the line that ends with its page number."""
    out, buf = [], []
    for r in L[a:b]:
        if r["t"] == "APPENDICES":
            out.append(("APPENDICES", ""))
            continue
        buf.append(r["t"])
        m = re.match(r"^(.*\S)\s+(\d+)$", r["t"])
        if m:
            out.append((join(buf[:-1] + [m.group(1)]), m.group(2)))
            buf = []
    if buf:
        out.append((join(buf), ""))
    return out


# ------------------------------------------------------------------ tables (cell text copied from the source)
TABLES = {
    1: dict(head=["Approach", "Synonym identification", "Production of evidence", "Fairness management", "Score production"],
            w=[0.20, 0.17, 0.25, 0.19, 0.19],
            rows=[["Keyword/Boolean ATS", "No", "No (only recognises keywords)", "None", "To an extent (guidelines exist)"],
                  ["Embeddings re-ranking", "Yes", "No (produces single level of similarity)", "Often not", "No"],
                  ["LLM analysis", "Yes", "Limited (in free-text form)", "Often not", "No (lacks reproducibility)"],
                  ["SkillSync", "Yes (employs ontology and search)", "Yes (quotations are given to underpin requirements)",
                   "Automatically identity-blind and with 4 audits", "Yes (Requirement trace)"]]),
    2: dict(head=["Stakeholder", "Role", "Functionality requirements"], w=[0.27, 0.31, 0.42],
            rows=[["Recruiter", "Job creation, resume upload and ranking and validation analysis",
                   "Ability to quickly shortlist; scoring justification; weighting control; fairness auditing"],
                  ["Candidate/student", "Resume upload and matching and roadmap analysis",
                   "Information on own status; clear progression; resume confidentiality"],
                  ["Administrator", "User and activity management and data deletion",
                   "User and activity overview; user and data deletion. Administrators cannot access resume information."],
                  ["Project guide and examiners", "Project analysis", "Searchable requirements; reproducible analysis; honest audit scope"],
                  ["Organisation/regulator (indirect)", "Decision accountability",
                   "Transparency; human oversight; evidence that bias has been audited"]]),
    3: dict(head=["ID", "Role", "Requirement"], w=[0.14, 0.16, 0.70],
            rows=[["FR-A1 to A5", "All users", "Users can register as either a recruiter or student. Login is achieved using an email and password. Incorrect login details result in one generic error. User role is continually verified. Users cannot access other users’ data (a 404 is returned). Users can delete their data."],
                  ["FR-R1, R2", "Recruiter", "Create a job based on a description. Requirements have a type (hard skill, experience, education, soft skill and duty), importance (must, should, nice), and (optionally) minimum years. Requirements can be amended. Default weightings are 3, 2 and 1."],
                  ["FR-R3, R4", "Recruiter", "Upload up to 200 PDF and/or DOCX resumes (each of up to 10MB). Scanned resumes are analysed using OCR and a confidence score is recorded. Low confidence is flagged."],
                  ["FR-R5 to R8", "Recruiter", "Initiate scoring. Receive a warning if the job has been changed since scoring. View candidates in bands. Immediately re-weight requirements using sliders without contacting the server. Open a validation sheet containing the validated quote, highlighted sentence and checklist. View soft skills and duties (but not scored)."],
                  ["FR-R9 to R12", "Recruiter", "Report unsuitable validation data (to inform the future gold information set). Undertake blind, counterfactual, adverse impact and embedding bias audits. Optionally perform learning analysis. Analyse jobs. Securely export data to CSV. Undertake semantic resume searching."],
                  ["FR-S1 to S4", "Student", "Upload resume. Analyse matching to jobs. Create and view a roadmap. Perform what-if analysis. Resume text is not retained after analysis."],
                  ["FR-D1, D2", "Administrator", "Overview of users and collate statistics. View activity data (type, ID and volume) but not resume information. Delete users and their data."]]),
    4: dict(head=["ID", "Requirement", "Verification"], w=[0.17, 0.43, 0.40],
            rows=[["NFR-1 Security", "Salted password hash. Signed temporary tokens. Login rate restriction.", "Test with false, expired and 'none’ algorithm tokens. Test incorrect password interface."],
                  ["NFR-2 Privacy", "Local models. Data deletion. Resume text is not logged. Only synthetic or authorised data is used.", "Admin log test. Data deletion interface test. Code review."],
                  ["NFR-3 Explainability", "Quotes are an exact resume extract. Scores can be traced.", "Quote validation rate (100%). Validation sheet trace."],
                  ["NFR-4 Fairness", "Scoring is blind by default. Audit scope is stated. Protected characteristics are not inferred.", "Blind and counterfactual auditing. WEAT test."],
                  ["NFR-5 Performance", "Ability to quickly (under 1s) re-weight requirements in browser.", "16 resume re-weights took 0.006ms and 200 resume re-weights 0.30ms."],
                  ["NFR-6 Reliability", "Language model back-up. Clear indication of file failure.", "Back-up test. Poor file interface test."],
                  ["NFR-7 to 9", "Usability, maintainability and portability Role specific interfaces. Single configuration file. Laptop and SQLite compatibility.", "Interface test. Configuration review."]]),
    5: dict(head=["Stakeholder", "Ease of use", "Transparency", "Trust", "Usefulness"], w=[0.32, 0.17, 0.21, 0.12, 0.18],
            rows=[["Sadiya Khan", "4", "4", "4", "4"], ["Gunjan Yadav", "5", "4", "3", "5"], ["Mean", "4.5", "4.0", "3.5", "4.5"]]),
    6: dict(head=["Validation information", "Weighting"], w=[0.72, 0.28],
            rows=[["Skill is mentioned in a work history chunk (project, role or achievement)", "0.85"],
                  ["Skill is only mentioned in the skills section or a technique indicates it", "0.50"],
                  ["Only a related skill is referred to", "0.35"],
                  ["No validation information is identified (maximum score)", "0.45. Status is not met."]]),
    7: dict(head=["", "Technology", "Reason"], w=[0.14, 0.38, 0.48],
            rows=[["API", "FastAPI, Uvicorn, Pydantic v2", "Data typing for API requests and responses. Single configuration class, which can be configured via environment variables."],
                  ["Database", "SQLAlchemy 2, SQLite (WAL mode)", "Easy laptop based use. Database can be read and updated simultaneously. Transition is facilitated to PostgreSQL via ORM."],
                  ["Security", "bcrypt, PyJWT", "Slower password hashing. Unbound (stateless), expiring tokens."],
                  ["Files and OCR", "PyMuPDF, python-docx, Tesseract, Pillow", "Understanding of a document. Page imaging, with word confidence. DOCX tables and headings."],
                  ["Models", "Llama 3.1 8B (Ollama), bge-base-en-v1.5, bge-reranker-base, DeBERTa-base-MNLI", "All models are run locally so no data is shared."],
                  ["Statistics", "scikit-learn, Fairlearn, NumPy", "Statistics. Statistics groupings."],
                  ["Front end", "React 19, Vite, Tailwind CSS, React Router, lucide-react", "Access control. Fast development. Standardised appearance."],
                  ["Testing", "pytest, pytest-cov, Playwright", "Automated backend testing. Automated web testing too."]]),
    8: dict(head=["Group", "Type(s)", "Function"], w=[0.20, 0.45, 0.35],
            rows=[["Good (01-05)", "PDF (4) and DOCX (1). Single and double column. Atypical bullet points and headings.", "CVs must meet all essential requirements. Evaluates data style robustness."],
                  ["Moderate (06-10)", "PDF (4) and DOCX (1). Between 1 and 4 years old. Limited evidence. One unsuitable degree.", "Evaluates moderate and lack of meeting of requirements."],
                  ["Poor (11-14)", "PDF (3) and DOCX (1). Humanities graduate. Student. Retail. Only front end experience.", "Where there is no occupational evidence, skills should not be considered met."],
                  ["Scanned (15,16)", "Poor quality, purely scanned images in PDF. Average OCR certainty 93.5 and 95.2.", "Evaluates OCR and unverifiability."],
                  ["Job adverts (3)", "Headings and bullet points. Age brackets. Possibly bullet points. Soft skills. Advantages paragraph.", "Evaluates requirement identification."]]),
    9: dict(head=["Measure", "Outcome"], w=[0.34, 0.66],
            rows=[["Quote verifiability", "Of the 81 quotes shown, all were identical to those in the resume (100%). Of the 144 cells, 81 contained evidence."],
                  ["Multi-requirement evidence use", "by >1 requirement: 7.6%"],
                  ["Poor quality evidence", "11.1%"],
                  ["Non-verifiable", "0.0% (good OCR confidence for scanned files)"],
                  ["Tier distribution", "3 strong, 3 medium, 10 weak"],
                  ["Requirement fulfilment (% of candidates fulfilling requirement)", "3-5 years SQL experience: 75%, SQL Server, Oracle or MySQL: 69%, stored procedures: 38%, strong SQL skills: 25%, query optimisation: 25%, degree: 100%, Python: 12%, Power BI or Tableau: 12%"]]),
    10: dict(head=["Audit", "Outcomes"], w=[0.24, 0.76],
             rows=[["Blind scoring", "Blind and standard scores are closely aligned. Mean absolute difference is 0.17 points. Maximum difference is 2.38 points (Rahul Deshmukh: 73.9-76.2). Two candidates switched ranking (Rahul Deshmukh moved from 3 rd to 2 nd and Sana Qureshi from 2 nd to 3 rd). Both are in the same tier."],
                   ["Counterfactual", "0 of 16 resumes were audited (audit threshold = 2.0 point difference). Greatest change was 0.10 points (arising from differing date formats). Alteration of name, pronoun and school had no impact."],
                   ["Adverse impact (dummy groups)", "Top 5 selection rates were 0.38 and 0.25. Ratio = 0.67 (<0.8, so audited). Parity difference = 0.125. As dummy groups were used and the groups are small, this merely demonstrates that auditing can be undertaken."],
                   ["WEAT on embedding model", "Male and female names: d = 0.36 (p = 0.24). Anglo and Indian names: d = 1.91 (p<0.001). Strong association."]]),
    11: dict(head=["Measure", "Performance"], w=[0.40, 0.60],
             rows=[["Parse resume (text, PDF, DOCX, scanned)", "PDF: 37.8s (includes embedder loading), 8.8s, 9.8s"],
                   ["Parse 16 resumes (3 workers)", "Total time: 127.2s. Per resume: 7.9s. 7.55 resumes per minute (language model is performance limiting)"],
                   ["Score 16 resumes (first run, cached, warm cache)", "12.6s, 2.1s, 7.7s (caching provides around 3.7x faster rescore times)"],
                   ["Browser re-ranking (2000 iterations)", "16 resume time: 0.006ms. 200 resume time: 0.30ms. Target < 1s."],
                   ["Job description parsing", "95.5s, 51.8s, 41.6s for the 3 job descriptions"]]),
    12: dict(head=["Goal", "SkillSync impact"], w=[0.40, 0.60],
             rows=[["SDG 8 – Decent work and economic growth (Target 8.5 – Full and productive employment, equal opportunity).", "Candidates are matched to skills from work experience. Resumes with non-standard formats are therefore not excluded by keyword filtering."],
                   ["SDG 10 – Reduced inequalities (Target 10.3 – Equal opportunity).", "Blind scoring and 4 audits seek to minimise the influence of name, gender and school."],
                   ["SDG 4 – Quality education (Target 4.4 – Appropriate skills for employment).", "Students’ roadmaps advise them of skills gaps for a target job and prioritise areas for learning."],
                   ["SDG 9 – Industry, innovation and infrastructure.", "A local, open source technology stack demonstrates that language models can be used on recruitment data without transmitting it."]]),
    13: dict(head=["Specification type", "Importance", "Weight", "Skill(s)/ minimum"], w=[0.36, 0.15, 0.10, 0.39],
             rows=[["SQL development experience", "Must", "3", "All sql. 3+ years’ experience"],
                   ["SQL (including joins, sub-queries, CTEs and window functions)", "Must", "3", "All joins, sub-queries, CTEs and window functions"],
                   ["Stored procedures, functions, views and triggers", "Must", "3", "All (each of these has been confirmed)"],
                   ["Query optimisation and indexing", "Must", "3", "All query optimisation and indexing"],
                   ["SQL Server, Oracle and/or MySQL", "Must", "3", "Any SQL Server, Oracle and/or MySQL"],
                   ["Computer Science (or similar) degree", "Must", "3", "All degree and subject"],
                   ["Problem solving", "Must", "0", "Demonstrated only"],
                   ["Communication and team working", "Must", "0", "Demonstrated only"],
                   ["Experience of ETL tools (e.g. SSIS)", "Nice", "1", "Any SSIS and/or ETL"],
                   ["Python scripting", "Nice", "1", "All Python"],
                   ["Power BI and/or Tableau", "Nice", "1", "Any Power BI and/or Tableau"]]),
    14: dict(head=["Commit", "Date", "Message"], w=[0.16, 0.20, 0.64],
             rows=[["ad6ac1a", "29/10/2026", "PDF scraping and schema"], ["7a4bd3c", "30/10/2026", "Front-end"], ["f74a1fb", "19/11/2026", "Stage 5-16"],
                   ["c66b04a", "19/11/2026", "User interface and routing"], ["d21f0d5", "21/11/2026", "Fixed QA issues"],
                   ["7c94eb4", "21/11/2026", "Initial plan (CI fix branch)"], ["ab122a6", "21/11/2026", "Fixed Python CI settings for backend"],
                   ["34f5b3d", "21/11/2026", "Merged pull request #1 (CI fix)"], ["4e62889", "21/11/2026", "Fixed QA issues 2.0"]]),
    15: dict(head=None, w=[0.22, 0.78],
             rows=[["Siddhanth Chauhan", "Backend, frontend, FastAPI, APIs, databases, authentication and role definition, resumes, OCR, React, dashboards, ranking, evidence visualisation and frontend and backend integration."],
                   ["Mehak", "AI/ML, Llama 3.1 for information extraction, NLP for requirement extraction, skill ontology, mixed BM25 and dense retrieval, Reciprocal Rank Fusion, cross-encoder re-ranking, DeBERTa for evidence verification, evidence scoring and assessment of model and fairness."],
                   ["Aditi Srivastava", "Stakeholder and system requirements analysis, synthetic data creation, test case design, quality assurance, functional and integration testing, model and system performance assessment, analysis and validation of results, assessing stakeholder feedback and model and fairness performance assessment."]]),
}
# where each table sits in the source: caption line (None = no caption line) and the last words of its last row
ZONES = {
    1: (r"^Table 1: ", "displays differing"), }
END = {1: "Yes\n(Requirement trace)", }

# line-level anchors for the table regions of the body
TABLE_START = {1: r"^Table 1: Resume", 2: r"^Table 2: Stakeholder", 3: r"^Table 3: Role", 4: r"^Table 4: Non-functional",
               5: r"^Table 5: Stakeholder feedback", 6: r"^Table 6: Hard skill", 7: r"^Technology Reason$", 8: r"^Table 8 ",
               9: r"^Table 9 ", 10: r"^Table 10 ", 11: r"^Table 11 ", 12: r"^Table 12 ", 13: r"^Table 13: ", 14: r"^Table 14: ",
               15: r"^Table 15: "}
TABLE_END = {1: "(Requirement trace)", 2: "evidence that bias has been audited", 3: "Delete users and their data.",
             4: "Configuration review.", 5: "4.5", 6: "0.45. Status is not met.", 7: "Automated web testing too.",
             8: "Evaluates requirement identification.", 9: "Power BI or Tableau: 12%", 10: "Strong association.",
             11: "for the 3 job descriptions", 12: "without transmitting it.", 13: "Power BI and/or Tableau",
             14: "Fixed QA issues 2.0", 15: "model and fairness performance assessment."}
CAPTIONED = {1, 2, 3, 4, 5, 6, 8, 9, 10, 11, 12, 13, 14, 15}
TABLE_CAPTION_ADDED = {7: "Table 7: Technologies and reasons for their application."}  # taken from the source list of tables


# ------------------------------------------------------------------ story
def build_story(doc, pagemap):
    S = []
    keys = {"fig": 0}

    def tok(fl, key):
        fl.tockey = key
        return fl

    def tab(n):
        t = TABLES[n]
        data = []
        if t["head"]:
            data.append([Paragraph(esc(h), CELLB) for h in t["head"]])
        data += [[Paragraph(esc(c), CELL) for c in r] for r in t["rows"]]
        tb = Table(data, colWidths=[w * CW for w in t["w"]], repeatRows=1 if t["head"] else 0)
        st = [("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#555555")), ("VALIGN", (0, 0), (-1, -1), "TOP"),
              ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
              ("TOPPADDING", (0, 0), (-1, -1), 2.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5)]
        n_rows = len(data)
        st += [("BACKGROUND", (0, i), (-1, i), colors.HexColor("#f6f6f6")) for i in range(2 if t["head"] else 1, n_rows, 2)]
        if t["head"]:
            st.append(("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dfe6f2")))
        else:
            st.append(("FONTNAME", (0, 0), (0, -1), "TNR-B"))
        tb.setStyle(TableStyle(st))
        S.append(tb)
        S.append(Spacer(1, 10))

    def caption(text, key):
        S.append(CondPageBreak(5 * cm))
        p_ = tok(Paragraph(esc(text), CAPT), key)
        p_.tocinfo = ("cap", text)
        S.append(p_)

    def figure(path, text, key, max_h=9.0, width=1.0):
        w, h = PI.open(path).size
        wd = CW * width
        hd = wd * h / w
        if hd > max_h * cm:
            wd, hd = wd * max_h * cm / hd, max_h * cm
        cp = tok(Paragraph(esc(text), CAP), key)
        cp.tocinfo = ("cap", text)
        kt = KeepTogether([Image(path, width=wd, height=hd), cp])
        kt.tocinfo = ("cap", text)
        S.append(tok(kt, key))

    # ---- cover
    S.append(Spacer(1, 1.0 * cm))
    for t in T[0:2]:
        S.append(Paragraph(esc(t), COVB))
    S.append(Paragraph(esc(T[2]), COV))
    S.append(Spacer(1, 1.6 * cm))
    S.append(Paragraph(esc(T[3]), COVT))
    S.append(Paragraph(esc(T[4]), COVB))
    S.append(Spacer(1, 1.0 * cm))
    S.append(Paragraph(esc(T[5]), COVB))
    S.append(Spacer(1, 0.6 * cm))
    S.append(Paragraph(esc(T[6]), COV))
    for t in T[7:10]:
        S.append(Paragraph(esc(t), COVB))
    S.append(Spacer(1, 0.6 * cm))
    S.append(Paragraph(esc(T[10]), COV))
    S.append(Paragraph(esc(T[11]), COVB))
    S.append(Spacer(1, 1.2 * cm))
    S.append(Paragraph(esc(T[12]), COV))
    S.append(Spacer(1, 0.8 * cm))
    S.append(Paragraph('Repository: <link href="%s" color="#1a4fa0">%s</link>' % (REPO, REPO), ParagraphStyle("repo", parent=COV, fontSize=12)))

    # ---- declaration
    S.append(PageBreak())
    S.append(Paragraph(esc(T[i_decl]), FRONT))
    for pr in paras(i_decl + 1, idx("By", i_decl + 1)):
        S.append(Paragraph(esc(pr), BODY))
    for t in T[idx("By", i_decl + 1):i_abs]:
        S.append(Paragraph(esc(t), SIG))

    # ---- abstract
    S.append(PageBreak())
    S.append(Paragraph(esc(T[i_abs]), FRONT))
    for pr in paras(i_abs + 1, i_toc):
        if pr.startswith("Keywords:"):
            S.append(Paragraph("<b>Keywords:</b>" + esc(pr[len("Keywords:"):]), BODY))
        else:
            S.append(Paragraph(esc(pr), BODY))

    # ---- contents and lists are built from the headings and captions that are really in the body, so numbers always match
    heads = pagemap.get("_heads", [])
    caps = pagemap.get("_caps", [])

    S.append(PageBreak())
    S.append(Paragraph("TABLE OF CONTENTS", FRONT))
    toc = TableOfContents()
    toc.levelStyles = [TOC0, TOC1]
    toc.dotsMinLevel = 0
    toc._lastEntries = [(0 if kind == "chapter" else 1, txt.upper() if kind == "chapter" else txt, num(pagemap.get(k, "")),
                         ("k_" + k) if k in pagemap else None) for kind, k, txt in heads]
    S.append(toc)

    S.append(PageBreak())
    S.append(Paragraph("LIST OF FIGURES", FRONT))
    lf = TableOfContents()
    lf.levelStyles = [TOCF]
    lf.dotsMinLevel = 0
    lf._lastEntries = [(0, txt, num(pagemap.get(k, "")), ("k_" + k) if k in pagemap else None) for k, txt in caps if k.startswith("F")]
    S.append(lf)

    S.append(PageBreak())
    S.append(Paragraph("LIST OF TABLES", FRONT))
    lt = TableOfContents()
    lt.levelStyles = [TOCF]
    lt.dotsMinLevel = 0
    lt._lastEntries = [(0, txt, num(pagemap.get(k, "")), ("k_" + k) if k in pagemap else None) for k, txt in caps if k.startswith("T")]
    S.append(lt)
    S.append(PageBreak())
    S.append(Marker(doc))

    # ---- body
    figno = {"n": 0}
    i = i_body
    end = len(L)
    # appendices/references start lines
    pending_fig = ["architecture", "pipeline", "sliders", "evidence"]
    FIGS = {1: (FIG("architecture.png"), 9.0), 2: (FIG("pipeline.png"), 8.5), 3: (SHOT("ranking-sliders.png"), 7.6), 4: (SHOT("evidence.png"), 7.6)}
    cur, py, pp, last_line = [], None, None, None
    in_refs = False

    def flush():
        nonlocal cur
        if not cur:
            return
        text = join(cur)
        cur = []
        if text.startswith("["):
            m = re.match(r"^\[PICTURE: (.*)\]$", text)
            if m:
                figno["n"] += 1
                n = figno["n"]
                cap = m.group(1)
                cap = cap if cap.startswith("Figure") else "Figure %d: %s" % (n, cap)
                path, mh = FIGS[n]
                figure(path, cap, "F%d" % n, max_h=mh)
                return
        if text.startswith("•"):
            S.append(Paragraph(esc(text[1:].strip()), BUL, bulletText="•"))
        elif re.match(r"^\[\d+\] ", text):
            S.append(Paragraph(esc(text), REF))
        else:
            S.append(Paragraph(esc(text), BODY))

    def heading(text):
        m = re.match(r"^CHAPTER (\d+)", text)
        if m:
            return ("chapter", "C" + m.group(1))
        m = re.match(r"^(\d)\. [A-Za-z]", text)
        if m:
            return ("chapter", "C" + m.group(1))
        if text == "References":
            return ("chapter", "REF")
        m = re.match(r"^Appendix ([A-C]) –", text)
        if m:
            return ("chapter", "A" + m.group(1))
        m = re.match(r"^(\d+\.\d+)\.(\d+) [A-Z]", text)
        if m:
            return ("h2", m.group(1) + "." + m.group(2))
        m = re.match(r"^(\d+\.\d+) [A-Z]", text)
        if m:
            return ("h1", m.group(1))
        return None

    def chapter_text(text, key):
        """'CHAPTER 6 Evaluation...', '3. REQUIREMENTS...' -> 'CHAPTER n: title' so all chapters are numbered alike."""
        if key.startswith("C"):
            t = re.sub(r"^(CHAPTER \d+:?|\d\.)\s*", "", text)
            return "CHAPTER %s: %s" % (key[1:], t)
        return text

    def emit_heading(text, kind, key):
        text = chapter_text(text, key) if kind == "chapter" else text
        if kind == "chapter":
            S.append(CondPageBreak(6 * cm))
            fl = tok(Paragraph(esc(text).upper(), CHAPTER), key)
        elif kind == "h1":
            S.append(CondPageBreak(6 * cm))
            fl = tok(Paragraph(esc(text), H1), key)
        else:
            S.append(CondPageBreak(4.5 * cm))
            fl = tok(Paragraph(esc(text), H2), key)
        fl.tocinfo = (kind, text)
        S.append(fl)

    from m3_additions import BLOCKS
    for kind, key, text in BLOCKS:
        if kind == "p":
            S.append(Paragraph(esc(text), BODY))
        elif kind == "bullet":
            S.append(Paragraph(esc(text), BUL, bulletText="•"))
        elif kind == "chapter":
            emit_heading(text, "chapter", key)
        else:
            emit_heading("%s %s" % (key, text), kind, key)
    i_rest = next(n for n in range(i_body, len(L)) if T[n] == "2.2 Lexical and dense search")
    src = [dict(r) for r in L[i_rest:]]
    # the source glues a heading to the end of Table 8; split it so the heading is a line of its own
    for k, r in enumerate(src):
        if r["t"].endswith("Evaluates requirement identification.6.2 Automated Testing"):
            r2 = dict(r)
            r["t"] = "Evaluates requirement identification."
            r2["t"] = "6.2 Automated Testing"
            r2["y"] = r["y"] + 20
            src.insert(k + 1, r2)
            break
    k = 0
    prev = None
    zone = None
    while k < len(src):
        r = src[k]
        t = r["t"]
        # table zones
        if zone is None:
            for n, pat in TABLE_START.items():
                if re.match(pat, t) and (n not in (14, 15, 13) or True):
                    # Table 7 has no caption line in the source: add the one from its list of tables
                    flush()
                    if n in CAPTIONED:
                        capl = [t]
                        j = k + 1
                        while j < len(src) and src[j]["p"] == src[j - 1]["p"] and src[j]["y"] - src[j - 1]["y"] < 19 and not re.match(
                                r"^(Approach|Stakeholder$|ID$|Validation|Group|Measure|Audit|Goal|Specification|Commit|Siddhanth)", src[j]["t"]):
                            capl.append(src[j]["t"])
                            j += 1
                        caption(join(capl), "T%d" % n)
                        k = j - 1
                    else:
                        caption(TABLE_CAPTION_ADDED[n], "T%d" % n)
                        k -= 0
                    zone = n
                    break
            if zone is not None:
                # skip lines until the table's last words, then draw the table
                endtxt = TABLE_END[zone]
                if zone == 7:
                    k += 0
                j = k
                while j < len(src) and endtxt not in src[j]["t"]:
                    j += 1
                if zone == 5:  # the last row ends with the number 4.5 on a line of its own (Mean row)
                    j = k
                    while j < len(src) and not (src[j]["t"].startswith("Mean")):
                        j += 1
                    j += 3
                tab(zone)
                k = j + 1
                zone = None
                prev = None
                continue
        h = heading(t)
        if h:
            flush()
            ht = t
            in_refs = in_refs or h[1] == "REF"
            emit_heading(ht, h[0], h[1])
            if h[1] == "C5":
                emit_heading("5.1 Technology", "h1", "5.1")  # the title is taken from the source's own contents list
            if h[1] == "AB":
                pass
            prev = r
            k += 1
            continue
        newp = False
        if cur:
            if r["p"] == prev["p"]:
                newp = r["y"] - prev["y"] > 19
            else:
                newp = not (prev["x1"] > 440 and cur[-1][-1:] not in ".:?!")
        if t.startswith("•") or (in_refs and re.match(r"^\[\d+\] ", t)):
            newp = True
        if t.startswith("[PICTURE") or t.startswith("Soft skills have all"):
            newp = True
        if newp:
            flush()
        cur.append(t)
        prev = r
        # the repository link sits under the commit log heading
        k += 1
    flush()
    return S


EXTRA_FIGS = [
    (FIG("usecase.png"), "Use case diagram for the three roles."),
    (FIG("dfd0.png"), "Level 0 (context) data flow diagram."),
    (FIG("dfd1.png"), "Level 1 data flow diagram."),
    (FIG("flowchart.png"), "Flowchart of scoring one candidate against one requirement."),
    (FIG("er.png"), "Entity relationship diagram of the thirteen database tables."),
    (FIG("sequence.png"), "Sequence diagram: resume upload, scoring and evidence review."),
    (SHOT("login.png"), "Login screen."),
    (SHOT("requirements.png"), "Requirements view for the SQL Developer job."),
    (SHOT("resumes.png"), "Resume upload with per-file parsing and OCR status."),
    (SHOT("fairness.png"), "Fairness tab with the four audits."),
    (SHOT("student-roadmap.png"), "Student roadmap with phases and a what-if estimate."),
    (SHOT("analytics.png"), "Job analytics: score distribution, tiers and requirement coverage."),
    (SHOT("admin-users.png"), "Administrator user list."),
    (SHOT("bad-files.png"), "Rejected files shown with reasons."),
    (SHOT("cross-user.png"), "A second user opening another user’s job receives a not-found page."),
]


def add_appendix_d(S, doc):
    S.append(PageBreak())
    S.append(_tok(Paragraph("APPENDIX D – ADDITIONAL DIAGRAMS AND SCREENSHOTS", CHAPTER), "AD"))
    S.append(Paragraph(esc("These diagrams and screenshots are taken from docs/milestone2/fig and docs/milestone2/shots in the project repository: ") +
                       '<link href="%s" color="#1a4fa0">%s</link>.' % (REPO, REPO), BODY))
    for j, (img, cap) in enumerate(EXTRA_FIGS, 5):
        w, h = PI.open(img).size
        wd = CW * (0.9 if "shots" in img else 1.0)
        hd = wd * h / w
        mh = 15.5 * cm if "fig" in img and h > w else 9.0 * cm
        if hd > mh:
            wd, hd = wd * mh / hd, mh
        S.append(_tok(KeepTogether([Image(img, width=wd, height=hd), _tok(Paragraph(esc("Figure %d: %s" % (j, cap)), CAP), "F%d" % j)]), "F%d" % j))


def _tok(fl, key):
    fl.tockey = key
    return fl


def run():
    pagemap = {}
    for n in range(4):
        doc = Doc(OUT, pagemap)
        S = build_story(doc, pagemap)
        # repository line right after the commit-log heading: done by editing the story
        out = []
        for fl in S:
            out.append(fl)
            if getattr(fl, "tockey", None) == "AB":
                out.append(Paragraph('Repository: <link href="%s" color="#1a4fa0">%s</link>' % (REPO, REPO), BODY))
        doc.build(out)
        doc.pagemap["_heads"] = list(doc.heads.values())
        doc.pagemap["_caps"] = list(doc.caps.items())
        if doc.pagemap == pagemap:
            break
        pagemap = doc.pagemap
    print("wrote", OUT, "pages", doc.page)


if __name__ == "__main__":
    run()
