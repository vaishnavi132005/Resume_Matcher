from sentence_transformers import SentenceTransformer, util
from jobs import JOBS

_model = None
_demo_vectors = None


def _text(j):
    return j["title"] + ". " + j["description"] + " Skills: " + ", ".join(j["skills"])


def _get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
    return _model


def rank_jobs(resume_text, resume_skills, years, jobs=None):
    global _demo_vectors
    model = _get_model()
    if jobs is None:
        jobs = JOBS
        if _demo_vectors is None:
            _demo_vectors = model.encode([_text(j) for j in JOBS], convert_to_tensor=True)
        vectors = _demo_vectors
    else:
        vectors = model.encode([_text(j) for j in jobs], convert_to_tensor=True)
    resume_vec = model.encode(resume_text[:3000], convert_to_tensor=True)
    sims = util.cos_sim(resume_vec, vectors)[0].tolist()
    have = {s.lower() for s in resume_skills}
    results = []
    for job, sim in zip(jobs, sims):
        semantic = max(0.0, min(100.0, (sim - 0.10) / 0.50 * 100))
        needed = {s.lower() for s in job["skills"]}
        matched = [s for s in job["skills"] if s.lower() in have]
        missing = [s for s in job["skills"] if s.lower() not in have]
        skill_score = len(matched) / max(len(needed), 4) * 100
        exp_score = 100.0 if job["min_years"] == 0 else min(100.0, years / job["min_years"] * 100)
        total = 0.50 * semantic + 0.35 * skill_score + 0.15 * exp_score
        if semantic < 35:
            total = min(total, 40.0)
        results.append({
            **job, "score": round(total, 1),
            "breakdown": {"semantic": round(semantic, 1), "skills": round(skill_score, 1), "experience": round(exp_score, 1)},
            "matched": matched, "missing": missing,
        })
    results.sort(key=lambda r: r["score"], reverse=True)
    return results
