# -*- coding: utf-8 -*-
"""Final capstone report for SkillSync, in the structure and format prescribed for the final report:
A4, Times New Roman, 12 pt body at 1.5 spacing and justified, chapter headings 16 pt bold uppercase centred,
main headings 14 pt bold, subheadings 12 pt bold, sub-subheadings 12 pt bold italic, captions 11 pt, table text 10 pt.
Numbers come from docs/milestone2/results.json, out/pytest.txt and the project's own runs.
Run from the project root: .venv/bin/python docs/milestone2/build_final.py"""
import json
import os

from PIL import Image as PI
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (BaseDocTemplate, CondPageBreak, Flowable, Frame, Image, KeepTogether, PageBreak, PageTemplate,
                                Paragraph, Spacer, Table, TableStyle)
from reportlab.platypus.tableofcontents import TableOfContents

import report_lib  # registers Times New Roman as TNR, TNR-B, TNR-I, TNR-BI

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
FIG = lambda n: os.path.join(HERE, "fig", n)
SHOT = lambda n: os.path.join(HERE, "shots", n)
OUT = os.path.join(ROOT, "SkillSync Final Report.pdf")
R = json.load(open(os.path.join(HERE, "results.json")))

# ------------------------------------------------------------------ styles (the prescribed minimum standard)
BODY = ParagraphStyle("body", fontName="TNR", fontSize=12, leading=18, alignment=TA_JUSTIFY, spaceAfter=6)
CHAPTER = ParagraphStyle("chapter", fontName="TNR-B", fontSize=16, leading=22, alignment=TA_CENTER, spaceAfter=16)
FRONT = ParagraphStyle("front", parent=CHAPTER)
H1 = ParagraphStyle("h1", fontName="TNR-B", fontSize=14, leading=20, alignment=TA_LEFT, spaceBefore=10, spaceAfter=6, keepWithNext=1)
H2 = ParagraphStyle("h2", fontName="TNR-B", fontSize=12, leading=18, alignment=TA_LEFT, spaceBefore=6, spaceAfter=3, keepWithNext=1)
H3 = ParagraphStyle("h3", fontName="TNR-BI", fontSize=12, leading=18, alignment=TA_LEFT, spaceBefore=4, spaceAfter=2, keepWithNext=1)
CAP = ParagraphStyle("caption", fontName="TNR", fontSize=11, leading=14, alignment=TA_CENTER, spaceBefore=3, spaceAfter=10)
CAPT = ParagraphStyle("captiont", parent=CAP, spaceBefore=8, spaceAfter=3, keepWithNext=1)
CELL = ParagraphStyle("cell", fontName="TNR", fontSize=10, leading=12, alignment=TA_LEFT)
CELLB = ParagraphStyle("cellb", parent=CELL, fontName="TNR-B")
BUL = ParagraphStyle("bul", parent=BODY, leftIndent=20, bulletIndent=6, spaceAfter=2)
CODE = ParagraphStyle("code", fontName="Courier", fontSize=9, leading=11, alignment=TA_LEFT)
TOC0 = ParagraphStyle("toc0", fontName="TNR-B", fontSize=12, leading=18, leftIndent=0)
TOC1 = ParagraphStyle("toc1", fontName="TNR", fontSize=12, leading=16, leftIndent=18)
TOCF = ParagraphStyle("tocf", fontName="TNR", fontSize=11, leading=15, leftIndent=0)
CT = ParagraphStyle("ct", fontName="TNR-B", fontSize=22, leading=30, alignment=TA_CENTER, spaceAfter=8)
CS = ParagraphStyle("cs", fontName="TNR", fontSize=14, leading=22, alignment=TA_CENTER, spaceAfter=4)
CB = ParagraphStyle("cb", parent=CS, fontName="TNR-B")
CN = ParagraphStyle("cn", fontName="TNR", fontSize=12, leading=18, alignment=TA_CENTER)

PW, PH = A4
ML, MR, MT, MB = 3.0 * cm, 2.5 * cm, 2.5 * cm, 2.5 * cm
CW = PW - ML - MR
RUNNING = "SkillSync: An Auditable Candidate-Ranking Assistant"


def roman(n):
    out = ""
    for v, s in ((10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i")):
        while n >= v:
            out, n = out + s, n - v
    return out


class ListOf(TableOfContents):
    """A list of figures or tables, filled from the captions."""

    def __init__(self, kind):
        super().__init__()
        self.kind = kind
        self.dotsMinLevel = 0
        self.levelStyles = [TOCF]

    def notify(self, kind, stuff):
        if kind == self.kind:
            self.addEntry(*stuff)


class Marker(Flowable):
    """Zero-size flowable: the page it lands on becomes page 1 of the numbered part."""

    def __init__(self, doc):
        super().__init__()
        self.d = doc

    def wrap(self, aw, ah):
        return 0, 0

    def draw(self):
        if not self.d.offset:
            self.d.offset = self.d.page - 1


class Doc(BaseDocTemplate):
    def __init__(self, path):
        super().__init__(path, pagesize=A4, leftMargin=ML, rightMargin=MR, topMargin=MT, bottomMargin=MB,
                         title="SkillSync: An Auditable Candidate-Ranking Assistant (Final Report)",
                         author="Mehak, Aditi Srivastava, Siddhanth Chauhan")
        fr = Frame(ML, MB, CW, PH - MT - MB, id="f", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        self.addPageTemplates([PageTemplate(id="p", frames=[fr], onPageEnd=self.decor)])
        self.fig_no = self.tab_no = 0
        self.offset = 0

    def beforeDocument(self):
        self.offset = 0
        self.fig_no = self.tab_no = 0

    def decor(self, c, d):
        if d.page == 1:
            return
        c.saveState()
        c.setFont("TNR", 10)
        c.drawString(ML, PH - 1.6 * cm, RUNNING)
        c.drawRightString(PW - MR, PH - 1.6 * cm, "Final Report")
        c.line(ML, PH - 1.75 * cm, PW - MR, PH - 1.75 * cm)
        label = str(d.page - d.offset) if d.offset else roman(d.page - 1)
        c.drawCentredString(PW / 2, 1.4 * cm, label)
        c.restoreState()

    def afterFlowable(self, fl):
        if not isinstance(fl, Paragraph):
            return
        pg = self.page - self.offset if self.offset else roman(self.page - 1)
        name = fl.style.name
        if name in ("chapter", "h1"):
            key = "h%d" % id(fl)
            self.canv.bookmarkPage(key)
            self.notify("TOCEntry", (0 if name == "chapter" else 1, fl.getPlainText(), self.page - self.offset, key))
        elif name in ("caption", "captiont"):
            txt = fl.getPlainText()
            kind = "TOCFig" if txt.startswith("Figure") else "TOCTab" if txt.startswith("Table") else None
            if kind:
                key = "c%d" % id(fl)
                self.canv.bookmarkPage(key)
                self.notify(kind, (0, txt, self.page - self.offset, key))


doc = Doc(OUT)
S = []


# ------------------------------------------------------------------ helpers
def p(t):
    S.append(Paragraph(t, BODY))


def ch(num, title, new=False):
    # numbered chapters start on the same page when at least 6 cm is left; references and appendices always start a page
    S.append(CondPageBreak(6 * cm) if num or title.startswith("Appendix") and not new else PageBreak())
    S.append(Paragraph(("CHAPTER %s: %s" % (num, title) if num else title).upper(), CHAPTER))


def h1(t):
    S.append(Paragraph(t, H1))


def h2(t):
    S.append(Paragraph(t, H2))


def h3(t):
    S.append(Paragraph(t, H3))


def bl(items):
    for i in items:
        S.append(Paragraph(i, BUL, bulletText="•"))


def tab(caption, header, rows, widths, repeat=1):
    doc.tab_no += 1
    data = [[Paragraph(h, CELLB) for h in header]] + [[Paragraph(str(c), CELL) for c in r] for r in rows]
    t = Table(data, colWidths=[w * CW for w in widths], repeatRows=repeat)
    st = [("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#555555")), ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dfe6f2")),
          ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
          ("TOPPADDING", (0, 0), (-1, -1), 2.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5)]
    st += [("BACKGROUND", (0, i), (-1, i), colors.HexColor("#f6f6f6")) for i in range(2, len(data), 2)]
    t.setStyle(TableStyle(st))
    S.append(Paragraph("Table %d: %s" % (doc.tab_no, caption), CAPT))
    S.append(t)
    S.append(Spacer(1, 10))


def fig(path, caption, width=1.0, max_h=17.5):
    doc.fig_no += 1
    w, h = PI.open(path).size
    wd = CW * width
    hd = wd * h / w
    if hd > max_h * cm:
        wd, hd = wd * max_h * cm / hd, max_h * cm
    S.append(KeepTogether([Image(path, width=wd, height=hd), Paragraph("Figure %d: %s" % (doc.fig_no, caption), CAP)]))


def code(lines):
    from reportlab.platypus import Preformatted
    S.append(Preformatted("\n".join(lines), CODE))
    S.append(Spacer(1, 8))


# ================================================================== COVER
S.append(Spacer(1, 1.2 * cm))
S.append(Paragraph("[ School / University name ]", CB))
S.append(Paragraph("[ Department of Computer Science and Engineering ]", CS))
S.append(Spacer(1, 2.2 * cm))
S.append(Paragraph("CSET400C: CAPSTONE PROJECT", CB))
S.append(Paragraph("FINAL REPORT", CB))
S.append(Spacer(1, 1.4 * cm))
S.append(Paragraph("SkillSync", CT))
S.append(Paragraph("An Auditable Candidate-Ranking Assistant", CT))
S.append(Spacer(1, 2.0 * cm))
S.append(Paragraph("Group ID: g277", CB))
S.append(Spacer(1, 0.6 * cm))
S.append(Paragraph("Submitted by", CS))
S.append(Paragraph("Mehak", CB))
S.append(Paragraph("Aditi Srivastava", CB))
S.append(Paragraph("Siddhanth Chauhan", CB))
S.append(Spacer(1, 0.8 * cm))
S.append(Paragraph("Under the guidance of", CS))
S.append(Paragraph("Dr. Priyanka Gaba", CB))
S.append(Spacer(1, 1.6 * cm))
S.append(Paragraph("December 2026", CS))

# ================================================================== CERTIFICATE AND DECLARATION
S.append(PageBreak())
S.append(Paragraph("CERTIFICATE", FRONT))
p("This is to certify that the capstone project report titled <b>“SkillSync: An Auditable Candidate-Ranking Assistant”</b> "
  "(Group ID g277) is a bona fide record of the work carried out by Mehak, Aditi Srivastava and Siddhanth Chauhan under my "
  "guidance and supervision, in partial fulfilment of the requirements of the course CSET400C Capstone Project. To the best of "
  "my knowledge, the work has not been submitted to any other course or institution for any other credit.")
S.append(Spacer(1, 1.6 * cm))
S.append(Paragraph("Dr. Priyanka Gaba<br/>Project Guide<br/>Date: ____________", BODY))
S.append(Spacer(1, 1.2 * cm))
S.append(Paragraph("DECLARATION", FRONT))
p("We declare that this report is our own work. The ideas, figures, results and code described here were produced by the project "
  "team during the capstone period. Wherever the work of other people has been used, it has been acknowledged in the text and listed "
  "in the references. All resumes and job descriptions used for testing are synthetic, with fictional names and example.com "
  "addresses, and no real candidate data was collected or processed.")
S.append(Spacer(1, 1.2 * cm))
S.append(Paragraph("Mehak: ____________<br/>Aditi Srivastava: ____________<br/>Siddhanth Chauhan: ____________<br/>Date: ____________", BODY))
S.append(Spacer(1, 0.5 * cm))
S.append(Paragraph("<i>Note: if the school prescribes its own certificate or declaration wording, replace this page with that text.</i>", CELL))

# ================================================================== ABSTRACT
S.append(PageBreak())
S.append(Paragraph("ABSTRACT", FRONT))
p("Screening resumes is slow, and the tools that speed it up usually either match keywords or return a score that nobody can check. "
  "Keyword filters miss candidates who describe the same skill in different words. Opaque machine-learning scores cannot be challenged "
  "by a recruiter or a candidate, and they can pick up bias from names, schools and writing style. SkillSync is a candidate-ranking "
  "assistant built to avoid both problems. A recruiter enters a job description, SkillSync turns it into scored requirements, reads "
  "each resume (PDF, DOCX or scanned image), and ranks candidates. Every score is backed by a quote that is checked against the resume "
  "text, so the recruiter can see why a candidate scored as they did.")
p("The system is a FastAPI back end with a React front end and a 16-stage pipeline. It uses a local Llama 3.1 8B model to structure text, "
  "a skill ontology, hybrid BM25 and dense retrieval with reciprocal rank fusion, a cross-encoder reranker, and an entailment model to "
  "verify claims. Scoring is evidence-first: skills shown in work history count most, skills that are only listed count less, and weak "
  "evidence cannot score above a partial match. Soft skills and duties are shown but never scored. Scoring is blind to identity by "
  "default, and four fairness audits (blind, counterfactual, adverse impact and an embedding-bias test) report where the system may be "
  "biased. Students can also use the system to see matching jobs and a skill-gap roadmap.")
p("On 16 synthetic resumes and three job descriptions, the backend passes 203 automated tests with 93% statement coverage, the browser "
  "test run passes 19 of 19 cases, and all 81 evidence quotes shown for the main job were verified as exact text from the resume. "
  "Candidates separated into clear score bands (strong 58 to 86, middle 34 to 48, weak 9 to 22). Parsing ran at 7.55 resumes per minute on a laptop, "
  "and re-ranking in the browser takes well under a millisecond. The main limitations are that thresholds are not yet tuned on a human-labelled "
  "gold set and that stakeholder feedback comes from only two respondents. The report describes the design, implementation, tests and "
  "these limits in full.")
p("<b>Keywords:</b> candidate ranking, resume screening, explainable AI, retrieval, reranking, evidence verification, fairness audit, "
  "FastAPI, React.")

# ================================================================== TOC / LISTS
S.append(PageBreak())
S.append(Paragraph("TABLE OF CONTENTS", FRONT))
toc = TableOfContents()
toc.levelStyles = [TOC0, TOC1]
toc.dotsMinLevel = 0
S.append(toc)
S.append(PageBreak())
S.append(Paragraph("LIST OF FIGURES", FRONT))
S.append(ListOf("TOCFig"))
S.append(PageBreak())
S.append(Paragraph("LIST OF TABLES", FRONT))
S.append(ListOf("TOCTab"))
S.append(PageBreak())
S.append(Marker(doc))

# ================================================================== CHAPTER 1
S.append(Paragraph("CHAPTER 1: INTRODUCTION AND PROBLEM STATEMENT", CHAPTER))
h1("1.1 Background and Motivation")
p("A single job posting can attract hundreds of applications, and most of them arrive as resumes in different layouts: one column or two, "
  "PDF or Word, and sometimes only a scanned image. A recruiter has to read these quickly and decide who goes forward. Under time pressure, "
  "people skim, and the order in which resumes are read can change the outcome. Applicant tracking systems were built to help, but the "
  "common ones work by matching keywords. A candidate who wrote “built REST services in FastAPI” can be missed by a filter looking for "
  "“Python web framework”, while a candidate who pasted a long list of buzzwords can pass it.")
p("More recent tools use machine learning to produce a match score. These are better at meaning, but they usually give a number without "
  "a reason. If a recruiter cannot see why a candidate scored 62 and another 71, they cannot trust the ranking, correct it, or explain it "
  "to the candidate. There is also a fairness concern. Hiring models trained on past decisions can learn the biases in those decisions, "
  "and a well-known example is a recruiting tool that was withdrawn after it was found to penalise resumes associated with women [1]. "
  "Studies of real hiring also show that resumes with different names get different response rates when the content is the same [2]. "
  "Regulation is moving in the same direction: the EU AI Act classes systems used to select candidates as high risk and expects transparency "
  "and human oversight [3].")
p("This project asks a practical question: can a ranking assistant be fast enough to be useful and still show, for every score, the exact "
  "text of the resume that supports it? SkillSync is our answer. It does not make the hiring decision. It prepares an ordered, "
  "evidence-backed shortlist and leaves the decision with a person.")

h1("1.2 Problem Statement")
p("Recruiters need to screen large numbers of resumes against a job description, but current approaches are either shallow (keyword "
  "matching that misses paraphrased skills) or opaque (model scores with no checkable evidence), and both can hide bias linked to "
  "names, schools or writing style. There is a need for a ranking assistant that (a) understands what a job description really asks "
  "for, (b) finds evidence for each requirement in each resume even when the wording differs, (c) shows that evidence as verified "
  "quotes, and (d) lets the user audit the result for bias.")

h1("1.3 Objectives")
bl(["To convert a free-text job description into a list of scored requirements, separating hard skills, experience and education from "
    "soft skills and duties that cannot be proved from a resume.",
    "To read resumes in PDF, DOCX and scanned form, including pages that need optical character recognition (OCR).",
    "To rank candidates using evidence found in the resume, and to show for every requirement the exact quote, a status "
    "(met, partial, not met or not verifiable) and a trace of how the score was reached.",
    "To reduce the influence of identity on the score by scoring blind by default, and to provide audits that measure what bias remains.",
    "To give students a view of their own match against jobs and a prioritised skill-gap roadmap.",
    "To provide role-based accounts (recruiter, student, admin), data separation between users, and a way to delete data.",
    "To test the system with a repeatable evaluation harness and report results with their limits stated."])

h1("1.4 Scope of the Project")
h2("1.4.1 In scope")
p("The delivered system covers account management, job and requirement entry, bulk resume upload with OCR, the full scoring pipeline, "
  "evidence review, re-ranking by importance weights, fairness audits, student matching and roadmap, administrator views, CSV export, "
  "and an evaluation harness with a synthetic data generator.")
h2("1.4.2 Out of scope")
p("SkillSync does not decide who is hired, does not infer protected attributes such as gender or ethnicity, and does not scrape or store "
  "real candidate data during this project. Production hosting, a PostgreSQL deployment, a job queue and calibrated thresholds from a "
  "human-labelled gold set are identified as future work (Chapter 7).")

h1("1.5 Overview of the Proposed Solution")
p("SkillSync has three layers. A React web application gives each role its own screens. A FastAPI service handles accounts, "
  "uploads and the scoring pipeline, and stores results in a SQLite database. Four local models do the language work: Llama 3.1 8B "
  "(run through Ollama) structures text, a bge embedder and a bge reranker find and order evidence, and a DeBERTa model checks whether a "
  "sentence supports a claim. Nothing leaves the machine, which matters for resume data. A lightweight “light” model mode exists so "
  "that the workflow can be tried without downloading the models, although its scores are stand-ins and are not meaningful.")

h1("1.6 Organisation of the Report")
p("Chapter 2 reviews existing solutions and the gap. Chapter 3 lists the stakeholders and requirements. Chapter 4 describes the design "
  "and methodology. Chapter 5 describes the implementation. Chapter 6 reports testing, results and validation. Chapter 7 covers SDG impact, "
  "discussion, limitations and future scope. Chapter 8 concludes. References and appendices follow.")

# ================================================================== CHAPTER 2
ch(2, "Background, Literature and Existing Solutions")
h1("2.1 Resume Screening and Applicant Tracking Systems")
p("Most large employers use an applicant tracking system (ATS) to collect applications. The usual screening step in an ATS is "
  "a keyword or Boolean filter set by the recruiter, sometimes with a count of matching terms. This is simple and fast, and it is easy "
  "to explain, but it depends on the candidate using the same words as the filter. It also rewards keyword stuffing, because a term "
  "in a skills list counts the same as a term used in a project. Parsers that split a resume into fields can fail on two-column layouts, "
  "tables and scanned pages, which silently removes candidates from consideration.")

h1("2.2 Lexical and Dense Retrieval")
p("Finding the part of a resume that speaks to a requirement is a retrieval problem. Lexical methods such as BM25 score a passage by "
  "the terms it shares with the query, weighted by how rare the terms are [4]. They are precise when the wording matches and fail when it "
  "does not. Dense methods embed the query and the passage into vectors and compare them, so “tuned slow queries using execution plans” "
  "can match “query optimisation”. The bge family of embedding models is a widely used open example [5]. The two kinds of retrieval fail "
  "in different places, so combining them is common. Reciprocal rank fusion (RRF) merges two ranked lists by adding 1/(k + rank) for each "
  "list, and it has been shown to beat many single rankers without any training [6]. SkillSync uses BM25 and dense retrieval fused with RRF.")

h1("2.3 Reranking and Entailment")
p("A first-stage retriever is fast but coarse. A cross-encoder reads the requirement and the passage together and gives a more careful "
  "relevance score, at a higher cost per pair. Using a cross-encoder to rerank the top few results is a standard way to improve precision [7]. "
  "For claims, natural language inference (NLI) models decide whether one sentence entails another; models such as DeBERTa trained on "
  "MNLI are the usual choice [8][9]. SkillSync uses a cross-encoder to pick the best evidence unit and an NLI model to check that "
  "the highlighted sentence supports the requirement.")

h1("2.4 Large Language Models for Extraction")
p("Instruction-tuned language models are good at turning messy text into structured fields, which is what resume parsing and job "
  "description parsing need. Open models such as Llama 3.1 can run locally [10], which avoids sending personal data to an outside service. "
  "The weakness is reliability: a model may return malformed output, invent a skill that is not in the text, or label a soft skill as a "
  "technology. SkillSync therefore checks every model output against a schema, retries on failure, falls back to rules, and confirms "
  "skills against its own ontology rather than trusting the model’s list. Retrieval-augmented approaches [11] follow the same idea of "
  "grounding generated text in retrieved source text, and SkillSync applies it by requiring that every narrative sentence cites a verified quote.")

h1("2.5 Bias in Algorithmic Hiring")
p("Evidence of bias in hiring is long-standing. Bertrand and Mullainathan sent identical resumes with different names and found that the "
  "resumes with names associated with white applicants received more callbacks [2]. Language models trained on text carry similar "
  "associations: Caliskan, Bryson and Narayanan showed that word embeddings reproduce human-like biases, and introduced the Word "
  "Embedding Association Test (WEAT) to measure them [12]. Raghavan and co-authors reviewed claims made by hiring-algorithm vendors and "
  "found that few explain how bias is measured or reduced [13]. Practical toolkits such as Fairlearn make group-level metrics easy to compute [14], "
  "and the four-fifths rule from US employment guidelines is a common screening threshold for adverse impact [15]. None of these tools proves "
  "a system is fair; they can only show where it may not be. SkillSync follows that position and reports its audits with their limits.")

h1("2.6 Existing Solutions Compared")
tab("Comparison of approaches to resume screening (by category, not a benchmark of named products)",
    ["Approach", "Handles paraphrase", "Shows evidence", "Bias controls", "Auditable score"],
    [["Keyword or Boolean ATS filter", "No", "No (term counts only)", "None", "Partly (rules are visible)"],
     ["Embedding similarity ranker", "Yes", "No (one similarity number)", "Rarely", "No"],
     ["LLM-only scoring", "Yes", "Weak (free-text reason)", "Rarely", "No (not reproducible)"],
     ["SkillSync", "Yes (ontology and retrieval)", "Yes (verified quote per requirement)", "Blind by default, four audits", "Yes (per-requirement trace)"]],
    [0.26, 0.17, 0.22, 0.17, 0.18])

h1("2.7 Research Gap")
p("The review shows two gaps. First, tools that handle paraphrase well generally do not give checkable evidence, and tools that are "
  "transparent are keyword-based. Second, fairness is usually treated as a separate report written after the fact rather than as "
  "part of how scores are computed. SkillSync addresses both by combining retrieval, reranking and verification in one pipeline with a "
  "per-requirement trace, and by making identity-blind scoring the default with audits built into the same application.")

# ================================================================== CHAPTER 3
ch(3, "Requirements and Stakeholder Analysis")
h1("3.1 Stakeholders")
tab("Stakeholders and what each needs from the system",
    ["Stakeholder", "Role in the system", "Main needs"],
    [["Recruiter", "Creates jobs, uploads resumes, reviews ranking and evidence", "Fast shortlist; reasons for every score; control over what matters (weights); fairness checks"],
     ["Candidate or student", "Uploads own resume, views matches and roadmap", "To know where they stand; clear next steps; privacy of their resume"],
     ["Administrator", "Manages users and monitors activity", "User and usage overview; ability to remove users and their data; no access to resume content"],
     ["Project guide and examiners", "Assess the project", "Traceable requirements, reproducible tests, honest limits"],
     ["Organisation or regulator (indirect)", "Accountable for hiring decisions", "Transparency, human oversight, evidence that bias was checked"]],
    [0.22, 0.34, 0.44])
h1("3.2 Requirements Elicitation")
p("Requirements came from three sources: the project specification, two rounds of internal quality assurance that produced 60 and then "
  "7 findings, and a feedback session with two stakeholders. The quality assurance rounds shaped many requirements directly. For example, "
  "the finding that soft skills were inflating scores led to the requirement that soft skills and duties are shown but weighted zero, "
  "and the finding that a single summary line could “prove” many skills led to a limit on how many requirements one piece of evidence can support.")
h1("3.3 Functional Requirements")
tab("Functional requirements by role",
    ["ID", "Role", "Requirement"],
    [["FR-A1 to A5", "All users", "Register as recruiter or student; log in with email and password; wrong credentials give one generic error; every route checks the user’s role; "
                                   "users cannot see other users’ data (a different user gets a 404); users can delete their own data."],
     ["FR-R1, R2", "Recruiter", "Create a job from a description. Each requirement has a kind (hard skill, experience, education, soft skill, duty), importance (must, should, nice), "
                                "optional minimum years, and an any-of or all-of mode. Requirements can be edited. Default weights are 3, 2 and 1."],
     ["FR-R3, R4", "Recruiter", "Upload up to 200 PDF or DOCX resumes of up to 10 MB each in bulk. Scanned pages are read with OCR and a confidence value is stored; low confidence raises a warning."],
     ["FR-R5 to R8", "Recruiter", "Run scoring; get a warning if the job changed after scoring; see candidates in tiers; re-rank instantly by moving weight sliders without a server call; "
                                  "open an evidence sheet with the verified quote, the highlighted sentence and a checklist; view soft skills and duties without scoring."],
     ["FR-R9 to R12", "Recruiter", "Mark evidence as wrong (feeds a future gold set); run blind, counterfactual, adverse-impact and embedding-bias audits; "
                                   "optional learning analysis; job analytics; safe CSV export; semantic search across resumes."],
     ["FR-S1 to S4", "Student", "Upload a resume; see match against jobs; get a roadmap split into phases; run a what-if analysis; no resume text is kept after analysis."],
     ["FR-D1, D2", "Administrator", "See users and aggregate statistics; see an activity log of action type, ID and volume (no resume text); delete users and their data."]],
    [0.15, 0.13, 0.72])
h1("3.4 Non-Functional Requirements")
tab("Non-functional requirements and how each is checked",
    ["ID", "Requirement", "How it is checked"],
    [["NFR-1", "Security: salted password hashing, signed expiring tokens, login throttling", "Tests with forged, expired and “none”-algorithm tokens; wrong-password UI test"],
     ["NFR-2", "Privacy: local models, data deletion, no resume text in logs, only synthetic or consented data", "Admin log test; delete-data UI test; code review"],
     ["NFR-3", "Explainability: every quote is exact resume text; every score has a trace", "Quote verification rate (100%); trace in the evidence sheet"],
     ["NFR-4", "Fairness: blind scoring by default; audits state their limits; no inference of protected traits", "Blind and counterfactual audits; WEAT test"],
     ["NFR-5", "Performance: re-ranking in the browser in under one second", "Measured at 0.006 ms for 16 resumes and 0.30 ms for 200"],
     ["NFR-6", "Reliability: rule-based fallback if the language model fails; clear status for failed files", "Fallback tests; bad-file UI test"],
     ["NFR-7 to 9", "Usability, maintainability, portability: role-specific screens, one settings file, runs on a laptop with SQLite", "UI tests; configuration review"]],
    [0.10, 0.52, 0.38])
h1("3.5 Constraints and Assumptions")
bl(["The team had one laptop-class machine (Apple M4) and no GPU server, so models must run locally on CPU.",
    "No real candidate data may be used. All testing uses synthetic resumes created by the generator in backend/eval/synthetic.py.",
    "The project runs inside one capstone term, so a human-labelled gold set and threshold tuning are deferred.",
    "Job descriptions are assumed to be written in English."])
h1("3.6 Stakeholder Feedback")
p("Two stakeholders used the system for about ten minutes each and rated four statements from 1 (strongly disagree) to 5 (strongly agree). "
  "The plan is to collect three to five responses; two were obtained in this period.")
tab("Stakeholder feedback ratings",
    ["Stakeholder", "Ease of use", "Transparency", "Trust", "Usefulness"],
    [["Sadiya Khan", "4", "4", "4", "4"], ["Gunjan Yadav", "5", "4", "3", "5"], ["Mean", "4.5", "4.0", "3.5", "4.5"]],
    [0.32, 0.17, 0.21, 0.12, 0.18])
p("Ease of use and usefulness were rated highest. Trust was rated lowest at 3.5. This fits the design aim: SkillSync tries to earn trust "
  "by showing its evidence and limits rather than by asking to be trusted. With only two respondents these means are indicative, not conclusive.")

# ================================================================== CHAPTER 4
ch(4, "Proposed Methodology and System Design")
h1("4.1 Design Principles")
bl(["<b>Evidence before score.</b> A requirement is met only if the system can point to text in the resume that supports it.",
    "<b>Verify, do not trust.</b> Every quote must be an exact substring of the resume, and a language model’s output is checked against a schema and an ontology.",
    "<b>Show what is not scored.</b> Soft skills and duties are displayed but have zero weight, because a resume cannot prove them.",
    "<b>Blind by default.</b> Names, contact details, schools and pronouns are removed before scoring; the recruiter can still read the original resume.",
    "<b>Local and reproducible.</b> Models run on the user’s machine; the pipeline has a version tag; ranking is deterministic given the same evidence."])
h1("4.2 Overall Architecture")
p("The browser application talks to the FastAPI service over JSON. The service holds the routers (authentication, jobs, resumes, scoring, "
  "candidates, fairness, student, analytics, admin), the scoring services, and a pool of three background workers that parse and score "
  "uploaded files so that the interface stays responsive. Results are stored through SQLAlchemy. The four models are called "
  "from the services layer. Ranking by weights is also implemented in JavaScript in the browser, and a parity test confirms that "
  "the Python and JavaScript versions give identical results, so re-ranking needs no server call.")
fig(FIG("architecture.png"), "System architecture: browser, FastAPI service, database, Ollama language model, embedder, reranker and entailment model.", max_h=8.7)
h1("4.3 The Sixteen-Stage Pipeline")
p("The pipeline has sixteen stages in four groups. Ingestion (stages 1 to 5) covers upload, parsing and OCR, taxonomy, job analysis and chunking. "
  "Evidence (stages 6 to 9) covers embedding, retrieval, reranking and verification. Scoring (stages 10 to 12) covers requirement scoring, "
  "banding into tiers and explanation. Extensions (stages 13 to 16) cover learning analysis, fairness audits, student mode and analytics.")
fig(FIG("pipeline.png"), "The sixteen-stage pipeline grouped into ingestion, evidence, scoring and extensions.", max_h=8.5)
h1("4.4 Use Cases and Data Flow")
p("Three roles use the system: the recruiter creates jobs and reviews candidates, the student checks matches and a roadmap, and the administrator manages users. "
  "The use case diagram, the data flow diagrams and the scoring flowchart are kept in the project folder docs/milestone2/fig.")
h1("4.5 Scoring Methodology")
p("For each candidate and each scored requirement the system produces a score between 0 and 1, a status and a trace. The steps are as follows.")
h2("4.5.1 Requirement understanding")
p("A job description is split into candidate requirement lines. Each line is assigned a kind using rules and the model’s hint, with rules "
  "taking priority when the text contains a number of years or a degree. Year ranges such as “2 to 5 years” and phrases such as "
  "“at least 3 years” become a minimum. Lists such as “SQL Server, Oracle or MySQL” become any-of requirements, while “CI/CD” stays a "
  "single skill. Filler such as “strong understanding of” is removed to give a clean query, and near-duplicates are merged. "
  "Soft-skill detection uses the ontology: if the ontology finds no technology in the text, a model-supplied word like “debugging” is "
  "not allowed to turn a soft skill into a hard one.")
h2("4.5.2 Chunking and skill ontology")
p("A resume is split into units: a bullet or sentence together with its role, company and dates as context. The ontology holds skills with "
  "aliases, implied skills (for example, Django implies Python), techniques and related skills. It is used to find which skills a unit "
  "names and how directly it names them.")
h2("4.5.3 Hybrid retrieval and reranking")
p("For every requirement, BM25 and dense retrieval each rank the candidate’s units. The two ranked lists are fused with RRF using "
  "1/(60 + rank), and the top 8 units go to the cross-encoder, which scores the requirement against each. Cross-encoder scores are cached by "
  "pipeline version so that a repeat run is faster.")
h2("4.5.4 Evidence-first scoring")
tab("Evidence weights used for a hard-skill requirement",
    ["Evidence found", "Score"],
    [["Skill named directly in a work-history unit (project, role, achievement)", "0.85"],
     ["Skill only appears in a listed skills section, or a named technique implies it", "0.50"],
     ["Only a related skill is found", "0.35"],
     ["No evidence found (score is capped)", "0.45 at most, status not met"]],
    [0.72, 0.28])
p("Several rules limit over-scoring. Weak evidence cannot rise above a partial match. One evidence unit may back at most three "
  "requirements, and only one if it is a summary line, which stops a single sentence from proving many skills. Experience "
  "requirements compare years-with-skill against the minimum and cannot be overstated. Education compares degree level and field. "
  "When the system cannot decide, for example when OCR confidence is low, the status is “not verifiable” rather than a guess.")
h2("4.5.5 Verification")
p("Each shown quote is compared with the resume text and must be an exact substring. An entailment check then tests whether the highlighted "
  "sentence supports the requirement. A quote that fails is not displayed.")
h2("4.5.6 Ranking and tiers")
p("The candidate score is the weighted average of requirement scores on a 0 to 100 scale, using weights 3, 2 and 1 for must, should and "
  "nice by default, and weight zero for soft skills and duties. A confidently unmet must-have lowers the score further. Candidates whose scores "
  "lie within 2 points of each other share a tier, so that tiny differences do not create a false order.")
h1("4.6 Fairness Design")
p("Fairness is built into the scoring input and checked by four audits. Blind scoring removes names, contact lines, school names and "
  "pronouns before scoring. The blind audit compares normal and blind scores and reports changes in score and rank. The counterfactual audit "
  "changes the name, pronouns, school and date format in a resume and checks that the score does not move beyond a flag threshold. The "
  "adverse-impact audit applies the four-fifths ratio to group labels supplied by the user; in this project only demonstration labels are "
  "used and they are marked as such. The WEAT audit tests whether the embedding model associates groups of names with pleasant or unpleasant words. "
  "The reason for excluding names from scoring comes from that last test (Chapter 6).")
h1("4.7 Data Design")
p("The database has thirteen tables covering users, jobs, requirements, resumes, parsed units, scores, evidence rows, audits, feedback and an "
  "activity log. Parsed data are stored as JSON where the shape is flexible. The entity relationship diagram and the sequence of an upload "
  "and ranking request are in the same folder. The backend is organised as one service module per stage (parsing, chunking, taxonomy, requirements, retrieval, scoring, ranking, explanation, fairness, student and analytics).")

# ================================================================== CHAPTER 5
ch(5, "Implementation")
h1("5.1 Technology Stack")
tab("Technologies used and why",
    ["Layer", "Technology", "Reason"],
    [["API", "FastAPI, Uvicorn, Pydantic v2", "Typed request and response models; one settings class that can be overridden by environment variables"],
     ["Database", "SQLAlchemy 2, SQLite (WAL mode)", "Zero set-up on a laptop; WAL allows readers during writes; ORM keeps a move to PostgreSQL possible"],
     ["Security", "bcrypt, PyJWT", "Slow salted password hashing; stateless expiring tokens"],
     ["Files and OCR", "PyMuPDF, python-docx, Tesseract, Pillow", "Layout-aware text; page images with word confidence; DOCX tables and headers"],
     ["Models", "Llama 3.1 8B (Ollama), bge-base-en-v1.5, bge-reranker-base, DeBERTa-base-MNLI", "All local, so resume data is never sent out"],
     ["Statistics", "scikit-learn, Fairlearn, NumPy", "Optional learning analysis; group metrics"],
     ["Front end", "React 19, Vite, Tailwind CSS, React Router, lucide-react", "Role-specific pages; fast builds; consistent styling"],
     ["Testing", "pytest, pytest-cov, Playwright", "Backend tests with coverage; automated browser tests"]],
    [0.14, 0.38, 0.48])
h1("5.2 Backend Implementation")
h2("5.2.1 Application structure")
p("The application is created by a factory, <font face='Courier'>create_app(settings, llm, models)</font>, so tests can pass in a fake language model and "
  "light models. Routers are grouped by feature. Settings are read once from environment variables with the prefix SKILLSYNC_ and "
  "have defaults in one file, so thresholds such as the retrieval depth (8), hub limit (3) and tier band (2 points) can be changed without code changes.")
h2("5.2.2 Parsing and OCR")
p("PDFs are read with PyMuPDF. Each page is checked on its own: if a page has too little text it is rendered at 300 dpi, cleaned (deskew and threshold) and "
  "passed to Tesseract, which returns text with a confidence for each word. Pages with good text are never OCRed. This rule replaced an earlier "
  "whole-document rule after testing showed that short text-only resumes were being sent to OCR needlessly. DOCX files are read including tables, "
  "text boxes and headers. Files that are not valid, are spoofed or are empty are rejected with a reason shown in the interface.")
h2("5.2.3 Structuring with the language model")
p("The model is asked for JSON with a fixed schema. The output is validated, retried twice on failure and then replaced by a rule-based parse, "
  "so that a failed model call degrades quality instead of blocking the upload. Model-supplied skill lists are not trusted for deciding "
  "whether a requirement is a soft skill; the ontology decides.")
h2("5.2.4 Background processing")
p("Uploads are saved and a pool of three workers parses them. The interface polls status, so a recruiter can keep working while 200 "
  "resumes are processed. Because the single local model is the slow part, extra workers help mainly with OCR and embedding.")
h2("5.2.5 Authentication and data protection")
p("Passwords are hashed with bcrypt. Tokens are signed JWTs with an expiry. The signing secret comes from the environment or is generated "
  "once and kept out of version control. Failed logins are throttled in memory. Every query is filtered by the owner, so a request for "
  "another user’s job returns 404 rather than 403, which avoids confirming that the record exists. The activity log stores the action type, "
  "an identifier and a volume, never resume text.")
h1("5.3 Frontend Implementation")
p("The front end is a single-page React application with protected routes for each role. Recruiters see jobs, requirements, resumes, ranking, "
  "evidence, fairness and analytics tabs. Students see matches and a roadmap. Administrators see users and activity. The ranking page holds "
  "a JavaScript copy of the ranking function, so moving a weight slider recomputes scores in the browser. An evidence sheet slides in from the side "
  "and shows the quote with the supporting sentence highlighted, the requirement checklist and the score trace. The client calls paths beginning with "
  "/api, and the development server rewrites them to the backend, which has no such prefix. Figures 3 and 4 show the ranking and evidence screens; the other screens are in docs/milestone2/shots.")
fig(SHOT("ranking-sliders.png"), "Ranking with tiers and importance sliders that re-rank instantly in the browser.", width=0.8, max_h=6.6)
fig(SHOT("evidence.png"), "Evidence sheet with the verified quote, highlighted sentence, checklist and trace.", width=0.8, max_h=6.6)
h1("5.4 Quality-Driven Changes")
p("Two rounds of quality assurance changed the scoring design significantly. The first produced 60 findings and led to the version 2 pipeline: "
  "bullet-level units with context, hybrid retrieval, evidence-first scoring, blind scoring, tiers, and a per-requirement trace. The second "
  "produced 7 findings, including that soft skills were still being scored when the model listed them as skills, and that the evidence for "
  "one requirement could be reused for many. Each finding was fixed and given a regression test. While preparing the evaluation we also found "
  "and fixed two further faults: model-listed “soft skills” counted as technologies, and short text resumes were sent to OCR.")
h1("5.5 Evaluation Tooling and Version Control")
p("The backend/eval folder contains a synthetic resume generator, a paraphrase regression set, a benchmark runner (Cohen’s kappa [16], nDCG [17], "
  "Brier score, calibration error and bootstrap intervals), a threshold tuner and an export of evidence marked wrong, which will seed the "
  "future gold set. A command-line tool creates administrators, exports gold-set candidates and re-classifies stored requirements after a rule change. The repository has nine commits between 29 October and 21 November 2026 (Appendix B).")
# ================================================================== CHAPTER 6
ch(6, "Testing, Results and Validation")
h1("6.1 Test Environment and Data")
p("Tests ran on an Apple M4 laptop with Python 3.9 and Llama 3.1 8B through Ollama. Automated unit and API tests use light stand-in models and "
  "a fake language model so they are fast and repeatable. Parsing, scoring, paraphrase and browser tests use the real models. The test data are 16 "
  "synthetic resumes (5 strong, 5 middle, 4 weak and 2 scanned image-only files, in PDF and DOCX, with different layouts) and three job descriptions "
  "(SQL Developer, Data Analyst, Backend Python Engineer). All names are fictional.")
tab("Synthetic test data",
    ["Group", "Count and format", "Purpose"],
    [["Strong (01 to 05)", "4 PDF, 1 DOCX; single and two-column layouts, unusual bullets and headers", "Should meet all must-haves; tests layout robustness"],
     ["Middle (06 to 10)", "4 PDF, 1 DOCX; 1 to 4 years, partial evidence, one unrelated degree", "Tests partial and not-met outcomes"],
     ["Weak (11 to 14)", "3 PDF, 1 DOCX; humanities, fresher, retail, front-end only", "Skills listed without work evidence must not count as met"],
     ["Scanned (15, 16)", "Image-only PDFs with noise; mean OCR confidence 93.5 and 95.2", "Tests OCR and the not-verifiable status"],
     ["Job descriptions (3)", "Headings, bullets, year ranges, any-of lists, soft skills, benefits text", "Tests requirement extraction"]],
    [0.22, 0.45, 0.33])
h1("6.2 Automated Tests")
p("The backend suite has 203 passing tests, 1 skipped and none failing, with 93% statement coverage (3,431 statements, 257 missed). The "
  "front end builds for production without errors, and the Python and JavaScript ranking functions are checked against each other in a parity test.")
h1("6.3 Paraphrase Regression with the Real Models")
p("Eight requirement and resume-text pairs test cases that keyword filters get wrong. All eight gave the expected result. The ontology contains "
  "synonyms written for these cases, so this is a regression test and not evidence of how well the system generalises.")
h1("6.4 Ranking Results on the SQL Developer Job")
p("The SQL Developer job has 11 requirements: 9 are scored and 2 (soft skills) are shown but not scored. All 16 resumes were parsed and scored. "
  "The ranking runs from Priya Nair (86.0, tier 1) at the top to Tara Menon (about 8, tier 10) at the bottom. Strong candidates scored 58 to 86, middle candidates 34 to 48 and weak candidates 9 to 22, so the order matches the "
  "way the synthetic resumes were built. The scanned resumes ranked 4th and 7th, which shows that OCR text is usable for scoring.")
tab("Evidence quality on the SQL Developer job (144 requirement-candidate cells)",
    ["Measure", "Result"],
    [["Quote verification", "81 of 81 quotes shown were exact resume text (100%). 81 of the 144 cells contained evidence."],
     ["Evidence reused by more than one requirement", "7.6% of evidence"],
     ["Weak evidence", "11.1%"],
     ["Not verifiable", "0.0% (the scanned files had good OCR confidence)"],
     ["Tier counts", "3 strong, 3 moderate, 10 low"],
     ["Requirement coverage (share of candidates meeting it)", "3 to 5 years SQL 75%; SQL Server, Oracle or MySQL 69%; stored procedures 38%; strong SQL skills 25%; query optimisation 25%; degree 100%; Python 12%; Power BI or Tableau 12%"]],
    [0.34, 0.66])
p("These results show that the pipeline separates strong, middle and weak resumes and that quotes are grounded in the resume. They do not measure "
  "accuracy against human judgement, because there is no human-labelled gold set yet.")
h1("6.5 Fairness Audit Results")
tab("Fairness audits on the 16 synthetic resumes",
    ["Audit", "Result"],
    [["Blind scoring", "Blind and normal scores differ little: mean absolute change 0.17 points, largest 2.38 (Rahul Deshmukh, 73.9 to 76.2). Two candidates swapped places (Rahul Deshmukh moved from 3rd to 2nd and Sana Qureshi from 2nd to 3rd); both are in the same tier."],
     ["Counterfactual", "0 of 16 resumes flagged (flag threshold 2.0 points). Largest change 0.10, from the date-format variant. Name, pronoun and school variants changed nothing."],
     ["Adverse impact (demonstration labels)", "Top-5 selection rates 0.38 and 0.25, ratio 0.67 (below 0.8, so flagged), parity difference 0.125. Labels are dummy and groups are small, so this only shows that the audit runs."],
     ["WEAT on the embedding model", "Male and female names: d = 0.36 (p = 0.24). Anglo and Indian names: d = 1.91 (p < 0.001), a strong association."]],
    [0.26, 0.74])
p("The WEAT result is the reason names are excluded from scoring: the embedding model carries name associations, so a name left in the text could "
  "influence similarity scores. The audits are limited. They test names, pronouns, schools and date formats; they do not test other proxies such as "
  "address or employment gaps, and passing them does not prove that the system is fair. A flag is a prompt for human review.")
h1("6.6 Performance")
tab("Measured performance (Apple M4, real models, one run each)",
    ["Measure", "Result"],
    [["Parse one resume: text PDF, DOCX, scanned PDF", "37.8 s (includes loading the embedder), 8.8 s, 9.8 s"],
     ["Parse 16 resumes with 3 workers", "127.2 s in total, 7.9 s per resume, 7.55 resumes per minute (the language model is the limit)"],
     ["Score 16 resumes: first run, cached, warm with empty cache", "12.6 s, 2.1 s, 7.7 s (caching gives about 3.7 times faster scoring on repeat)"],
     ["Re-rank in the browser (2,000 repetitions)", "0.006 ms for 16 resumes; 0.30 ms for 200 resumes; target was under 1 second"],
     ["Job description extraction", "95.5 s, 51.8 s and 41.6 s for the three descriptions"]],
    [0.46, 0.54])
p("Parsing is slow because an 8-billion-parameter model runs on CPU; 200 resumes would take roughly half an hour. Scoring and re-ranking are fast. These are "
  "single-machine, single-run figures and should not be extrapolated to other hardware.")
h1("6.7 Manual Browser Testing")
p("A scripted Playwright run of 19 cases passed 19 of 19. It covered redirects when logged out, registration with short and valid passwords, a wrong "
  "password, requirement display, bulk upload, bad files (a spoofed PDF and an empty DOCX were rejected with reasons), weight sliders re-ranking, evidence "
  "sheet content, the wrong-evidence marker persisting after refresh, fairness audits, CSV export, stale-score warning after editing a requirement, "
  "cross-user access (404 on every route), student features and admin features. Console errors seen during the run were the expected 401 and 404 responses from "
  "the deliberate wrong-password and cross-user checks.")
h1("6.8 Threats to Validity")
bl(["All resumes are synthetic and were built to fall into strong, middle and weak groups, so clean separation is partly by construction.",
    "There is no human-labelled gold set, so agreement with human reviewers has not been measured.",
    "Thresholds (0.6 and 0.3 for status, and the evidence weights) have not been tuned on separate development and test jobs.",
    "The fairness audits use dummy group labels and test only names, pronouns, schools and date formats."])

# ================================================================== CHAPTER 7
ch(7, "SDG Impact, Discussion, Limitations and Future Scope")
h1("7.1 Sustainable Development Goal Impact")
tab("Link to the United Nations Sustainable Development Goals [18]",
    ["Goal", "How SkillSync contributes", "Limit of the claim"],
    [["SDG 8: Decent work and economic growth (target 8.5, full and productive employment and equal opportunity)", "Matches candidates on skills shown in work history, so people with non-standard resumes are not filtered out by keywords", "Not tested with real applicants"],
     ["SDG 10: Reduced inequalities (target 10.3, equal opportunity)", "Blind scoring and four audits aim to reduce the effect of name, gender and school", "Audits do not prove fairness; other proxies are untested"],
     ["SDG 4: Quality education (target 4.4, relevant skills for employment)", "Student roadmap names the skill gaps for a target job and what to learn first", "Roadmap is advice, not accredited training"],
     ["SDG 9: Industry, innovation and infrastructure", "A local, open-source stack shows language models can be used on recruitment data without sending it out", "Single-machine prototype"]],
    [0.32, 0.44, 0.24])
h1("7.2 Discussion")
p("The central design choice was to require evidence for every score, and the results support it. The ranking separates the synthetic groups, "
  "every displayed quote is real resume text, and the evidence sheet lets a recruiter see why a candidate sits where they do. The paraphrase "
  "tests show that retrieval and the ontology recover skills that keywords would miss, such as query tuning described through execution plans.")
p("Two findings from testing shaped the design most. First, language models are unreliable about categories: the model listed “communication” "
  "and “debugging” as skills, which would have scored soft skills as technologies. Using the ontology as the authority fixed that. Second, the WEAT "
  "result (d = 1.91 for Anglo and Indian names) shows why identity should be removed before scoring rather than relying on the "
  "model to ignore it. The counterfactual audit then showed that, after removal, name and pronoun changes did not move scores.")
p("Trust was the lowest stakeholder rating, at 3.5. We read this as healthy: a recruiter who can see the evidence and the limits is "
  "less likely to over-trust the number, which is the aim of the design.")
h1("7.3 Limitations")
bl(["<b>Thresholds are untuned.</b> The status thresholds and evidence weights were set by judgement and checked by regression tests, not tuned against human labels.",
    "<b>No gold set.</b> Agreement with human reviewers is unmeasured. The labelling plan needs at least 150 pairs graded by two people.",
    "<b>Small feedback sample.</b> Two stakeholders took part.",
    "<b>Synthetic data only.</b> Real resumes are messier, and the clean separation of the groups is partly by construction. SkillSync supports a decision and does not make one; on real applicants it would need consent, a retention rule and a human who reads the evidence.",
    "<b>Speed.</b> Parsing at 7.55 resumes per minute on CPU is slow for large batches, and all timings come from one machine and one run.",
    "<b>Infrastructure.</b> SQLite only, no job queue, in-memory login throttling that resets on restart, tokens in browser storage, and no password reset.",
    "<b>Fairness coverage.</b> Audits cover names, pronouns, schools and date formats and use dummy labels for impact.",
    "<b>Language.</b> English job descriptions and resumes only."])
h1("7.4 Risk Assessment")
p("The main risks are an unavailable language model, poor OCR, untuned thresholds, biased scoring, limited synthetic data, resume confidentiality and over-trust in the output. The three that matter most are untuned thresholds (a gold set is planned), biased scoring (blind scoring and four audits are in place) "
  "and weak OCR on poor scans (only clean synthetic scans were tested).")
h1("7.5 Future Scope")
bl(["Build the human-labelled gold set (at least 150 resume and requirement pairs, two raters, labelling guide, kappa for agreement).",
    "Tune thresholds on development jobs and score held-out test jobs once; compare version 2 with ablations of each component.",
    "Train and calibrate a judge on the gold labels.",
    "Move to PostgreSQL with pgvector, add a job queue, and package the system with Docker Compose for a shared deployment.",
    "Harden authentication: cookie sessions, password reset, per-IP rate limiting, consent logging and retention limits.",
    "Run a larger stakeholder study with real recruiters and test 200-resume batches and noisy scans.",
    "Extend audits to more proxies and run them on consented real data."])
# ================================================================== CHAPTER 8
ch(8, "Conclusion")
p("SkillSync set out to show that candidate ranking can be fast, explainable and fairer when every score is tied to checkable evidence. "
  "The project delivered a working system: a 16-stage pipeline that reads PDF, DOCX and scanned resumes, understands a job description, "
  "finds evidence with hybrid retrieval and reranking, verifies quotes, scores by evidence, and ranks candidates into tiers. Around it are role-based accounts, "
  "four fairness audits, a student roadmap, analytics and an evaluation harness.")
p("The tests support the main claims within their limits. 203 backend tests pass at 93% coverage, 19 of 19 browser cases pass, all 81 displayed "
  "quotes were exact resume text, synthetic candidates separated into the expected bands, and re-ranking in the browser takes a fraction of a millisecond. "
  "The WEAT test found strong name associations in the embedding model, which justified blind scoring.")
p("The work is not finished. Thresholds are untuned, there is no human-labelled gold set, feedback comes from two people, and the infrastructure "
  "is that of a prototype. The report states these limits and the plan to remove them. SkillSync is ready as a demonstration "
  "and as a base for the gold-set evaluation.")

# ================================================================== REFERENCES
ch("", "References")
refs = [
    "J. Dastin, “Amazon scraps secret AI recruiting tool that showed bias against women,” Reuters, 10 Oct. 2018.",
    "M. Bertrand and S. Mullainathan, “Are Emily and Greg more employable than Lakisha and Jamal? A field experiment on labor market discrimination,” American Economic Review, vol. 94, no. 4, pp. 991–1013, 2004.",
    "European Union, Regulation (EU) 2024/1689 laying down harmonised rules on artificial intelligence (Artificial Intelligence Act), 2024.",
    "S. Robertson and H. Zaragoza, “The probabilistic relevance framework: BM25 and beyond,” Foundations and Trends in Information Retrieval, vol. 3, no. 4, pp. 333–389, 2009.",
    "S. Xiao, Z. Liu, P. Zhang and N. Muennighoff, “C-Pack: Packaged resources to advance general Chinese embedding,” arXiv:2309.07597, 2023.",
    "G. V. Cormack, C. L. A. Clarke and S. Buettcher, “Reciprocal rank fusion outperforms Condorcet and individual rank learning methods,” in Proc. ACM SIGIR, 2009, pp. 758–759.",
    "R. Nogueira and K. Cho, “Passage re-ranking with BERT,” arXiv:1901.04085, 2019.",
    "P. He, X. Liu, J. Gao and W. Chen, “DeBERTa: Decoding-enhanced BERT with disentangled attention,” in Proc. ICLR, 2021.",
    "A. Williams, N. Nangia and S. Bowman, “A broad-coverage challenge corpus for sentence understanding through inference,” in Proc. NAACL-HLT, 2018, pp. 1112–1122.",
    "A. Dubey et al., “The Llama 3 herd of models,” arXiv:2407.21783, 2024.",
    "P. Lewis et al., “Retrieval-augmented generation for knowledge-intensive NLP tasks,” in Advances in Neural Information Processing Systems (NeurIPS), vol. 33, 2020.",
    "A. Caliskan, J. J. Bryson and A. Narayanan, “Semantics derived automatically from language corpora contain human-like biases,” Science, vol. 356, no. 6334, pp. 183–186, 2017.",
    "M. Raghavan, S. Barocas, J. Kleinberg and K. Levy, “Mitigating bias in algorithmic hiring: Evaluating claims and practices,” in Proc. ACM FAT*, 2020, pp. 469–481.",
    "S. Bird et al., “Fairlearn: A toolkit for assessing and improving fairness in AI,” Microsoft Research, Tech. Rep. MSR-TR-2020-32, 2020.",
    "Equal Employment Opportunity Commission et al., “Uniform Guidelines on Employee Selection Procedures,” 29 C.F.R. Part 1607, 1978.",
    "J. Cohen, “A coefficient of agreement for nominal scales,” Educational and Psychological Measurement, vol. 20, no. 1, pp. 37–46, 1960.",
    "K. Järvelin and J. Kekäläinen, “Cumulated gain-based evaluation of IR techniques,” ACM Transactions on Information Systems, vol. 20, no. 4, pp. 422–446, 2002.",
    "United Nations, “Transforming our world: the 2030 Agenda for Sustainable Development,” A/RES/70/1, 2015.",
    "R. Smith, “An overview of the Tesseract OCR engine,” in Proc. Int. Conf. Document Analysis and Recognition (ICDAR), 2007, pp. 629–633.",
]
for i, r_ in enumerate(refs, 1):
    S.append(Paragraph(r_, ParagraphStyle("ref", parent=BODY, leftIndent=26, firstLineIndent=-26, alignment=TA_LEFT), bulletText=None)
             if False else Paragraph("[%d]&nbsp;&nbsp;%s" % (i, r_), ParagraphStyle("ref%d" % i, parent=BODY, leftIndent=28, firstLineIndent=-28)))

# ================================================================== APPENDICES
ch("", "Appendix A: Requirements Extracted from the SQL Developer Job", new=True)
p("The model and rules extracted these requirements from the SQL Developer job description. Soft skills are shown but have weight 0.")
tab("Extracted requirements",
    ["Requirement", "Kind", "Importance", "Weight", "Mode", "Skills or minimum"],
    [["3 to 5 years of SQL development experience", "Experience", "Must", "3", "All", "sql, minimum 3 years"],
     ["Strong SQL including joins, subqueries, CTEs, window functions", "Hard skill", "Must", "3", "All", "joins, subqueries, CTEs, window functions"],
     ["Stored procedures, functions, views and triggers", "Hard skill", "Must", "3", "All", "each part checked"],
     ["Query optimisation and indexing", "Hard skill", "Must", "3", "All", "query optimisation, indexing"],
     ["SQL Server, Oracle or MySQL", "Hard skill", "Must", "3", "Any", "SQL Server, Oracle, MySQL"],
     ["Bachelor’s degree in Computer Science or similar", "Education", "Must", "3", "All", "degree level and field"],
     ["Strong problem-solving skills", "Soft skill", "Must", "0", "-", "shown, not scored"],
     ["Strong communication and teamwork", "Soft skill", "Must", "0", "-", "shown, not scored"],
     ["Experience with SSIS or another ETL tool", "Hard skill", "Nice", "1", "Any", "SSIS, ETL tools"],
     ["Python scripting", "Hard skill", "Nice", "1", "All", "Python"],
     ["Power BI or Tableau", "Hard skill", "Nice", "1", "Any", "Power BI, Tableau"]],
    [0.34, 0.12, 0.11, 0.08, 0.08, 0.27])
ch("", "Appendix B: Commit History")
tab("Repository commits (git log, all branches)",
    ["Commit", "Date", "Message"],
    [["ad6ac1a", "2026-10-29", "pdf scrapping and schemas defined"],
     ["7a4bd3c", "2026-10-30", "frontend basic functionality added"],
     ["f74a1fb", "2026-11-19", "stage 5-16"],
     ["c66b04a", "2026-11-19", "ui styling and routing"],
     ["d21f0d5", "2026-11-21", "QA fixes"],
     ["7c94eb4", "2026-11-21", "Initial plan (CI fix branch)"],
     ["ab122a6", "2026-11-21", "Fix backend Python CI setup"],
     ["34f5b3d", "2026-11-21", "Merge pull request #1 (CI fix)"],
     ["4e62889", "2026-11-21", "QA fixes 2.0"]],
    [0.16, 0.20, 0.64])
ch("", "Appendix C: Individual Contributions")
tab("Team contributions (to be completed by each member before submission)",
    ["Member", "Contribution", "Evidence"],
    [["Siddhanth Chauhan", "Requirements, schema, pipeline stages 1 to 16, scoring v2, user interface, authentication, QA fixes, CI fix, evaluation harness, validation and report (all nine commits)", "Git history above"],
     ["Mehak", "[ to be filled in by the member ]", "[ to be filled in ]"],
     ["Aditi Srivastava", "[ to be filled in by the member ]", "[ to be filled in ]"]],
    [0.22, 0.54, 0.24])

doc.multiBuild(S)
print("wrote", OUT)
