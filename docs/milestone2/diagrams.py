"""Draws every diagram in the Milestone 2 report with matplotlib (no external diagram tools needed)."""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyArrowPatch, FancyBboxPatch, Rectangle

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fig")
FONT = "DejaVu Serif"
COL = {"ui": "#dbe7fb", "api": "#e1f2e1", "svc": "#fff2cc", "model": "#f8dcdc", "db": "#e6e0f3", "actor": "#f4f4f4", "ext": "#eeeeee"}


def canvas(w, h, xmax=100, ymax=None):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, xmax)
    ax.set_ylim(0, ymax or xmax * h / w)
    ax.axis("off")
    return fig, ax


def box(ax, x, y, w, h, text, fc="#ffffff", fs=7, bold=False, ec="#333333", lw=0.9, round_=True, ha="center"):
    p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.25,rounding_size=0.8" if round_ else "square,pad=0", fc=fc, ec=ec, lw=lw)
    ax.add_patch(p)
    tx = x + w / 2 if ha == "center" else x + 1
    ax.text(tx, y + h / 2, text, ha=ha, va="center", fontsize=fs, family=FONT, fontweight="bold" if bold else "normal", wrap=True, linespacing=1.25)


def arrow(ax, a, b, label=None, fs=6, style="-|>", ls="-", rad=0.0, lw=0.9, lpos=0.5, dx=0, dy=0.8, color="#222222"):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle=style, mutation_scale=8, lw=lw, ls=ls, color=color, connectionstyle="arc3,rad=%s" % rad))
    if label:
        ax.text(a[0] + (b[0] - a[0]) * lpos + dx, a[1] + (b[1] - a[1]) * lpos + dy, label, ha="center", va="bottom", fontsize=fs, family=FONT,
                bbox=dict(fc="white", ec="none", pad=0.6, alpha=0.9))


def save(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)


# ------------------------------------------------------------------------------------------------ 1 architecture
def architecture():
    fig, ax = canvas(6.4, 6.0, 100, 94)
    # browser
    ax.add_patch(Rectangle((2, 66), 96, 22, fc="#f3f7fe", ec="#7a93c4", lw=0.9, ls="--"))
    ax.text(4, 85, "Browser: React 19 + Vite + Tailwind + React Router", fontsize=7, family=FONT, fontweight="bold", va="center")
    for i, (t) in enumerate(["Auth pages\nlogin / register", "Recruiter\njobs, ranking,\nevidence, fairness", "Student\nmatch, roadmap,\nwhat-if", "Admin\nusers, activity", "lib/rank.js\nre-rank in browser\n(no server call)"]):
        box(ax, 4 + i * 19, 69, 17, 12, t, COL["ui"], fs=6.2)
    # api
    ax.add_patch(Rectangle((2, 38), 96, 24, fc="#f4faf4", ec="#79a879", lw=0.9, ls="--"))
    ax.text(4, 59, "FastAPI backend (Python 3.9): routers, services, background worker pool (3 threads)", fontsize=7, family=FONT, fontweight="bold", va="center")
    box(ax, 4, 41, 20, 14, "Routers + deps\nJWT auth, role checks,\nownership (404)", COL["api"], fs=6.2)
    box(ax, 27, 41, 34, 14, "Services\nparsing, chunking, taxonomy, retrieval,\nrerank, verify, scoring, ranking,\nexplain, fairness, student, analytics", COL["svc"], fs=6.2)
    box(ax, 64, 41, 32, 14, "IngestPool (3 workers)\nparse, structure, embed;\nscoring runs as background tasks", COL["api"], fs=6.2)
    # models + db
    box(ax, 4, 8, 17, 22, "Ollama\nLlama 3.1 8B\n(structuring,\nnarrative,\nroadmap text)\nlocalhost:11434", COL["model"], fs=6.2)
    box(ax, 24, 8, 17, 22, "Embedder\nbge-base-en-v1.5\n(sentence-\ntransformers)", COL["model"], fs=6.2)
    box(ax, 44, 8, 17, 22, "Reranker\nbge-reranker-base\n(cross-encoder,\nsigmoid)", COL["model"], fs=6.2)
    box(ax, 64, 8, 14, 22, "NLI\nDeBERTa-base\nMNLI\n(entailment)", COL["model"], fs=6.2)
    box(ax, 81, 8, 17, 22, "Database\nSQLAlchemy 2\nSQLite (WAL)\n13 tables;\nvectors as JSON", COL["db"], fs=6.2)
    box(ax, 4, -3, 57, 4.5, "Tesseract OCR (per-page, scanned PDFs)  |  PyMuPDF, python-docx (extraction)", COL["ext"], fs=6)
    for x in (13.5, 32.5, 52.5):
        arrow(ax, (x, 41), (x, 30.5), style="<|-|>")
    arrow(ax, (71, 41), (71, 30.5), style="<|-|>")
    arrow(ax, (89.5, 41), (89.5, 30.5), style="<|-|>")
    arrow(ax, (50, 69), (50, 62), "HTTPS / JSON  (/api proxy in dev)", style="<|-|>", dx=14, dy=-0.5)
    arrow(ax, (22, 1.5), (22, 8), style="-|>")
    save(fig, "architecture.png")


# ------------------------------------------------------------------------------------------------ 2 pipeline
def pipeline():
    fig, ax = canvas(6.4, 6.3, 100, 98)
    stages = [
        ("1", "Upload and\nvalidation", "ing"), ("2", "Text extraction\n+ OCR", "ing"), ("3", "Resume\nstructuring (LLM)", "ing"), ("4", "Job\nunderstanding", "ing"),
        ("5", "Sectioning and\nunits", "ing"), ("6", "Embedding\nand indexing", "ev"), ("7", "Hybrid\nretrieval", "ev"), ("8", "Reranking", "ev"),
        ("9", "Evidence\nverification", "ev"), ("10", "Requirement\nscoring", "sc"), ("11", "Ranking and\nre-weighting", "sc"), ("12", "Explanations\nand gaps", "sc"),
        ("13", "Learning from\nfeedback", "ex"), ("14", "Fairness\naudits", "ex"), ("15", "Student mode", "ex"), ("16", "Analytics", "ex"),
    ]
    fc = {"ing": "#dbe7fb", "ev": "#fff2cc", "sc": "#e1f2e1", "ex": "#f3e1f3"}
    pos = []
    for i, (n, t, g) in enumerate(stages):
        r, c = divmod(i, 4)
        x, y = 3 + c * 24.5, 78 - r * 21
        if r % 2 == 1:
            x = 3 + (3 - c) * 24.5
        box(ax, x, y, 21, 13, "%s. %s" % (n, t), fc[g], fs=6.8)
        pos.append((x, y))
    for i in range(15):
        (x1, y1), (x2, y2) = pos[i], pos[i + 1]
        if y1 == y2:
            a, b = ((x1 + 21, y1 + 6.5), (x2, y2 + 6.5)) if x2 > x1 else ((x1, y1 + 6.5), (x2 + 21, y2 + 6.5))
        else:
            a, b = (x1 + 10.5, y1), (x2 + 10.5, y2 + 13)
        arrow(ax, a, b)
    for i, (t, c) in enumerate([("Ingestion (1-5)", "ing"), ("Evidence (6-9)", "ev"), ("Score and rank (10-12)", "sc"), ("Extensions (13-16)", "ex")]):
        ax.add_patch(Rectangle((3 + i * 24.5, 1.5), 3, 3, fc=fc[c], ec="#333333", lw=0.6))
        ax.text(7 + i * 24.5, 3, t, fontsize=6.3, family=FONT, va="center")
    save(fig, "pipeline.png")


# ------------------------------------------------------------------------------------------------ 3 use case
def usecase():
    fig, ax = canvas(6.4, 8.6, 100, 135)
    ax.add_patch(Rectangle((26, -1), 48, 124, fc="#fcfcfc", ec="#444444", lw=0.9))
    ax.text(50, 119.5, "SkillSync system", ha="center", fontsize=7.5, family=FONT, fontweight="bold")

    def actor(x, y, name):
        ax.add_patch(plt.Circle((x, y + 7), 1.6, fc="white", ec="#222222", lw=0.9))
        ax.plot([x, x], [y + 5.4, y + 1.5], color="#222222", lw=0.9)
        ax.plot([x - 3, x + 3], [y + 4, y + 4], color="#222222", lw=0.9)
        ax.plot([x, x - 2.5], [y + 1.5, y - 2], color="#222222", lw=0.9)
        ax.plot([x, x + 2.5], [y + 1.5, y - 2], color="#222222", lw=0.9)
        ax.text(x, y - 5, name, ha="center", fontsize=7, family=FONT, fontweight="bold")

    groups = [
        ("r", "#e8f0fd", "#4a6aa8", ["Register / sign in", "Create job from description", "Review and edit requirements", "Upload resumes (batch)", "Run scoring",
                                     "View ranking, re-weight", "Open evidence and flag it", "Run fairness audits", "Rate candidates / learn", "Export CSV, search resumes"]),
        ("s", "#e8f6e8", "#4a8a4a", ["Upload own resume", "Match against jobs", "View roadmap", "Try what-if estimate"]),
        ("a", "#fdeee0", "#a8774a", ["Manage users", "View activity log"]),
        ("c", "#efe8f7", "#7a5aa8", ["Delete my data / account"]),
    ]
    y = 112
    ys = {}
    for key, fc, ec, items in groups:
        ys[key] = []
        for t in items:
            ax.add_patch(Ellipse((50, y), 40, 5.0, fc=fc, ec=ec, lw=0.8))
            ax.text(50, y, t, ha="center", va="center", fontsize=6.2, family=FONT)
            ys[key].append(y)
            y -= 6.4
        y -= 1.6
    rc, sc, ac = sum(ys["r"]) / len(ys["r"]), sum(ys["s"]) / len(ys["s"]), sum(ys["a"]) / len(ys["a"])
    actor(10, rc - 2, "Recruiter")
    actor(10, sc - 2, "Student")
    actor(90, ac - 2, "Admin")
    for yy in ys["r"]:
        arrow(ax, (14, rc + 1), (30, yy), style="-", lw=0.5)
    for yy in ys["s"]:
        arrow(ax, (14, sc + 1), (30, yy), style="-", lw=0.5)
    for yy in ys["a"]:
        arrow(ax, (86, ac + 1), (70, yy), style="-", lw=0.5)
    arrow(ax, (14, sc + 1), (30, ys["c"][0]), style="-", lw=0.5, ls=":")
    arrow(ax, (14, rc + 1), (30, ys["c"][0]), style="-", lw=0.4, ls=":")
    arrow(ax, (86, ac + 1), (70, ys["c"][0]), style="-", lw=0.4, ls=":")
    ax.text(50, -4.5, "Every use case except register / sign in requires a signed-in account.", ha="center", fontsize=6, family=FONT, style="italic")
    ax.set_ylim(-8, 128)
    save(fig, "usecase.png")


# ------------------------------------------------------------------------------------------------ 4/5 DFD
def dfd0():
    fig, ax = canvas(6.4, 3.6, 100, 56)
    ax.add_patch(Ellipse((50, 28), 30, 22, fc="#fff2cc", ec="#333333", lw=1))
    ax.text(50, 28, "0\nSkillSync\nsystem", ha="center", va="center", fontsize=8, family=FONT, fontweight="bold")
    box(ax, 2, 40, 18, 9, "Recruiter", COL["actor"], fs=7.5, round_=False)
    box(ax, 2, 6, 18, 9, "Student", COL["actor"], fs=7.5, round_=False)
    box(ax, 80, 40, 18, 9, "Administrator", COL["actor"], fs=7.5, round_=False)
    box(ax, 80, 6, 18, 9, "Ollama LLM\n(local)", COL["ext"], fs=7, round_=False)
    arrow(ax, (20, 46), (38, 35), "job description,\nresumes, ratings", dy=1.2, fs=6)
    arrow(ax, (38, 31), (20, 42), "ranking, evidence,\naudit reports, CSV", rad=-0.15, dy=-5.5, fs=6)
    arrow(ax, (20, 11), (38, 22), "own resume,\njob descriptions", dy=-4, fs=6)
    arrow(ax, (38, 25), (20, 14), "match, roadmap,\nwhat-if estimate", rad=-0.15, dy=1, fs=6)
    arrow(ax, (80, 45), (65, 35), "user / log queries", dy=1, fs=6)
    arrow(ax, (65, 31), (80, 42), "users, activity,\nstatistics", rad=-0.15, dy=-5, fs=6)
    arrow(ax, (65, 23), (80, 12), "prompts + schema", dy=1, fs=6)
    arrow(ax, (80, 9), (63, 21), "validated JSON", rad=-0.15, dy=-4, fs=6)
    save(fig, "dfd0.png")


def dfd1():
    fig, ax = canvas(6.4, 7.8, 100, 122)

    def proc(y, t):
        ax.add_patch(Ellipse((50, y), 36, 10.5, fc="#fff2cc", ec="#333333", lw=0.9))
        ax.text(50, y, t, ha="center", va="center", fontsize=6.2, family=FONT)

    def store(x, y0, y1, w, t):
        ax.add_patch(Rectangle((x, y0), w, y1 - y0, fc="#efeaf8", ec="#333333", lw=0.9))
        ax.plot([x + 2.2, x + 2.2], [y0, y1], color="#333333", lw=0.9)  # the open-ended store marker
        ax.text(x + 2.2 + (w - 2.2) / 2, (y0 + y1) / 2, t, ha="center", va="center", fontsize=6.0, family=FONT)

    ys = [104, 88, 72, 56, 40, 24, 8, -8]
    names = ["1.0 Ingest\nupload, OCR, structure", "2.0 Index\nunits, context, vectors", "3.0 Understand job\nrequirements, kinds",
             "4.0 Score\nretrieve, rerank, verify", "5.0 Rank and explain\ntiers, gaps, narrative", "6.0 Audit\nblind, counterfactual, impact, WEAT",
             "7.0 Student mode\nmatch, roadmap, what-if", "8.0 Analytics and export\ncharts, CSV, search"]
    for y, t in zip(ys, names):
        proc(y, t)
    # stores
    store(1, 70, 110, 22, "D2\nCandidates\nand units")
    store(1, -14, 56, 22, "D3\nScores\n(requirement-\nevidence\nmatrix)")
    store(77, 60, 92, 22, "D1\nUsers, jobs,\nrequirements")
    store(77, 44, 52, 22, "D5 Rerank cache")
    store(77, 12, 22, 22, "D4 Audit runs,\ngold labels")
    box(ax, 77, 104, 22, 9, "Recruiter /\nStudent", COL["actor"], fs=6.5, round_=False)
    box(ax, 77, 26, 22, 10, "Recruiter /\nStudent\n(results)", COL["actor"], fs=6.5, round_=False)
    # flows
    arrow(ax, (77, 108), (67, 105), "files", dy=0.6, fs=5.8)
    arrow(ax, (82, 104), (66, 77), "job description", dx=8, dy=-1, fs=5.8, lpos=0.35)
    arrow(ax, (32, 104), (23, 100), "profile, text", dy=0.6, fs=5.8)
    arrow(ax, (23, 80), (32, 88), "text", dy=0.2, fs=5.8)
    arrow(ax, (32, 88), (23, 78), "units, vectors", dy=-3.2, fs=5.8)
    ax.set_ylim(-22, 122)
    arrow(ax, (50, 98.7), (50, 93.3))
    arrow(ax, (50, 82.7), (50, 77.3))
    arrow(ax, (68, 72), (77, 78), "requirements", dy=0.6, fs=5.8)
    arrow(ax, (50, 66.7), (50, 61.3))
    arrow(ax, (77, 66), (66, 59), "requirements", dx=2, dy=0.5, fs=5.8)
    arrow(ax, (68, 56), (77, 49), "cache", dy=0.4, fs=5.8, ls="--")
    arrow(ax, (32, 56), (23, 52), "matrix rows", dy=0.6, fs=5.8)
    arrow(ax, (23, 44), (32, 40), "scores", dy=0.4, fs=5.8)
    arrow(ax, (23, 26), (32, 24), "scores", dy=0.4, fs=5.8)
    arrow(ax, (68, 24), (77, 19), "audit reports", dy=0.6, fs=5.8)
    arrow(ax, (23, 12), (32, 8), "scores", dy=0.4, fs=5.8)
    arrow(ax, (23, 2), (32, -8), "scores", dy=0.4, fs=5.8)
    arrow(ax, (68, 40), (77, 33), "ranking, evidence,\nnarrative", dx=-1, dy=1.5, fs=5.8, lpos=0.45)
    arrow(ax, (66, 9), (79, 26), "match, roadmap,\nwhat-if", dx=-4, dy=-1, fs=5.8, lpos=0.15)
    arrow(ax, (66, -6), (84, 26), "charts, CSV", dx=9, dy=-2, fs=5.8, lpos=0.4)
    save(fig, "dfd1.png")


# ------------------------------------------------------------------------------------------------ 6 flowchart
def flowchart():
    fig, ax = canvas(6.4, 8.2, 100, 128)

    def step(y, t, fc="#fff2cc", w=56):
        box(ax, 50 - w / 2, y, w, 8.5, t, fc, fs=6.0)
        return y

    def dec(y, t):
        ax.add_patch(plt.Polygon([[50, y + 9], [72, y + 4.5], [50, y], [28, y + 4.5]], fc="#e6e0f3", ec="#333333", lw=0.9))
        ax.text(50, y + 4.5, t, ha="center", va="center", fontsize=6.2, family=FONT)

    steps = [
        (113, "Start: candidate parsed, scoring text + units stored", "#dbe7fb"),
        (101, "For each SCORED requirement (hard skill, experience, education):\nretrieve the top 8 units (dense cosine + BM25, fused by RRF)", "#fff2cc"),
        (89, "Rerank the 8 units (cross-encoder, cached by version)", "#fff2cc"),
    ]
    for y, t, fc in steps:
        step(y, t, fc)
    dec(74, "Kind?")
    ax.text(30, 79, "", fontsize=6)
    box(ax, 3, 61, 27, 9, "Hard skill:\nontology reads the units;\nfound in work 0.85, listed 0.5,\ntechnique 0.5, related 0.35", "#e1f2e1", fs=5.8)
    box(ax, 36.5, 61, 27, 9, "Experience:\nyears with the skill / years\nrequired; below minimum\n=> capped under Met", "#e1f2e1", fs=5.8)
    box(ax, 70, 61, 27, 9, "Education:\nlevel / level required\nx field-of-study factor,\nequivalence rule", "#e1f2e1", fs=5.8)
    arrow(ax, (28, 78.5), (16, 70.5)); arrow(ax, (50, 74), (50, 70.5)); arrow(ax, (72, 78.5), (83, 70.5))
    box(ax, 22, 48, 56, 8.5, "Pick one evidence unit: work text beats summary beats skills list;\nat most 3 requirements per unit, 1 for a summary line", "#fff2cc", fs=5.8)
    for x in (16, 50, 83):
        arrow(ax, (x, 61), (x if x == 50 else (36 if x == 16 else 64), 56.5))
    box(ax, 22, 36, 56, 8.5, "Verify: the unit must be an exact substring of the scoring text;\nentailment (DeBERTa) on the supporting sentence", "#fff2cc", fs=5.8)
    arrow(ax, (50, 48), (50, 44.5))
    dec(22, "Weak evidence?")
    arrow(ax, (50, 36), (50, 31.5))
    box(ax, 76, 24, 21, 9, "Cap at partial\n(never Met)", "#f8dcdc", fs=6.3)
    arrow(ax, (72, 26.5), (76, 28.5))
    ax.text(74.5, 31.5, "yes", fontsize=6, family=FONT)
    box(ax, 22, 8, 56, 8.5, "Status: met >= 0.6, partial >= 0.3, else not met\n(not verifiable if the scan was read poorly)", "#e1f2e1", fs=5.8)
    arrow(ax, (50, 22), (50, 16.5)); ax.text(51.5, 18.5, "no", fontsize=6, family=FONT)
    arrow(ax, (86.5, 24), (73, 14), rad=-0.1)
    box(ax, 6, -6.5, 88, 11, "Store the matrix row (score, status, quote, sentence, trace)\nRank: weighted mean x 0.9 per confidently unmet must, then tiers\nExplain: gaps by points gained, narrative limited to verified quotes", "#dbe7fb", fs=5.8)
    arrow(ax, (50, 8), (50, 4.6))
    ax.set_ylim(-9, 124)
    save(fig, "flowchart.png")


# ------------------------------------------------------------------------------------------------ 7 sequence
def sequence():
    fig, ax = canvas(6.5, 7.6, 100, 118)
    actors = [("Recruiter\n(browser)", 8), ("FastAPI\nrouters", 30), ("Worker\npool", 50), ("Models\n+ Ollama", 70), ("Database", 91)]
    for name, x in actors:
        box(ax, x - 8, 104, 16, 7, name, "#dbe7fb", fs=6.5)
        ax.plot([x, x], [3, 104], color="#888888", lw=0.7, ls="--")
    X = dict((n.split("\n")[0], x) for n, x in actors)
    xs = [x for _, x in actors]
    msgs = [
        (0, 1, 99, "POST /jobs/{id}/resumes (files)"), (1, 4, 94, "validate, insert row (queued)"), (1, 2, 90, "submit(file)"), (1, 0, 87, "202 + status list", "back"),
        (2, 3, 82, "extract text, OCR if needed; Llama -> profile JSON"), (3, 2, 78, "validated profile", "back"),
        (2, 3, 74, "embed units"), (2, 4, 70, "store units, vectors, status = done"),
        (0, 1, 65, "GET /jobs/{id}/status (poll)"), (1, 0, 62, "all done", "back"),
        (0, 1, 57, "POST /jobs/{id}/score"), (1, 2, 53, "submit scoring task"),
        (2, 3, 49, "retrieve, rerank, entailment"), (3, 2, 45, "scores", "back"), (2, 4, 41, "store matrix rows + trace"),
        (0, 1, 36, "GET /jobs/{id}/matrix"), (1, 4, 32, "read scores (owner-checked)"), (1, 0, 28, "matrix JSON", "back"),
        (0, 0, 24, "re-rank in browser (rank.js)", "self"),
        (0, 1, 19, "GET /candidates/{id}/explanation"), (1, 3, 15, "narrative (Llama, quotes checked)"), (1, 0, 10, "evidence, gaps, narrative", "back"),
    ]
    for m in msgs:
        a, b, y, t = m[:4]
        kind = m[4] if len(m) > 4 else "fwd"
        if kind == "self":
            ax.add_patch(FancyArrowPatch((xs[a], y + 1.5), (xs[a], y - 1.5), arrowstyle="-|>", mutation_scale=7, lw=0.8, connectionstyle="arc3,rad=-1.6"))
            ax.text(xs[a] + 4, y, t, fontsize=6, family=FONT, va="center")
            continue
        arrow(ax, (xs[a], y), (xs[b], y), None, ls="--" if kind == "back" else "-")
        ax.text((xs[a] + xs[b]) / 2, y + 0.9, t, ha="center", va="bottom", fontsize=5.9, family=FONT, bbox=dict(fc="white", ec="none", pad=0.4, alpha=0.9))
    save(fig, "sequence.png")


# ------------------------------------------------------------------------------------------------ 8 ER
def er():
    fig, ax = canvas(6.5, 8.8, 100, 135)
    colsA = [("users", ["PK id", "email (unique)", "password_hash", "full_name", "role", "created_at"]),
             ("activity_log", ["PK id", "user_id", "action", "detail", "created_at"]),
             ("chunks", ["PK id", "FK candidate_id", "idx, section, text", "context, meta", "embedding (JSON)", "embedding_model"]),
             ("feedback", ["PK id", "FK candidate_id (unique)", "user_id, rating", "features (JSON)"])]
    colsB = [("jobs", ["PK id", "FK user_id", "title, text", "requirements_source", "mode, scores_stale", "created_at"]),
             ("candidates", ["PK id", "FK user_id", "FK job_id (null = student)", "filename, status, error", "profile (JSON)", "raw_text, scoring_text", "needs_ocr, parse_confidence", "chunk_version"]),
             ("scores", ["PK id", "FK candidate_id", "FK requirement_id", "run_id", "rerank_score, final_score", "status, quote, sentence", "entailment, verified, hub", "trace (JSON), pipeline_version", "UNIQUE(candidate, requirement)"]),
             ("gold_labels", ["PK id", "FK candidate_id", "FK requirement_id", "user_id, judgement, grade", "model_status, model_score", "pipeline_version"])]
    colsC = [("requirements", ["PK id", "FK job_id", "idx, text", "type, importance, weight", "meta (kind, skills,", "  mode, years, query)"]),
             ("score_runs", ["PK id", "FK job_id", "status, done, total", "config (JSON)", "created_at, finished_at"]),
             ("job_models", ["PK id", "FK job_id (unique)", "params, metrics (JSON)"]),
             ("audit_runs", ["PK id", "FK job_id", "kind", "params, metrics (JSON)"]),
             ("rerank_cache", ["PK id", "req_hash, seg_hash, model", "score", "(no foreign keys)"])]
    rect = {}
    W, GAP = 26, 5.5
    for x, col in ((2, colsA), (37, colsB), (72, colsC)):
        y = 126
        for name, cols in col:
            h = 4.2 + 3.0 * len(cols) + 1.2
            ax.add_patch(Rectangle((x, y - h), W, h, fc="white", ec="#333333", lw=0.9))
            ax.add_patch(Rectangle((x, y - 4.2), W, 4.2, fc="#dbe7fb", ec="#333333", lw=0.9))
            ax.text(x + W / 2, y - 2.1, name, ha="center", va="center", fontsize=6.8, family=FONT, fontweight="bold")
            for i, c in enumerate(cols):
                ax.text(x + 1.2, y - 4.2 - 2.4 - i * 3.0, c, fontsize=5.6, family=FONT, va="center", fontweight="bold" if c.startswith("PK") else "normal")
            rect[name] = (x, y - h, W, h)
            y -= h + GAP

    def pt(n, side, f=0.5):
        x, y, w, h = rect[n]
        return {"l": (x, y + h * f), "r": (x + w, y + h * f), "t": (x + w * f, y + h), "b": (x + w * f, y)}[side]

    def rel(a, sa, fa, b, sb, fb, la="1", lb="N"):
        p, q = pt(a, sa, fa), pt(b, sb, fb)
        ax.plot([p[0], q[0]], [p[1], q[1]], color="#333333", lw=0.8)
        ax.text(p[0] + (q[0] - p[0]) * 0.14 + (0.6 if sa == "r" else -2.2 if sa == "l" else 0.8), p[1] + (q[1] - p[1]) * 0.14 + 0.7, la, fontsize=6, family=FONT, fontweight="bold")
        ax.text(p[0] + (q[0] - p[0]) * 0.86 + (-2.2 if sb == "l" else 0.6 if sb == "r" else 0.8), p[1] + (q[1] - p[1]) * 0.86 + 0.7, lb, fontsize=6, family=FONT, fontweight="bold")

    rel("users", "r", 0.8, "jobs", "l", 0.8)
    rel("users", "b", 0.5, "activity_log", "t", 0.5)
    rel("jobs", "r", 0.8, "requirements", "l", 0.8)
    rel("jobs", "b", 0.5, "candidates", "t", 0.5)
    rel("jobs", "r", 0.35, "score_runs", "l", 0.5)
    rel("jobs", "r", 0.15, "job_models", "l", 0.5)
    rel("candidates", "l", 0.30, "chunks", "r", 0.5)
    rel("candidates", "b", 0.5, "scores", "t", 0.5)
    rel("requirements", "l", 0.25, "scores", "r", 0.2)
    rel("candidates", "l", 0.12, "feedback", "r", 0.5)
    rel("scores", "b", 0.5, "gold_labels", "t", 0.5)
    rel("candidates", "r", 0.5, "audit_runs", "l", 0.5, "1", "N")
    ax.text(50, -3.5, "PK = primary key, FK = foreign key; 1 and N mark cardinality. rerank_cache is keyed by hashes, not by foreign keys.\n"
            "Deleting a job cascades to its candidates, requirements, scores and audits.", ha="center", fontsize=5.8, family=FONT, style="italic")
    ax.set_ylim(-8, 135)
    save(fig, "er.png")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for f in (architecture, pipeline, usecase, dfd0, dfd1, flowchart, sequence, er):
        f()
    print(sorted(os.listdir(OUT)))
