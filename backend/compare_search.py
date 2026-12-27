"""Compare keyword search with semantic search on the same jobs.

Part 1: a small demo with invented sentences (no internet, no keys).
Part 2: your real resume against real Adzuna jobs. Both methods rank the SAME jobs,
        so the only difference is how they rank them.
"""
import csv
import json
import os
import re

import requests
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
_model = None


def clean(text):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", text or "")).strip()


def keyword_scores(resume, job_texts):
    """Keyword search: scores jobs by the exact words they share with the resume (TF-IDF)."""
    vec = TfidfVectorizer(stop_words="english")
    matrix = vec.fit_transform([resume] + job_texts)
    return cosine_similarity(matrix[0:1], matrix[1:])[0].tolist()


def semantic_scores(resume, job_texts):
    """Semantic search: scores jobs by how close the MEANING is (sentence embeddings)."""
    global _model
    from sentence_transformers import SentenceTransformer, util
    if _model is None:
        _model = SentenceTransformer(MODEL_NAME)
    r = _model.encode(resume[:3000], convert_to_tensor=True)
    j = _model.encode(job_texts, convert_to_tensor=True)
    return util.cos_sim(r, j)[0].tolist()


def ranks(scores):
    order = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)
    out = [0] * len(scores)
    for pos, i in enumerate(order, 1):
        out[i] = pos
    return out


def demo():
    print("\n=== PART 1: small demo (invented sentences, for illustration only) ===")
    resume = "Built predictive models from historical sales data and presented the findings with dashboards."
    jobs = [
        ("Machine Learning Engineer", "Develop machine learning algorithms and statistical forecasting systems."),
        ("Data Analyst", "Create reports and visual insights from business data for managers."),
        ("Receptionist", "Greet visitors, answer phone calls and manage appointments at the front desk."),
    ]
    texts = [t + ". " + d for t, d in jobs]
    kw = keyword_scores(resume, texts)
    sm = semantic_scores(resume, texts)
    print("Resume: " + resume + "\n")
    print("%-28s %-14s %-14s" % ("Job", "Keyword score", "Semantic score"))
    for (t, _), k, s in zip(jobs, kw, sm):
        print("%-28s %-14.3f %-14.3f" % (t, k, s))
    print("\nLook at the Machine Learning Engineer row. It shares almost no exact words with the")
    print("resume, so keyword search scores it near zero. Semantic search compares meaning.")


def fetch_adzuna(app_id, app_key, words, city, limit=30):
    cache = "jobs_cache_%s_%s.json" % (re.sub(r"\W+", "_", words), re.sub(r"\W+", "_", city))
    if os.path.exists(cache):
        print("Using saved jobs from %s (no Adzuna call used)." % cache)
        return json.load(open(cache, encoding="utf-8"))
    params = {"app_id": app_id, "app_key": app_key, "results_per_page": limit, "what_or": words}
    if city:
        params["where"] = city
    r = requests.get("https://api.adzuna.com/v1/api/jobs/in/search/1", params=params, timeout=20)
    if r.status_code != 200:
        raise SystemExit("Adzuna answered %s. Check your ID and key." % r.status_code)
    jobs = []
    for x in r.json().get("results", []):
        jobs.append({
            "title": clean(x.get("title")),
            "company": (x.get("company") or {}).get("display_name", ""),
            "location": (x.get("location") or {}).get("display_name", ""),
            "text": clean(x.get("title")) + ". " + clean(x.get("description")),
        })
    json.dump(jobs, open(cache, "w", encoding="utf-8"))
    return jobs


def read_resume_text(path):
    ext = os.path.splitext(path)[1].lower()
    if ext == ".pdf":
        import pymupdf
        doc = pymupdf.open(path)
        text = "\n".join(p.get_text() for p in doc)
        doc.close()
        return text
    if ext == ".docx":
        from docx import Document
        return "\n".join(p.text for p in Document(path).paragraphs)
    raise SystemExit("Please use a PDF or DOCX resume.")


def show_top(title, order, jobs, other_rank, own_rank_name, other_name, n=10):
    print("\n--- %s: top %d ---" % (title, n))
    print("%-4s %-38s %-22s %s" % ("#", "Job", "Company", "%s rank" % other_name))
    for pos, i in enumerate(order[:n], 1):
        print("%-4d %-38s %-22s %d" % (pos, jobs[i]["title"][:37], jobs[i]["company"][:21], other_rank[i]))


def real_comparison():
    print("\n=== PART 2: your resume against real jobs ===")
    path = input("Resume file name (put it in this backend folder), e.g. resume.pdf: ").strip()
    resume = read_resume_text(path)
    if len(resume) < 50:
        raise SystemExit("No readable text found in the resume.")
    words = input("Job search words, e.g. python developer: ").strip() or "software developer"
    city = input("City, e.g. Pune (or press Enter for all India): ").strip()
    app_id = input("Adzuna Application ID: ").strip()
    app_key = input("Adzuna Application Key: ").strip()
    jobs = fetch_adzuna(app_id, app_key, words, city)
    if len(jobs) < 5:
        raise SystemExit("Only %d jobs came back. Try other search words." % len(jobs))
    texts = [j["text"] for j in jobs]
    kw, sm = keyword_scores(resume, texts), semantic_scores(resume, texts)
    kr, sr = ranks(kw), ranks(sm)
    k_order = sorted(range(len(jobs)), key=lambda i: kr[i])
    s_order = sorted(range(len(jobs)), key=lambda i: sr[i])
    print("\nBoth methods ranked the same %d jobs." % len(jobs))
    show_top("KEYWORD search", k_order, jobs, sr, "keyword", "Semantic")
    show_top("SEMANTIC search", s_order, jobs, kr, "semantic", "Keyword")

    print("\n--- Biggest differences (jobs the two methods disagree on) ---")
    diffs = sorted(range(len(jobs)), key=lambda i: abs(kr[i] - sr[i]), reverse=True)[:5]
    for i in diffs:
        print("%-38s keyword #%-3d semantic #%-3d" % (jobs[i]["title"][:37], kr[i], sr[i]))

    pool = []
    for i in k_order[:10] + s_order[:10]:
        if i not in pool:
            pool.append(i)
    print("\n--- Your own check ---")
    print("Here are the jobs that appeared in either top 10. Decide for yourself which are")
    print("really relevant to your resume. Do not look at the method ranks while deciding.")
    for n, i in enumerate(pool, 1):
        print("%2d. %-40s %s" % (n, jobs[i]["title"][:39], jobs[i]["company"][:25]))
    raw = input("\nType the numbers of the RELEVANT jobs, comma separated (or press Enter to skip): ").strip()
    if raw:
        chosen = {pool[int(x) - 1] for x in re.findall(r"\d+", raw) if 1 <= int(x) <= len(pool)}
        for name, order in (("Keyword", k_order), ("Semantic", s_order)):
            hits = len([i for i in order[:5] if i in chosen])
            print("%s search: %d of its top 5 are relevant (precision@5 = %.0f%%)" % (name, hits, hits / 5 * 100))
        print("This used ONE resume and your own judgement, so it is a small example, not proof.")

    with open("compare_results.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["job", "company", "location", "keyword_score", "keyword_rank", "semantic_score", "semantic_rank"])
        for i, j in enumerate(jobs):
            w.writerow([j["title"], j["company"], j["location"], round(kw[i], 4), kr[i], round(sm[i], 4), sr[i]])
    print("\nSaved all scores to compare_results.csv (you can open it in Excel for your slides).")


if __name__ == "__main__":
    demo()
    real_comparison()
