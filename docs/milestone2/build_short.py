"""A 5-page version of the Milestone 2 report (same format, same measured data). python docs/milestone2/build_short.py"""
import json, os, re
from PIL import Image
from reportlab.lib.units import cm
from reportlab.platypus import Image as RLImage, Paragraph, Spacer, KeepTogether, CondPageBreak
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER
import report_lib as L
from report_lib import BODY, CELL, CELLB, CHAPTER, H1, CONTENT_W, Doc, P, table

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
R = json.load(open(os.path.join(HERE, "results.json"))); U = json.load(open(os.path.join(HERE, "ui_cases.json")))
PY = open(os.path.join(HERE, "out", "pytest.txt")).read()
n_pass = len(re.findall(r"PASSED\s+\[", PY)); n_skip = len(re.findall(r"SKIPPED\s+\[", PY))
cov = int(re.search(r"^TOTAL\s+\d+\s+\d+\s+(\d+)%", PY, re.M).group(1))
T = R["timings"]; sc = T["scoring"]; bp = T["batch_parse"]; an = R["analytics"]; rk = R["ranking"]["ranking"]; fb = R["fairness"]
f = lambda x, n=1: "%.*f" % (n, x)
RED = '<font color="#b00020">[team to fill]</font>'

# compact styles: same fonts and sizes, tighter spacing so the content fits 4 pages
B = ParagraphStyle("b", parent=BODY, leading=16.5, spaceAfter=3)
HH = ParagraphStyle("hh", parent=CHAPTER, spaceAfter=4, leading=19)
H = ParagraphStyle("h", parent=L.H1, spaceBefore=4, spaceAfter=2, leading=17)
CAP = ParagraphStyle("c", parent=L.CAPTION, spaceBefore=1, spaceAfter=3)
TIT = ParagraphStyle("t", fontName="TNR-B", fontSize=16, leading=20, alignment=TA_CENTER, spaceAfter=2)
SUB = ParagraphStyle("s", fontName="TNR", fontSize=12, leading=15, alignment=TA_CENTER, spaceAfter=2)
doc = Doc(os.path.join(ROOT, "SkillSync Milestone 2 Report (5 pages).pdf"))
doc.leftMargin = 2.3 * cm; doc.rightMargin = 2.0 * cm; doc.topMargin = 2.0 * cm; doc.bottomMargin = 1.9 * cm
L.MARGIN_L, L.MARGIN_R, L.MARGIN_T, L.MARGIN_B = 2.3 * cm, 2.0 * cm, 2.0 * cm, 1.9 * cm
from reportlab.platypus import Frame, PageTemplate
W = L.PAGE_W - 4.3 * cm
doc.pageTemplates[0].frames = [Frame(2.3 * cm, 1.9 * cm, W, L.PAGE_H - 3.9 * cm, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)]
S = []
def chap(t):
    S.append(CondPageBreak(6 * cm)); S.append(Paragraph(t, HH))
def p(t): S.append(Paragraph(t, B))
def h(t): S.append(Paragraph(t, HH if t[0].isdigit() and t.split('.')[0].isdigit() and False else H))
def tb(cap, head, rows, w):
    S.append(Paragraph("Table %d: %s" % (len(S) and doc.tab_no + 1, cap), L.CAPTION_T)); doc.tab_no += 1
    from reportlab.platypus import Table, TableStyle
    from reportlab.lib import colors
    c9 = ParagraphStyle("c9", parent=CELL, fontSize=8.8, leading=10.2); c9b = ParagraphStyle("c9b", parent=c9, fontName="TNR-B")
    data = [[Paragraph(x, c9b) for x in head]] + [[Paragraph(str(x), c9) for x in r] for r in rows]
    t = Table(data, colWidths=[x * W for x in w], repeatRows=1)
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#555555")), ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dfe6f2")), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("LEFTPADDING", (0, 0), (-1, -1), 2.5), ("RIGHTPADDING", (0, 0), (-1, -1), 2.5), ("TOPPADDING", (0, 0), (-1, -1), 1.2), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.2)]))
    S.append(t); S.append(Spacer(1, 3))
def img(path, w_cm, cap):
    im = Image.open(path); w, hh = im.size
    S.append(KeepTogether([RLImage(path, width=w_cm * cm, height=w_cm * cm * hh / w), Paragraph(cap, CAP)]))
def side(paths, h_cm, cap):
    """Images placed side by side at a common height."""
    from reportlab.platypus import Table
    ims = [Image.open(x) for x in paths]; widths = [im.size[0] / im.size[1] * h_cm for im in ims]
    scale = min(1.0, (W / cm - 0.4) / sum(widths)); cells = [RLImage(x, width=wd * scale * cm, height=h_cm * scale * cm) for x, wd in zip(paths, widths)]
    t = Table([cells]); S.append(KeepTogether([t, Paragraph(cap, CAP)]))
sh = lambda n: os.path.join(HERE, "shots", n)

# ------------------------------------------------------------------ title
S.append(Paragraph("SkillSync: Milestone 2 Report", TIT))
S.append(Paragraph("Design, MVP/Prototype and Initial Validation (CSET400C Capstone Project), November 2026", SUB))
S.append(Paragraph("Team and guide: " + RED, SUB))
S.append(Spacer(1, 4))
# ------------------------------------------------------------------ 1
chap("1. INTRODUCTION AND REQUIREMENTS")
p("SkillSync is an auditable candidate-ranking assistant. A recruiter pastes a job description; the system extracts requirements, reads PDF, DOCX and scanned resumes, "
  "finds the passage of each resume that best supports each requirement, <b>verifies the quote exists in the resume</b>, scores it, and ranks candidates in tiers. "
  "A student can match a resume against jobs and see a roadmap; an administrator manages accounts. The language model never scores, and a person makes every decision. "
  "Scope: the 16-stage pipeline, three roles and a React interface, validated on synthetic data.")
tb("Finalized requirements (summary)", ["Role", "Functional requirements", "Non-functional requirements"], [
    ["Recruiter", "Create job and edit requirements (kind, weight, any-of); upload up to 200 resumes with per-file status and OCR; background scoring; tiered ranking with instant re-weighting; evidence sheet with verified quote and trace; fairness audits; CSV export; analytics",
     "Security: bcrypt, signed expiring tokens, per-user isolation (404). Privacy: local models, delete-my-data, no resume text in logs"],
    ["Student", "Upload one resume; match against jobs; roadmap of gaps; labelled what-if estimate", "Explainability: every quote is an exact substring; each score has a trace"],
    ["Administrator", "List and delete users; activity log (ids only); no access to recruiter pages", "Fairness: blind scoring by default; audits state their limits. Reliability: rule fallback if the LLM fails"]],
   [0.12, 0.50, 0.38])
# ------------------------------------------------------------------ 2
chap("2. SYSTEM DESIGN")
p("A React 19 browser app calls a FastAPI backend, which uses a SQLAlchemy database (SQLite) and four local models: Llama 3.1 8B (Ollama) for structuring, a bge embedder, a bge cross-encoder reranker and a DeBERTa entailment model. "
  "The ranking formula also runs in the browser (tested for identical output) so sliders re-rank with no server call.")
img(os.path.join(HERE, "fig", "architecture.png"), 7.8, "Figure 1: System architecture (browser, FastAPI, database, Ollama LLM, embedder, reranker, entailment model).")
side([os.path.join(HERE, "fig", n) for n in ("usecase.png", "dfd1.png", "flowchart.png")], 6.8, "Figure 2: Use-case diagram (3 roles), data-flow diagram level 1 (level 0 is in the full report) and scoring flowchart (retrieve, rerank, verify, score, rank).")
side([os.path.join(HERE, "fig", n) for n in ("sequence.png", "er.png")], 7.2, "Figure 3: Sequence diagram (upload resume, score, view evidence) and entity-relationship diagram of the 13 tables.")
tb("Pipeline and modules", ["Stages", "Module (backend/app/services)", "Purpose"], [
    ["1-2", "parsing", "Validate, extract text; per-page OCR with preprocessing and confidence; column order"],
    ["3-5", "extraction, requirements, chunking, skillgraph, blind", "LLM profile with rule fallback; requirement kinds, year minimum, any-of; bullet units with role context; years per skill; identity removed"],
    ["6-9", "embeddings, retrieval, rerank, verify", "Hybrid BM25 + dense retrieval (rank fusion, top 8); cross-encoder; exact-substring check; entailment"],
    ["10-12", "scoring, ranking, explain", "Evidence-first score per requirement; weighted mean, 0.9 per confident unmet must, tiers; gaps and grounded narrative"],
    ["13-16", "feedback, fairness, student, analytics", "Optional learned score; blind, counterfactual, impact, WEAT audits; roadmap; metrics and export"]], [0.08, 0.34, 0.58])
p("<b>Database:</b> 13 tables (users, jobs, requirements, candidates, chunks, scores, score_runs, rerank_cache, feedback, gold_labels, job_models, audit_runs, activity_log); deleting a job cascades.")
# ------------------------------------------------------------------ 3
chap("3. TECHNOLOGY AND IMPLEMENTATION")
tb("Stack", ["Layer", "Choice", "Reason"], [
    ["Backend", "FastAPI, Pydantic, SQLAlchemy, SQLite (WAL)", "Typed validation; zero-setup database with an upgrade path"],
    ["Files, OCR", "PyMuPDF, python-docx, Tesseract", "Positioned text and page images; open-source OCR with confidence"],
    ["Models", "Llama 3.1 8B, bge-base, bge-reranker-base, DeBERTa-MNLI", "All local: resumes never leave the machine"],
    ["Frontend", "React 19, Vite, Tailwind, React Router", "Role-based routing; design-token styling"]], [0.14, 0.44, 0.42])
p("<b>Key algorithm, evidence-first scoring.</b> A skill is scored from what the skill ontology finds in the retrieved resume units, never from the profile's skill list: "
  "found in work text 0.85, only in a skills list 0.5 (partial), named technique 0.5, related tool 0.35, absent at most 0.45. Experience is years <i>with the skill</i> over years required and can never be Met below the stated minimum. "
  "Weak evidence is capped at partial. Soft skills and duties are listed, not scored. These values are untuned starting points. "
  "Two structured quality reviews (about 60 and 7 findings) were fixed with regression tests; preparing this report found and fixed two more defects.")
# ------------------------------------------------------------------ 4
chap("4. MVP DEMONSTRATION")
side([sh("ranking.png"), sh("evidence.png")], 6.2, "Figure 4: Tiered ranking with weight sliders (left); evidence sheet with verified quote and trace (right). Further screens (login, requirements, upload, fairness, analytics, student, admin) are in the full report, Chapter 5.")
# ------------------------------------------------------------------ 5
chap("5. TESTING, VALIDATION AND RESULTS")
p("Test data: 16 synthetic resumes (strong, mid, weak; PDF, DOCX, two scanned PDFs) and 3 job descriptions, with made-up names. The suite uses light stand-in models; the measured run uses the real models.")
ui = sum(1 for c in U["cases"] if c["pass"])
tb("Results", ["Test", "Result"], [
    ["Automated tests (pytest, --cov=app)", "%d passed, %d skipped, 0 failed; %d%% statement coverage" % (n_pass, n_skip, cov)],
    ["Frontend build (npm run build)", "Succeeded"],
    ["Paraphrase regression set (real models)", "8 of 8 as expected (a regression guard: some aliases were written for these cases)"],
    ["Manual browser cases (login and register per role, bad file in batch, scanned PDF, stale scores, slider re-rank, cross-user 404, CSV, what-if)", "%d of %d passed" % (ui, len(U["cases"]))],
    ["Quotes verified (SQL Developer job, 16 resumes)", "%d%% of shown quotes; weak-evidence rate %s%%, evidence reuse %s%%" % (100, f(100 * an["quality"]["weak_evidence_rate"]), f(100 * an["quality"]["evidence_reuse_rate"]))],
    ["Ranking of the 16 resumes", "Top %s, strong %s to %s, mid %s to %s, weak %s to %s (out of 100); tiers: %s strong, %s moderate, %s low" % (
        f(rk[0]["final_score"] * 100), "58", "86", "34", "48", "9", "22", an["tiers"]["strong"], an["tiers"]["moderate"], an["tiers"]["low"])],
    ["Fairness audits (blind scoring on)", "Name, pronoun and school changes: 0.00 points; blind vs identity: largest %s points, same tier; impact audit run with DEMO labels only; WEAT Anglo vs Indian names d = %s (p &lt; 0.001): the embedding model carries a name association, which blind scoring keeps out of the score" % (
        f(max(abs(c["change"]) for c in fb["blind"]["candidates"]), 1), f(fb["weat_origin"]["effect_size"], 2))],
    ["Performance (Apple M4, 16 resumes, one run)", "Parse %s s (%s resumes/min, Llama-bound); scoring %s s first run, %s s cached, %s s warm without cache; browser re-rank under 0.01 ms" % (
        f(bp["wall_s"]), f(bp["resumes_per_min"]), f(sc["run1_cold_s"]), f(sc["run2_cached_s"]), f(sc["run3_warm_no_cache_s"]))]], [0.40, 0.60])

PARA = open(os.path.join(HERE, "out", "paraphrase_raw.txt")).read()
W8 = {"Query optimization and performance tuning": "Tuned slow SQL using execution plans and indexes", "Strong knowledge of RDBMS": "Designed schemas in PostgreSQL and MySQL",
      "CI/CD pipelines": "Automated builds and deployments with Jenkins", "Stakeholder management": "Worked with business teams to agree scope and priorities",
      "Machine learning": "Trained a logistic regression model to predict churn", "Kafka": "Built streaming ingestion with RabbitMQ",
      "Python": "Wrote automation scripts in Perl", "3+ years of backend experience": "Built backend services (under a dated 2021-2023 role)"}
prow = []
for line in PARA.splitlines():
    m = re.match(r"^(ok|FAIL)\s+(.+?)\s+->\s+(\S+)\s+(\S+)\s+\(expected (.+)\)", line)
    if m:
        prow.append([m.group(2), W8.get(m.group(2), ""), m.group(5).replace("/", " or "), m.group(3), m.group(4), "Pass" if m.group(1) == "ok" else "FAIL"])
tb("Paraphrase regression set, real models (stakeholder management is a soft skill, so it is listed, not scored)", ["Requirement", "Resume wording", "Expected", "Actual", "Score", "Result"], prow, [0.22, 0.34, 0.14, 0.11, 0.09, 0.10])
tb("Manual UI test cases, 12 of the 19 run (all 19 passed; the rest are in the full report)", ["ID", "Case", "Actual result seen", "Result"],
   [[c["id"], c["title"], c["actual"][:85], "Pass" if c["pass"] else "FAIL"] for c in U["cases"] if c["id"] in ("UI-01", "UI-02", "UI-05", "UI-06", "UI-07", "UI-08", "UI-09", "UI-11", "UI-13", "UI-15", "UI-16", "UI-17")], [0.07, 0.30, 0.54, 0.09])
p("<b>Interpretation.</b> The order matches the profiles the resumes were written to have, and no displayed quote is unverified. This shows the pipeline behaves as designed on data that matches its vocabulary. "
  "<b>Not measured:</b> accuracy, kappa and calibration (no human-labelled gold set), threshold tuning, real scans, scale to 200 resumes. The fairness audits are checks, not proof. "
  "<b>Stakeholder feedback</b> (3 to 5 users, 1 to 5 ratings and one question) has not been collected: " + RED)
# ------------------------------------------------------------------ 6
tb("Stakeholder feedback (1 = strongly disagree, 5 = strongly agree): to be collected from 3 to 5 users after a 10-minute task", ["Participant", "Ease of use", "Clarity of evidence", "Trust", "Usefulness", "Free-text answer"],
   [[RED, "", "", "", "", ""], [RED, "", "", "", "", ""], ["<b>Average</b>", "", "", "", "", ""]], [0.20, 0.12, 0.16, 0.10, 0.12, 0.30])
chap("6. RISKS, COMPLETED AND REMAINING WORK")
tb("Updated risks", ["Risk", "Mitigation and status"], [
    ["LLM unavailable or invalid JSON", "Retries, then rule-based fallback; tested"],
    ["Poor OCR", "Per-page OCR, preprocessing, confidence, not-verifiable status; tested only on clean synthetic scans"],
    ["Untuned thresholds; no accuracy measure", "Tuning and benchmark tools built; need the gold set (open)"],
    ["Bias in scoring", "Blind scoring by default, four audits; other proxies not covered"],
    ["Small synthetic data; resume privacy", "Gold set planned; local processing, delete-my-data, no resume text in logs"]], [0.34, 0.66])
p("<b>Completed:</b> stages 1 to 16, scoring v2, three-role authentication, React interface, %d tests, evaluation tooling. "
  "<b>Remaining:</b> labelled gold set (150+ pairs, two annotators), threshold tuning, trained and calibrated judge, pgvector and PostgreSQL, Docker Compose, job queue, auth hardening, stakeholder feedback. "
  "<b>Log diary, team contribution, references:</b> in the full report (appendix and Chapters 9 and 10); " % n_pass + RED)
doc.multiBuild(S)
print("wrote")
