# -*- coding: utf-8 -*-
"""Formats the team's humanized text (Skillsync HUMANIZED TXT.pdf) in the style of the 12-page report.
The wording is taken verbatim from that PDF; only layout (headings, tables, figures, captions) is added."""
import os
from html import escape
from PIL import Image
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak, Frame, Image as RLImage, KeepTogether, Paragraph, Spacer, Table, TableStyle
import report_lib as L
from report_lib import BODY, CELL, CHAPTER, Doc

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
X = lambda s: escape(s, quote=False)
B = ParagraphStyle("b", parent=BODY, fontSize=12, leading=18, spaceAfter=3)
HH = ParagraphStyle("hh", parent=CHAPTER, fontSize=16, leading=19, spaceAfter=3, spaceBefore=2)
H = ParagraphStyle("h", parent=L.H1, fontSize=12, leading=16, spaceBefore=3, spaceAfter=2)
CAP = ParagraphStyle("c", parent=L.CAPTION, fontSize=11, leading=12.5, spaceBefore=1, spaceAfter=3)
TIT = ParagraphStyle("t", fontName="TNR-B", fontSize=16, leading=20, alignment=TA_CENTER, spaceAfter=2)
SUB = ParagraphStyle("s", fontName="TNR", fontSize=12, leading=15, alignment=TA_CENTER, spaceAfter=1)
BUL = ParagraphStyle("bl", parent=B, leftIndent=14, bulletIndent=3, spaceAfter=1, leading=16.5)
doc = Doc(os.path.join(ROOT, "SkillSync Milestone 2 Report (humanized, formatted).pdf"))
doc.leftMargin, doc.rightMargin, doc.topMargin, doc.bottomMargin = 2.3 * cm, 2.0 * cm, 2.0 * cm, 1.9 * cm
W = L.PAGE_W - 4.3 * cm
doc.pageTemplates[0].frames = [Frame(2.3 * cm, 1.9 * cm, W, L.PAGE_H - 3.9 * cm, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)]
S = []
FIG = lambda n: os.path.join(HERE, "fig", n); SH = lambda n: os.path.join(HERE, "shots", n)

def chap(t, need=5): S.append(CondPageBreak(need * cm)); S.append(Paragraph(X(t), HH))
def h(t): S.append(CondPageBreak(3 * cm)); S.append(Paragraph(X(t), H))
def p(t): S.append(Paragraph(X(t), B))
def pl(label, rest): S.append(Paragraph("<b>%s</b> %s" % (X(label), X(rest)), B))
def bl(label, rest): S.append(Paragraph("<b>%s</b> %s" % (X(label), X(rest)), BUL, bulletText="•"))
def tb(cap, head, rows, w, fs=8.6, raw=()):
    doc.tab_no += 1
    c = ParagraphStyle("c9", parent=CELL, fontSize=fs, leading=fs + 1.4); cb = ParagraphStyle("c9b", parent=c, fontName="TNR-B")
    data = [[Paragraph(X(x), cb) for x in head]] + [[Paragraph(x.replace("&lt;super&gt;", "<super>").replace("&lt;/super&gt;", "</super>") if "<super>" in x else X(x), c) for x in r] for r in rows]
    t = Table(data, colWidths=[x * W for x in w], repeatRows=1)
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#555555")), ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dfe6f2")), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("LEFTPADDING", (0, 0), (-1, -1), 2.5), ("RIGHTPADDING", (0, 0), (-1, -1), 2.5), ("TOPPADDING", (0, 0), (-1, -1), 1.1), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.1)]))
    S.append(CondPageBreak(2.6 * cm))
    S.append(Paragraph(X(cap), ParagraphStyle("ct", parent=L.CAPTION_T, keepWithNext=0, fontSize=11, leading=12.5, spaceBefore=4, spaceAfter=2)))
    S.append(t); S.append(Spacer(1, 3))
def fig(paths, h_cm, cap):
    paths = [paths] if isinstance(paths, str) else paths
    ims = [Image.open(x) for x in paths]; ws = [im.size[0] / im.size[1] * h_cm for im in ims]
    k = min(1.0, (W / cm - 0.3 * len(ims)) / sum(ws))
    cells = [RLImage(x, width=w_ * k * cm, height=h_cm * k * cm) for x, w_ in zip(paths, ws)]
    doc.fig_no += 1
    S.append(KeepTogether([Table([cells], style=[("LEFTPADDING", (0, 0), (-1, -1), 1), ("RIGHTPADDING", (0, 0), (-1, -1), 1), ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]),
                           Paragraph("Figure %d: %s" % (doc.fig_no, X(cap)), CAP)]))

# ------------------------------------------------------------------ title block
S.append(Paragraph("Skillsync", TIT))
S.append(Paragraph("CSET400C Capstone Project Nov 2026", SUB))
S.append(Paragraph("Mehak, Aditi Srivastava and Siddhanth Chauhan. Mentee: Dr. Priyanka Gaba. Group: g277.", SUB))
S.append(Spacer(1, 3))
# ------------------------------------------------------------------ INTRODUCTION
chap("INTRODUCTION", 3)
p("SkillSync allows a recruiter to enter a job brief. Then, resumes can be analysed in various formats including PDF, DOCX and/or scanned. SkillSync detects a relevant resume section, confirms that there is a relevant quote and subsequently analyses this. Candidates are analysed and ranked. Students can also analyse their resume and identify appropriate jobs. They can then formulate a student development plan. An administrator will manage accounts. Human analysis is always carried out and no language models are utilised.")
pl("Summary of proposal:", "There are 16 processes, namely upload, analyse, taxonomy, job analysis, chunking, embedding, querying, re-ranking, verification, analyse, band, explain, learning, fairness, student and analytics. Quotes must precisely align with resume text. Conclusions must not be drawn about protected attributes. Taxonomy and weightings should be combined in one file. There are 16 processes, 3 sections and a React interface. Synthetic data has been employed for testing. From milestone 1, the analysing process has been completely re-designed. Initial, bullet-point (contextual) analysis, hybrid query, default identity-blind analysis and page-wise OCR are all part of this. Banding is also undertaken.")
tb("Table 1: Link to United Nations Sustainable Development Goals", ["SDG", "Link"], [
    ["8 Decent work", "Analyses skills in various formats and is therefore applicable to unconventional resumes."],
    ["10 Reduced inequalities", "Identity-blind analysis is undertaken along with fairness auditing, in an attempt to reduce the influence of name, gender and school. As above, this does not definitively confirm fairness."],
    ["4 Quality education", "Students can ascertain areas for which they require further skills and so construct a priority development plan."],
    ["9 Innovation and infrastructure", "An independent open-source solution is used to illustrate how language models can securely be utilised within recruitment data."]], [0.27, 0.73])
# ------------------------------------------------------------------ FINAL REQUIREMENTS
chap("FINAL REQUIREMENTS", 5)
tb("Table 2: Functional requirements for each role (see test cases for reference numbers)", ["ID", "Role", "Requirement"], [
    ["FR-A1..A5", "All", "Users can register as either a recruiter or student. Incorrect email and/or password will prompt one error message. Temporary tokens are signed. Access is controlled. Users are separated (other users receive a 404 error when attempting to see their data). Users can remove data. Page access is restricted."],
    ["FR-R1, R2", "Recruiter", "Create a job. This can be based around a hard skill, experience, education or a soft skill or responsibility. Priority, minimum years of experience and/or ‘any of’ and ‘all of’ can be defined. Alterations can be made. Default weights are 3, 2 and 1. Source information is provided. More than 15 analysed requirements triggers an alert."],
    ["FR-R3, R4", "Recruiter", "Upload up to 200 x 10MB PDF and/or DOCX resumes. Whilst file types can be restricted, bulk uploading is permitted. Scanned PDF resumes are analysed using OCR, alongside associated confidence data. Files with low confidence provoke an alert."],
    ["FR-R5..R8", "Recruiter", "Undertake initial analysis. An alert is raised if a job is altered and re-analysed. Candidates are banded. Instant re-ranking can also be carried out (again without server connection) by manipulating a slider. Summary verification comprises confirmed quote, highlighted sentence and yes/no lists. Soft skills and responsibilities can be viewed, although these are not analysed."],
    ["FR-R9..R12", "Recruiter", "A ‘bad evidence’ button contributes to a forthcoming gold dataset. Identity-blind, counterfactual and impact (with or without consent/demo tag) auditing is conducted. Voluntary learning analysis is available. Cross and job specific analytics are accessible. CSV exporting adheres to formula requirements. Semantic querying is supported."],
    ["FR-S1..S4", "Student", "Upload resume. Analyse for relevant jobs. Student development is displayed and can be broken down into initial, subsequent and further development. Tagged ‘what if’ analysis is visible. Student data is not retained. Plain text lists are prohibited."],
    ["FR-D1, D2", "Admin", "Access user and statistical data. Log in information and volume is recorded. Users (and their data) can be deleted. Access to recruiter and student pages is prohibited."]], [0.14, 0.11, 0.75])
tb("Table 3: Non-functional requirements", ["ID", "Description and validation method"], [
    ["NFR-1 Security", "bcrypt and signed temporary tokens. Login is controlled. Fake, outdated and no algorithm tokens are tested."],
    ["NFR-2 Privacy", "Modelling is self-contained. Uploaded data is deleted post-analysis. Resume text is not retained. Only synthetic and/or consented data is used."],
    ["NFR-3 Explainability", "Quotes are an exact section of resume text. All analyses include an audit trail. Narratives can solely refer to validated text."],
    ["NFR-4 Fairness", "Default identity-blind analysis is implemented. Audit reports highlight the constraints of this type of analysis. Conclusions are not drawn about protected attributes."],
    ["NFR-5 Performance", "Secondary ranking can be instantly (under 1 second) manipulated in the browser. Analysis and analysis duration is monitored and analysed (see 6.5). No throughput target is specified."],
    ["NFR-6 Reliability", "Alternative rules can be implemented should a language model malfunctions. Upload and analysis difficulties are notified. Lightweight modelling backend facilitates offline testing."],
    ["NFR-7 to 9", "Usability (including access control, error and blank message provision). Maintainability (centralised configuration file and stratified coding). Portability (laptop capability). Default database: SQLite."]], [0.17, 0.83])
# ------------------------------------------------------------------ SYSTEM DESIGN
chap("SYSTEM DESIGN", 6)
p("A React 19 front-end communicates with a FastAPI back-end, which in turn links with a SQLAlchemy (SQLite) database. Furthermore, 4 local models are used; Llama 3.1 8B (Ollama), bge embedder, bge re-ranker and DeBERTa entailed model. Banding is also calculated in-browser (it has been confirmed that this produces identical results). Therefore no server communication is necessary for secondary ranking.")
fig(FIG("architecture.png"), 8.8, "System design involving browser, FastAPI, database, Ollama language model, embedder, re-ranker and entailed model.")
fig(FIG("pipeline.png"), 6.6, "Sixteen-stage process (ingestion (steps 1-5); evidence (steps 6-9); analysis/banding (steps 10-12); and extension (steps 13-16)).")
fig([FIG("usecase.png"), FIG("dfd1.png")], 10.6, "Use case (for the 3 roles) (left) and level 1 data flow (right).")
fig([FIG("dfd0.png"), FIG("flowchart.png")], 7.8, "Level 0 (context) data flow and analysis flowchart (re-rank, retrieve, verify, analyse, band).")
fig([FIG("sequence.png"), FIG("er.png")], 9.6, "Sequence diagram (resume upload, analysing and evidence review). Entity relationship diagram (backend/app/db.py) depicting the 13 tables.")
tb("Table 4: Module design", ["Module", "Functionality", "Input", "Output"], [
    ["parsing", "Analysis and page-wise OCR. Pre-processing", "File path", "Text and page OCR with confidence"],
    ["chunking", "Sectioning and bullet point generation with role context", "Resume text", "Unit (section, text, context and dates)"],
    ["taxonomy", "Skill ontology. Synonyms, derived skills, methods and tools are available", "Skill, text", "Direct/inferred, method and/or related or none"],
    ["retrieval", "Hybrid (BM25 and dense) querying. Internal secondary ranking is performed. Top 8 units are kept.", "Query vector, text and units", ""],
    ["rerank", "Across-encoder pairwise comparison of requirement and unit analysis. Results are cached", "Text pairs", "Scores (between 0 and 1)"],
    ["verify", "Exact text comparison. Entailment review of supporting sentence", "Quote, resume and requirement", "Validation indication and probability"],
    ["scoring", "Requirement analysis, beginning with evidence. Status and audit trail are presented", "Requirements, units and profile", "One requirement row"],
    ["ranking", "Weighted average. Deduction for sure non-fulfilment of must-have requirements. Banding. Skills deficits are identified.", "Scores, weights and thresholds", "Banded rows and skills deficits"],
    ["explain", "Requirement prioritisation. Skills deficits. Narratives with source tagging", "Scores and resume text", "Explanatory text with source tag"],
    ["fairness", "Identity-blind, counterfactual and impact (with or without consent/demo tag) auditing", "Scores, text and tags", "Audit report identifying restrictions"],
    ["student", "Student development and what if analysis", "Scores and extra text", "Phases. Pre and post-analysis scores"],
    ["analytics", "Spread, scope and quality. Exporting and searching", "Archived scores", "Chart, CSV and hit data"]], [0.10, 0.40, 0.24, 0.26], fs=8.2)
# ------------------------------------------------------------------ TECHNOLOGY AND IMPLEMENTATION
chap("TECHNOLOGY AND IMPLEMENTATION", 7)
tb("Table 5: Technologies and reasons for their selection", ["Layer", "Technology", "Reason(s)"], [
    ["API", "FastAPI, Uvicorn and Pydantic v2", "Schema validation. One class for configuration with the option to override environment variables."],
    ["Database", "SQLAlchemy 2 and SQLite (WAL)", "Easy laptop set-up. Multiple writers and one or more readers can be accommodated using WAL. ORM guarantees PostgreSQL compatibility."],
    ["Security", "bcrypt and PyJWT", "Slow, salted password encryption. Stateless temporary token production."],
    ["Files and OCR", "PyMuPDF, python-docx, Tesseract and Pillow", "Column alignment. Page images (and associated word confidence) are analysed. DOCX tables, text boxes and headers are supported."],
    ["Models", "Llama 3.1 8B (Ollama), bge-base-en-v1.5, bge-reranker-base and DeBERTa-base-MNLI", "All models are local so data is never sent. Cross encoder simultaneously evaluates a requirement and passage."],
    ["Statistics", "scikit-learn, Fairlearn and NumPy", "Optional learning analysis (combined with cross-validation). Illustration of demographic parity difference."],
    ["Front-end", "React 19, Vite, Tailwind, React Router and lucide-react", "Rolespecific pages. Design tokens are employed for styling. Rapid application development."],
    ["Testing", "pytest, pytest-cov and Playwright", "Backend testing and coverage. Automated browser testing."]], [0.13, 0.37, 0.50])
pl("Evidence-driven analysis is central.", "Appropriate resume units are analysed for skills. Should a skill be mentioned in passage text, it is attributed a score of 0.85. If a skill is solely cited in skills text, then it is awarded either 0.5 or partial score. Named methods and relevant tools are respectively assigned 0.5 and 0.35. Where there is no evidence a score of 0.45 is given. Experience (where provided) reflects how long an individual has had a particular skill in proportion to the required amount of experience. Under achievement is not possible in this category. Education scores are generated by comparing a person’s degree level with the aspired level. Partial evidence is limited to partial scores. Although soft skills and responsibilities are denoted, these are not analysed. Basic scores can vary.")
pl("Hybrid querying and verification.", "Units are bullet points with context. Dense and BM25 queries are executed on an applicant’s units for each requirement. Following this, an internal secondary ranking system (reciprocal rank 1/(60 + rank) for each list) is used. The best 8 units are extracted for cross-encoder analysis. The emphasised unit must be an exact sub-string of analysed text. Sentence support is confirmed by entailment. One unit can support up to 3 requirements. Candidate banding is calculated by multiplying an applicant’s weighted average requirement analysis score by 0.9. An extra 0.9 point is subtracted for each confidently unmet must-have requirement. Candidates who score within 2 points are banded equivalently.")
pl("Quality testing.", "Following 2 structured quality assurance sessions (which recognised 60 and then 7 issues), improvements have been implemented using regression testing. During the production of this report, 2 issues were identified and rectified. Although soft skills were recognised by the model as skills, these continued to be analysed. Secondly, short resumes were erroneously having their OCR applied. Lastly, due to a new cloning problem, the requirements file has been completed.")
# ------------------------------------------------------------------ MVP SHOWCASE
chap("MVP SHOWCASE", 6)
p("Live system screen shots were taken. This was run using 16 synthetic resumes and the SQL Developer job description. All names are fictional.")
fig([SH("login.png"), SH("requirements.png"), SH("resumes.png")], 5.4, "Login. Modification of requirement (type, any of and non-analysed). Resume upload and file and OCR status.")
fig([SH("ranking-sliders.png"), SH("evidence.png"), SH("fairness.png")], 5.4, "Banding and weighting sliders. Verification summary with validated quote and audit trail. Fairness tab.")
fig([SH("analytics.png"), SH("student-roadmap.png"), SH("admin-users.png")], 5.4, "Job analytics. Student development and what if analysis. Admin user list.")
# ------------------------------------------------------------------ TESTING
chap("TESTING, VALIDATION AND RESULTS", 6)
p("The testing environment comprises an Apple M4 laptop, Python 3.9 and Llama 3.1 8B (Ollama). Lightweight mock models and synthetic data are utilised for automated testing. However, real models are used for running, paraphrasing and browser testing. Testing data incorporates 16 synthetic resumes (5 high, 5 medium and 4 low - exhibiting differing formats), 3 job briefs (SQL Developer, Data Analyst and Backend Python Engineer) and all have fictional names and contact details.")
tb("Table 6: Synthetic test data (fictional names and example.com emails). Back-end/eval/synthetic.py was used to generate this data.", ["Files", "Level", "Format and attributes", "Purpose"], [
    ["strong_01-strong_05 (4 PDFs and 1 DOCX)", "High", "One, header and 2 column. Embedded headers (for example, Education: ). Unusual bullets. New lines. Unconventional headers.", "To test data format resilience. All must-haves should be fulfilled."],
    ["mid_06-mid_10 (4 PDFs and 1 DOCX)", "Medium", "Experience (1-4 years). Partial evidence. One mechanical engineering degree.", "To test partial and non-fulfilment."],
    ["weak_11-weak_14 (3 PDFs and 1 DOCX)", "Low", "Humanities. SQL only skills, a fresher. Retail. Front-end only.", "Skills only listings should not be regarded as fulfilled."],
    ["scan_15, scan_16", "High and medium", "Images only. Distorted and noisy PDFs.", "To test OCR. (Average confidence levels were: 93.5 and 95.2)"],
    ["jd1 SQL Developer, jd2 Data Analyst and jd3 Backend Python Engineer", "-", "Headers, bullet points, year range, any of lists, soft skills and benefit text.", "To extract requirements."]], [0.26, 0.10, 0.38, 0.26], fs=8.2)
h("6.1 Automated testing and application creation")
T7 = [["analytics", "Analytics, CSV and search", "5", "5", "paraphrase", "Paraphrase set", "2", "1"],
      ["api", "Upload, analyse and status", "9", "9", "parsing", "Parsing and OCR", "12", "12"],
      ["auth", "Authentication, roles, data separation and privacy", "19", "19", "pipeline_api", "Matrix and quote HTTP", "13", "13"],
      ["chunking", "Chunking (v1)", "8", "8", "pipeline_v2", "Analysis v2, page-wise OCR and DOCX", "22", "22"],
      ["dates", "Dates and years", "5", "5", "rank_parity", "Python and JS ranking", "1", "1"],
      ["eval_metrics", "Kappa, nDCG and tuning", "7", "7", "requirements_v2", "Requirement types and ranges", "9", "9"],
      ["extraction", "LLM analysis and re-trying", "13", "13", "retrieval_v2", "Hybrid querying", "3", "3"],
      ["fairness", "Fairness auditing", "9", "9", "review2", "Second QA session", "13", "13"],
      ["fallback", "Rule-based alternatives", "6", "6", "scoring_core", "Analysis and banding", "17", "17"],
      ["learning", "Learning analysis", "6", "6", "student", "Student mode", "7", "7"],
      ["ontology", "Ontology", "12", "12", "units_v2", "Units and headers", "6", "6"]]
tb("Table 7: pytest -v --cov=app: 203 tests have passed, 1 has been skipped and none have failed. Statement coverage: 93%", ["Module", "Area", "n", "Tests passed.", "Module", "Area", "n", "Tests passed"], T7, [0.13, 0.26, 0.05, 0.08, 0.15, 0.22, 0.05, 0.06], fs=8)
tb("Table 8: Coverage by package (statements, misses and cover). Complete package coverage table is available in docs/milestone2/out/pytest.txt", ["Package", "Stmts", "Miss", "Cover", "Package", "Stmts", "Miss", "Cover"], [
    ["app/ init .py", "0", "0", "100%", "app/routers", "683", "39", "94%"],
    ["app/cli.py", "65", "23", "65%", "app/schemas.py", "153", "0", "100%"],
    ["app/config.py", "61", "1", "98%", "app/security.py", "55", "7", "87%"],
    ["app/db.py", "178", "7", "96%", "app/services", "2149", "180", "92%"],
    ["app/deps.py", "44", "0", "100%", "TOTAL", "3431", "257", "93%"],
    ["app/main.py", "43", "0", "100%", "", "", "", ""]], [0.20, 0.08, 0.08, 0.10, 0.20, 0.08, 0.08, 0.10], fs=8)
fig(FIG("build_success.png"), 2.9, "npm run build. Build for production was successful.")
h("True model regression: paraphrase set")
tb("Table 9: python -m eval.paraphrase (As expected, 8 of 8 were fulfilled). Note: Ontology synonyms have specifically been formulated for these scenarios. Thus this constitutes a regression test, not an example of generalisability. Given that stakeholder management is a soft skill, this was noted on a resume but not analysed.",
   ["Requirement", "Resume text", "Expected", "Actual", "Score", "Result"], [
    ["Query optimisation and performance tuning", "Optimised SQL queries by examining execution plans and implementing indexes", "met", "met", "0.85", "Pass"],
    ["Good knowledge of RDBMS", "Designed schemas for PostgreSQL and MySQL", "met", "met", "0.85", "Pass"],
    ["CI/CD pipelines", "Automated builds and deployments using Jenkins", "met", "met", "0.85", "Pass"],
    ["Stakeholder management", "Worked with business teams to establish scope and priorities", "unscored", "unscored", "-", "Pass"],
    ["Machine learning", "Trained a logistic regression model to forecast customer churn", "partial", "partial", "0.50", "Pass"],
    ["Kafka", "Established a RabbitMQ based stream intake mechanism", "not_met or partial", "partial", "0.35", "Pass"],
    ["Python", "Wrote scripts in Perl for automation", "not_met", "not_met", "0.00", "Pass"],
    ["3+ years’ backend experience", "Developed backend services (role 2021-2023)", "met", "met", "1.00", "Pass"]], [0.22, 0.34, 0.14, 0.11, 0.09, 0.10])
h("Internal quality data (SQL Developer job, 16 resumes, 144 requirement-candidate cells)")
tb("Table 10: Data from Analytics tab", ["Metric", "Value"], [
    ["Valid quote percentage", "81 of 81 = 100.0%. Only valid quotes are shown. Of the 144 cells, 81 contained evidence (no evidence was identified for the remaining cells)."],
    ["Evidence reuse, weakness and non-verifiability", "7.6%, 11.1% and 0.0% respectively."],
    ["Score distribution (number of candidates in each 10 point 0-100 band)", "0-10: 3, 20-30: 1, 30-40: 1, 40-50: 5, 50-60: 1, 60-70: 2, 70-80: 2, 80-90: 1"],
    ["Band distribution", "3 high (>75), 3 moderate (50-74) and 10 low (<50)."],
    ["Candidates fulfilling requirements", "75% have 3-5 years’ SQL development experience. Individuals with good SQL skills (including jo) 25%. Those with stored procedure experience 38%. Optimised queries and indexing 25%. SQL Server, Oracle or MySQL 69%. Degree in Computer (bachelor’s) 100%. Experience of SSIS or other 12%. Python scripting 12%. Power BI or Tableau 12%."],
    ["Profile banding", "Top 86.0. High (58-86), moderate (34-48), low (9-22) (out of 100)."]], [0.34, 0.66])
h("Overview")
p("Resumes are ranked and audited, and quotes within them have been checked. Therefore, the system works well and with suitable data. This is however, not a test of accuracy.")
h("Fairness audit (see tab. Fairness, option: blind scoring on)")
tb("Table 11", ["Audit result", "Observation"], [
    ["Blind", "2 out of 16 resumes were swapped. Mean absolute difference = 0.17. Highest difference = 2.38. (Rahul Deshmukh) These resumes fall into the same band."],
    ["Counterfactual", "0 out of 16 resumes were flagged (flag line= 2.0). Maximum difference = 0.10. Name, pronoun and school sub-variant = 0.00. As expected, blind scoring on resulted in a maximum score difference of 0.1. Date format resulted in this maximum difference."],
    ["Impact (DEMO labels)", "Top 5. Demo A = 0.38, Demo B = 0.25. Ratio = 0.67 (flagged if <0.8). Difference in parity = 0.125. Dummy labels have been used. Small groups of 8. This shows that the audit feature works."],
    ["WEAT (embedding model)", "Male/female name association d = 0.36 (p=0.24). Anglo/Indian name association d = 1.91 (p<0.001). Strong name associations are evident in the embedding model and so names are excluded from scoring. This is a model, not a ranking, evaluation."]], [0.20, 0.80])
p("There are limitations to the system. Audits can be performed on both consensual and demo group labels. Basic text changes are also made. Proxy data such as school, address and unemployment are not evaluated. Nor does this guarantee fairness in operation. An audit flag should stimulate human investigation. It is not claimed that the system is bias free.")
h("Performance (Apple M4, real models; one run each)")
tb("Table 12", ["Measurements", "Results"], [
    ["One resume Parsing and scanning Text (PDF/DOCX) PDF (OCR)", "37.8 s / 8.8 s / 9.8 s (the first includes loading the embedder)"],
    ["16 resumes (3 people - Llama is the limiting factor)", "Total time = 127.2 seconds (7.9 seconds per resume) = 7.55 resumes per minute."],
    ["16 resume scoring (initial, cached and warmed models. Empty cache.)", "12.6/2.1/7.7 seconds. Caching provides a 3.7x speed boost. Thus 462 and 124 resumes can be scored per minute (cached and un-cached respectively)."],
    ["Browser re-ranking (Timer encompassing rankCandidates function. 2000 iterations.)", "Mean time for 16 resumes = 0.006 milliseconds. For 200 resumes = 0.30 milliseconds. (Goal is to reduce this to under 1 second.)"]], [0.42, 0.58])
h("Analysis")
p("Parsing is slow given that the on-site model has 8 billion parameters. Approximately 30 minutes is required to process 200 resumes. Scoring is quick. With caching, this is then done 4x more rapidly. Re-ranking is virtually instantaneous. However, results from one machine, one run cannot easily be extrapolated.")
h("Manual UI testing")
tb("Table 13", ["Test ID", "Description", "Expected outcome", "Observed outcome", "Pass/Fail", "Screen shot"], [
    ["UI-01", "Log-out and navigate to /recruiter/jobs.", "Redirect to login", "Page was redirected to /login. Sign in form was presented.", "P", "login"],
    ["UI-02", "Register as a recruiter. Enter short password", "Button disabled then dashboard presented.", "Entering a short password did indeed disable the button. Later with a valid password", "P", "register"],
    ["UI-04", "Invalid password", "Error message shown: ‘Incorrect email or password’.", "Page stayed on /login.", "P", "-"],
    ["UI-05", "Navigate to job. View requirements", "‘any-of’ and ‘listed’, but not scored", "11 requirements. ‘Listed, not scored’ panel shown. Text relating to range: 3", "P", "requirements"],
    ["UI-06", "Navigate to resumes", "16 resumes identified as Done.", "Mention of OCR: Yes.", "P", "resumes"],
    ["UI-07", "Upload good PDF, spoof PDF and blank DOCX", "1 resume identified as Done. 2 files failed for various reasons.", "1 resume identified as done. 2 files failed. Reasons: m2_fake.pdf - not a valid PD", "P", "bad-files"],
    ["UI-08", "Change 2 slider weights", "Re-ranking occurs instantaneously without an API request.", "Initially top 3: Priya Nair, Rahul Deshmukh, Sana Qureshi. Post-weight change top scorer: Priya N", "P", "ranking-sliders"],
    ["UI-09", "View top resume", "Quote, highlight, checklist and trace features", "9 quotes. Sentence successfully highlighted. Checklist (x of y identified", "P", "evidence"],
    ["UI-10", "Click on ‘Wrong evidence’ and refresh", "Verdict unchanged.", "Attribute aria-pressed was still true after refresh.", "P", "-"],
    ["UI-11", "Carry out 4 audits (dummy labels)", "Impact button disabled until labels are entered; DEMO tick", "Prior to entering labels, impact button was disabled: Yes. Dummy tick: Yes. 4 au", "P", "fairness"],
    ["UI-13", "Export CSV", "Ranked and secure file", "Downloaded: skillsync-job-1-ranking.csv. Included 16 rows (one for each candidate). Header:", "P", "-"],
    ["UI-15", "Edit requirement Access Ranking", "Notice requirement text has changed since last run.", "Re", "P", "stale-scores"],
    ["UI-16", "Second user reviews first user’s job", "404 errors for all sections", "Status codes for job, matrix, candidates and CSV were 404. Text on page:", "P", "cross-user"],
    ["UI-17", "Student features", "Upload, match, what-if and keyword listings", "Estimate produced. Keyword listings rejected. Roadmap displayed. What-if added +14.1 points. Estimate indicated: Yes.", "P", "student-roadmap"],
    ["UI-18", "Admin features", "Users, log and deletion features", "Functioned. No resume text was logged. 4 then 3 users were shown. Resume text was not included in log.", "P", "admin-users"]], [0.065, 0.18, 0.21, 0.30, 0.09, 0.155], fs=7.8)
# ------------------------------------------------------------------ STAKEHOLDER FEEDBACK
chap("STAKEHOLDER FEEDBACK", 4.5)
p("Around 10 minutes was spent testing the system by 2 stakeholders. They then completed a survey (rated 1-5 for 4 statements). Ideally between 3-5 stakeholders will give feedback. Further stakeholders will be sought.")
tb("Table 14: Stakeholder feedback (1 – strongly disagree; 5 – strongly agree)", ["Person", "Ease of use", "Transparency", "Trust", "System utility"], [
    ["Sadiya Khan", "4", "4", "4", "4"], ["Gunjan Yadav", "5", "4", "3", "5"], ["Mean", "4.5", "4.0", "3.5", "4.5"]], [0.32, 0.17, 0.21, 0.12, 0.18])
p("Ease of use and utility were most highly rated. Least trust was expressed (mean 3.5). Again, this is inline with the systems design which emphasises transparent operation and limitations rather than trust. However, with only 2 stakeholders, these means are only indicative.")
# ------------------------------------------------------------------ RISK
chap("REVISITED RISK ASSESSMENT", 4)
tb("Table 15", ["Risk", "L", "I", "Action and present status"], [
    ["LLM/JSON not available", "M", "M", "Schema check. Two re-tries. Rule back-up. Tested with non-operational dummy."],
    ["Low quality scan OCR", "M", "H", "Page OCR. Scans made at 300dpi. Deskew, threshold and confidence applied. Non-verifiable status introduced. Only clean synthetic scans were tested (confidence: 93-95%)."],
    ["Un-optimal thresholds. Inadequate accuracy", "H", "H", "Thresholds, skill thresholds and associated relationship threshold are not optimal. Development jobs will be used to refine these. Test jobs will be scored once. Gold data manually labelled by 2 people is required."],
    ["Biased scoring", "M", "H", "Default scoring is blind. 4 audits executed. Name associations were found in the embedding model. Other proxies are not addressed."],
    ["Limited synthetic data", "H", "M", "Gold data (minimum 150+ pairs) will be manually labelled by 2 people. So far only 2 stakeholder responses have been obtained."],
    ["Resume confidentiality", "M", "H", "Data is locally processed. Uploaded data is deleted. Resume text is not logged. Data is user specific. ‘Delete my data’ functionality exists. Static data encryption and data storage duration is in place."],
    ["System generated evidence. Over-trusting", "M", "H", "Quotes must be exact. Narrative is reviewed. Bands are displayed when scores are tightly clustered. Poor and duplicated evidence is labelled."]], [0.27, 0.04, 0.04, 0.65], fs=8.4)
# ------------------------------------------------------------------ WORK DONE / TO DO
chap("WORK DONE, TO DO AND ROADMAP TO FINAL EVALUATION", 6)
h("Work done")
bl("Pipeline", "The 16 pipeline elements work behind the scenes. Front-end displays include resume uploading, OCR, scoring, re-ranking, auditing, student and analytics. (See table 4 and figure 2).")
bl("Scoring", "Candidate skills are determined from resume data. Bullet points are analysed to ensure relevancy. Keyword and embedding searching is used. Poor evidence counts as partial evidence. Soft skills are recognised but are not scored. Candidates are banded. Quantities of requirements fulfilled are detailed.")
bl("Fairness by design", "Scoring does not consider a resume’s name, contact details, school or pronouns. The recruiter can see the original resume. 4 audit types (blind, counterfactual, adverse impact and WEAT) are performed. Each identifies specific system limitations.")
bl("Account, security and logging", "Recruiters, students and admins can set up accounts. Passwords are encrypted. Tokens have limited lifespans. Login is restricted. All access checks a person’s account type and prevents access to other people’s data. Users can delete their data. Logs detail activity type, ID and volume.")
bl("UI", "Different user UIs, developed in React. These allow editing of requirements, resume uploading and status display. Re-ranking with weight adjustment. Evidence sheet. Fairness and analytics. Plus student and admin UIs.")
bl("Quality", "Two formal quality evaluations have been carried out. Regression testing has also been completed.")
p("Whilst compiling this report a further 2 issues were identified and resolved.")
h("Tools for testing and evaluation")
p("There are 203 passing tests (93% test coverage). Ranking is consistent between the Python and browser versions. Tools for benchmarking (kappa, nDCG, Brier score, calibration error and bootstrapping intervals) together with a threshold refinement script and a tool for incorrectly exported evidence (to aid future gold data creation) have been created.")
h("Work to do")
bl("Gold data", "Gold data (minimum 150 resume and requirement pairs) will be manually labelled (0, 1 or 2) by 2 people. A labelling manual will be used. Kappa will be used to investigate inter-rater reliability. This will support evaluation, threshold refinement and judge training.")
bl("Threshold refinement", "Present thresholds (0.6 and 0.3), skill thresholds and associated relationship threshold are not optimal and so must be refined. Development jobs will be used for this. Test jobs will be scored once.")
bl("Judge training and calibration.", "Optimise and train judges. Calibrated cross-encoder functionality will be compared with v2 using ablation studies.")
bl("Platform", "PostgreSQL, pgvector, job queue and Docker Compose. CI pipeline will be hosted.")
bl("Additional security", "Features include cookie based sessions. Password changing. Rate limiting for IP addresses. Data storage duration. Consent logging.")
bl("Refinement of testing", "Further stakeholder feedback (only 2 stakeholders have so far given feedback). Testing using resume image scans. And resume scalability testing (200 resumes).")
h("Planned/ work to do")
tb("Table 16", ["Work member/s", "Output/Contribution", "Evidence"], [
    ["Requirements, specification, schema and pipeline elements 1-5. Initial UI", "29, 30 October", "Commits:"],
    ["Pipeline elements 6-16. User UI. Account and roles", "19 November", "Commits:"],
    ["Scoring evaluation and redevelopment (twice). CI issue resolution", "21 November", "Commits:"],
    ["Validation, measurement, diagrams and report", "docs/milestone2", ""],
    ["Gold data. Threshold refinement. Judge training. Platform development. Security refinement", "-", "-"]], [0.50, 0.28, 0.22], fs=8.4)
p("Roadmap to final evaluation: During weeks 1 and 2, compile a labelling manual. Pilot 30 pairs. Then manually label 150+ pairs. Week 3: Undertake initial benchmarking and threshold refinement using development jobs. Weeks 4 and 5: Further refine and train judges. Perform ablation studies. Week 6: Develop platform components (PostgreSQL, queue and Docker). Conduct further stakeholder sessions. Week 7: Write final report. Ensure all quantitative information can be related to particular runs.")
p("Requirements have been drawn from the SQL Developer job advertisement. Llama 3.1 8B and rules were used.")
p("(Note: Model’s ‘skills’ area is not used for soft skills.)")
tb("Table 17", ["Requirement", "Type", "Importance", "Weight", "Type", "Skills", "Minimum years"], [
    ["Minimum 3-5 years’ experience of SQL development", "Experience", "Must", "3", "All", "sql", "3"],
    ["Good SQL skills (including joins, sub-queries, CTEs and window )", "Hard skill", "Must", "3", "All", "joins, sub-queries, CTEs, window fu", ""],
    ["Experience of building stored procedures, functions, views and tr", "Hard skill", "Must", "3", "All", "stored procedures, functions, view", ""],
    ["Experience of query refinement and indexing", "Hard skill", "Must", "3", "All", "query optimisation, indexing", ""],
    ["SQL Server, Oracle or MySQL", "Hard skill", "Must", "3", "Any", "SQL Server, Oracle, MySQL", ""],
    ["Degree (bachelor’s) in Computer Science or similar", "Education", "Must", "3", "All", "", ""],
    ["Good problem solving skills", "Soft skill", "Must", "0", "All", "debugging", ""],
    ["Good communication and team working skills", "Soft skill", "Must", "0", "All", "communication, teamwork", ""],
    ["Experience of using SSIS or other ETL tool", "Hard skill", "Nice", "1", "Any", "SSIS, ETL tools", ""],
    ["Python coding", "Hard skill", "Nice", "1", "All", "Python", ""],
    ["Power BI or Tableau", "Hard skill", "Nice", "1", "Any", "Power BI, Tableau", ""]], [0.33, 0.11, 0.10, 0.07, 0.06, 0.22, 0.11], fs=8.2)
h("Weekly summary")
tb("Table 18", ["Week", "Tasks", "Commits"], [
    ["1 (26<super>th</super> - 1<super>st</super> Nov)", "Investigation of requirements. Pipeline elements 1-5. Backend schemas. Resume upload, text and LLM extraction (with rule based back-up). Initial UI", "29, 30 Oct: ad6ac1a, 7a4bd3c"],
    ["2 (2-8 Nov)", "Dividing up. Embeddings. Hybrid search. Re-ranking. Evidence evaluation. Requirement scoring and requirement-evidence matrix", "Batched in: 19 Nov: f74a1fb"],
    ["3 (9-15 Nov)", "Ranking. Evidence. Learning from feedback. Fairness audit. Student and analytics modes. Account and roles. Admin features", "f74a1fb, c66b04a (19 Nov)"],
    ["4 (16-22 Nov)", "User UI. Design. CI pipeline repair. Initial and second scoring evaluation (scoring v2). Synthetic data testing. Report", "c66b04a, 7c94eb4, ab122a6, d21f0d5, 34f5b3d, 4e62889 (19-21 Nov)"]], [0.20, 0.52, 0.28], fs=8.4)
doc.build(S)
print("wrote")
