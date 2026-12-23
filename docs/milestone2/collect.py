"""Milestone 2 measurements, taken over HTTP from a running backend (real models, Llama, empty database).

    SKILLSYNC_DATABASE_URL=sqlite:///docs/milestone2/run/m2.db uvicorn app.main:create_app --factory --port 8000   (in backend/)
    python docs/milestone2/collect.py

Writes docs/milestone2/results.json. Nothing here is estimated: every number is read from a run.
"""
import json
import os
import sqlite3
import sys
import time

import httpx

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
DB = os.path.join(HERE, "run", "m2.db")
BASE = "http://localhost:8000"
c = httpx.Client(base_url=BASE, timeout=600)
RESCORE = "--rescore" in sys.argv  # keep the parse measurements, redo scoring, results and audits (after a code fix)
out = {"timings": {}}


def auth(role, n=1):
    body = {"email": "m2.%s%d@example.com" % (role, n), "password": "milestone-two-1", "full_name": role.title() + " Demo", "role": role}
    r = c.post("/auth/register", json=body)
    if r.status_code == 409:
        r = c.post("/auth/login", json=body)
    r.raise_for_status()
    c.headers["Authorization"] = "Bearer " + r.json()["access_token"]
    return r.json()


def upload(job_id, names):
    files = [("files", (n, open(os.path.join(DATA, n), "rb"), "application/octet-stream")) for n in names]
    r = c.post("/jobs/%d/resumes" % job_id, files=files)
    r.raise_for_status()


def wait_parsed(job_id, total, stamp):
    t0 = time.time()
    done_at = {}
    while True:
        st = c.get("/jobs/%d/status" % job_id).json()
        now = time.time() - t0
        for f in st["files"]:
            if f["status"] in ("done", "failed") and f["filename"] not in done_at:
                done_at[f["filename"]] = round(now, 1)
        if st["counts"]["done"] + st["counts"]["failed"] >= total:
            return st, done_at, time.time() - t0
        time.sleep(0.5)


def score(job_id):
    t0 = time.time()
    c.post("/jobs/%d/score" % job_id).raise_for_status()
    while c.get("/jobs/%d/score/status" % job_id).json()["status"] == "running":
        time.sleep(0.5)
    s = c.get("/jobs/%d/score/status" % job_id).json()
    assert s["status"] == "done", s
    return time.time() - t0


auth("recruiter")
if RESCORE:
    out = json.load(open(os.path.join(HERE, "results.json")))
    j1 = out["job_id"]
    names = sorted(n for n in os.listdir(DATA) if n.endswith((".pdf", ".docx")))
    for k in list(out["jobs"]):
        j = c.get("/jobs/%d" % out["jobs"][k]["id"]).json()
        out["jobs"][k]["requirements"] = [{"text": r["text"], "importance": r["importance"], "weight": r["weight"], "kind": r["meta"].get("kind"),
                                           "mode": r["meta"].get("skills_mode"), "skills": r["meta"].get("skills"), "years": r["meta"].get("years_min"),
                                           "query": r["meta"].get("query")} for r in j["requirements"]]
else:
    # ---- three job descriptions (requirement extraction by Llama)
    jobs = {}
    for fname, title in (("jd1_sql_developer.txt", "SQL Developer"), ("jd2_data_analyst.txt", "Data Analyst"), ("jd3_backend_python.txt", "Backend Python Engineer")):
        t0 = time.time()
        j = c.post("/jobs", json={"title": title, "text": open(os.path.join(DATA, fname)).read()}).json()
        out["timings"]["job_extraction_s_" + fname.split("_")[0]] = round(time.time() - t0, 1)
        jobs[fname.split("_")[0]] = j
    out["jobs"] = {k: {"id": v["id"], "title": v["title"], "source": v["requirements_source"],
                       "requirements": [{"text": r["text"], "importance": r["importance"], "weight": r["weight"], "kind": r["meta"].get("kind"),
                                         "mode": r["meta"].get("skills_mode"), "skills": r["meta"].get("skills"), "years": r["meta"].get("years_min"),
                                         "query": r["meta"].get("query")} for r in v["requirements"]]} for k, v in jobs.items()}
    j1 = jobs["jd1"]["id"]

    # ---- single-resume parse latency (one file alone: text PDF, DOCX, scanned PDF)
    probe = {}
    for label, name in (("text_pdf", "strong_01_priya_nair.pdf"), ("docx", "strong_03_meera_krishnan.docx"), ("scanned_pdf", "scan_15_leela_pillai.pdf")):
        pj = c.post("/jobs", json={"title": "probe " + label, "text": open(os.path.join(DATA, "jd1_sql_developer.txt")).read()}).json()["id"]
        t0 = time.time()
        upload(pj, [name])
        st, _, dt = wait_parsed(pj, 1, None)
        probe[label] = {"file": name, "seconds": round(dt, 1), "status": st["files"][0]["status"], "source": st["files"][0]["source"]}
        c.delete("/jobs/%d" % pj)
    out["timings"]["single_resume_parse"] = probe

    # ---- the batch: 16 resumes on job 1, three workers
    names = sorted(n for n in os.listdir(DATA) if n.endswith((".pdf", ".docx")))
    t0 = time.time()
    upload(j1, names)
    status, done_at, wall = wait_parsed(j1, len(names), None)
    out["timings"]["batch_parse"] = {"resumes": len(names), "wall_s": round(wall, 1), "per_resume_s": round(wall / len(names), 1),
                                     "resumes_per_min": round(len(names) / wall * 60, 2), "done_at_s": done_at}
    out["parse_status"] = [{"file": f["filename"], "status": f["status"], "source": f["source"], "ocr": f["needs_ocr"], "error": f["error"],
                            "low": (f["parse_confidence"] or {}).get("low"), "reasons": (f["parse_confidence"] or {}).get("reasons"),
                            "ocr_confidence": (f["parse_confidence"] or {}).get("ocr_confidence")} for f in status["files"]]


# ---- scoring: cold (models load), cached, and warm models with an empty cache
def clear_cache():
    con = sqlite3.connect(DB)
    con.execute("delete from rerank_cache")
    con.commit()
    con.close()


clear_cache()      # run 1: models not loaded yet (fresh backend) and an empty cache
r1 = score(j1)
r2 = score(j1)     # run 2: every pair is in the cache
clear_cache()
r3 = score(j1)     # run 3: models loaded, cache empty
n = len(names)
out["timings"]["scoring"] = {"resumes": n, "run1_cold_s": round(r1, 1), "run2_cached_s": round(r2, 1), "run3_warm_no_cache_s": round(r3, 1),
                             "cache_speedup_vs_warm": round(r3 / r2, 1), "resumes_per_min_cached": round(n / r2 * 60, 1),
                             "resumes_per_min_uncached": round(n / r3 * 60, 1)}

# ---- results
out["matrix"] = c.get("/jobs/%d/matrix" % j1).json()
out["ranking"] = c.get("/jobs/%d/ranking" % j1).json()
out["analytics"] = c.get("/jobs/%d/analytics" % j1).json()
ranked = out["ranking"]["ranking"]
out["explanations"] = {str(r["candidate_id"]): c.get("/candidates/%d/explanation" % r["candidate_id"]).json() for r in (ranked[0], ranked[len(ranked) // 2], ranked[-1])}

# ---- fairness audits (impact uses clearly marked demo labels)
f = {}
for kind, body in (("blind", None), ("counterfactual", None)):
    t0 = time.time()
    f[kind] = c.post("/jobs/%d/audit/%s" % (j1, kind)).json()
    f[kind]["seconds"] = round(time.time() - t0, 1)
labels = {str(r["candidate_id"]): ("Demo A" if i % 2 == 0 else "Demo B") for i, r in enumerate(ranked)}
f["impact"] = c.post("/jobs/%d/audit/impact" % j1, json={"groups": labels, "top_n": 5, "demo": True}).json()
f["weat_gender"] = c.post("/jobs/%d/audit/weat" % j1, json={"groups": "gender"}).json()
f["weat_origin"] = c.post("/jobs/%d/audit/weat" % j1, json={"groups": "origin"}).json()
out["fairness"] = f
out["job_id"] = j1
json.dump(out, open(os.path.join(HERE, "results.json"), "w"), indent=1)
print(json.dumps(out["timings"], indent=1))
