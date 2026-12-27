import os
import tempfile
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from parser import read_resume, estimate_years
from skills import extract_skills
from matcher import rank_jobs
from roles import best_roles
from education import detect_education
from live_jobs import fetch_jobs, fetch_keyword_jobs, fetch_role_jobs, skill_words, _keys

app = FastAPI(title="Resume Job Matching API")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
MAX_BYTES = 5 * 1024 * 1024
HERE = os.path.dirname(os.path.abspath(__file__))


async def _resume_text(file):
    ext = os.path.splitext(file.filename or "")[1].lower()
    if ext not in (".pdf", ".docx"):
        raise HTTPException(400, "Please upload a PDF or DOCX resume.")
    data = await file.read()
    if len(data) > MAX_BYTES:
        raise HTTPException(400, "File is too large (max 5 MB).")
    with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
        tmp.write(data)
        path = tmp.name
    try:
        text = read_resume(path, ext)
    except Exception:
        raise HTTPException(400, "Could not read this file. Is it a valid resume?")
    finally:
        os.remove(path)
    if len(text) < 50:
        raise HTTPException(400, "No readable text found. Scanned resumes are not supported yet.")
    return text


@app.get("/")
def home():
    return {"message": "Resume Job Matching API is running"}


@app.post("/analyze")
async def analyze(file: UploadFile = File(...), location: str = Form("")):
    text = await _resume_text(file)
    skills = extract_skills(text)
    years = estimate_years(text)
    roles = best_roles(text)
    edu_level, edu_label = detect_education(text)
    live = [j for j in (fetch_jobs(roles, skills, location.strip()) or []) if len(j["skills"]) >= 2]
    jobs = rank_jobs(text, skills, years, live if live else None, edu_level)
    stated = [j for j in jobs if j.get("edu_required")]
    print("EDUCATION: your degree =", edu_label, "| jobs that state a degree:", len(stated), "of", len(jobs))
    return {
        "profile": {"skills": skills, "years": years, "characters": len(text), "education": edu_label if edu_level else None},
        "jobs": jobs,
        "source": "live" if live else "demo",
        "searched": roles,
    }


# ---------- Side-by-side comparison: keyword search vs semantic search ----------
def _slim(j, rank, other):
    return {"id": j["id"], "title": j["title"], "company": j["company"], "location": j["location"],
            "min_years": j["min_years"], "url": j.get("url"), "score": j["score"], "matched": j["matched"],
            "missing": j["missing"], "rank": rank, "other_rank": other.get(j["id"])}


def _summary(jobs, years):
    top = jobs[:10]
    return {"found": len(jobs),
            "top_score": top[0]["score"] if top else 0,
            "avg_matched": round(sum(len(j["matched"]) for j in top) / max(len(top), 1), 1),
            "more_exp": sum(1 for j in top if j["min_years"] - years >= 2)}


@app.get("/compare")
def compare_page():
    return FileResponse(os.path.join(HERE, "compare.html"))


@app.post("/compare/run")
async def compare_run(file: UploadFile = File(...), location: str = Form("")):
    app_id, app_key = _keys()
    if not (app_id and app_key):
        raise HTTPException(400, "Adzuna keys are not loaded. Stop the backend and start it with: python start.py")
    text = await _resume_text(file)
    skills = extract_skills(text)
    years = estimate_years(text)
    edu_level, _ = detect_education(text)
    loc = location.strip()
    words = skill_words(text, 5)
    roles = best_roles(text)
    kw_jobs = fetch_keyword_jobs(words, loc, 25)
    sem_jobs = fetch_role_jobs(roles, loc, 25)
    if not kw_jobs and not sem_jobs:
        raise HTTPException(502, "Adzuna returned no jobs. Check the backend terminal for an ADZUNA ERROR line.")
    kw = rank_jobs(text, skills, years, kw_jobs, edu_level, mode="keyword") if kw_jobs else []
    sem = rank_jobs(text, skills, years, sem_jobs, edu_level, mode="semantic") if sem_jobs else []
    kw_rank = {j["id"]: i + 1 for i, j in enumerate(kw)}
    sem_rank = {j["id"]: i + 1 for i, j in enumerate(sem)}
    both = len({j["id"] for j in kw[:10]} & {j["id"] for j in sem[:10]})
    print("COMPARE: keyword words =", words, "| semantic titles =", roles, "| overlap in top 10:", both)
    return {
        "profile": {"skills": skills, "years": years},
        "overlap_top10": both,
        "keyword": {"words": words, "summary": _summary(kw, years), "jobs": [_slim(j, i + 1, sem_rank) for i, j in enumerate(kw[:15])]},
        "semantic": {"roles": roles, "summary": _summary(sem, years), "jobs": [_slim(j, i + 1, kw_rank) for i, j in enumerate(sem[:15])]},
    }


if os.path.isdir("static"):
    from fastapi.staticfiles import StaticFiles
    app.mount("/app", StaticFiles(directory="static", html=True), name="static")
