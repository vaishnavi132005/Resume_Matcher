import re

LABELS = {0: "Not found", 1: "Diploma", 2: "Bachelor's", 3: "Master's", 4: "PhD"}

# Case-insensitive patterns: (level, regex). Degrees are written in many ways, so each level lists many spellings.
_PATTERNS = [
    (4, r"\bph\.?\s?d\b|\bdoctorate\b|\bdoctor of philosophy\b"),
    (3, r"\bm\.?\s?tech\b|\bmca\b|\bm\.?\s?sc\b|\bmba\b|\bm\.?\s?com\b|\bmaster'?s?\b|\bmasters? of\b"
        r"|\bpost[- ]?graduate\b|\bpg\s?diploma\b|\bpgdm\b|\bpgdbm\b|\bpg\b degree|\bm\.?\s?phil\b"),
    (2, r"\bb\.?\s?tech\b|\bbca\b|\bb\.?\s?sc\b|\bb\.?\s?com\b|\bbba\b|\bbbm\b|\bbachelor'?s?\b|\bbachelors? of\b"
        r"|\bundergraduate\b|\bb\.?\s?eng\b|\bb\.?\s?pharm\b|\bb\.?\s?arch\b|\bllb\b|\bb\.?\s?des\b|\bb\.?\s?ed\b"),
    (1, r"\bdiploma\b|\bpolytechnic\b"),
]

# Case-sensitive patterns for short forms that are also ordinary words (BE, ME, BS, MS, BA, MA).
# They only count when written in capitals and in a degree-like context, so "to be" or "MS Office" are ignored.
_CASE = [
    (3, r"\bM\.\s?E\b(?!\w)|\bME(?=\s*(?:/|,|\(|-|–|in\b|Comp|IT\b|Info|Elect|Mech|Civil|\d{4}))"
        r"|\bM\.\s?S\.|\bMS(?=\s+in\b)|\bM\.\s?A\.|\bMA(?=\s+in\b)|\bLLM\b"),
    (2, r"\bB\.\s?E\b(?!\w)|\bBE(?=\s*(?:/|,|\(|-|–|in\b|Comp|IT\b|Info|Elect|Mech|Civil|E&TC|ENTC|\d{4}))"
        r"|\bB\.\s?S\.|\bBS(?=\s+in\b)|\bB\.\s?A\.|\bBA(?=\s+in\b)"),
]
_GENERIC = re.compile(r"\bdegree\b|\bgraduat(?:e|ion)\b", re.I)
_FLEX = re.compile(r"equivalent (?:experience|qualification)|or equivalent", re.I)


def _levels(text):
    t = text or ""
    found = [lvl for lvl, rx in _PATTERNS if re.search(rx, t, re.I)]
    found += [lvl for lvl, rx in _CASE if re.search(rx, t)]
    if not found and _GENERIC.search(t):
        found = [2]  # a bare "degree" or "graduate" is read as a Bachelor's
    return sorted(set(found))


def detect_education(resume_text):
    """Highest education level found in the resume (0 if none)."""
    found = _levels(resume_text)
    level = max(found) if found else 0
    return level, LABELS[level]


def required_education(job_text):
    """Minimum education a job asks for: (level or None, flexible?)."""
    found = _levels(job_text)
    if not found:
        return None, False
    return min(found), bool(_FLEX.search(job_text or ""))


def education_score(have_level, job_text):
    """Return (score or None, required label or None). None means: do not use education for this job."""
    need, flexible = required_education(job_text)
    if need is None:
        return None, None
    if have_level == 0:
        return None, LABELS[need]          # resume level unknown: do not penalise
    gap = need - have_level
    score = 100.0 if gap <= 0 else 50.0 if gap == 1 else 0.0
    if flexible and score < 70:
        score = 70.0
    return score, LABELS[need]
