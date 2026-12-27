import math
import re
from collections import Counter
from sentence_transformers import SentenceTransformer, util
from jobs import JOBS
from education import education_score

try:
    from education import assumed_education
except ImportError:
    def assumed_education(title):
        return None

_model = None
_demo_vectors = None
_STOP = set("a an and are as at be by for from has have in is it its of on or our that the their this to we will with you your etc not can may per via".split())


def _text(j):
    return j["title"] + ". " + j["description"] + " Skills: " + ", ".join(j["skills"])


def _get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
    return _model


def _tokens(text):
    out = []
    for w in re.findall(r"[a-z][a-z0-9+#.]*", (text or "").lower()):
        w = w.strip(".")
        if len(w) > 1 and w not in _STOP:
            out.append(w)
    return out


def keyword_scores(resume_text, job_texts):
    """Plain keyword matching (TF-IDF cosine): only exact shared words count, no meaning."""
    docs = [Counter(_tokens(t)) for t in job_texts] + [Counter(_tokens(resume_text))]
    n = len(docs)
    df = Counter()
    for d in docs:
        df.update(d.keys())
    idf = {w: math.log((n + 1) / (c + 1)) + 1 for w, c in df.items()}

    def vec(d):
        return {w: c * idf[w] for w, c in d.items()}

    def norm(v):
        return math.sqrt(sum(x * x for x in v.values())) or 1.0

    rv = vec(docs[-1])
    rn = norm(rv)
    scores = []
    for d in docs[:-1]:
        jv = vec(d)
        dot = sum(x * jv.get(w, 0.0) for w, x in rv.items())
        scores.append(dot / (rn * norm(jv)))
    return scores


def rank_jobs(resume_text, resume_skills, years, jobs=None, edu_level=0, mode="semantic"):
    """mode 'semantic' = meaning (AI). mode 'keyword' = shared exact words. Everything else is identical."""
    global _demo_vectors
    if jobs is None:
        jobs = JOBS
    if mode == "keyword":
        kw = keyword_scores(resume_text, [_text(j) for j in jobs])
        top = max(kw) if kw and max(kw) > 0 else 1.0
        sems = [k / top * 100 for k in kw]
    else:
        model = _get_model()
        if jobs is JOBS:
            if _demo_vectors is None:
                _demo_vectors = model.encode([_text(j) for j in JOBS], convert_to_tensor=True)
            vectors = _demo_vectors
        else:
            vectors = model.encode([_text(j) for j in jobs], convert_to_tensor=True)
        resume_vec = model.encode(resume_text[:3000], convert_to_tensor=True)
        sims = util.cos_sim(resume_vec, vectors)[0].tolist()
        sems = [max(0.0, min(100.0, (s - 0.10) / 0.50 * 100)) for s in sims]
    have = {s.lower() for s in resume_skills}
    results = []
    for job, semantic in zip(jobs, sems):
        needed = {s.lower() for s in job["skills"]}
        matched = [s for s in job["skills"] if s.lower() in have]
        missing = [s for s in job["skills"] if s.lower() not in have]
        skill_score = len(matched) / max(len(needed), 4) * 100
        exp_score = 100.0 if job["min_years"] == 0 else min(100.0, years / job["min_years"] * 100)
        edu_score, edu_required = education_score(edu_level, job["title"] + " " + job["description"])
        if edu_score is None:
            total = 0.50 * semantic + 0.35 * skill_score + 0.15 * exp_score
        else:
            total = 0.45 * semantic + 0.30 * skill_score + 0.15 * exp_score + 0.10 * edu_score
        if semantic < 35:
            total = min(total, 40.0)
        gap = job["min_years"] - years
        if gap >= 4:
            total = min(total, 40.0)
        elif gap >= 2:
            total = min(total, 55.0)
        results.append({
            **job,
            "score": round(total, 1),
            "breakdown": {
                "semantic": round(semantic, 1),
                "skills": round(skill_score, 1),
                "experience": round(exp_score, 1),
                "education": None if edu_score is None else round(edu_score, 1),
            },
            "edu_required": edu_required,
            "edu_assumed": assumed_education(job["title"]) if edu_required is None else None,
            "matched": matched,
            "missing": missing,
        })
    results.sort(key=lambda r: r["score"], reverse=True)
    return results
