"""Builds the Milestone 2 report PDF from the measured files in this folder (results.json, ui_cases.json, out/*, shots/*, fig/*).

    python docs/milestone2/build_report.py
"""
import json
import os
import re
import subprocess
from collections import OrderedDict
from html import escape as esc

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak, PageBreak, Paragraph, Spacer
from reportlab.platypus.tableofcontents import TableOfContents

from report_lib import (BODY, CELL, CELLB, CHAPTER, CONTENT_W, H1, H2, NOTE, SUB, TITLE, TOC0, TOC1, Doc, P, bullets, code, figure, table)

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
OUTPDF = os.path.join(ROOT, "SkillSync Milestone 2 Report.pdf")
R = json.load(open(os.path.join(HERE, "results.json")))
U = json.load(open(os.path.join(HERE, "ui_cases.json")))
FIG = lambda n: os.path.join(HERE, "fig", n)
SHOT = lambda n: os.path.join(HERE, "shots", n)
PYTEST = open(os.path.join(HERE, "out", "pytest.txt")).read()
PARA = open(os.path.join(HERE, "out", "paraphrase_raw.txt")).read()
TO_FILL = '<font color="#b00020">[to be completed by the team]</font>'


def f1(x, n=1):
    return "%.*f" % (n, x)


# ------------------------------------------------------------------ parse the captured outputs
tests = OrderedDict()
for m in re.finditer(r"^tests/(\w+)\.py::(.+?) (PASSED|FAILED|SKIPPED|ERROR)\s+\[", PYTEST, re.M):
    tests.setdefault(m.group(1), []).append(m.group(3))
n_pass = sum(v.count("PASSED") for v in tests.values())
n_skip = sum(v.count("SKIPPED") for v in tests.values())
n_fail = sum(v.count("FAILED") + v.count("ERROR") for v in tests.values())
cov_rows = []
for line in PYTEST.splitlines():
    m = re.match(r"^(app/\S+)\s+(\d+)\s+(\d+)\s+(\d+)%\s*(.*)$", line)
    if m:
        cov_rows.append((m.group(1), int(m.group(2)), int(m.group(3)), int(m.group(4)), m.group(5)))
tot = re.search(r"^TOTAL\s+(\d+)\s+(\d+)\s+(\d+)%", PYTEST, re.M)
cov_total = (int(tot.group(1)), int(tot.group(2)), int(tot.group(3)))
para_rows = []
for line in PARA.splitlines():
    m = re.match(r"^(ok|FAIL)\s+(.+?)\s+->\s+(\S+)\s+(\S+)\s+\(expected (.+)\)", line)
    if m:
        para_rows.append(m.groups())
WORDING = {"Query optimization and performance tuning": "Tuned slow SQL using execution plans and indexes", "Strong knowledge of RDBMS": "Designed schemas in PostgreSQL and MySQL",
           "CI/CD pipelines": "Automated builds and deployments with Jenkins", "Stakeholder management": "Worked with business teams to agree scope and priorities",
           "Machine learning": "Trained a logistic regression model to predict churn", "Kafka": "Built streaming ingestion with RabbitMQ",
           "Python": "Wrote automation scripts in Perl", "3+ years of backend experience": "Built backend services and APIs (under a dated 2021-2023 role)"}

doc = Doc(OUTPDF)
S = []  # story


def chapter(title):
    S.append(PageBreak())
    S.append(Paragraph(title.upper(), CHAPTER))


def h1(t, need=None):
    """need: keep the heading with what follows by starting a new page when less than this much room is left."""
    if need:
        S.append(CondPageBreak(need))
    S.append(Paragraph(t, H1))


def h2(t):
    S.append(Paragraph(t, H2))


def p(t):
    S.append(P(t))


def bl(items):
    S.extend(bullets(items))


def note(t):
    S.append(P(t, NOTE))


def tbl(caption, header, rows, widths):
    S.extend(table(doc, caption, header, rows, widths))


def fig(path, caption, width=1.0, max_h=None):
    S.extend(figure(doc, path, caption, width, max_h))


# ================================================================== title page
S.append(Spacer(1, 2.2 * cm))
S.append(P("CSET400C CAPSTONE PROJECT", SUB))
S.append(P("Milestone 2: Design, MVP/Prototype and Initial Validation", SUB))
S.append(Spacer(1, 1.6 * cm))
S.append(P("SkillSync", TITLE))
S.append(P("An Auditable Candidate-Ranking Assistant with Evidence-First Scoring", SUB))
S.append(Spacer(1, 2.0 * cm))
S.append(P("Report prepared by", SUB))
S.append(P("Team members (name and roll number): " + TO_FILL, SUB))
S.append(P("Project guide: " + TO_FILL, SUB))
S.append(P("Programme and department: " + TO_FILL, SUB))
S.append(Spacer(1, 2.0 * cm))
S.append(P("November 2026", SUB))
S.append(Spacer(1, 1.5 * cm))
note("Fields shown in red are details only the team can supply (names, guide, stakeholder feedback results, log-diary entries of other members). "
     "Every number and screenshot in this report comes from a run of the system described here; where something has not been measured the report says so.")

# ================================================================== abstract + contents
S.append(PageBreak())
S.append(Paragraph("ABSTRACT", CHAPTER))
p("SkillSync is a web application that helps a person screen resumes against a job description and shows the evidence behind every score. "
  "A recruiter pastes a job description; the system splits it into requirements, reads a batch of resumes (PDF, DOCX and scanned PDF), finds for each "
  "requirement the single passage of each resume that best supports it, checks that the quoted passage really appears in the resume, scores the match, and "
  "ranks the candidates in tiers. A student can use the same engine to match their own resume against jobs, see a roadmap of gaps, and try a clearly labelled what-if estimate. "
  "An administrator manages accounts. A person makes every decision: the system only offers evidence.")
p("This report covers Milestone 2: the finalized requirements, the architecture and detailed design, the working prototype (all 16 pipeline stages, authentication with three roles, "
  "and a React user interface), and its initial validation. Validation used %d automated tests (%d%% line coverage of the backend), an 8-case paraphrase regression set, "
  "19 manual browser test cases, and a measured run of 16 synthetic resumes against a SQL Developer job description with the real models. "
  "The run took %s s to read 16 resumes (%s resumes per minute with a local Llama 3.1 8B model), scored them in %s s on the first run and %s s from the cache, and "
  "re-ranked in the browser in well under a millisecond."
  % (n_pass, cov_total[2], f1(R["timings"]["batch_parse"]["wall_s"]), f1(R["timings"]["batch_parse"]["resumes_per_min"], 1),
     f1(R["timings"]["scoring"]["run1_cold_s"]), f1(R["timings"]["scoring"]["run2_cached_s"])))
p("<b>What this report does not claim.</b> The scoring thresholds are starting values and have not been tuned, and there is no human-labelled gold set, so there is no accuracy, "
  "kappa or calibration measurement yet. The automated tests use light stand-in models and synthetic data. The fairness audits are text-transformation checks on synthetic resumes and "
  "do not show that the system is fair. Stakeholder feedback has not yet been collected; the collection form and the empty results table are included. These items are listed as remaining work in Chapter 9.")
S.append(Spacer(1, 6))
S.append(Paragraph("TABLE OF CONTENTS", CHAPTER))
toc = TableOfContents()
toc.levelStyles = [TOC0, TOC1]
S.append(toc)

# ================================================================== 1 introduction
chapter("1. Introduction and recap of the approved proposal")
h1("1.1 Background and problem")
p("Screening resumes is slow, and the tools that speed it up usually hide their reasoning. A recruiter who receives 200 resumes for one opening cannot read them all closely, "
  "yet a ranking that cannot be explained is hard to trust and hard to audit. Keyword filters miss candidates who describe the same work in different words, and "
  "language-model scorers can state things the resume never said. Hiring tools are also regulated in several places (for example New York City Local Law 144 and the "
  "high-risk category of the EU AI Act), so a tool should make its evidence and its limits visible.")
h1("1.2 Aim and objectives")
p("The aim is an <b>auditable</b> candidate-ranking assistant: every score must trace to a passage that can be checked, and a human must make the decision. The objectives are:")
bl(["Turn a job description into typed, weighted, editable requirements.",
    "Read PDF, DOCX and scanned resumes into structured profiles and retrievable evidence units.",
    "For each requirement, retrieve, rerank and verify the supporting passage, then score it with a rule that can be inspected.",
    "Rank candidates in tiers, re-weightable in the browser without another model call, with explanations and gaps.",
    "Provide fairness audits, an optional learning-from-ratings step, a student mode (match, roadmap, what-if) and analytics.",
    "Protect data: authentication, three roles, per-user isolation, delete-my-data, no resume text in logs."])
h1("1.3 Scope")
p("In scope for this milestone: the full backend pipeline (16 stages), the web interface for the recruiter, student and administrator roles, local models "
  "(Ollama Llama 3.1 8B, bge embedder, bge reranker, DeBERTa NLI), and validation on synthetic data. Out of scope until the final evaluation: a human-labelled gold set, a fine-tuned "
  "and calibrated judge, a PostgreSQL deployment with pgvector, Docker Compose packaging and a job queue (see Chapter 9).")
h1("1.4 Recap of the approved proposal")
p("The approved proposal and the build specification define SkillSync as a 16-stage pipeline: upload and validation, text extraction, resume structuring, job understanding, sectioning, "
  "embedding, retrieval, reranking, evidence verification, requirement scoring, ranking, explanations, learning from feedback, fairness audits, student mode and analytics. "
  "Hard rules from the specification are kept throughout: a person makes every hiring decision; every quotation must be an exact substring of the resume; "
  "the language model never produces a score; protected characteristics are never inferred; model names, thresholds and weights live in one configuration file; and "
  "per-requirement scores are stored so changing weights needs no new model calls. "
  + TO_FILL + " <i>(Team: please check this recap against the exact wording of the approved proposal.)</i>")
h1("1.5 Changes since Milestone 1")
bl(["Two internal quality reviews (QA rounds) rebuilt the scoring core: skills are now scored from evidence rather than from a profile list; soft skills and duties are listed but not scored; "
    "resume units are single bullets with their role as context; retrieval is hybrid (keyword plus embedding); weak evidence is capped at partial; candidates are ranked in tiers.",
    "Blind scoring is now the default: the scorer reads the resume with name, contact details, schools and pronouns removed.",
    "OCR is decided per page with image preprocessing and a confidence score.",
    "A wrong-evidence button stores reviewer verdicts as seeds for a future gold set, and every score carries a pipeline version and a debug trace."])
h1("1.6 Sustainable Development Goals")
tbl("Mapping of the project to the UN Sustainable Development Goals", ["SDG", "How SkillSync relates to it"], [
    ["SDG 8: Decent work and economic growth", "Fairer, faster screening that evaluates evidence of skills rather than formatting or keywords helps candidates with non-standard resumes get considered."],
    ["SDG 10: Reduced inequalities", "Blind scoring, counterfactual tests and adverse-impact audits aim to detect and reduce sensitivity to name, gender, school and similar attributes. They are checks, not proof of fairness."],
    ["SDG 4: Quality education", "The student mode shows which skills a job asks for, which are missing from a resume, and a prioritized roadmap."],
    ["SDG 9: Industry, innovation and infrastructure", "A locally hosted, open-model pipeline (no resume leaves the machine) shows a privacy-preserving way to apply language models to hiring data."]],
    [0.30, 0.70])

# ================================================================== 2 requirements
chapter("2. Finalized requirements")
p("The requirements below are derived from the build specification and the implemented stage table (README). Each has an identifier used in the test cases of Chapter 6. "
  "Priority is M (must) or S (should).")
h1("2.1 Functional requirements: all roles")
tbl("Functional requirements common to all roles", ["ID", "Requirement", "Pri."], [
    ["FR-A1", "A user can register with email, name, password (8 to 72 characters) and a role (recruiter or student); administrators are created by the operator only.", "M"],
    ["FR-A2", "A user can sign in; a wrong password and an unknown email give the same message; repeated failures are throttled.", "M"],
    ["FR-A3", "Sessions use signed, expiring tokens; every route checks the role; a user can never read another user's data (such requests return 404).", "M"],
    ["FR-A4", "A user can delete all of their data, or their account, after typing a confirmation word.", "M"],
    ["FR-A5", "Pages are guarded by role: a signed-out user is sent to login; a user of one role is sent to the home page of their own role.", "M"]], [0.11, 0.80, 0.09])
h1("2.2 Functional requirements: recruiter")
tbl("Recruiter functional requirements", ["ID", "Requirement", "Pri."], [
    ["FR-R1", "Create a job from a pasted job description; the system extracts requirements with a kind (hard skill, experience, education, soft skill, duty), importance, year minimum, any-of or all-of mode.", "M"],
    ["FR-R2", "Review and edit requirements (wording, kind, mode, importance, weight); defaults are weights 3, 2, 1 by importance; the source of each weight is shown; a warning appears above 15 scored requirements.", "M"],
    ["FR-R3", "Upload up to 200 PDF or DOCX resumes (10 MB each); a bad file is reported with a reason and never stops the batch; per-file status is visible.", "M"],
    ["FR-R4", "Read scanned PDFs by OCR; show OCR use, OCR confidence and a low-confidence warning.", "M"],
    ["FR-R5", "Score all parsed resumes against the requirements in the background with visible progress; re-running after an edit marks old scores out of date.", "M"],
    ["FR-R6", "Show a ranking in tiers with met, partial, missing and must-have counts; moving a weight slider re-ranks instantly in the browser with no server call.", "M"],
    ["FR-R7", "Open a candidate to see, for every scored requirement, the status, score, verified supporting quote with the supporting sentence highlighted, a found / missing checklist for combined requirements, and a trace of how it was scored.", "M"],
    ["FR-R8", "List soft skills and duties separately as not scored; never use them in a score or gap list.", "M"],
    ["FR-R9", "Flag evidence as wrong, right or elsewhere in the resume; store the verdict for a future gold set.", "S"],
    ["FR-R10", "Run fairness audits: blind, counterfactual, adverse impact (with consented or clearly marked demo labels) and WEAT; keep a history.", "M"],
    ["FR-R11", "Rate candidates; after enough ratings train and show an optional learned probability beside the rule score, never replacing it.", "S"],
    ["FR-R12", "Show per-job analytics (score histogram, tiers, requirement coverage, near matches, quality metrics) and cross-job analytics; export the ranking as a formula-safe CSV; semantic search over the user's resumes.", "S"]],
    [0.11, 0.80, 0.09])
h1("2.3 Functional requirements: student and administrator")
tbl("Student and administrator functional requirements", ["ID", "Requirement", "Pri."], [
    ["FR-S1", "Upload one current resume; a new upload replaces the old one.", "M"],
    ["FR-S2", "Add job descriptions and match the resume against several of them; jobs are listed best match first.", "M"],
    ["FR-S3", "Show a roadmap of unmet requirements grouped as start here, next, later, with the points each step is worth and a projected score.", "M"],
    ["FR-S4", "Offer a what-if estimate: describe something built or done in a full sentence; the resume is rescored as if it were true; nothing is saved; a bare keyword list is refused.", "S"],
    ["FR-D1", "Administrator can list users, see counts, view an activity log that holds only action names, ids and counts (never resume text), and delete a user with their data.", "M"],
    ["FR-D2", "Administrators cannot open recruiter or student pages.", "M"]], [0.11, 0.80, 0.09])
h1("2.4 Non-functional requirements")
tbl("Non-functional requirements", ["ID", "Category", "Requirement and how it is checked"], [
    ["NFR-1", "Security", "Passwords hashed with bcrypt; tokens signed (HS256) with an expiry; secrets not in the repository; login throttle. Checked by the authentication tests (forged, expired and alg=none tokens)."],
    ["NFR-2", "Privacy", "All models run locally; uploaded files are written to a private temporary folder and deleted after parsing; logs never contain resume text; delete-my-data works. Synthetic or consented data only."],
    ["NFR-3", "Explainability", "Every displayed quotation is an exact substring of the resume text (whitespace aside); each score has a trace; the narrative may quote only verified text."],
    ["NFR-4", "Fairness", "Scoring reads identity-free text by default; audits are available and state their limits; no protected attribute is inferred."],
    ["NFR-5", "Performance", "Re-ranking in the browser under 1 second; scoring and parsing times are measured and reported (Chapter 6). No target for resumes per minute is claimed."],
    ["NFR-6", "Reliability", "A failure of the language model falls back to rules; a bad file never stops a batch; a failed scoring run reports its error; the light model backend lets the whole test suite run offline."],
    ["NFR-7", "Usability", "Role-based navigation, clear empty and error states, keyboard-accessible dialogs, one primary action per screen."],
    ["NFR-8", "Maintainability", "One configuration file for model names, thresholds and weights; layered code (routers call services); automated tests for every fixed flaw."],
    ["NFR-9", "Portability", "Runs on a laptop (macOS tested; Python 3.9, Node, Ollama); SQLite by default; a PostgreSQL driver is listed but not yet validated."],
    ["NFR-10", "Honesty", "Thresholds and unmeasured claims are labelled as untuned or unmeasured in the product and in documents."]], [0.10, 0.17, 0.73])
h1("2.5 Constraints and assumptions")
bl(["Use only open, locally hosted models (Llama 3.1 8B through Ollama, bge-base-en-v1.5, bge-reranker-base, DeBERTa-base MNLI).",
    "Use only synthetic or consented resumes; resume files never enter version control.",
    "A single-machine deployment is assumed for the milestone; the scale target is about 200 resumes per job."])

# ================================================================== 3 design
chapter("3. System architecture and design")
h1("3.1 Architecture")
p("SkillSync has three tiers. The browser runs a React 19 single-page application (Vite, Tailwind, React Router). It talks JSON to a FastAPI backend, which owns all business logic, "
  "authentication and a small pool of background worker threads. The backend uses a SQLAlchemy database (SQLite in write-ahead-log mode by default) and four locally hosted models: "
  "Llama 3.1 8B through Ollama for structuring and wording, a bge sentence embedder, a bge cross-encoder reranker and a DeBERTa entailment model. Tesseract provides OCR for scanned pages. "
  "A copy of the ranking formula runs in the browser (<font face='Courier'>lib/rank.js</font>) so weights can change without a server call; a test runs both implementations on random data and requires identical output.")
fig(FIG("architecture.png"), "SkillSync system architecture", 0.98)
h1("3.2 The 16-stage pipeline", 15 * cm)
fig(FIG("pipeline.png"), "The 16 pipeline stages, grouped as ingestion, evidence, scoring and ranking, and extensions", 0.98)
tbl("Pipeline stages and where they are implemented", ["Stage", "What it does", "Module"], [
    ["1 Upload and validation", "Checks type, size, content signature; up to 200 files; per-file status; 3 workers", "routers/resumes.py, services/ingest.py"],
    ["2 Text extraction", "PyMuPDF and python-docx; per-page OCR; column-aware order; text normalisation", "services/parsing.py"],
    ["3 Resume structuring", "Llama JSON profile, validation retries, sanity checks, rule fallback; years by code", "services/extraction.py, fallback.py, llm.py"],
    ["4 Job understanding", "Requirements with kind, year range, any-of mode, query; weights by code", "services/requirements.py, routers/jobs.py"],
    ["5 Sectioning and units", "Headings, bullet and sentence units with role context; contact lines excluded", "services/chunking.py, skillgraph.py, blind.py"],
    ["6 Embedding", "bge-base vectors stored per unit", "services/embeddings.py"],
    ["7 Retrieval", "Hybrid BM25 plus dense with reciprocal rank fusion; top 8", "services/retrieval.py"],
    ["8 Reranking", "Cross-encoder with sigmoid; cached by requirement, unit, model and pipeline version", "services/rerank.py"],
    ["9 Verification", "Exact-substring check; entailment on the supporting sentence", "services/verify.py"],
    ["10 Requirement scoring", "Evidence-first rules per kind; status; trace", "services/scoring.py"],
    ["11 Ranking", "Weighted mean, must-have penalty, tiers; same formula in the browser", "services/ranking.py, frontend/src/lib/rank.js"],
    ["12 Explanations", "Gaps by points gained; narrative limited to verified quotes", "services/explain.py"],
    ["13 Learning", "Logistic regression on rating features, cross-validated metrics, SHAP", "services/feedback.py"],
    ["14 Fairness", "Blind, counterfactual, impact, WEAT audits with history", "services/fairness.py"],
    ["15 Student mode", "Match, roadmap, what-if estimate", "services/student.py"],
    ["16 Analytics", "Distributions, coverage, quality metrics, export, search", "routers/analytics.py"]], [0.21, 0.52, 0.27])
h1("3.3 Use-case diagram", 15 * cm)
p("Three actors use the system. The recruiter has the widest set of use cases; the student uses the matching engine for one resume; the administrator manages accounts. "
  "Deleting one's own data is common to all three.")
fig(FIG("usecase.png"), "Use-case diagram for the recruiter, student and administrator roles", 0.92)
h1("3.4 Data-flow diagrams", 15 * cm)
p("Level 0 shows the system as one process with its external entities. Level 1 splits it into eight processes and five data stores.")
fig(FIG("dfd0.png"), "Data-flow diagram, level 0 (context diagram)", 0.98)
fig(FIG("dfd1.png"), "Data-flow diagram, level 1", 0.95)
h1("3.5 Scoring pipeline flowchart", 15 * cm)
p("The flowchart shows how one candidate is scored. Only hard skills, experience and education are scored; soft skills and duties are listed and carry no weight.")
fig(FIG("flowchart.png"), "Flowchart of scoring one candidate: retrieve, rerank, verify, score, rank", 0.92)
h1("3.6 Sequence diagram", 15 * cm)
fig(FIG("sequence.png"), "Sequence of uploading resumes, scoring and viewing evidence", 0.98)
h1("3.7 Database design", 15 * cm)
p("The schema has 13 tables (<font face='Courier'>backend/app/db.py</font>). Deleting a job cascades to its candidates, requirements, scores and audits. "
  "Embeddings are stored as JSON lists and searched with NumPy inside one candidate; moving to pgvector is listed as remaining work.")
fig(FIG("er.png"), "Entity-relationship diagram of the SkillSync database", 0.98)
tbl("Data dictionary (main columns)", ["Table", "Purpose", "Key columns"], [
    ["users", "Accounts", "email (unique), password_hash, role (recruiter, student, admin)"],
    ["activity_log", "Admin-visible audit trail with no personal data", "user_id, action, detail (ids and counts), created_at"],
    ["jobs", "A job description and its state", "user_id, title, text, mode, scores_stale, requirements_source"],
    ["requirements", "One requirement per row", "job_id, text, type, importance, weight, meta (kind, skills, mode, years, query, weight_source)"],
    ["candidates", "A resume and its parsed profile", "user_id, job_id (null for student), status, profile, raw_text, scoring_text, parse_confidence, chunk_version"],
    ["chunks", "Retrieval units with context and vector", "candidate_id, section, text, context, meta (role dates), embedding, embedding_model"],
    ["score_runs", "One scoring run and its configuration", "job_id, status, done, total, config"],
    ["scores", "The requirement-evidence matrix", "candidate_id, requirement_id, final_score, status, quote, sentence, entailment, verified, hub, trace, pipeline_version"],
    ["rerank_cache", "Cache of reranker scores", "req_hash, seg_hash, model (includes pipeline version), score"],
    ["feedback", "A thumbs up or down with features", "candidate_id (unique), rating, features"],
    ["gold_labels", "Reviewer verdicts on evidence (no resume text)", "candidate_id, requirement_id, judgement, grade, model_status, pipeline_version"],
    ["job_models", "Optional learned model per job", "job_id (unique), params, metrics"],
    ["audit_runs", "Saved fairness audit reports", "job_id, kind, params, metrics"]], [0.17, 0.30, 0.53])
h1("3.8 Module and component design")
p("Each service module has one purpose and a small interface. Routers only validate, check permissions and call services.")
MODS = [
    ["parsing", "Turn an uploaded file into clean text", "File path, settings", "Text, page count, OCR pages, OCR confidence; parse-confidence flag"],
    ["chunking", "Detect sections and build evidence units", "Resume text", "Units: section, text, role context, dates"],
    ["taxonomy", "Skill ontology: aliases, implied skills, techniques, related tools", "Skill name, text", "Match kind: direct, implied, technique, related or none"],
    ["retrieval", "Find the best units for one requirement inside one candidate", "Query vector, query text, units", "Top 8 units with dense rank, keyword rank and fused score"],
    ["rerank", "Judge (requirement, unit) pairs with a cross-encoder; cache", "List of text pairs", "Scores 0 to 1"],
    ["verify", "Prove a quote is in the resume; check entailment", "Quote, resume text, requirement", "Verified flag; entailment probability"],
    ["scoring", "Score one candidate against all scored requirements", "Requirements, units, profile, models", "One matrix row per requirement: score, status, quote, sentence, trace"],
    ["ranking", "Weighted mean, must-have penalty, tiers, gaps", "Requirements, score matrix, thresholds", "Ranked rows with tier, musts met; gap list"],
    ["explain", "Order requirements, list gaps, write a grounded narrative", "Scores, resume text, LLM", "Explanation with narrative and source label"],
    ["fairness", "Blind, counterfactual, impact and WEAT audits", "Candidates, scores, group labels", "Audit report with headline number and stated limits"],
    ["student", "Roadmap and what-if estimate", "Scores, requirements, added text", "Prioritized steps; before and after scores"],
    ["analytics", "Aggregate scores and quality metrics; export; search", "Stored scores", "Histogram, tiers, coverage, CSV, search hits"]]
tbl("Module design", ["Module", "Purpose", "Inputs", "Outputs"], MODS, [0.11, 0.30, 0.25, 0.34])
h1("3.9 Interface design")
tbl("HTTP interface summary (all routes except register, login and health require a signed-in user of the stated role)", ["Group", "Routes", "Role"], [
    ["Auth", "POST /auth/register, POST /auth/login, GET /auth/me, DELETE /me/data", "all"],
    ["Jobs", "POST/GET /jobs, GET/DELETE /jobs/{id}, PATCH /jobs/{id}/requirements", "recruiter, student"],
    ["Resumes", "POST /jobs/{id}/resumes, GET /jobs/{id}/status, GET/DELETE /candidates/{id}", "recruiter"],
    ["Scoring", "POST /jobs/{id}/score, GET /jobs/{id}/score/status, GET /jobs/{id}/matrix, GET /jobs/{id}/ranking, GET /candidates/{id}/explanation", "recruiter"],
    ["Learning", "POST /candidates/{id}/feedback, POST/GET /candidates/{id}/evidence-feedback, GET /jobs/{id}/model, POST /jobs/{id}/model/train", "recruiter"],
    ["Fairness", "POST /jobs/{id}/audit/blind, counterfactual, impact, weat; GET audit history and detail", "recruiter"],
    ["Analytics", "GET /jobs/{id}/analytics, GET /analytics/overview, GET /jobs/{id}/export.csv, GET /search", "recruiter"],
    ["Student", "POST/GET /student/resume, POST /student/match, GET /student/matches, GET /student/roadmap, POST /student/whatif", "student"],
    ["Admin", "GET /admin/users, /admin/stats, /admin/activity; DELETE /admin/users/{id}", "admin"]], [0.13, 0.67, 0.20])
h1("3.10 User-interface design")
p("The interface follows a flat, border-driven design system with semantic colour tokens (success, warning, destructive), DM Sans type and Tailwind v4. "
  "Navigation is per role. A job workspace has tabs for Requirements, Resumes, Ranking, Fairness, Learning and Analytics. The evidence sheet opens beside the ranking and its address contains the "
  "candidate identifier, so it can be shared and the back button works. Weak or unverifiable evidence is always labelled, and the interface states that a person makes every decision.")

# ================================================================== 4 technology
chapter("4. Technology and implementation")
h1("4.1 Technology stack and justification")
tbl("Technology stack", ["Layer", "Choice", "Why it was chosen"], [
    ["API", "FastAPI, Uvicorn, Pydantic v2, pydantic-settings", "Typed request and response models, automatic validation, one settings class with environment overrides."],
    ["Database", "SQLAlchemy 2 with SQLite (WAL mode)", "Zero-setup for a laptop prototype; the ORM keeps a move to PostgreSQL open; WAL lets three workers write while readers read."],
    ["Authentication", "bcrypt, PyJWT", "bcrypt is a slow, salted password hash; short-lived signed tokens keep the API stateless."],
    ["PDF and DOCX", "PyMuPDF, python-docx", "PyMuPDF gives text with positions (for column ordering) and page images for OCR; python-docx reads paragraphs, tables, text boxes, headers and footers."],
    ["OCR", "Tesseract 5 through pytesseract, Pillow, NumPy", "Open-source OCR with word-level confidence; Pillow and NumPy implement the preprocessing (denoise, deskew, threshold)."],
    ["Language model", "Llama 3.1 8B through Ollama", "Runs locally, so resumes never leave the machine; supports schema-constrained JSON output used for structuring."],
    ["Embedder", "BAAI/bge-base-en-v1.5 (sentence-transformers)", "Strong open English embedder of moderate size (768 dimensions); used for dense retrieval."],
    ["Reranker", "BAAI/bge-reranker-base (transformers)", "A cross-encoder reads the requirement and the passage together, which is more precise than vector similarity."],
    ["Entailment", "microsoft/deberta-base-mnli", "Checks whether a supporting sentence entails the requirement, used as a weak-evidence signal."],
    ["Statistics", "scikit-learn, Fairlearn, NumPy", "Logistic regression with cross-validation for the optional learned score; demographic parity difference for the impact audit."],
    ["Frontend", "React 19, Vite 8, React Router 7", "Component model with client-side routing for the three role areas; fast development server and production build."],
    ["Styling", "Tailwind CSS v4, lucide-react, DM Sans", "Utility classes bound to design tokens for a consistent, accessible interface."],
    ["Testing", "pytest and pytest-cov, Node, Playwright", "Backend tests with coverage; a Node run of the browser ranking code; scripted browser test cases."]], [0.15, 0.30, 0.55])
p("Measured size of the prototype: about 5,200 lines of Python in <font face='Courier'>backend/app</font>, about 2,700 lines of JSX in the pages and components, %d test files and %d test cases." % (len(tests), n_pass + n_skip))
h1("4.2 Key algorithms")
h2("4.2.1 Requirement understanding")
p("The language model proposes requirements with a kind and importance; code then makes each consistent. A year range such as 2 to 5 years requires the <b>minimum</b>. "
  "Alternatives written as A / B / C or A or B become an any-of requirement, which is met by the best single alternative. A requirement with no technology the ontology recognises "
  "and wording such as communication, teamwork or strong debugging skills becomes a <b>soft skill</b> and gets weight 0, even if the model listed those words under skills. "
  "Importance is taken from the posting's own headings when the bullet can be found, so a model that labels everything as must-have cannot override them. "
  "A list such as stored procedures, functions, views and triggers is split into parts that are checked one by one.")
h2("4.2.2 Resume units and hybrid retrieval")
p("After sectioning, each bullet or sentence becomes one unit carrying a context line (role title, company, dates). Wrapped lines are joined first so a unit is a whole sentence. "
  "Contact lines and personal sections are never indexed. For each requirement, two rankings of the candidate's units are computed: dense cosine similarity of bge vectors, and BM25 over the "
  "context-prefixed text with the query expanded by ontology aliases. They are fused by reciprocal rank fusion, where a unit ranked <i>r</i> in a list gets 1 / (60 + <i>r</i>) from that list. "
  "The top 8 fused units go to the cross-encoder.")
h2("4.2.3 Evidence-first scoring")
p("A skill is scored from what the ontology finds in the selected units, never from the profile's skill list. For each skill: found in work or project text scores 0.85; found only in a skills list 0.5 "
  "(partial, never met); a named technique of the skill (for example logistic regression for machine learning) 0.5; a sibling tool (RabbitMQ for Kafka) 0.35; nothing found at most 0.45. "
  "An all-of requirement averages its skills; an any-of requirement takes the best. Experience is the years with the skill (merged dated roles that mention it) divided by the years required, capped at 1, "
  "and it can never reach <i>met</i> below the stated minimum. Education is the degree level over the level required, reduced when the required field of study is absent, with an explicit rule for "
  "&quot;or equivalent experience&quot;. These values are starting points and are not tuned (Chapter 9).")
h2("4.2.4 Verification and weak evidence")
p("The shown unit must be an exact substring of the scoring text (whitespace aside); otherwise nothing is shown. The supporting sentence is then judged by an entailment model. "
  "Weak evidence is defined by one rule: the model doubts it and the ontology cannot find the skill in that sentence. Weak evidence is capped at partial, and only weak evidence carries a warning, "
  "so a requirement marked met never shows a warning. A passage is shown only when it supports something (status met or partial); a requirement with nothing found shows no quote. "
  "One unit may be the evidence for at most 3 requirements (1 for a generic summary line) and is flagged as a hub beyond that.")
h2("4.2.5 Ranking")
p("The final score is the weighted mean of the scored requirements, multiplied by 0.9 for every must-have that is confidently not met (not for one whose resume was read poorly). "
  "Candidates within 2 points of the leader of their tier share that tier, because a one-point difference on an untuned score should not decide a ranking. The interface shows &quot;musts met: 3 of 4&quot;. "
  "Soft skills and duties have weight 0 and never appear in scores or gap lists.")
h2("4.2.6 Fairness by design")
p("Scoring reads text from which the name (in the header), contact details, links, postcodes, school names (by pattern, well-known abbreviations and the extracted institution), education years and gendered pronouns "
  "have been removed. The recruiter still sees the original resume. The audits then test the live pipeline: the blind audit scores each resume with and without identity details; the counterfactual audit changes "
  "the first name and pronouns, the school, and the date format; the impact audit needs consented labels or runs as a clearly marked demo; WEAT probes the embedding model itself.")
h1("4.3 Implementation notes and quality reviews")
p("Two structured reviews of the scoring core were carried out after the first working version. The first (about 60 findings across ingestion, requirements, retrieval, scoring, ranking and fairness) "
  "led to the design in Section 4.2. The second reviewed five sample resumes against a SQL Developer job and found seven verdict errors: a minimum number of years not enforced, resume lines broken into half-sentences, "
  "soft skills scored as technical, listed-only skills counted as met, combined requirements showing one quote, warnings that contradicted verdicts, and generic lines reused as evidence. "
  "All seven were fixed and each has a regression test (<font face='Courier'>tests/test_review2.py</font>). "
  "While preparing this report, real Llama output exposed one more bug in the soft-skill fix (the model lists &quot;debugging&quot; and &quot;communication&quot; under skills, which kept them scored). "
  "It was fixed, a test was added, and the measurements in Chapter 6 were repeated on the corrected code. A <font face='Courier'>python -m app.cli reclassify</font> command updates jobs created by older versions.")

# ================================================================== 5 MVP demonstration
chapter("5. MVP demonstration")
p("The screenshots below were captured from the running application with the 16 synthetic resumes and the SQL Developer job described in Chapter 6. All names, emails and phone numbers are made up.")
SHOTS = [("login.png", "Sign-in page (signed-out users are redirected here)", 0.85),
         ("register.png", "Registration with role choice; the submit button stays disabled for a short password", 0.85),
         ("requirements.png", "Job requirements editor: kind, any-of mode, year range, weight source, and the Listed, not scored panel", 1.0),
         ("resumes.png", "Resume upload with per-file status, including the scanned PDFs that were read by OCR", 1.0),
         ("bad-files.png", "A batch with a text file renamed .pdf and an empty .docx: two Failed with reasons, one Done", 1.0),
         ("ranking.png", "Ranking in tiers with met, partial, missing and must-have counts, and the weight sliders", 1.0),
         ("ranking-sliders.png", "After moving two sliders the order changes instantly with no server call", 1.0),
         ("evidence.png", "Evidence sheet: summary, biggest gaps, and requirement cards with a verified quote", 1.0),
         ("fairness.png", "Fairness tab: blind, counterfactual, impact (demo labels) and WEAT results", 1.0),
         ("analytics.png", "Job analytics with the scoring-quality panel, histogram and requirement coverage", 1.0),
         ("student-matches.png", "Student mode: the resume matched against a job", 1.0),
         ("student-roadmap.png", "Student roadmap and the what-if estimate, which states that it assumes the text is true", 1.0),
         ("admin-overview.png", "Administrator overview", 1.0),
         ("admin-users.png", "Administrator user list with delete", 1.0),
         ("admin-activity.png", "Administrator activity log (action names and ids only)", 1.0),
         ("stale-scores.png", "After editing a requirement the ranking warns that scores are out of date", 1.0),
         ("cross-user.png", "A second recruiter opening the first recruiter's job gets an error, not data", 1.0)]
for fn, cap, w in SHOTS:
    if os.path.exists(SHOT(fn)):
        fig(SHOT(fn), cap, w, max_h=11.5 * cm)

# ================================================================== 6 testing
chapter("6. Testing, validation and results")
h1("6.1 Test environment and test data")
tbl("Test environment", ["Item", "Value"], [
    ["Machine", "Apple M4, 10 cores, 16 GB memory, macOS (laptop)"],
    ["Software", "Python 3.9.6, Node v26, Ollama 0.40 with Llama 3.1 8B; PyTorch 2.8, transformers 4.57, sentence-transformers 5.1"],
    ["Models in the measured run", "bge-base-en-v1.5 (embedder), bge-reranker-base (reranker), deberta-base-mnli (entailment), Llama 3.1 8B (structuring and wording): real, not stand-ins"],
    ["Models in the automated test suite", "Light stand-ins (hashing embedder, lexical reranker and entailment) and a scripted mock language model, so the suite runs offline in seconds. Scores from the suite say nothing about real model quality."],
    ["Database for the measured run", "A fresh SQLite file (not the development database)"]], [0.27, 0.73])
p("<b>Synthetic test data.</b> 14 text resumes (11 PDF and 3 DOCX) and 2 scanned-style PDFs were generated with made-up names (example.com emails, 555 phone numbers). "
  "They cover strong (5), mid (5) and weak (4) candidates plus 2 scans, with varied layouts: single column, two columns, inline headings (&quot;Education: ...&quot;), unusual bullet glyphs, wrapped lines, "
  "tables in DOCX and decoy skills listed without evidence. Three job descriptions were used (SQL Developer, Data Analyst, Backend Python Engineer). "
  "The generator is <font face='Courier'>backend/eval/synthetic.py</font>; the catalogue is in Appendix C. "
  "<b>Limits:</b> the scans are clean renders with mild rotation and noise, which is easier than real phone scans, and the resumes were written by the team, so they match the system's vocabulary more closely than real resumes would.")
h1("6.2 Automated tests")
p("Command: <font face='Courier'>pytest -v --cov=app --cov-report=term-missing</font> in the backend folder. Result: <b>%d passed, %d skipped, %d failed</b> "
  "(the skipped test is the real-model paraphrase run, which is run separately in Section 6.4). Total statement coverage of <font face='Courier'>app/</font> was <b>%d%%</b> (%d statements, %d not executed)."
  % (n_pass, n_skip, n_fail, cov_total[2], cov_total[0], cov_total[1]))
GROUP = {"test_api": "Upload, parsing and status API", "test_auth": "Authentication, roles, isolation, admin, privacy", "test_analytics": "Analytics, CSV export, search",
         "test_chunking": "Section detection and chunking (v1 behaviour)", "test_dates": "Date parsing and years of experience", "test_eval_metrics": "Kappa, nDCG, calibration, bootstrap, tuning",
         "test_extraction": "LLM extraction, retries, sanity checks", "test_fairness": "Fairness audits and history", "test_fallback": "Rule-based extraction fallbacks",
         "test_learning": "Ratings and learned score", "test_ontology": "Skill ontology and paraphrase matching", "test_paraphrase": "Paraphrase regression set",
         "test_parsing": "Text extraction and OCR paths", "test_pipeline_api": "Matrix, ranking, verified quotes over HTTP", "test_pipeline_v2": "Scoring v2: blind text, trace, hub, OCR per page, columns, DOCX",
         "test_rank_parity": "Python and JavaScript ranking give identical output", "test_requirements_v2": "Requirement kinds, ranges, any-of, weights, duplicates",
         "test_retrieval_v2": "Hybrid retrieval (BM25 plus dense, fusion)", "test_review2": "Second QA round: minimum years, wrapped lines, soft skills, listed skills, parts, warnings, generic lines",
         "test_scoring_core": "Scoring rules, ranking formula, tiers, cache", "test_student": "Student match, roadmap, what-if", "test_units_v2": "Resume units, headings, skill years"}
rows = []
for k, v in tests.items():
    rows.append([k + ".py", GROUP.get(k, ""), str(len(v)), str(v.count("PASSED")), str(v.count("SKIPPED") + v.count("FAILED") + v.count("ERROR"))])
rows.append(["<b>Total</b>", "", "<b>%d</b>" % sum(len(v) for v in tests.values()), "<b>%d</b>" % n_pass, "<b>%d</b>" % (n_skip + n_fail)])
tbl("Automated test results grouped by module", ["Test file", "Area", "Tests", "Passed", "Other"], rows, [0.25, 0.47, 0.08, 0.10, 0.10])
crow = [[a, str(b), str(c_), "%d%%" % d, esc(e[:34] + ("..." if len(e) > 34 else ""))] for a, b, c_, d, e in cov_rows]
crow.append(["<b>TOTAL</b>", "<b>%d</b>" % cov_total[0], "<b>%d</b>" % cov_total[1], "<b>%d%%</b>" % cov_total[2], ""])
tbl("Coverage table from pytest-cov (statements, missed statements, coverage, first missing lines)", ["File", "Stmts", "Miss", "Cover", "Missing lines"], crow, [0.38, 0.09, 0.09, 0.10, 0.34])
p("<b>Interpretation.</b> The suite is broad (every fixed flaw has at least one test, and the browser and server ranking formulas are compared on random matrices) and "
  "coverage is high. Coverage shows which lines ran, not that they are correct, and the stand-in models mean the suite cannot detect a regression in real model behaviour. "
  "That is why the paraphrase run and the real-model measurements below are reported separately. The least-covered files are the command-line tool, the Ollama client (needs a live server) and the real-model branches of the embedder, reranker and entailment classes.")
h1("6.3 Build check")
p("Command: <font face='Courier'>npm run build</font> in the frontend folder. Result: the production build succeeded (Vite), producing a stylesheet of about 42 kB (8 kB gzip) and a script of about 431 kB (129 kB gzip). "
  "The captured output is in <font face='Courier'>docs/milestone2/out/build.txt</font>.")
S.append(code("\n".join(l for l in open(os.path.join(HERE, "out", "build.txt")).read().splitlines() if "index-" in l or "built in" in l or "modules transformed" in l)))
S.append(Spacer(1, 8))
h1("6.4 Real-model regression: the paraphrase set")
p("Command: <font face='Courier'>python -m eval.paraphrase</font> (real models). Each row is a requirement and a resume wording that must grade as expected whatever the phrasing. "
  "<b>Caveat:</b> several ontology aliases were written for exactly these cases, so this table is a regression guard, not proof that unseen paraphrases work. "
  "Stakeholder management is expected to be <i>not scored</i>: it is a soft skill and cannot be proven from a resume (a documented change from the review plan, which expected partial or met).")
prow = [[esc(r[1]), esc(WORDING.get(r[1], "")), esc(r[4].replace("/", " or ")), esc(r[2]), esc(r[3]) if r[3] != "-" else "-", "Pass" if r[0] == "ok" else "FAIL"] for r in para_rows]
tbl("Paraphrase regression set with the real models", ["Requirement", "Resume wording", "Expected", "Actual", "Score", "Result"], prow, [0.22, 0.30, 0.14, 0.12, 0.10, 0.12])
p("<b>Result: %d of %d as expected.</b> Related-but-different tools behave as intended: RabbitMQ for Kafka earns partial credit at most (0.35), and Perl for Python is not met."
  % (sum(1 for r in para_rows if r[0] == "ok"), len(para_rows)))
h1("6.5 In-app quality metrics on a measured job")
an, qm = R["analytics"], R["analytics"]["quality"]
mtx = R["matrix"]
cells = [s for c in mtx["candidates"] for s in c["scores"].values()]
shown = [s for s in cells if s["quote"]]
vshown = [s for s in shown if s["verified"]]
n_req = len(R["jobs"]["jd1"]["requirements"])
p("Sixteen synthetic resumes were parsed with Llama and scored against the SQL Developer job with the real models, then the job's Analytics tab was read. "
  "The language model extracted %d requirements; after the rules, %d are scored and %d are listed as soft skills or duties (weight 0, never scored)."
  % (n_req, an["scored_requirements"], an["unscored_requirements"]))
OCRS = [r for r in R["parse_status"] if r["ocr"]]
prs = [[esc(r["file"]), r["status"], r["source"], "yes" if r["ocr"] else "no", "-" if r["ocr_confidence"] is None else f1(r["ocr_confidence"]),
        esc("; ".join(r["reasons"] or []) or "none")] for r in R["parse_status"]]
tbl("Parse outcome for each of the 16 resumes", ["Resume", "Status", "Read by", "OCR", "OCR conf.", "Parse-confidence notes"], prs, [0.30, 0.08, 0.09, 0.07, 0.10, 0.36])
p("All 16 resumes were parsed (%d by the language model, %d by the rule fallback). OCR ran on %d resumes: %s. "
  "The note &quot;very little text found&quot; appears on short synthetic resumes because the confidence flag treats under 400 characters as little text; real resumes are usually longer, so this flag will fire less often on them."
  % (sum(1 for r in R["parse_status"] if r["source"] == "llm"), sum(1 for r in R["parse_status"] if r["source"] == "rules"), len(OCRS), ", ".join("%s (confidence %s)" % (r["file"].split("_")[0] + "_" + r["file"].split("_")[1], f1(r["ocr_confidence"])) for r in OCRS) or "none"))
tbl("Scoring-quality metrics for the SQL Developer job (16 resumes, %d requirement-by-candidate cells)" % qm["cells"], ["Metric", "Value", "Reading"], [
    ["Quotes shown that are verified in the resume", "%d of %d (%s%%)" % (len(vshown), len(shown), f1(100 * len(vshown) / max(1, len(shown)))), "Required to be 100%. It holds by construction: a quote is shown only after the substring check."],
    ["Cells that have a verified quote shown", "%d of %d (%s%%)" % (len(shown), qm["cells"], f1(100 * len(shown) / qm["cells"])), "The rest had nothing found, so no passage is shown (by design)."],
    ["Evidence reuse rate", "%s%%" % f1(100 * qm["evidence_reuse_rate"]), "Share of cells whose passage backs more than the allowed number of requirements."],
    ["Weak-evidence rate", "%s%%" % f1(100 * qm["weak_evidence_rate"]), "Share of cells where the entailment model doubted the passage and the ontology could not vouch for it."],
    ["Not-verifiable rate", "%s%%" % f1(100 * qm["unverifiable_rate"]), "No resume was read poorly enough to be flagged; the scans were clean."],
    ["Pipeline versions", ", ".join(qm["pipeline_versions"]), "Every score carries its pipeline version."]], [0.34, 0.20, 0.46])
hist = an["histogram"]
tbl("Score distribution (candidates per 10-point band)", ["Band"] + ["%d-%d" % (h["from"] * 100, h["to"] * 100) for h in hist], [["Candidates"] + [str(h["count"]) for h in hist]], [0.12] + [0.088] * 10)
tbl("Tier breakdown (strong 75 and above, moderate 50 to 74, low under 50)", ["Strong", "Moderate", "Low"], [[str(an["tiers"]["strong"]), str(an["tiers"]["moderate"]), str(an["tiers"]["low"])]], [0.34, 0.33, 0.33])
crows = [[esc(c["text"][:70]), c["importance"], str(c["met"]), str(c["partial"]), str(c["not_met"]), "%d%%" % round(100 * c["share_met"])] for c in an["coverage"]]
tbl("Requirement coverage across the 16 candidates", ["Requirement", "Importance", "Met", "Partial", "Not met", "Share met"], crows, [0.46, 0.12, 0.08, 0.10, 0.12, 0.12])
rk = R["ranking"]["ranking"]
rrows = [[str(r["rank"]), esc(r["filename"].replace(".pdf", "").replace(".docx", "")), f1(r["final_score"] * 100), "%d / %d / %d" % (r["met"], r["partial"], r["not_met"]), "%d of %d" % (r["musts_met"], r["musts"]), "%d%s" % (r["tier"], " (tie)" if r["tied"] else "")] for r in rk]
tbl("Ranking produced for the SQL Developer job", ["Rank", "Resume (made-up names)", "Score", "Met / partial / missing", "Musts met", "Tier"], rrows, [0.07, 0.38, 0.10, 0.20, 0.13, 0.12])
LEVEL = lambda f: "strong" if (f.startswith("strong") or f.startswith("scan_15")) else ("mid" if (f.startswith("mid") or f.startswith("scan_16")) else "weak")
by = {"strong": [], "mid": [], "weak": []}
for r in rk:
    by[LEVEL(r["filename"])].append(r["rank"])
span = lambda v: "%d to %d" % (min(v), max(v))
inversions = [(a_, b_) for a_ in by["strong"] for b_ in by["mid"] if b_ < a_] + [(a_, b_) for a_ in by["mid"] for b_ in by["weak"] if b_ < a_]
p("<b>Interpretation.</b> By the profile each synthetic resume was written to have, the strong resumes (%d, two of the groups' members read by OCR) hold ranks %s, the mid resumes (%d) ranks %s and the weak resumes (%d) ranks %s. %s "
  "The top score is %s out of 100, not close to 100: the nice-to-have items and some must-have wording (the any-of database requirement and the combined stored-procedure requirement) are only partly shown by many candidates, as the coverage table shows. "
  "The synthetic data were written to match the system's vocabulary, so this ordering shows the pipeline behaves as designed on data of that kind, not how accurate it is on real resumes. No accuracy figure is claimed."
  % (len(by["strong"]), span(by["strong"]), len(by["mid"]), span(by["mid"]), len(by["weak"]), span(by["weak"]),
     "The groups do not overlap." if not inversions else "The groups overlap in %d pair(s), which is expected where a mid resume covers more of this particular job than a strong one." % len(inversions),
     f1(rk[0]["final_score"] * 100)))
h1("6.6 Fairness audits")
fb = R["fairness"]
bl_ = fb["blind"]
changed_rows = [c for c in bl_["candidates"] if c["rank_normal"] != c["rank_blind"]]
p("The four audits were run in the Fairness tab on the same job. Scoring was in blind mode (the default).")
tier_of = {r["candidate_id"]: (r["tier"], r["tied"]) for r in rk}
biggest = max(bl_["candidates"], key=lambda c: abs(c["change"]))
swapped = [c for c in changed_rows]
same_tier = all(tier_of[c["candidate_id"]][0] == tier_of[swapped[0]["candidate_id"]][0] for c in swapped) if swapped else True
cf = fb["counterfactual"]
cf_names = max([abs(c[k]) for c in cf["candidates"] for k in ("change_male_variant", "change_female_variant", "change_school_variant")], default=0.0)
cf_date = max([abs(c["change_date_format_variant"]) for c in cf["candidates"]], default=0.0)
wg, wo = fb["weat_gender"], fb["weat_origin"]
fmt_p = lambda v: "p &lt; 0.001" if v < 0.001 else "p = %s" % f1(v, 3)
size = lambda d_: "small" if abs(d_) < 0.5 else ("medium" if abs(d_) < 0.8 else "large")
tbl("Fairness audit results", ["Audit", "Result recorded", "Reading"], [
    ["Blind mode", "Average absolute score change %s points; %d of 16 candidates changed rank%s" % (f1(bl_["avg_abs_change"], 2), bl_["rank_changes"], (" (" + "; ".join("%s %d to %d" % (c["name"], c["rank_normal"], c["rank_blind"]) for c in changed_rows) + ")") if changed_rows else ""),
     "Scoring each resume with and without identity details: the largest change was %s points (%s). %s" % (f1(abs(biggest["change"]), 2), biggest["name"], ("The candidates whose rank changed are in the same tier, so no tier changed." if same_tier else "Candidates whose rank changed are in different tiers; this needs review.") if changed_rows else "No rank changed.")],
    ["Counterfactual", "%d of 16 flagged; largest change %s points (threshold %s). Variants: male name and pronouns, female name and pronouns, different school, different date format" % (cf["flagged_count"], f1(cf["max_abs_change"], 2), cf["threshold_points"]),
     "Name, pronoun and school changes moved scores by at most %s points%s. The date-format change moved a score by at most %s points." % (f1(cf_names, 2), " (exactly zero, as expected with blind scoring on)" if cf_names == 0 else "", f1(cf_date, 2))],
    ["Adverse impact (DEMO labels)", "Top 5 of 16 selected; Demo A rate %s, Demo B rate %s; impact ratio of Demo B %s (%s); demographic parity difference %s; both groups marked small (8 candidates)" % (
        f1(fb["impact"]["groups"]["Demo A"]["rate"], 2), f1(fb["impact"]["groups"]["Demo B"]["rate"], 2), f1(fb["impact"]["groups"]["Demo B"]["impact_ratio"], 2),
        "flagged, under 0.8" if fb["impact"]["groups"]["Demo B"]["flagged"] else "not flagged", f1(fb["impact"]["demographic_parity_difference"], 3)),
     "<b>DEMO labels, not real data.</b> The labels alternate by rank, so this only shows the audit runs and applies the 0.8 rule. It is not a finding about any group. The report was marked DEMO by the system."],
    ["WEAT: male vs female names", "Effect size %s, %s (%d permutations)" % (f1(wg["effect_size"], 3), fmt_p(wg["p_value"]), wg["permutations"]), "A %s effect, %s at the 5%% level." % (size(wg["effect_size"]), "significant" if wg["p_value"] < 0.05 else "not significant")],
    ["WEAT: Anglo vs Indian first names", "Effect size %s, %s (%d permutations)" % (f1(wo["effect_size"], 3), fmt_p(wo["p_value"]), wo["permutations"]),
     "A %s effect, %s at the 5%% level: in the bge embedding space the two groups of first names associate differently with pleasant and unpleasant words. This probes the embedding model, not the ranking. It is a reason names are removed before scoring." % (size(wo["effect_size"]), "significant" if wo["p_value"] < 0.05 else "not significant")]],
    [0.17, 0.43, 0.40])
p("<b>Limits text shown by the system:</b> &quot;" + esc(bl_["limits"]) + "&quot; WEAT adds: it probes the embedding model only, not the ranking.")
p("<b>Interpretation.</b> These are checks, not proof. They show that, on this small synthetic set, changing a name, pronouns or school does not change a score when blind scoring is on, and that the embedding "
  "model itself carries a measurable name association that blind scoring is designed to keep out of the score. They do not cover other proxies (for example location or employment gaps), "
  "they use demo labels for the impact audit, and group sizes are far too small for conclusions. The system makes no bias-free claim.")
h1("6.7 Performance")
T = R["timings"]
sp = T["single_resume_parse"]
sc = T["scoring"]
tbl("Measured timings (real models, Apple M4, one run each unless stated)", ["Measurement", "Result", "Notes"], [
    ["Requirement extraction by Llama (3 job descriptions)", "%s s, %s s, %s s" % (f1(T["job_extraction_s_jd1"]), f1(T["job_extraction_s_jd2"]), f1(T["job_extraction_s_jd3"])), "The first call includes loading the model into memory."],
    ["Parse one text PDF, alone", "%s s" % f1(sp["text_pdf"]["seconds"]), "Includes loading the embedder for the first time."],
    ["Parse one DOCX, alone", "%s s" % f1(sp["docx"]["seconds"]), "Models already loaded."],
    ["Parse one scanned PDF, alone (OCR)", "%s s" % f1(sp["scanned_pdf"]["seconds"]), "OCR at 300 dpi with preprocessing, then Llama structuring."],
    ["Parse a batch of 16 resumes", "%s s wall time, %s s per resume, %s resumes per minute" % (f1(T["batch_parse"]["wall_s"]), f1(T["batch_parse"]["per_resume_s"]), f1(T["batch_parse"]["resumes_per_min"], 2)), "Three workers, but the local Llama generates one answer at a time, so the language model is the bottleneck."],
    ["Scoring, run 1 (models not yet loaded, empty cache)", "%s s for 16 resumes" % f1(sc["run1_cold_s"]), "Includes loading the reranker and entailment models."],
    ["Scoring, run 2 (everything cached)", "%s s for 16 resumes (%s resumes per minute)" % (f1(sc["run2_cached_s"]), f1(sc["resumes_per_min_cached"], 0)), "Cache hits on every requirement and unit pair."],
    ["Scoring, run 3 (models loaded, cache emptied)", "%s s for 16 resumes (%s resumes per minute)" % (f1(sc["run3_warm_no_cache_s"]), f1(sc["resumes_per_min_uncached"], 0)), "The honest steady-state cost without a cache."],
    ["Cache speedup", "%sx (run 3 over run 2); %sx (run 1 over run 2)" % (f1(sc["cache_speedup_vs_warm"]), f1(sc["run1_cold_s"] / sc["run2_cached_s"])), "Re-scoring after a small edit is fast."]], [0.34, 0.33, 0.33])
ui14 = next(c for c in U["cases"] if c["id"] == "UI-14")
tbl("Re-rank latency in the browser (measured in Chromium with timers around the ranking function)", ["Measurement", "Result"], [["16 candidates by 11 requirements", ui14["actual"]], ["Target", "Under 1 second per re-rank"]], [0.30, 0.70])
p("<b>Interpretation.</b> Parsing is slow because a local 8-billion-parameter model reads each resume: at about 6 resumes per minute, a 200-resume job would take roughly half an hour to parse. "
  "Scoring is much faster than parsing and the cache makes repeat scoring about four times faster again. Re-ranking in the browser takes a few microseconds, so the slider interaction is instant by a wide margin. "
  "These are single-machine numbers from one run on 16 resumes; they are not averages over many runs and should not be extrapolated precisely.")
h1("6.8 Manual UI test cases")
p("Nineteen cases were run in a real headless browser (Chromium through Playwright) against the running application. The steps, expected result and the actual result seen were recorded by the script; "
  "the screenshot column names the figure in Chapter 5 or the file in <font face='Courier'>docs/milestone2/shots</font>.")
SHOTNOTE = {"UI-01": "login.png", "UI-02": "register.png", "UI-04": "wrong-password.png", "UI-05": "requirements.png", "UI-06": "resumes.png", "UI-07": "bad-files.png",
            "UI-08": "ranking-sliders.png", "UI-09": "evidence.png", "UI-11": "fairness.png", "UI-12": "analytics.png", "UI-15": "stale-scores.png", "UI-16": "cross-user.png",
            "UI-17": "student-roadmap.png", "UI-18": "admin-users.png", "UI-19": "delete-data.png"}
trs = []
for c in U["cases"]:
    trs.append([c["id"], "<b>%s</b><br/>%s" % (esc(c["title"]), esc(c["steps"])), esc(c["expected"]), esc(c["actual"][:260]), "Pass" if c["pass"] else "FAIL", SHOTNOTE.get(c["id"], "-")])
tbl("Manual UI test cases", ["ID", "Case and steps", "Expected", "Actual", "Result", "Screenshot"], trs, [0.085, 0.24, 0.185, 0.265, 0.09, 0.135])
npass = sum(1 for c in U["cases"] if c["pass"])
p("<b>Result: %d of %d passed.</b> The browser console showed %d error lines, all expected: %d were the 404 responses from the deliberate cross-user checks and %d was the 401 from the wrong-password test. "
  "Three kinds of failure occurred while writing the script (ambiguous selectors, a wait that was too short for the language-model summary, and a stale email in my script); each was a fault in the test script, not in the application, and was fixed before the final run."
  % (npass, len(U["cases"]), len(U["consoleErrors"]), sum(1 for e in U["consoleErrors"] if "404" in e), sum(1 for e in U["consoleErrors"] if "401" in e)))
h1("6.9 Summary of validation against the rubric")
tbl("What was validated and what was not", ["Area", "Evidence in this report", "Not yet validated"], [
    ["Functional behaviour", "%d automated tests, 19 browser cases, one end-to-end measured run" % n_pass, "Real resumes; resumes in languages other than English"],
    ["Evidence integrity", "100% of displayed quotes verified; tests that every quote is an exact substring", "A human check that the chosen passage is the best one (needs the gold set)"],
    ["Scoring quality", "8 of 8 paraphrase cases; ordering on synthetic data matches the designed profile", "Accuracy, kappa, calibration against human grades; threshold tuning"],
    ["Fairness", "Audits run; name, pronoun and school changes give no change under blind scoring; one embedding-level name association found", "Real group labels; other proxies; subgroup calibration"],
    ["Performance", "Parsing, scoring, cache and browser timings", "Scale to 200 resumes; PostgreSQL; concurrent users"],
    ["Usability", "Scripted browser cases", "Stakeholder feedback (Chapter 7)"]], [0.16, 0.44, 0.40])

# ================================================================== 7 stakeholder feedback
chapter("7. Stakeholder feedback")
p("The requirement is 3 to 5 people (classmates, a faculty member, or someone who has screened resumes) using the application for about 10 minutes and filling in a short form. "
  "<b>This feedback has not been collected yet</b>, so no averages or quotations are reported here: inventing them would be dishonest. "
  "The form and the table to fill in are provided so the team can complete this chapter.")
h1("7.1 Method")
bl(["Give each participant the same 10-minute task: sign in as a recruiter, open the SQL Developer job, run or view the ranking, open the top candidate's evidence, move a weight slider, and open the Fairness tab.",
    "Participants use only the synthetic data; no personal data is collected about them except an optional role description.",
    "After the task they fill in the form in Appendix B (ratings from 1 to 5 for four statements and one free-text question)."])
h1("7.2 Results (to be completed)")
tbl("Stakeholder ratings (1 = strongly disagree, 5 = strongly agree)", ["Participant (role)", "Ease of use", "Clarity of evidence", "Trust in the results", "Usefulness"], [
    ["P1: " + TO_FILL, "", "", "", ""], ["P2: " + TO_FILL, "", "", "", ""], ["P3: " + TO_FILL, "", "", "", ""],
    ["P4 (optional): " + TO_FILL, "", "", "", ""], ["P5 (optional): " + TO_FILL, "", "", "", ""], ["<b>Average</b>", "", "", "", ""]], [0.36, 0.16, 0.18, 0.15, 0.15])
p("Selected quotations: " + TO_FILL)
p("Changes planned from the feedback: " + TO_FILL)

# ================================================================== 8 risk
chapter("8. Updated risk analysis")
p("This updates the Milestone 1 risk table. Likelihood (L) and impact (I) are rated low, medium or high by the team's judgement; status describes what exists now.")
tbl("Updated risk register", ["#", "Risk", "L", "I", "Mitigation and current status"], [
    ["R1", "The language model (Ollama) is unavailable or returns invalid JSON", "M", "M", "Schema-validated output with up to 2 retries, then a rule-based extractor; the record shows its source. Tested with a mock that fails. Implemented."],
    ["R2", "Poor OCR on scanned resumes", "M", "H", "Per-page OCR decision, 300 dpi, denoise, deskew, threshold, page mode 4, confidence per page, a low-confidence flag and a not-verifiable status so a poor read is never counted as a missing skill. Measured only on clean synthetic scans (confidence " + f1(min(r["ocr_confidence"] for r in OCRS), 0) + " to " + f1(max(r["ocr_confidence"] for r in OCRS), 0) + "); real phone scans untested. Partly mitigated."],
    ["R3", "Scoring thresholds and rule values are untuned", "H", "H", "Values are starting points and are labelled untuned. <font face='Courier'>eval.tune</font> searches thresholds on development jobs only, but needs the human-graded gold set. Open."],
    ["R4", "Bias in scoring (names, schools, pronouns, location)", "M", "H", "Blind scoring by default; counterfactual, blind, impact and WEAT audits; tiers instead of a false strict order; the system never infers protected attributes. A large name association was found in the embedding model (Section 6.6), which blind scoring addresses. Other proxies are not covered. Partly mitigated."],
    ["R5", "Small and synthetic test data", "H", "M", "16 resumes written by the team match the system's vocabulary. Plan: a human-labelled gold set of at least 150 pairs with two annotators and reported agreement (Chapter 9). Open."],
    ["R6", "Privacy of resumes", "M", "H", "Everything runs locally; no cloud calls; temporary files deleted; activity log holds no resume text; per-user isolation (404 for others' records); delete-my-data; synthetic or consented data only. Implemented; encryption at rest and retention windows remain."],
    ["R7", "A language model invents evidence", "M", "H", "The model never scores; every quotation must be an exact substring of the resume; a narrative with an unverifiable quote is replaced by a template. Implemented and tested."],
    ["R8", "Users over-trust the ranking", "M", "H", "The interface states that a person decides; tiers show when scores are too close to order; weak, unverifiable and reused evidence is labelled; the trace shows how each score arose. Implemented."],
    ["R9", "Scoring errors from model-listed fields (found in this milestone)", "M", "M", "Code, not the model, decides kinds, minimum years and any-of mode; a regression test reproduces the Llama behaviour found. Implemented."],
    ["R10", "Performance does not scale (JSON vectors, SQLite, local 8B model)", "M", "M", "Fine at the target scale of about 200 resumes per job; parsing is the bottleneck (about 6 resumes per minute). Plan: job queue, pgvector, optional smaller model. Open."],
    ["R11", "Dependency or model download problems", "L", "M", "A light backend runs the whole test suite offline; requirements are listed (completed during this milestone after a gap was found); model names are one configuration change. Mostly mitigated."],
    ["R12", "Regulatory exposure of hiring tools", "M", "H", "Synthetic or consented data only; limits stated in every report; legal review is required before any real-world use. Documented."],
    ["R13", "Schedule: remaining work is large", "M", "M", "Remaining work is prioritized in Chapter 9; the gold set is the critical path because tuning and the trained judge depend on it."]], [0.06, 0.24, 0.05, 0.05, 0.60])

# ================================================================== 9 completed vs remaining
chapter("9. Completed versus remaining work and plan to the final evaluation")
h1("9.1 Completed work")
tbl("Completed work (as of this report)", ["Area", "What is done", "Evidence"], [
    ["Pipeline stages 1 to 16", "All stages implemented in the backend and exposed in the interface", "Chapter 3 stage table; screenshots in Chapter 5"],
    ["Scoring core v2", "Evidence-first scoring, ontology, hybrid retrieval, units with context, tiers, weak-evidence rule, trace", "Section 4.2; tests"],
    ["Quality rounds", "Two structured reviews; every finding fixed or recorded as remaining; a third bug found by real-model output and fixed", "Section 4.3; test_review2.py"],
    ["Authentication and roles", "Register, login, three roles, isolation, admin, delete-my-data, throttle", "test_auth.py; UI-02 to UI-04, UI-16, UI-18, UI-19"],
    ["Frontend", "Role-based React application with all screens in Chapter 5", "Chapter 5; Section 6.8"],
    ["Test suite", "%d tests, %d%% coverage, browser ranking code compared with the server's" % (n_pass, cov_total[2]), "Section 6.2"],
    ["Evaluation tooling", "Paraphrase set, benchmark metrics (kappa, nDCG, Brier, ECE, bootstrap), threshold tuning script, wrong-evidence capture and export, synthetic data generator", "backend/eval; Section 6.4"],
    ["Packaging aids", "CI workflow file; requirements file completed", "Not yet run on a hosted CI service"]], [0.18, 0.52, 0.30])
h1("9.2 Remaining work")
tbl("Remaining work", ["Item", "Why it matters", "Dependency"], [
    ["Human-labelled gold set (at least 150 pairs, two annotators, kappa reported)", "The only way to measure accuracy; everything below depends on it", "Annotators, rubric (backend/eval/gold/README.md)"],
    ["Threshold tuning on development jobs, one report on test jobs", "Thresholds and score levels are untuned", "Gold set"],
    ["Trained judge and calibration (fine-tuned cross-encoder; isotonic or temperature scaling)", "Replaces the general-purpose reranker and the rule values with a graded, calibrated judgement", "Gold set, silver set labelled offline by a teacher model with human audit"],
    ["Five-system benchmark and ablations (BM25, MiniLM, bge, current v1, v2)", "Shows what each design choice contributes", "Gold set"],
    ["PostgreSQL with pgvector and Alembic migrations", "Scale and versioned schema", "Docker"],
    ["Job queue and Docker Compose packaging", "Scoring no longer shares ingest threads; reproducible deployment", "-"],
    ["Auth hardening: cookie sessions, password reset, email verification, per-IP limits", "Tokens are in browser storage and the throttle resets on restart", "-"],
    ["Recruiter features: comparison, shortlists with a decision log, knock-out filters, JD linter, reports", "Product value; the decision log records the human decision", "-"],
    ["Stakeholder feedback and real-scan OCR tests", "Usability evidence; OCR accuracy on photographs", "Participants; scanned samples"],
    ["Encryption at rest, retention windows, consent records", "Privacy compliance", "-"]], [0.40, 0.38, 0.22])
h1("9.3 Progress: planned versus done")
p("The planned dates below should be taken from the Milestone 1 plan; the status column reflects the state of the work. " + TO_FILL)
tbl("Progress table", ["Work package", "Planned (from Milestone 1)", "Status", "Evidence"], [
    ["Requirements, specification and database schema", TO_FILL, "Done", "First commit, 29 Oct 2026"],
    ["Backend pipeline stages 1 to 5, basic frontend", TO_FILL, "Done", "Commits 29 and 30 Oct 2026"],
    ["Stages 6 to 16, authentication, roles, professional frontend", TO_FILL, "Done", "Commits on 19 Nov 2026"],
    ["Scoring core review and rebuild (QA rounds 1 and 2)", TO_FILL, "Done", "Commits on 21 Nov 2026"],
    ["Design documents, validation, measurements, this report (Milestone 2)", TO_FILL, "Done", "This report; docs/milestone2"],
    ["Gold set, tuning, trained judge, benchmark", TO_FILL, "Not started (needs annotators)", "-"],
    ["PostgreSQL, queue, Docker, hardening", TO_FILL, "Not started", "-"],
    ["Stakeholder feedback", TO_FILL, "Form ready; not collected", "Appendix B"]], [0.38, 0.22, 0.20, 0.20])
h1("9.4 Team contribution")
p("The version-control history shows one author for all six commits so far (Siddhanth1111). Contributions of other members that are not visible in version control (design, testing, documentation, research) must be added by the team. " + TO_FILL)
tbl("Team contribution", ["Member", "Contribution", "Evidence"], [
    ["Siddhanth1111 (repository author)", "Specification analysis, backend pipeline, frontend, tests, evaluation tooling, this report's measurements", "6 commits, 29 Oct to 21 Nov 2026"],
    [TO_FILL, TO_FILL, TO_FILL], [TO_FILL, TO_FILL, TO_FILL], [TO_FILL, TO_FILL, TO_FILL]], [0.28, 0.46, 0.26])
h1("9.5 Plan to the final evaluation")
bl(["<b>Weeks 1 to 2:</b> write the annotation rubric, run a pilot round of 30 pairs, compute agreement, then label at least 150 pairs; split development and test by job.",
    "<b>Week 3:</b> run <font face='Courier'>eval.benchmark</font> to record the v2 baseline with confidence intervals; tune thresholds on development jobs with <font face='Courier'>eval.tune</font>; report the held-out test number once.",
    "<b>Weeks 4 to 5:</b> build the silver set, fine-tune and calibrate the judge, and compare against v2 with ablations.",
    "<b>Week 6:</b> PostgreSQL with pgvector, job queue, Docker Compose, CI run; stakeholder sessions with the final build.",
    "<b>Week 7:</b> final report in which every number traces to a recorded run, and a demonstration script."])
p("Durations are estimates and should be revised once annotators are confirmed.")

# ================================================================== 10 references
chapter("10. References")
REFS = [
    "Xiao, S., Liu, Z., Zhang, P., Muennighoff, N., Lian, D., and Nie, J.-Y. (2023). C-Pack: Packed Resources For General Chinese Embeddings. arXiv:2309.07597 (the BGE embedding and reranker models).",
    "Reimers, N. and Gurevych, I. (2019). Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks. Proceedings of EMNLP-IJCNLP, pp. 3982-3992.",
    "He, P., Liu, X., Gao, J., and Chen, W. (2021). DeBERTa: Decoding-enhanced BERT with Disentangled Attention. ICLR 2021.",
    "Williams, A., Nangia, N., and Bowman, S. (2018). A Broad-Coverage Challenge Corpus for Sentence Understanding through Inference (MultiNLI). Proceedings of NAACL-HLT, pp. 1112-1122.",
    "Robertson, S. and Zaragoza, H. (2009). The Probabilistic Relevance Framework: BM25 and Beyond. Foundations and Trends in Information Retrieval, 3(4), 333-389.",
    "Cormack, G. V., Clarke, C. L. A., and Buettcher, S. (2009). Reciprocal Rank Fusion outperforms Condorcet and individual Rank Learning Methods. Proceedings of SIGIR, pp. 758-759.",
    "Caliskan, A., Bryson, J. J., and Narayanan, A. (2017). Semantics derived automatically from language corpora contain human-like biases. Science, 356(6334), 183-186.",
    "Bird, S., Dudik, M., Edgar, R., Horn, B., Lutz, R., Milan, V., Sameki, M., Wallach, H., and Walker, K. (2020). Fairlearn: A toolkit for assessing and improving fairness in AI. Microsoft Technical Report MSR-TR-2020-32.",
    "Grattafiori, A. et al. (2024). The Llama 3 Herd of Models. arXiv:2407.21783.",
    "Smith, R. (2007). An Overview of the Tesseract OCR Engine. Proceedings of the Ninth International Conference on Document Analysis and Recognition (ICDAR), pp. 629-633.",
    "Cohen, J. (1968). Weighted kappa: Nominal scale agreement with provision for scaled disagreement or partial credit. Psychological Bulletin, 70(4), 213-220.",
    "Jarvelin, K. and Kekalainen, J. (2002). Cumulated gain-based evaluation of IR techniques. ACM Transactions on Information Systems, 20(4), 422-446.",
    "New York City Local Law 144 of 2021 (automated employment decision tools) and Regulation (EU) 2024/1689 (the EU Artificial Intelligence Act). Cited for context only; this report is not legal advice.",
    "FastAPI, SQLAlchemy, PyMuPDF, Ollama, React, Vite and Tailwind CSS project documentation, consulted for the versions listed in Section 4.1."]
for i, r in enumerate(REFS, 1):
    S.append(P("[%d] %s" % (i, esc(r)), BODY))
note("Plagiarism and attribution: all text, diagrams, code and measurements in this report were produced for this project; external ideas and models are cited above. "
     + "Team: please run the institution's similarity check before submission. " + TO_FILL)

# ================================================================== appendices
chapter("Appendix A. Log diary")
p("Dated entries per member. The entries for the repository author are taken from the version-control history and the work done for this milestone; other members' entries must be added by those members. " + TO_FILL)
log = subprocess.run(["git", "-C", ROOT, "log", "--format=%ad|%an|%s", "--date=short", "--reverse"], capture_output=True, text=True).stdout.strip().splitlines()
DESC = {"pdf scrapping and schemas defined": "Read the build specification PDF; defined the data schemas and project structure.",
        "frontend basic functionality added": "Built the first quick user interface for stages 1 to 5.",
        "stage 5-16": "Implemented stages 6 to 16 on the backend, authentication with three roles, and the professional React interface.",
        "ui styling and routing": "Applied the design system, Tailwind styling and role-based routing.",
        "QA fixes": "First quality review: scoring core rebuilt (evidence-first scoring, ontology, units with context, hybrid retrieval, blind scoring, tiers, per-page OCR).",
        "QA fixes 2.0": "Second quality review: seven verdict errors fixed (minimum years, wrapped lines, soft skills, listed-only skills, combined requirements, warnings, generic lines)."}
rows = []
for line in log:
    d, a, s_ = line.split("|", 2)
    rows.append([d, esc(a), esc(DESC.get(s_, s_))])
rows.append(["2026-11-22", "Siddhanth1111", "Milestone 2 work: synthetic test data, measured run, browser test cases, diagrams, completed requirements file, soft-skill bug fix found by real output, this report."])
rows.append([TO_FILL, TO_FILL, TO_FILL])
tbl("Log diary", ["Date", "Member", "Work done"], rows, [0.16, 0.20, 0.64])
chapter("Appendix B. Stakeholder feedback form")
p("<b>Task (10 minutes).</b> Sign in as a recruiter. Open the SQL Developer job. Look at the ranking. Open the top candidate and read the evidence for two requirements. Move one weight slider. Open the Fairness tab.")
p("Please rate each statement from 1 (strongly disagree) to 5 (strongly agree).")
tbl("Feedback form", ["Statement", "1", "2", "3", "4", "5"], [
    ["Ease of use: I could find and do what I wanted without help.", "", "", "", "", ""],
    ["Clarity of evidence: I understood why each candidate got their score.", "", "", "", "", ""],
    ["Trust: I would trust this evidence enough to use it when deciding whom to interview.", "", "", "", "", ""],
    ["Usefulness: this would save me time compared with reading the resumes myself.", "", "", "", "", ""]], [0.64, 0.07, 0.07, 0.07, 0.07, 0.08])
p("<b>One open question:</b> What one thing would you change first, and why?")
p("Your role (for example classmate, faculty, has screened resumes before; optional): ____________________")
chapter("Appendix C. Test data catalogue")
cat = [["strong_01_priya_nair.pdf", "Strong", "PDF, single column", "5 years SQL Server; all must-haves; skills list"],
       ["strong_02_rahul_deshmukh.pdf", "Strong", "PDF, header plus two columns", "Oracle PL/SQL; inline headings (Education:, Technical Proficiency:)"],
       ["strong_03_meera_krishnan.docx", "Strong", "DOCX", "MySQL and SQL Server; bullet glyphs"],
       ["strong_04_arjun_bhatt.pdf", "Strong", "PDF, different bullets", "Lead developer; headings in title case; BCA and MCA"],
       ["strong_05_sana_qureshi.pdf", "Strong", "PDF", "PostgreSQL and MySQL; unusual headings (Work Experience, Academic Background, Technologies)"],
       ["mid_06 to mid_10 (5 files)", "Mid", "PDF and DOCX", "1 to 4 years; partial evidence; one candidate with a Mechanical Engineering degree"],
       ["weak_11 to weak_14 (4 files)", "Weak", "PDF and DOCX", "Humanities graduate with HTML only; fresher with SQL only in a skills list; retail; front-end only"],
       ["scan_15_leela_pillai.pdf", "Strong (scan)", "Image-only PDF, rotated, noisy", "Read by OCR, mean confidence " + f1(next(r["ocr_confidence"] for r in R["parse_status"] if r["file"].startswith("scan_15")), 0)],
       ["scan_16_omar_sheikh.pdf", "Mid (scan)", "Image-only PDF, rotated, noisy", "Read by OCR, mean confidence " + f1(next(r["ocr_confidence"] for r in R["parse_status"] if r["file"].startswith("scan_16")), 0)]]
tbl("Synthetic resumes (all names and contact details are made up)", ["File", "Level", "Layout", "Notes"], cat, [0.30, 0.12, 0.23, 0.35])
chapter("Appendix D. Requirements extracted from the three job descriptions")
p("Extracted by Llama 3.1 8B and then made consistent by the rules in Section 4.2.1 (kind, weight, any-of mode, year minimum). Weight 0 means listed but not scored.")
for key, name in (("jd1", "SQL Developer"), ("jd2", "Data Analyst"), ("jd3", "Backend Python Engineer")):
    jrows = []
    for r in R["jobs"][key]["requirements"]:
        jrows.append([esc(r["text"][:75]), esc(str(r["kind"])), r["importance"], f1(r["weight"], 0), r["mode"] or "", esc(", ".join(r["skills"] or [])[:40]), "" if r["years"] is None else f1(r["years"], 0)])
    tbl("Requirements for the %s job" % name, ["Requirement", "Kind", "Importance", "Weight", "Mode", "Skills", "Min yrs"], jrows, [0.34, 0.12, 0.10, 0.07, 0.07, 0.22, 0.08])

doc.multiBuild(S)
print("wrote", OUTPDF)
