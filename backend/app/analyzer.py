import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

SECTIONS = {
    "summary": ["summary", "objective", "profile"],
    "experience": ["experience", "employment", "work history", "internship"],
    "education": ["education", "academic"],
    "skills": ["skills", "technologies", "tech stack"],
    "projects": ["projects"],
}

ACTION_VERBS = {
    "achieved", "automated", "built", "created", "delivered", "deployed", "designed",
    "developed", "drove", "engineered", "implemented", "improved", "increased",
    "integrated", "launched", "led", "managed", "migrated", "optimized", "reduced",
    "refactored", "resolved", "scaled", "shipped", "streamlined", "trained", "wrote",
}

SKILLS = [
    "python", "java", "javascript", "typescript", "c++", "c#", "go", "rust", "sql",
    "react", "next.js", "node.js", "express", "fastapi", "flask", "django", "spring boot",
    "html", "css", "tailwind", "docker", "kubernetes", "aws", "azure", "gcp", "linux",
    "git", "ci/cd", "rest", "graphql", "postgresql", "mysql", "mongodb", "redis",
    "machine learning", "deep learning", "nlp", "pytorch", "tensorflow", "scikit-learn",
    "pandas", "numpy", "llm", "data analysis", "power bi", "tableau", "excel",
    "agile", "scrum", "microservices", "testing", "pytest", "jest",
]

BULLET_RE = re.compile(r"^\s*[-•*▪●–·]\s*(.+)$")


def _has_term(text: str, term: str) -> bool:
    return re.search(rf"(?<![\w+#.]){re.escape(term)}(?![\w+#])", text, re.I) is not None


def find_skills(text: str) -> set[str]:
    return {s for s in SKILLS if _has_term(text, s)}


HEAD = re.compile(r"^(summary|objective|profile|experience|work experience|internships?|projects?|education|technical skills|skills|certifications?|achievements|awards)\b", re.I)
ACTIVE = {"experience", "work experience", "internship", "internships", "project", "projects"}


def get_bullets(text: str) -> list[str]:
    """Bullets under Experience/Projects only; wrapped PDF lines are joined."""
    out, cur, active = [], None, False
    for line in (l.strip() for l in text.splitlines()):
        if not line:
            continue
        h = HEAD.match(line)
        if h and len(line.split()) <= 4:
            if cur:
                out.append(cur); cur = None
            active = h.group(1).lower() in ACTIVE
            continue
        if not active:
            continue
        m = BULLET_RE.match(line)
        if m:
            if cur:
                out.append(cur)
            cur = m.group(1)
        elif cur and "|" not in line:
            cur += " " + line
        elif cur:
            out.append(cur); cur = None
    if cur:
        out.append(cur)
    return [b for b in out if len(b.split()) >= 5]


ROLES = [
    ("Full Stack Developer", ["react", "node.js", "javascript", "sql", "html", "css", "git", "rest"]),
    ("Backend Developer", ["python", "fastapi", "django", "sql", "postgresql", "docker", "rest", "git"]),
    ("Frontend Developer", ["react", "javascript", "typescript", "html", "css", "tailwind", "git", "rest"]),
    ("Software Development Intern", ["python", "java", "javascript", "sql", "git", "rest", "testing"]),
    ("Data Analyst", ["python", "sql", "excel", "pandas", "data analysis", "tableau", "power bi"]),
    ("Data Scientist", ["python", "machine learning", "pandas", "numpy", "scikit-learn", "sql", "data analysis"]),
    ("Machine Learning Engineer", ["python", "machine learning", "pytorch", "tensorflow", "scikit-learn", "numpy", "docker"]),
    ("AI / LLM Engineer", ["python", "llm", "nlp", "deep learning", "pytorch", "fastapi", "docker", "git"]),
    ("Cloud / DevOps Engineer", ["aws", "docker", "kubernetes", "linux", "git", "ci/cd", "python"]),
    ("Java Backend Developer", ["java", "spring boot", "sql", "mysql", "rest", "microservices", "docker", "git"]),
]


def role_matches(have: set[str]) -> list[dict]:
    out = []
    for title, req in ROLES:
        got = [s for s in req if s in have]
        out.append({"title": title, "match": round(100 * len(got) / len(req)), "matched": got,
                    "missing": [s for s in req if s not in have]})
    return sorted(out, key=lambda r: -r["match"])[:6]


def check_structure(text: str) -> tuple[int, list[str]]:
    lower = text.lower()
    issues, score = [], 0
    for name, aliases in SECTIONS.items():
        if any(a in lower for a in aliases):
            score += 4
        elif name in ("experience", "education", "skills"):
            issues.append(f"Missing a '{name.title()}' section.")
    if re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", text):
        score += 4
    else:
        issues.append("No email address found.")
    if re.search(r"(\+?\d[\d\s().-]{8,}\d)", text):
        score += 3
    else:
        issues.append("No phone number found.")
    if re.search(r"linkedin\.com|github\.com", lower):
        score += 3
    else:
        issues.append("Add a LinkedIn or GitHub link.")
    words = len(text.split())
    if 250 <= words <= 900:
        score += 0
    elif words < 250:
        issues.append(f"Resume looks short ({words} words). Add detail on projects and results.")
        score -= 3
    else:
        issues.append(f"Resume is long ({words} words). Aim for one or two pages.")
        score -= 3
    return max(0, min(30, score + 3)), issues


def check_impact(bullets: list[str]) -> tuple[int, list[dict]]:
    if not bullets:
        return 0, []
    weak, good = [], 0
    for b in bullets:
        first = re.sub(r"\W", "", b.split()[0]).lower() if b.split() else ""
        has_verb = first in ACTION_VERBS or first.endswith("ed")
        has_metric = re.search(r"\d", b) is not None
        problems = []
        if not has_verb:
            problems.append("Start with a strong action verb")
        if not has_metric:
            problems.append("Add a number (%, users, time saved)")
        if problems:
            weak.append({"bullet": b, "problems": problems})
        else:
            good += 1
    return round(40 * good / len(bullets)), weak[:8]


def match_job(resume: str, jd: str) -> dict:
    vec = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
    m = vec.fit_transform([resume, jd])
    similarity = float(cosine_similarity(m[0], m[1])[0][0])
    r_sk, j_sk = find_skills(resume), find_skills(jd)
    skill_cov = len(r_sk & j_sk) / len(j_sk) if j_sk else similarity
    match = round(100 * (0.5 * min(1, similarity * 2) + 0.5 * skill_cov))
    return {
        "match_percent": match,
        "matched_skills": sorted(r_sk & j_sk),
        "missing_skills": sorted(j_sk - r_sk),
    }


def analyze(text: str, job_description: str = "") -> dict:
    structure, issues = check_structure(text)
    bullets = get_bullets(text)
    impact, weak = check_impact(bullets)
    if not bullets:
        issues.append("No bullet points found under Experience or Projects. Describe your work as short bullets.")
    skills = sorted(find_skills(text))
    job = match_job(text, job_description) if job_description.strip() else None
    keywords = round(30 * job["match_percent"] / 100) if job else min(30, len(skills) * 3)
    roles = role_matches(set(skills))
    top = roles[0]
    strengths = []
    if len(skills) >= 8:
        strengths.append(f"Broad technical skills: {len(skills)} relevant skills detected.")
    if structure >= 24:
        strengths.append("Clear, ATS-friendly structure with the key sections and contact details.")
    if bullets and len(weak) < len(bullets) / 2:
        strengths.append("Most bullet points use action verbs and measurable results.")
    if re.search(r"github\.com|linkedin\.com", text.lower()):
        strengths.append("Includes a GitHub or LinkedIn link for recruiters.")
    weaknesses = issues[:3] + ([f"{len(weak)} bullet points lack an action verb or a number."] if weak else [])
    suggestions = []
    if top["missing"]:
        suggestions.append(f"To fit {top['title']} ({top['match']}% match), add: {', '.join(top['missing'][:4])}.")
    if weak:
        suggestions.append("Rewrite bullets as: action verb + what you built + a number (users, % faster, hours saved).")
    suggestions += [i for i in issues if "link" in i or "phone" in i or "email" in i][:2]
    suggestions.append("Keep it to one page and tailor the skills line to each job you apply for.")
    interview = [f"Tell me about a project where you used {s}. What was the hardest part?" for s in skills[:5]]
    interview += ["Walk me through the project you are most proud of.", "How do you debug a problem you have never seen before?"]
    return {
        "score": structure + impact + keywords,
        "ats": round(100 * structure / 30),
        "breakdown": {"structure": {"score": structure, "max": 30}, "impact": {"score": impact, "max": 40},
                      "keywords": {"score": keywords, "max": 30}},
        "skills_found": skills, "issues": issues, "weak_bullets": weak, "job_match": job,
        "roles": roles, "strengths": strengths, "weaknesses": weaknesses,
        "suggestions": suggestions, "interview": interview,
    }
