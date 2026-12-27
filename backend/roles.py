from sentence_transformers import util

try:
    from matcher import _get_model
except ImportError:
    from sentence_transformers import SentenceTransformer
    _m = {}

    def _get_model():
        if "m" not in _m:
            _m["m"] = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
        return _m["m"]

ROLES = {
    "Software Developer": "programming software development Python Java JavaScript C++ applications Git",
    "Python Developer": "Python programming FastAPI Flask Django REST API backend SQL",
    "Java Developer": "Java programming backend REST API SQL Spring applications",
    "Backend Developer": "backend development APIs databases SQL REST servers Python Java",
    "Frontend Developer": "frontend web development HTML CSS JavaScript React user interfaces",
    "Full Stack Developer": "full stack web development React JavaScript Python APIs databases",
    "Web Developer": "web development HTML CSS JavaScript websites React",
    "Data Analyst": "data analysis SQL Excel Power BI Tableau dashboards reports visualization",
    "Data Scientist": "data science machine learning statistics Python pandas models analysis",
    "Machine Learning Engineer": "machine learning models Python TensorFlow PyTorch training deployment",
    "AI Engineer": "artificial intelligence deep learning NLP neural networks models Python",
    "NLP Engineer": "natural language processing text language models Python transformers",
    "Data Engineer": "data pipelines SQL Python ETL databases big data cloud",
    "DevOps Engineer": "DevOps Docker AWS Linux deployment automation cloud infrastructure",
    "Cloud Engineer": "cloud computing AWS infrastructure Linux Docker deployment",
    "Business Analyst": "business analysis requirements Excel SQL reports stakeholders data",
}
_vecs = {}


def best_roles(resume_text, k=2):
    model = _get_model()
    titles = list(ROLES)
    if "v" not in _vecs:
        _vecs["v"] = model.encode([t + ". " + d for t, d in ROLES.items()], convert_to_tensor=True)
    resume_vec = model.encode(resume_text[:3000], convert_to_tensor=True)
    sims = util.cos_sim(resume_vec, _vecs["v"])[0].tolist()
    order = sorted(range(len(titles)), key=lambda i: sims[i], reverse=True)[:k]
    return [titles[i] for i in order]
