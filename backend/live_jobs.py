import os
import re
import time
import requests
from skills import extract_skills

_cache = {"t": 0, "jobs": []}


def _clean(t):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", t or "")).strip()


def _years(text):
    m = re.search(r"(\d{1,2})\+?\s*(?:years|yrs)", text.lower())
    return min(int(m.group(1)), 10) if m else 0


def _adzuna(skills, location, limit):
    params = {
        "app_id": os.getenv("946df0c6"), "app_key": os.getenv("4686f8d3d864cc0a5a351fe956da2cf0"),
        "results_per_page": limit, "content-type": "application/json",
        "what_or": " ".join(skills[:5]) or "software developer",
    }
    if location:
        params["where"] = location
    try:
        r = requests.get("https://api.adzuna.com/v1/api/jobs/in/search/1", params=params, timeout=15)
        r.raise_for_status()
        results = r.json().get("results", [])
    except Exception as e:
        print('ADZUNA ERROR:', repr(e))
        return None
    jobs = []
    for x in results:
        title, desc = _clean(x.get("title")), _clean(x.get("description"))
        jobs.append({
            "id": "adz-" + str(x.get("id")), "title": title,
            "company": (x.get("company") or {}).get("display_name", "Company not listed"),
            "location": (x.get("location") or {}).get("display_name", ""),
            "min_years": _years(title + " " + desc),
            "skills": extract_skills(title + " " + desc),
            "description": desc[:700], "url": x.get("redirect_url"),
        })
    return jobs


def _remotive():
    if _cache["jobs"] and time.time() - _cache["t"] < 600:
        return _cache["jobs"]
    jobs, seen = [], set()
    for cat, n in (("software-dev", 40), ("data", 20)):
        try:
            r = requests.get("https://remotive.com/api/remote-jobs", params={"category": cat, "limit": n}, timeout=15)
            r.raise_for_status()
            items = r.json().get("jobs", [])
        except Exception:
            continue
        for x in items:
            if x.get("id") in seen:
                continue
            seen.add(x.get("id"))
            title, desc = _clean(x.get("title")), _clean(x.get("description"))
            tags = " ".join(x.get("tags") or [])
            jobs.append({
                "id": "rem-" + str(x.get("id")), "title": title,
                "company": x.get("company_name") or "Company not listed",
                "location": x.get("candidate_required_location") or "Remote",
                "min_years": _years(title + " " + desc),
                "skills": extract_skills(title + " " + desc + " " + tags),
                "description": desc[:700], "url": x.get("url"),
            })
    if jobs:
        _cache.update(t=time.time(), jobs=jobs)
    return jobs or None


def fetch_jobs(skills, location, limit=20):
    if os.getenv("946df0c6") and os.getenv("4686f8d3d864cc0a5a351fe956da2cf0"):
        found = _adzuna(skills, location, limit)
        if found:
            print('SOURCE: Adzuna,', len(found), 'jobs')
            return found
        print('SOURCE: Adzuna returned nothing, using Remotive')
    else:
        print('SOURCE: no Adzuna keys in this terminal, using Remotive')
    return _remotive()
