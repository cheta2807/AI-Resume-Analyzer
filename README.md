# AI Resume Analyzer

Upload a PDF/DOCX resume (and optionally a job description) and get a score, job-match percentage, missing skills, weak bullet points and optional AI-written rewrites.

**Stack:** FastAPI, pdfplumber, python-docx, scikit-learn (TF-IDF matching), Anthropic API (optional), React + Vite, Docker.

## How scoring works (100 points)
- **Structure (30):** key sections, contact details, links, length.
- **Impact (40):** share of bullets that start with an action verb and include a number.
- **Keywords (30):** TF-IDF similarity plus skill overlap with the job description (or skills found when none is given).
- **AI feedback (optional):** set `ANTHROPIC_API_KEY` for a summary, strengths and bullet rewrites.

## Run locally
```bash
# backend
cd backend
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
pytest

# frontend (new terminal)
cd frontend
cp .env.example .env
npm install && npm run dev
```

## Deploy
**Backend on Render:** New > Blueprint (uses `render.yaml`) or New > Web Service > Docker with root directory `backend`. Set `ALLOWED_ORIGINS` to your Vercel URL and optionally `ANTHROPIC_API_KEY`.

**Frontend on Vercel:** Import the repo, set root directory to `frontend`, and add `VITE_API_URL` = your Render URL (no trailing slash).

Redeploy the backend after you know the Vercel URL so CORS allows it. The Render free tier sleeps when idle, so the first request can take about 50 seconds.

## Privacy
Uploaded files are processed in memory and never saved to disk or a database.

## Ideas to extend
Sentence-transformer embeddings, user accounts with history, a labeled test set to report extraction accuracy, and PDF export of the report.
