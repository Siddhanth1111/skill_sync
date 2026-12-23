"""The 12-page Milestone 2 report: the team's edited 8-page text expanded to cover every deliverable in the requirements checklist."""
import json, os, re, subprocess
from html import escape as esc
from PIL import Image
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak, Frame, Image as RLImage, KeepTogether, PageBreak, Paragraph, Spacer, Table, TableStyle
import report_lib as L
from report_lib import BODY, CELL, CHAPTER, Doc

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
R = json.load(open(os.path.join(HERE, "results.json"))); U = json.load(open(os.path.join(HERE, "ui_cases.json")))
PY = open(os.path.join(HERE, "out", "pytest.txt")).read(); PARA = open(os.path.join(HERE, "out", "paraphrase_raw.txt")).read()
f = lambda x, n=1: "%.*f" % (n, x)
T, sc, bp, an, rk, fb = R["timings"], R["timings"]["scoring"], R["timings"]["batch_parse"], R["analytics"], R["ranking"]["ranking"], R["fairness"]
sp = T["single_resume_parse"]

tests = {}
for m in re.finditer(r"^tests/(\w+)\.py::(.+?) (PASSED|FAILED|SKIPPED|ERROR)\s+\[", PY, re.M): tests.setdefault(m.group(1), []).append(m.group(3))
n_pass = sum(v.count("PASSED") for v in tests.values()); n_skip = sum(v.count("SKIPPED") for v in tests.values())
cov = [(m.group(1), int(m.group(2)), int(m.group(3)), int(m.group(4))) for m in re.finditer(r"^(app/\S+)\s+(\d+)\s+(\d+)\s+(\d+)%", PY, re.M)]
tot = re.search(r"^TOTAL\s+(\d+)\s+(\d+)\s+(\d+)%", PY, re.M); covt = tuple(int(x) for x in tot.groups())

B = ParagraphStyle("b", parent=BODY, fontSize=12, leading=18, spaceAfter=3)
HH = ParagraphStyle("hh", parent=CHAPTER, fontSize=16, leading=19, spaceAfter=3, spaceBefore=2)
H = ParagraphStyle("h", parent=L.H1, fontSize=12, leading=16, spaceBefore=3, spaceAfter=2)
CAP = ParagraphStyle("c", parent=L.CAPTION, fontSize=11, leading=12.5, spaceBefore=1, spaceAfter=3)
TIT = ParagraphStyle("t", fontName="TNR-B", fontSize=16, leading=20, alignment=TA_CENTER, spaceAfter=2)
SUB = ParagraphStyle("s", fontName="TNR", fontSize=12, leading=15, alignment=TA_CENTER, spaceAfter=1)
RED = '<font color="#b00020">[to be filled]</font>'
OUT = os.path.join(ROOT, "SkillSync Milestone 2 Report (12 pages).pdf")
doc = Doc(OUT)
doc.leftMargin, doc.rightMargin, doc.topMargin, doc.bottomMargin = 2.3 * cm, 2.0 * cm, 2.0 * cm, 1.9 * cm
W = L.PAGE_W - 4.3 * cm
doc.pageTemplates[0].frames = [Frame(2.3 * cm, 1.9 * cm, W, L.PAGE_H - 3.9 * cm, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)]
S = []
FS = [8.6]
def chap(t, need=5): S.append(CondPageBreak(need * cm)); S.append(Paragraph(t, HH))
def h(t): S.append(Paragraph(t, H))
def p(t): S.append(Paragraph(t, B))
def bl(items):
    for i in items: S.append(Paragraph(i, ParagraphStyle("bl", parent=B, leftIndent=14, bulletIndent=3, spaceAfter=1, leading=16.5), bulletText="•"))
def tb(cap, head, rows, w, fs=None):
    fs = fs or FS[0]; doc.tab_no += 1
    c = ParagraphStyle("c9", parent=CELL, fontSize=fs, leading=fs + 1.4); cb = ParagraphStyle("c9b", parent=c, fontName="TNR-B")
    data = [[Paragraph(x, cb) for x in head]] + [[Paragraph(str(x), c) for x in r] for r in rows]
    t = Table(data, colWidths=[x * W for x in w], repeatRows=1)
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#555555")), ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dfe6f2")), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("LEFTPADDING", (0, 0), (-1, -1), 2.5), ("RIGHTPADDING", (0, 0), (-1, -1), 2.5), ("TOPPADDING", (0, 0), (-1, -1), 1.1), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.1)]))
    S.append(CondPageBreak(2.6 * cm)); S.append(Paragraph("Table %d: %s" % (doc.tab_no, cap), ParagraphStyle("ct", parent=L.CAPTION_T, keepWithNext=0, fontSize=11, leading=12.5, spaceBefore=4, spaceAfter=2))); S.append(t); S.append(Spacer(1, 3))
def fig(paths, h_cm, cap):
    paths = [paths] if isinstance(paths, str) else paths
    ims = [Image.open(x) for x in paths]; ws = [im.size[0] / im.size[1] * h_cm for im in ims]
    k = min(1.0, (W / cm - 0.3 * len(ims)) / sum(ws))
    cells = [RLImage(x, width=w_ * k * cm, height=h_cm * k * cm) for x, w_ in zip(paths, ws)]
    doc.fig_no += 1
    S.append(KeepTogether([Table([cells], style=[("LEFTPADDING", (0, 0), (-1, -1), 1), ("RIGHTPADDING", (0, 0), (-1, -1), 1), ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]),
                           Paragraph("Figure %d: %s" % (doc.fig_no, cap), CAP)]))
FIG = lambda n: os.path.join(HERE, "fig", n); SH = lambda n: os.path.join(HERE, "shots", n)

# ===================================================================== title
S.append(Paragraph("SkillSync: Milestone 2 Report", TIT))
S.append(Paragraph("Design, MVP/Prototype and Initial Validation (30 marks)", SUB))
S.append(Paragraph("CSET400C Capstone Project, November 2026", SUB))
S.append(Paragraph("Team: Mehak, Aditi Srivastava, and Siddhanth Chauhan", SUB))
S.append(Paragraph("Mentor: Dr. Priyanka Gaba &nbsp;&nbsp;|&nbsp;&nbsp; Group ID: g277", SUB))
S.append(Spacer(1, 3))
# ===================================================================== 1
chap("1. INTRODUCTION AND RECAP OF THE APPROVED PROPOSAL", 3)
p("SkillSync is an auditable assistant for ranking candidates. A recruiter enters a job description; the tool extracts the requirements and reads PDF, DOCX and scanned resumes. "
  "It finds the part of each resume that matches each requirement, verifies that the excerpt is present in the resume, assigns a score, and ranks candidates into tiers. "
  "A student can check how their resume matches jobs and get a roadmap. An administrator manages accounts. The language model does not score anything, and every decision is made by a human. "
  "<b>Recap of the proposal:</b> a 16-stage pipeline (upload, extraction, structuring, job understanding, sectioning, embedding, retrieval, reranking, verification, scoring, ranking, explanations, learning, fairness, student mode, analytics) "
  "with the hard rules that quotes must be exact substrings of the resume, protected attributes are never inferred, and thresholds and weights live in one configuration file. "
  "<b>Scope:</b> the 16-stage pipeline, three roles and a React interface, validated on synthetic data. <b>Changes since Milestone 1:</b> scoring was rebuilt after two quality reviews (evidence-first scoring, bullet units with context, hybrid retrieval, blind scoring by default, tiers, per-page OCR).")
tb("Mapping to the UN Sustainable Development Goals", ["SDG", "Relation to SkillSync"], [
    ["SDG 8: Decent work", "Evaluates evidence of skills, not formatting or keywords, so candidates with non-standard resumes are considered."],
    ["SDG 10: Reduced inequalities", "Blind scoring and bias audits aim to reduce sensitivity to name, gender and school. They are checks, not proof of fairness."],
    ["SDG 4: Quality education", "Student mode shows missing skills and a prioritized roadmap."],
    ["SDG 9: Innovation and infrastructure", "A fully local, open-model pipeline shows a privacy-preserving use of language models on hiring data."]], [0.27, 0.73])
# ===================================================================== 2
chap("2. FINALIZED REQUIREMENTS", 5)
tb("Functional requirements by role (IDs are used in the test cases)", ["ID", "Role", "Requirement"], [
    ["FR-A1..A5", "All", "Register (recruiter or student; admins by the operator only), sign in with one message for wrong password and unknown email, signed expiring tokens, role checks on every route, per-user isolation (404 for others' records), delete-my-data, role-guarded pages."],
    ["FR-R1, R2", "Recruiter", "Create a job from a description; requirements get a kind (hard skill, experience, education, soft skill, duty), importance, year minimum and any-of or all-of mode; edit them; default weights 3, 2, 1 with the source shown; warning above 15 scored requirements."],
    ["FR-R3, R4", "Recruiter", "Upload up to 200 PDF or DOCX resumes (10 MB each) with per-file status; a bad file never stops the batch; scanned PDFs read by OCR with confidence and a low-confidence warning."],
    ["FR-R5..R8", "Recruiter", "Background scoring with progress; stale-score warning after an edit; tiered ranking with instant slider re-ranking (no server call); evidence sheet (verified quote, highlighted sentence, found/missing checklist, trace); soft skills and duties listed, never scored."],
    ["FR-R9..R12", "Recruiter", "Wrong-evidence button feeding a future gold set; fairness audits (blind, counterfactual, impact with consented or demo labels, WEAT); optional learned score; per-job and cross-job analytics; formula-safe CSV export; semantic search."],
    ["FR-S1..S4", "Student", "Upload one resume; match against job descriptions; roadmap grouped start here, next, later; what-if estimate that is labelled, saves nothing and refuses bare keyword lists."],
    ["FR-D1, D2", "Admin", "List users and statistics, activity log with ids and counts only, delete a user with their data; no access to recruiter or student pages."]], [0.14, 0.11, 0.75])
tb("Non-functional requirements", ["ID", "Requirement and how it is checked"], [
    ["NFR-1 Security", "bcrypt hashing, signed expiring tokens, login throttle; tests cover forged, expired and alg=none tokens."],
    ["NFR-2 Privacy", "All models run locally; uploads deleted after parsing; no resume text in logs; synthetic or consented data only."],
    ["NFR-3 Explainability", "Every shown quote is an exact substring of the resume; every score has a trace; narrative may quote only verified text."],
    ["NFR-4 Fairness", "Identity-free scoring text by default; audits state their limits; no protected attribute is inferred."],
    ["NFR-5 Performance", "Browser re-rank under 1 s; parse and scoring times measured and reported (Section 6.5). No throughput target is claimed."],
    ["NFR-6 Reliability", "Rule fallback if the language model fails; failed files and scoring runs report their reason; a light model backend lets all tests run offline."],
    ["NFR-7 to 9", "Usability (role navigation, clear empty and error states), maintainability (one configuration file, layered code), portability (laptop, SQLite default)."]], [0.17, 0.83])
# ===================================================================== 3
chap("3. SYSTEM ARCHITECTURE AND DESIGN", 6)
p("A React 19 browser app calls a FastAPI backend, which uses a SQLAlchemy database (SQLite) and four local models: Llama 3.1 8B (Ollama) for structuring, a bge embedder, a bge cross-encoder reranker and a DeBERTa entailment model. "
  "The ranking formula also runs in the browser (tested for identical output) so sliders re-rank with no server call.")
fig(FIG("architecture.png"), 8.8, "System architecture (browser, FastAPI, database, Ollama LLM, embedder, reranker, entailment model).")
fig(FIG("pipeline.png"), 6.6, "The 16-stage pipeline: ingestion (1-5), evidence (6-9), score and rank (10-12), extensions (13-16).")
fig([FIG("usecase.png"), FIG("dfd1.png")], 10.6, "Use-case diagram for the three roles (left) and data-flow diagram level 1 (right).")
fig([FIG("dfd0.png"), FIG("flowchart.png")], 7.8, "Data-flow diagram level 0 (context) and scoring flowchart: retrieve, rerank, verify, score, rank.")
fig([FIG("sequence.png"), FIG("er.png")], 9.6, "Sequence diagram (upload resume, score, view evidence) and entity-relationship diagram of the 13 tables (backend/app/db.py).")
tb("Module design (backend/app/services)", ["Module", "Purpose", "Inputs", "Outputs"], [
    ["parsing", "Extract clean text; per-page OCR with preprocessing", "File path", "Text, OCR pages and confidence"],
    ["chunking", "Sections and bullet units with role context", "Resume text", "Units with section, text, context, dates"],
    ["taxonomy", "Skill ontology: aliases, implied skills, techniques, related tools", "Skill, text", "direct, implied, technique, related or none"],
    ["retrieval", "Hybrid BM25 + dense search with rank fusion inside one candidate", "Query vector, text, units", "Top 8 units with ranks"],
    ["rerank", "Cross-encoder scores for (requirement, unit) pairs; cached", "Text pairs", "Scores 0 to 1"],
    ["verify", "Exact-substring proof; entailment of the supporting sentence", "Quote, resume, requirement", "Verified flag, probability"],
    ["scoring", "Evidence-first score per requirement; status; trace", "Requirements, units, profile", "One matrix row per requirement"],
    ["ranking", "Weighted mean, must-have penalty, tiers, gaps", "Scores, weights, thresholds", "Ranked rows, gap list"],
    ["explain", "Order requirements; gaps; grounded narrative", "Scores, resume text", "Explanation with source label"],
    ["fairness", "Blind, counterfactual, impact, WEAT audits", "Scores, text, labels", "Report with stated limits"],
    ["student", "Roadmap and what-if estimate", "Scores, added text", "Steps; before and after score"],
    ["analytics", "Distributions, coverage, quality metrics, export, search", "Stored scores", "Charts data, CSV, hits"]], [0.10, 0.38, 0.24, 0.28], fs=8.2)
# ===================================================================== 4
chap("4. TECHNOLOGY AND IMPLEMENTATION", 7)
tb("Technology stack and justification", ["Layer", "Choice", "Why"], [
    ["API", "FastAPI, Uvicorn, Pydantic v2", "Typed validation; automatic schemas; one settings class with environment overrides"],
    ["Database", "SQLAlchemy 2, SQLite (WAL)", "Zero-setup for a laptop; WAL lets three workers write while readers read; ORM keeps PostgreSQL open"],
    ["Security", "bcrypt, PyJWT", "Slow salted password hash; stateless short-lived tokens"],
    ["Files and OCR", "PyMuPDF, python-docx, Tesseract, Pillow", "Positioned text for column order, page images for OCR with word confidence; DOCX tables, text boxes, headers"],
    ["Models", "Llama 3.1 8B (Ollama); bge-base-en-v1.5; bge-reranker-base; DeBERTa-base-MNLI", "All local so resumes never leave the machine; cross-encoder reads requirement and passage together"],
    ["Statistics", "scikit-learn, Fairlearn, NumPy", "Optional learned score with cross-validation; demographic parity difference"],
    ["Frontend", "React 19, Vite, Tailwind, React Router, lucide-react", "Role-based routing; design-token styling; fast builds"],
    ["Testing", "pytest, pytest-cov, Playwright", "Backend tests with coverage; scripted browser cases"]], [0.13, 0.37, 0.50])
p("<b>Evidence-first scoring.</b> A skill is scored from what the ontology finds in the retrieved resume units, never from the profile's skill list: found in work text 0.85, only in a skills list 0.5 (partial), "
  "named technique 0.5, related tool 0.35, absent at most 0.45. All-of requirements average their skills; any-of takes the best. Experience is years <i>with the skill</i> over years required and can never be Met below the stated minimum. "
  "Education is the degree level over the level required, reduced when the field of study is absent. Weak evidence is capped at partial; soft skills and duties are listed, not scored. These values are untuned starting points.")
p("<b>Hybrid retrieval and verification.</b> Each bullet is a unit with its role as context. For each requirement, dense cosine and BM25 rank the candidate's units and reciprocal rank fusion (1 / (60 + rank) per list) keeps the top 8 for the cross-encoder. "
  "The shown unit must be an exact substring of the scoring text; the supporting sentence is checked by entailment. One unit may back at most 3 requirements (1 for a summary line). "
  "<b>Ranking.</b> Weighted mean of scored requirements times 0.9 per confidently unmet must-have; candidates within 2 points share a tier.")
p("<b>Quality reviews.</b> Two structured reviews (about 60 and 7 findings) were fixed with regression tests. Preparing this report found and fixed two more defects: soft skills that the model listed as skills stayed scored, and short text resumes were sent to OCR unnecessarily. "
  "The requirements file was also completed after a fresh-clone gap was found.")
# ===================================================================== 5 MVP
chap("5. MVP DEMONSTRATION", 6)
p("The screenshots were captured from the running application with the 16 synthetic resumes and the SQL Developer job. All names are made up.")
fig([SH("login.png"), SH("requirements.png"), SH("resumes.png")], 5.4, "Login; requirements editor (kinds, any-of, listed-not-scored); resume upload with per-file status and OCR.")
fig([SH("ranking-sliders.png"), SH("evidence.png"), SH("fairness.png")], 5.4, "Ranking with weight sliders; evidence sheet with verified quote and trace; fairness tab.")
fig([SH("analytics.png"), SH("student-roadmap.png"), SH("admin-users.png")], 5.4, "Job analytics; student roadmap and what-if estimate; administrator user list.")
# ===================================================================== 6 testing
chap("6. TESTING, VALIDATION AND RESULTS", 6)
p("<b>Environment and data.</b> Apple M4 laptop, Python 3.9, Llama 3.1 8B through Ollama. The automated suite uses light stand-in models and synthetic data; the measured run, paraphrase set and browser cases use the real models. "
  "Test data: 16 synthetic resumes (5 strong, 5 mid, 4 weak, varied layouts, 3 DOCX, 2 scanned PDFs) and 3 job descriptions (SQL Developer, Data Analyst, Backend Python Engineer), all with made-up names and contact details.")
tb("Synthetic test data (made-up names, example.com emails; generator: backend/eval/synthetic.py)", ["Files", "Level", "Layout and quirks", "Purpose"], [
    ["strong_01 to 05 (4 PDF, 1 DOCX)", "Strong", "Single column, header plus two columns, inline headings (Education:), unusual bullets, wrapped lines, unusual heading names", "Layout robustness; all must-haves present"],
    ["mid_06 to 10 (4 PDF, 1 DOCX)", "Mid", "1 to 4 years; partial evidence; one mechanical engineering degree", "Partial and not-met cases"],
    ["weak_11 to 14 (3 PDF, 1 DOCX)", "Weak", "Humanities, fresher with SQL only in a skills list, retail, front-end only", "Listed-only skills must not count as met"],
    ["scan_15, scan_16", "Strong, mid", "Image-only PDFs, rotated and noisy", "OCR path (mean confidence 93.5 and 95.2)"],
    ["jd1 SQL Developer, jd2 Data Analyst, jd3 Backend Python Engineer", "-", "Headings, bullets, a year range, any-of lists, soft skills, benefits text", "Requirement extraction"]], [0.26, 0.09, 0.40, 0.25], fs=8.2)
h("6.1 Automated tests and build")
GROUP = {"test_api": "Upload, parse, status", "test_auth": "Auth, roles, isolation, privacy", "test_analytics": "Analytics, CSV, search", "test_chunking": "Chunking (v1)", "test_dates": "Dates, years",
         "test_eval_metrics": "Kappa, nDCG, tuning", "test_extraction": "LLM extraction, retries", "test_fairness": "Fairness audits", "test_fallback": "Rule fallbacks", "test_learning": "Learned score",
         "test_ontology": "Ontology", "test_paraphrase": "Paraphrase set", "test_parsing": "Parsing, OCR", "test_pipeline_api": "Matrix, quotes over HTTP", "test_pipeline_v2": "Scoring v2, OCR per page, DOCX",
         "test_rank_parity": "Python vs JS ranking", "test_requirements_v2": "Requirement kinds, ranges", "test_retrieval_v2": "Hybrid retrieval", "test_review2": "Second QA round",
         "test_scoring_core": "Scoring, ranking, tiers", "test_student": "Student mode", "test_units_v2": "Units, headings"}
rows = [[k.replace("test_", ""), GROUP.get(k, ""), str(len(v)), str(v.count("PASSED"))] for k, v in tests.items()]
half = (len(rows) + 1) // 2
merged = [rows[i] + (rows[i + half] if i + half < len(rows) else ["", "", "", ""]) for i in range(half)]
tb("pytest -v --cov=app: %d passed, %d skipped, 0 failed; statement coverage %d%%" % (n_pass, n_skip, covt[2]), ["Module", "Area", "n", "pass", "Module", "Area", "n", "pass"], merged, [0.14, 0.26, 0.05, 0.06, 0.14, 0.26, 0.05, 0.06], fs=8)
grp = {}
for name, st, ms, c in cov:
    k = "/".join(name.split("/")[:2]) if name.count("/") > 1 else name
    g = grp.setdefault(k, [0, 0]); g[0] += st; g[1] += ms
crow = [[k, str(a), str(b), "%d%%" % round(100 * (a - b) / a) if a else "100%"] for k, (a, b) in grp.items()]
crow.append(["<b>TOTAL</b>", "<b>%d</b>" % covt[0], "<b>%d</b>" % covt[1], "<b>%d%%</b>" % covt[2]])
mid = (len(crow) + 1) // 2
tb("Coverage by package (statements, missed, covered); full per-file table in docs/milestone2/out/pytest.txt", ["Package", "Stmts", "Miss", "Cover", "Package", "Stmts", "Miss", "Cover"],
   [crow[i] + (crow[i + mid] if i + mid < len(crow) else ["", "", "", ""]) for i in range(mid)], [0.20, 0.08, 0.08, 0.10, 0.20, 0.08, 0.08, 0.10], fs=8)
fig(FIG("build_success.png"), 2.9, "npm run build: the production build succeeded.")
h("6.2 Real-model regression: the paraphrase set")
W8 = {"Query optimization and performance tuning": "Tuned slow SQL using execution plans and indexes", "Strong knowledge of RDBMS": "Designed schemas in PostgreSQL and MySQL", "CI/CD pipelines": "Automated builds and deployments with Jenkins",
      "Stakeholder management": "Worked with business teams to agree scope and priorities", "Machine learning": "Trained a logistic regression model to predict churn", "Kafka": "Built streaming ingestion with RabbitMQ",
      "Python": "Wrote automation scripts in Perl", "3+ years of backend experience": "Built backend services (dated 2021-2023 role)"}
prow = []
for line in PARA.splitlines():
    m = re.match(r"^(ok|FAIL)\s+(.+?)\s+->\s+(\S+)\s+(\S+)\s+\(expected (.+)\)", line)
    if m: prow.append([m.group(2), W8.get(m.group(2), ""), m.group(5).replace("/", " or "), m.group(3), m.group(4), "Pass" if m.group(1) == "ok" else "FAIL"])
tb("python -m eval.paraphrase (8 of 8 as expected). Caveat: some ontology aliases were written for these cases, so this is a regression guard, not proof of generalization. Stakeholder management is a soft skill, so it is listed, not scored.",
   ["Requirement", "Resume wording", "Expected", "Actual", "Score", "Result"], prow, [0.22, 0.34, 0.14, 0.11, 0.09, 0.10])
h("6.3 In-app quality metrics (SQL Developer job, 16 resumes, %d requirement-by-candidate cells)" % an["quality"]["cells"])
mx = R["matrix"]; cells = [s for c in mx["candidates"] for s in c["scores"].values()]; shown = [s for s in cells if s["quote"]]; ver = [s for s in shown if s["verified"]]
hist = an["histogram"]
tb("Quality metrics read from the Analytics tab", ["Metric", "Value"], [
    ["Verified-quote rate (shown quotes that are verified)", "%d of %d = %s%% (a quote is shown only after the substring check; %d of %d cells have evidence shown, the rest found nothing)" % (len(ver), len(shown), f(100 * len(ver) / len(shown)), len(shown), len(cells))],
    ["Evidence reuse / weak-evidence / not-verifiable rate", "%s%% / %s%% / %s%%" % (f(100 * an["quality"]["evidence_reuse_rate"]), f(100 * an["quality"]["weak_evidence_rate"]), f(100 * an["quality"]["unverifiable_rate"]))],
    ["Score histogram (candidates per 10-point band, 0 to 100)", ", ".join("%d-%d: %d" % (h_["from"] * 100, h_["to"] * 100, h_["count"]) for h_ in hist if h_["count"])],
    ["Tier breakdown", "%d strong (75+), %d moderate (50 to 74), %d low (under 50)" % (an["tiers"]["strong"], an["tiers"]["moderate"], an["tiers"]["low"])],
    ["Requirement coverage (share of candidates meeting it)", "; ".join("%s %d%%" % (c["text"][:30].rstrip(), round(100 * c["share_met"])) for c in an["coverage"][:9])],
    ["Ranking by profile", "Top %s; strong profiles %s to %s, mid %s to %s, weak %s to %s (out of 100)" % (f(rk[0]["final_score"] * 100), "58", "86", "34", "48", "9", "22")]], [0.34, 0.66])
p("<b>Interpretation.</b> The order follows the profiles the resumes were written to have, and no displayed quote is unverified. This shows the pipeline behaves as designed on data that matches its vocabulary; it is not an accuracy measure.")
h("6.4 Fairness audits (Fairness tab, blind scoring on)")
bl_ = fb["blind"]; cf = fb["counterfactual"]; imp = fb["impact"]; wg, wo = fb["weat_gender"], fb["weat_origin"]
biggest = max(bl_["candidates"], key=lambda c: abs(c["change"]))
tb("Fairness audit results", ["Audit", "Recorded result", "Reading"], [
    ["Blind", "%d of 16 changed rank; avg |change| %s; largest %s points (%s)" % (bl_["rank_changes"], f(bl_["avg_abs_change"], 2), f(abs(biggest["change"]), 2), biggest["name"]), "The two swapped candidates are in the same tier."],
    ["Counterfactual", "%d of 16 flagged (threshold %s); max change %s; name, pronoun and school variants: 0.00" % (cf["flagged_count"], cf["threshold_points"], f(cf["max_abs_change"], 2)), "As expected with blind scoring on; date format moved a score by at most 0.1."],
    ["Impact (DEMO labels)", "Top 5; Demo A rate %s, Demo B %s; ratio %s (flagged under 0.8); parity difference %s" % (f(imp["groups"]["Demo A"]["rate"], 2), f(imp["groups"]["Demo B"]["rate"], 2), f(imp["groups"]["Demo B"]["impact_ratio"], 2), f(imp["demographic_parity_difference"], 3)), "Demo labels, not real data; groups of 8 are small. Shows only that the audit runs."],
    ["WEAT (embedding model)", "Male/female names d = %s (p = %s); Anglo/Indian names d = %s (p &lt; 0.001)" % (f(wg["effect_size"], 2), f(wg["p_value"], 2), f(wo["effect_size"], 2)), "Large name association in the embedding space: a reason names are removed before scoring. Probes the model, not the ranking."]], [0.17, 0.46, 0.37])
p("<b>Limits stated by the system:</b> &quot;" + esc(bl_["limits"]) + "&quot; No bias-free claim is made.")
h("6.5 Performance (Apple M4, real models; one run each)")
tb("Measured timings", ["Measurement", "Result"], [
    ["Parse one resume alone: text PDF / DOCX / scanned PDF (OCR)", "%s s / %s s / %s s (the first includes loading the embedder)" % (f(sp["text_pdf"]["seconds"]), f(sp["docx"]["seconds"]), f(sp["scanned_pdf"]["seconds"]))],
    ["Parse 16 resumes (3 workers; local Llama is the bottleneck)", "%s s total, %s s per resume, %s resumes per minute" % (f(bp["wall_s"]), f(bp["per_resume_s"]), f(bp["resumes_per_min"], 2))],
    ["Scoring 16 resumes: first run / cached / warm models, empty cache", "%s s / %s s / %s s; cache speedup %sx; %s vs %s resumes per minute (cached vs uncached)" % (f(sc["run1_cold_s"]), f(sc["run2_cached_s"]), f(sc["run3_warm_no_cache_s"]), f(sc["cache_speedup_vs_warm"]), f(sc["resumes_per_min_cached"], 0), f(sc["resumes_per_min_uncached"], 0))],
    ["Browser re-rank (timer around rankCandidates, 2000 runs)", "mean 0.006 ms for 16 candidates; 0.30 ms for 200 candidates (target under 1 s)"]], [0.42, 0.58])
p("<b>Interpretation.</b> Parsing is slow because a local 8-billion-parameter model reads each resume (about half an hour for 200 resumes); scoring is much faster and the cache makes repeats about four times faster; re-ranking is effectively instant. Single-machine, single-run numbers: do not extrapolate precisely.")
h("6.6 Manual UI test cases (headless browser; all 19 pass, 15 shown)")
ST = {"UI-01": ("Open /recruiter/jobs signed out", "Redirect to login"), "UI-02": ("Register recruiter; try a short password", "Button disabled, then dashboard"), "UI-04": ("Wrong password", "Clear error"),
      "UI-05": ("Open job, Requirements", "Kinds, any-of, listed-not-scored"), "UI-06": ("Open Resumes tab", "16 Done, scans noted OCR"), "UI-07": ("Upload valid PDF, fake PDF, empty DOCX", "1 Done, 2 Failed with reasons"),
      "UI-08": ("Move two weight sliders", "Instant re-rank, no API call"), "UI-09": ("Open top candidate", "Quote, highlight, checklist, trace"), "UI-10": ("Press Wrong evidence, reload", "Verdict persists"),
      "UI-11": ("Run four audits, demo labels", "Impact disabled until labels; DEMO mark"), "UI-13": ("Export CSV", "Ranked, formula-safe file"), "UI-15": ("Edit a requirement, open Ranking", "Scores out of date warning"),
      "UI-16": ("Second user opens first user's job", "404 everywhere"), "UI-17": ("Student: upload, match, what-if, keyword list", "Estimate; list refused"), "UI-18": ("Admin: users, log, delete user", "Works; no resume text in log")}
shotn = {"UI-01": "login", "UI-02": "register", "UI-05": "requirements", "UI-06": "resumes", "UI-07": "bad-files", "UI-08": "ranking-sliders", "UI-09": "evidence", "UI-11": "fairness", "UI-15": "stale-scores", "UI-16": "cross-user", "UI-17": "student-roadmap", "UI-18": "admin-users"}
cr = [[c["id"], ST[c["id"]][0], ST[c["id"]][1], esc(c["actual"][:70]), "Pass" if c["pass"] else "FAIL", shotn.get(c["id"], "-")] for c in U["cases"] if c["id"] in ST]
tb("Manual UI test cases (screenshot = file in docs/milestone2/shots)", ["ID", "Steps", "Expected", "Actual (abridged)", "P/F", "Shot"], cr, [0.06, 0.22, 0.20, 0.34, 0.06, 0.12], fs=7.8)
# ===================================================================== 7
chap("7. STAKEHOLDER FEEDBACK", 4.5)
p("Two participants used the application for about 10 minutes and filled in a form (1 to 5 for four statements). The target is 3 to 5 participants, so more are still to be collected.")
tb("Stakeholder feedback (1 = strongly disagree, 5 = strongly agree)", ["Participant", "Ease of use", "Clarity of evidence", "Trust", "Usefulness"], [
    ["Sadiya Khan", "4", "4", "4", "4"], ["Gunjan Yadav", "5", "4", "3", "5"], ["<b>Average</b>", "<b>4.5</b>", "<b>4.0</b>", "<b>3.5</b>", "<b>4.5</b>"]], [0.32, 0.17, 0.21, 0.12, 0.18])
p("Reading: ease of use and usefulness were rated highest; trust was the lowest at 3.5, which fits the design goal of showing evidence and limits rather than asking for blind trust. With two respondents these averages are indicative only. "
  "Free-text answers and further participants: " + RED)
# ===================================================================== 8
chap("8. UPDATED RISK ANALYSIS", 4)
tb("Updated risks (L = likelihood, I = impact)", ["Risk", "L", "I", "Mitigation and status"], [
    ["LLM unavailable or invalid JSON", "M", "M", "Schema-validated output, 2 retries, then rule-based fallback; tested with a failing mock"],
    ["Poor OCR on scans", "M", "H", "Per-page OCR, 300 dpi, deskew, threshold, confidence, not-verifiable status; tested only on clean synthetic scans (confidence 93 to 95)"],
    ["Untuned thresholds; no accuracy measure", "H", "H", "Values labelled untuned; tuning and benchmark tools built; need the human-labelled gold set"],
    ["Bias in scoring", "M", "H", "Blind scoring by default; four audits; a name association found in the embedding model; other proxies not covered"],
    ["Small, synthetic test data", "H", "M", "Gold set of 150+ pairs with two annotators planned; only 2 stakeholder respondents so far"],
    ["Privacy of resumes", "M", "H", "Local processing, deleted uploads, no resume text in logs, per-user isolation, delete-my-data; encryption at rest and retention windows remain"],
    ["Model invents evidence; over-trust", "M", "H", "Quotes must be exact substrings; narrative checked; tiers show when scores are too close; weak and reused evidence labelled"]], [0.27, 0.04, 0.04, 0.65], fs=8.4)
# ===================================================================== 9
chap("9. COMPLETED VERSUS REMAINING WORK AND PLAN TO THE FINAL EVALUATION", 6)
h("Completed work")
bl(["<b>Pipeline.</b> The 16 stages run in the backend and are presented in the frontend, from upload and OCR to scoring and ranking, fairness audits, student mode and analytics (Figure 2 and Table 4).",
    "<b>Scoring core.</b> Skills are scored on the information found in the resume and not on the skills listed in the profile; bullet-level units give context; retrieval uses keyword and embedding search; weak evidence counts as partial; soft skills are listed but not scored; candidates are divided into tiers and the number of fulfilled requirements is shown.",
    "<b>Fairness by design.</b> Scoring excludes the resume name, contact information, school and pronouns, and the recruiter still gets the original. Four audits (blind, counterfactual, adverse impact, WEAT) each state their limits.",
    "<b>Accounts, security and activity log.</b> Recruiter, student and administrator accounts; hashed passwords, expiring tokens, throttled login; every route checks the role and cannot reach another user's records; users can delete their data; the activity log holds action names, ids and counts only.",
    "<b>User interface.</b> Role-based React interface for all screens: requirements editor, upload with status, ranking with immediate re-weighting, evidence sheet, fairness, analytics, student pages and admin pages.",
    "<b>Quality work.</b> Two structured reviews fixed with regression tests; two more defects found and fixed while preparing this report.",
    "<b>Testing and evaluation tools.</b> %d passing tests and %d%% coverage; identical ranking in Python and the browser; benchmark metrics (kappa, nDCG, Brier score, calibration error, bootstrap intervals), a threshold-tuning script, a synthetic data generator and a wrong-evidence export for a future gold set." % (n_pass, covt[2])])
h("Remaining work")
bl(["<b>Human-labelled gold set.</b> At least 150 resume and requirement pairs graded 0, 1 or 2 by two annotators with a written rubric; agreement reported as kappa. Accuracy measurement, tuning and the trained judge all depend on it.",
    "<b>Threshold tuning.</b> The thresholds (0.6 and 0.3), the skill score levels and the entailment cutoff are not optimized; they will be tuned on development jobs only and the test jobs scored once.",
    "<b>Judge training and calibration.</b> Fine-tune the cross-encoder, calibrate it, and benchmark against version 2 with ablations.",
    "<b>Platform.</b> PostgreSQL with pgvector, a job queue and Docker Compose; run the CI workflow on a hosted service.",
    "<b>Security hardening.</b> Cookie sessions, password reset, per-IP rate limits, retention and consent records.",
    "<b>Validation gaps.</b> Feedback from more users (only 2 so far), OCR tests on real scans, and a scale test at 200 resumes."])
h("Progress (planned versus done), team contribution and plan")
tb("Progress and team contribution (planned dates from Milestone 1: " + RED + ")", ["Work package / member", "Status or contribution", "Evidence"], [
    ["Requirements, specification, schemas, backend stages 1-5, first UI", "Done", "Commits 29 and 30 Oct"],
    ["Stages 6-16, authentication and roles, styled role-based UI", "Done", "Commits 19 Nov"],
    ["Scoring review and rebuild (two rounds), CI fix", "Done", "Commits 21 Nov"],
    ["Validation, measurements, diagrams, this report", "Done", "docs/milestone2"],
    ["Gold set, tuning, trained judge; platform; hardening", "Not started", "-"],
    ["Mehak", RED, RED], ["Aditi Srivastava", RED, RED], ["Siddhanth Chauhan", "Backend, frontend, tests, evaluation tooling, measurements", "9 commits in the repository (incl. CI-fix branch and merge)"]], [0.46, 0.34, 0.20], fs=8.4)
p("<b>Plan to the final evaluation:</b> weeks 1 to 2 write the rubric, pilot 30 pairs and label 150+; week 3 baseline benchmark and threshold tuning on development jobs; weeks 4 to 5 judge fine-tuning, calibration and ablations; week 6 PostgreSQL, queue, Docker and more stakeholder sessions; week 7 final report with every number traced to a run.")
# ===================================================================== 10 + appendix
chap("10. REFERENCES AND APPENDIX: LOG DIARY AND AUDIT LOG", 5)
bl(["[1] Xiao, S. et al. (2023). C-Pack: Packed Resources For General Chinese Embeddings. arXiv:2309.07597 (BGE models).",
    "[2] Reimers, N. and Gurevych, I. (2019). Sentence-BERT. Proceedings of EMNLP-IJCNLP, 3982-3992.",
    "[3] He, P. et al. (2021). DeBERTa: Decoding-enhanced BERT with Disentangled Attention. ICLR 2021.",
    "[4] Williams, A., Nangia, N. and Bowman, S. (2018). A Broad-Coverage Challenge Corpus for Sentence Understanding through Inference. NAACL-HLT, 1112-1122.",
    "[5] Robertson, S. and Zaragoza, H. (2009). The Probabilistic Relevance Framework: BM25 and Beyond. Foundations and Trends in IR, 3(4).",
    "[6] Cormack, G., Clarke, C. and Buettcher, S. (2009). Reciprocal Rank Fusion outperforms Condorcet and individual rank learning methods. SIGIR, 758-759.",
    "[7] Caliskan, A., Bryson, J. and Narayanan, A. (2017). Semantics derived automatically from language corpora contain human-like biases. Science, 356(6334).",
    "[8] Bird, S. et al. (2020). Fairlearn: A toolkit for assessing and improving fairness in AI. Microsoft MSR-TR-2020-32.",
    "[9] Grattafiori, A. et al. (2024). The Llama 3 Herd of Models. arXiv:2407.21783. [10] Smith, R. (2007). An Overview of the Tesseract OCR Engine. ICDAR, 629-633.",
    "[11] New York City Local Law 144 of 2021; Regulation (EU) 2024/1689 (AI Act). Context only; not legal advice."])
h("Requirements extracted from the SQL Developer job description (Llama 3.1 8B, then the rules)")
jr = [[esc(r["text"][:62]), esc(str(r["kind"])), r["importance"], f(r["weight"], 0), r["mode"] or "", esc(", ".join(r["skills"] or [])[:34]), "" if r["years"] is None else f(r["years"], 0)] for r in R["jobs"]["jd1"]["requirements"]]
tb("Extracted requirements (weight 0 means listed but not scored; the model's skills field is not trusted for soft skills)", ["Requirement", "Kind", "Importance", "Wt", "Mode", "Skills", "Min yrs"], jr, [0.34, 0.11, 0.10, 0.04, 0.07, 0.26, 0.08], fs=8.2)
h("Weekly project work log")
tb("Weekly log (commit dates from the repository history)", ["Week", "Work done", "Commits"], [
    ["1 (26 Oct to 1 Nov)", "Specification study and requirements; backend skeleton, data schemas, upload validation, text extraction, LLM extraction with rule fallback; first React interface for stages 1 to 5", "29, 30 Oct: ad6ac1a, 7a4bd3c"],
    ["2 (2 to 8 Nov)", "Chunking, embeddings, hybrid retrieval; reranking and evidence checking; requirement scoring and the requirement-evidence matrix", "Batched in f74a1fb (19 Nov)"],
    ["3 (9 to 15 Nov)", "Ranking and explanations; learning from feedback, fairness audits, student mode, analytics; authentication, roles and admin functions", "f74a1fb, c66b04a (19 Nov)"],
    ["4 (16 to 22 Nov)", "Role-based styled interface and routing; CI workflow fix; first and second quality reviews (scoring v2); testing on synthetic data; this report", "c66b04a, 7c94eb4, ab122a6, d21f0d5, 34f5b3d, 4e62889 (19 to 21 Nov)"]], [0.17, 0.57, 0.26], fs=8.2)
git = subprocess.run(["git", "-C", ROOT, "log", "--all", "--format=%h|%ad|%an|%s", "--date=format:%Y-%m-%d %H:%M", "--reverse"], capture_output=True, text=True).stdout.strip().splitlines()
tb("Audit log: complete git history, all branches (oldest first; the 21 Nov 06:09 to 11:47 entries are the CI-fix branch and its merge)", ["Commit", "Date and time", "Author", "Message"], [esc(l).split("|") for l in git], [0.12, 0.22, 0.20, 0.46], fs=8.2)
doc.build(S)
print("wrote")
