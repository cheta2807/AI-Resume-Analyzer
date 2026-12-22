<div align="center">

# AI Resume Analyzer

**Upload your resume. Get a score, matching job roles, missing skills and bullet-by-bullet fixes in seconds.**

[![Live Demo](https://img.shields.io/badge/Live_Demo-Open_App-7c5cff?style=for-the-badge)](https://ai-resume-analyzer-smoky-tau.vercel.app/)
[![API Docs](https://img.shields.io/badge/API-Swagger_Docs-22d3ee?style=for-the-badge)](https://ai-resume-analyzer-n2g9.onrender.com/docs)

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)
![Vite](https://img.shields.io/badge/Vite-646CFF?logo=vite&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-F7931E?logo=scikitlearn&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)
![Render](https://img.shields.io/badge/Backend-Render-46E3B7?logo=render&logoColor=black)
![Vercel](https://img.shields.io/badge/Frontend-Vercel-000000?logo=vercel&logoColor=white)

### [Try it live: ai-resume-analyzer-smoky-tau.vercel.app](https://ai-resume-analyzer-smoky-tau.vercel.app/)

</div>

> The backend runs on Render's free tier, so the **first request after a quiet period can take up to 50 seconds** while the server wakes up. After that it responds in a couple of seconds.

<!--
SCREENSHOTS: add your images to a docs/ folder with these exact names,
then delete the opening and closing comment lines around this block.

## Screenshots

| Dashboard and score | Job matches |
|---|---|
| ![Dashboard](docs/dashboard.png) | ![Job matches](docs/jobs.png) |

| Interview prep | Mobile view |
|---|---|
| ![Interview prep](docs/interview.png) | ![Mobile](docs/mobile.png) |
-->

## Features

| | Feature | What it does |
|---|---|---|
| 📊 | **Resume score (0-100)** | Weighted score across structure, impact and keywords, with a clear breakdown |
| 🤖 | **ATS compatibility** | Checks for key sections, contact details, links and sensible length |
| 🎯 | **Job role matching** | Compares your skills with 10 common roles and shows a match percentage for each |
| 🔎 | **Live job search links** | One click to search LinkedIn, Naukri and Indeed for each matched role |
| 🧩 | **Skill gap analysis** | Shows the skills you already have and the ones a role or job post still expects |
| 📝 | **Job description match** | Paste any job posting to get a TF-IDF similarity and skill-overlap score |
| ✍️ | **Bullet point review** | Flags bullets that lack an action verb or a measurable result |
| 💪 | **Strengths, weaknesses, suggestions** | Plain-language feedback you can act on straight away |
| 🎤 | **Interview prep** | Practice questions generated from the skills on your resume |
| 🕘 | **History and report** | Past analyses saved in your browser, plus a downloadable text report |
| ✨ | **Optional AI feedback** | With an Anthropic API key, adds a summary and rewritten bullets |
| 🔒 | **Privacy first** | Files are processed in memory and never saved to disk or a database |

## How it works

```mermaid
flowchart LR
    A[Upload PDF or DOCX] --> B[Extract text<br/>pdfplumber / python-docx]
    B --> C[Rule-based checks<br/>sections, contact, length]
    B --> D[Bullet analysis<br/>verbs and numbers]
    B --> E[Skill extraction<br/>keyword matching]
    E --> F[Role matching<br/>10 job roles]
    G[Job description] --> H[TF-IDF similarity<br/>scikit-learn]
    E --> H
    C --> I[Score and feedback]
    D --> I
    F --> I
    H --> I
    I -.optional.-> J[LLM feedback<br/>summary and rewrites]
    I --> K[React dashboard]
    J --> K
```

### Scoring (100 points)

| Category | Points | How it is calculated |
|---|---|---|
| Structure | 30 | Presence of summary, experience, education, skills and projects; email, phone and profile links; resume length |
| Impact | 40 | Share of bullets under Experience and Projects that start with an action verb **and** include a number |
| Keywords | 30 | Match with the job description (TF-IDF cosine similarity plus skill overlap), or the number of skills found when no job description is given |

The **ATS compatibility** percentage comes from the structure checks.

## Tech stack

| Layer | Technology |
|---|---|
| Frontend | React 18, Vite, custom CSS (dark dashboard, responsive) |
| Backend | Python 3.11, FastAPI, Uvicorn |
| Parsing | pdfplumber (PDF), python-docx (DOCX) |
| NLP and matching | scikit-learn (TF-IDF, cosine similarity), rule-based skill extraction |
| AI (optional) | Anthropic API for summaries and bullet rewrites |
| Testing | pytest |
| Deployment | Docker, Render (API), Vercel (web app) |

## Project structure

```
ai-resume-analyzer/
├── backend/
│   ├── app/
│   │   ├── main.py        # FastAPI app, CORS, /analyze endpoint
│   │   ├── parser.py      # PDF and DOCX text extraction
│   │   ├── analyzer.py    # scoring, bullets, skills, role matching
│   │   └── llm.py         # optional AI feedback
│   ├── tests/             # pytest tests
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/               # React dashboard (App.jsx, styles.css)
│   └── vercel.json
├── render.yaml            # Render blueprint
└── README.md
```

## API

Interactive docs: [`/docs`](https://ai-resume-analyzer-n2g9.onrender.com/docs)

```bash
curl -X POST https://ai-resume-analyzer-n2g9.onrender.com/analyze \
  -F "file=@resume.pdf" \
  -F "job_description=Looking for a Python developer with Docker and AWS experience"
```

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | Health check |
| `POST` | `/analyze` | Accepts `file` (PDF or DOCX, max 5 MB) and optional `job_description`, returns the analysis as JSON |

The response includes `score`, `ats`, `breakdown`, `skills_found`, `roles`, `job_match`, `weak_bullets`, `strengths`, `weaknesses`, `suggestions`, `interview` and, when enabled, `ai_feedback`.

## Run locally

**Prerequisites:** Python 3.11+, Node.js 18+

```bash
# 1. Backend
cd backend
python -m venv .venv
.venv\Scripts\activate          # Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env          # Mac/Linux: cp .env.example .env
uvicorn app.main:app --reload   # runs on http://localhost:8000

# 2. Frontend (new terminal)
cd frontend
copy .env.example .env          # Mac/Linux: cp .env.example .env
npm install
npm run dev                     # runs on http://localhost:5173

# 3. Tests
cd backend && pytest
```

### Environment variables

| Variable | Where | Purpose |
|---|---|---|
| `VITE_API_URL` | frontend | URL of the backend API |
| `ALLOWED_ORIGINS` | backend | Comma-separated list of frontend URLs allowed by CORS |
| `ANTHROPIC_API_KEY` | backend | Optional. Enables AI summary and bullet rewrites |
| `LLM_MODEL` | backend | Optional. Model name used for AI feedback |

## Deployment

- **Backend:** Render, Docker web service with root directory `backend`. Set `ALLOWED_ORIGINS` to the Vercel URL.
- **Frontend:** Vercel, root directory `frontend`, with `VITE_API_URL` set to the Render URL (no trailing slash).

## Privacy

Uploaded resumes are read in memory, analyzed and discarded. Nothing is written to disk or a database. Analysis history is stored only in your own browser (`localStorage`) and can be cleared from the History page.

## Limitations

- Scanned or image-only PDFs cannot be read. Use a text-based PDF.
- Role and skill matching use a fixed list of roles and skills, so niche skills may not be detected.
- Job search buttons open search pages. They do not pull live listings into the app.

## Roadmap

- [ ] Semantic matching with sentence-transformer embeddings
- [ ] Live job listings through a job search API
- [ ] User accounts with cloud-saved history
- [ ] Export the report as a styled PDF
- [ ] Larger skill and role database, plus an accuracy report on labeled resumes

## Author

**Chetan Patil**, final-year B.Tech student, Electrical Engineering

[![GitHub](https://img.shields.io/badge/GitHub-cheta2807-181717?logo=github)](https://github.com/cheta2807)

If you find this project useful, consider giving it a ⭐
