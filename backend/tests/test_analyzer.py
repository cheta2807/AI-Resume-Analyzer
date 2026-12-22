from app.analyzer import analyze, find_skills

RESUME = """Jane Doe jane@example.com +91 98765 43210 github.com/jane
Summary: Backend developer.
Experience
- Built a FastAPI service handling 10k requests per day
- Responsible for various tasks
Education
B.Tech Computer Science
Skills
Python, FastAPI, Docker, SQL, C++
""" * 3

JD = "We need a developer with Python, Docker, Kubernetes and AWS experience."


def test_find_skills_handles_symbols():
    assert "c++" in find_skills("I know C++ and Python")


def test_analyze_returns_score_and_match():
    out = analyze(RESUME, JD)
    assert 0 <= out["score"] <= 100
    assert "kubernetes" in out["job_match"]["missing_skills"]
    assert out["weak_bullets"]


def test_analyze_without_jd():
    assert analyze(RESUME)["job_match"] is None
