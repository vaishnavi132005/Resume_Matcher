import os
import re
import time
import requests
from skills import extract_skills

try:
    from skills import SKILLS
except ImportError:
    SKILLS = {}

_rem = {"t": 0, "jobs": []}
_acache = {}


def _clean(t):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", t or "")).strip()


def _years(text, title=""):
    t = text.lower()
    r = re.search(r"(\d{1,2})\s*(?:-|to)\s*(\d{1,2})\s*\+?\s*(?:years|yrs)", t)
    if r:
        return min(int(r.group(1)), 10)
    m = re.search(r"(\d{1,2})\+?\s*(?:years|yrs)", t)
    if m:
        return min(int(m.group(1)), 10)
    ti = title.lower()
    if re.search(r"\b(lead|principal|staff|architect|head|manager|director)\b", ti):
        return 8
    if re.search(r"\b(senior|sr)\b", ti):
        return 5
    return 0


def _keys():
    return os.environ.get("ADZUNA_APP_ID", "").strip(), os.environ.get("ADZUNA_APP_KEY", "").strip()


def _adzuna(query, mode, location, limit):
    """mode 'phrase' = the whole phrase must appear; 'or' = any word may appear."""
    cache_key = (query, mode, location, limit)
    hit = _acache.get(cache_key)
    if hit and time.time() - hit[0] < 900:
        return hit[1]
    app_id, app_key = _keys()
    params = {"app_id": app_id, "app_key": app_key, "results_per_page": limit}
    params["what_phrase" if mode == "phrase" else "what_or"] = query
    if location:
        params["where"] = location
    try:
        r = requests.get("https://api.adzuna.com/v1/api/jobs/in/search/1", params=params, timeout=15)
        r.raise_for_status()
        results = r.json().get("results", [])
    except Exception as e:
        print("ADZUNA ERROR:", type(e).__name__, str(e)[:80])
        return None
    jobs = []
    for x in results:
        title, desc = _clean(x.get("title")), _clean(x.get("description"))
        jobs.append({
            "id": "adz-" + str(x.get("id")),
            "title": title,
            "company": (x.get("company") or {}).get("display_name", "Company not listed"),
            "location": (x.get("location") or {}).get("display_name", ""),
            "min_years": _years(title + " " + desc, title),
            "skills": extract_skills(title + " " + desc),
            "description": desc[:700],
            "url": x.get("redirect_url"),
        })
    if jobs:
        _acache[cache_key] = (time.time(), jobs)
    return jobs


def _remotive():
    if _rem["jobs"] and time.time() - _rem["t"] < 600:
        return _rem["jobs"]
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
                "id": "rem-" + str(x.get("id")),
                "title": title,
                "company": x.get("company_name") or "Company not listed",
                "location": x.get("candidate_required_location") or "Remote",
                "min_years": _years(title + " " + desc, title),
                "skills": extract_skills(title + " " + desc + " " + tags),
                "description": desc[:700],
                "url": x.get("url"),
            })
    if jobs:
        _rem.update(t=time.time(), jobs=jobs)
    return jobs or None


def fetch_jobs(roles, skills, location, limit=20):
    app_id, app_key = _keys()
    if not (app_id and app_key):
        print("SOURCE: no Adzuna keys in this terminal, using Remotive")
        return _remotive()
    found, seen = [], set()
    for role in roles[:2]:
        for j in _adzuna(role, "phrase", location, limit) or []:
            if j["id"] not in seen:
                seen.add(j["id"])
                found.append(j)
    if not found:
        words = " ".join(skills[:5]) or "software developer"
        found = _adzuna(words, "or", location, limit) or []
    if found:
        print("SOURCE: Adzuna,", len(found), "jobs for", roles[:2], "in", repr(location))
        return found
    print("SOURCE: Adzuna returned nothing, using Remotive")
    return _remotive()


def skill_words(text, n=5):
    """The n skills your resume mentions most often (used for the keyword search)."""
    t = (text or "").lower()
    counts = []
    for name, aliases in SKILLS.items():
        c = 0
        for a in aliases:
            c += len(re.findall(r"(?<![a-z0-9+#])" + re.escape(a) + r"(?![a-z0-9+#])", t))
        if c:
            counts.append((c, name))
    counts.sort(key=lambda x: -x[0])
    words = [name.lower() for _, name in counts[:n]]
    if not words:
        words = [x.lower() for x in extract_skills(text)[:n]]
    return words


def fetch_keyword_jobs(words, location, limit=25):
    """Pipeline A: send the skill words straight to Adzuna (no AI choosing titles)."""
    if not words:
        return []
    return _adzuna(" ".join(words), "or", location, limit) or []


def fetch_role_jobs(roles, location, limit=25):
    """Pipeline B: search Adzuna for the role titles the AI picked."""
    found, seen = [], set()
    for role in roles[:2]:
        for j in _adzuna(role, "phrase", location, limit) or []:
            if j["id"] not in seen:
                seen.add(j["id"])
                found.append(j)
    return found
