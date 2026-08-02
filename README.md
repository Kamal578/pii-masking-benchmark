# PII Masking Benchmark Deliverable

This folder is the clean project deliverable for:

**Benchmarking LLMs Against Traditional PII Detection Tools for Sensitive Data Masking**

It contains the final report, reproducible experiment artifacts, benchmark scripts, and a Dockerized full-stack demonstration app.

## Contents

- `backend/`: FastAPI service for Presidio/Gemini side-by-side masking.
- `frontend/`: React/Tailwind dashboard for benchmark summaries, gold examples, and live masking comparison.
- `interim_project/`: Core benchmark pipeline used by the backend and experiments.
- `final_project/`: Final report, figures, experiment artifacts, diagnostics, and additional experiment scripts.
- `docker-compose.yml`: Runs the backend and frontend together.
- `Dockerfile`: Builds the backend API as a standalone container.
- `.env.example`: Template for local API configuration.

Local secrets, Python virtual environments, frontend dependencies, build outputs, caches, and system files are intentionally excluded.

## Quick Start With Docker

From this `deliverable/` directory:

```bash
cp .env.example .env
```

Edit `.env` and set `GEMINI_API_KEY` if you want Gemini enabled. Presidio-only mode works without a Gemini key.

Build and run:

```bash
docker compose up --build
```

Open the dashboard:

```text
http://127.0.0.1:5173
```

Backend API:

```text
http://127.0.0.1:8000/api/health
```

To build only the backend API image:

```bash
docker build -t pii-masking-backend .
```

## Local Development Without Docker

Backend:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
python -m spacy download en_core_web_sm
uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

Open:

```text
http://127.0.0.1:5173
```

## Report and Artifacts

The final report is available at:

```text
final_project/Final Project Report.pdf
```

Primary experiment artifacts are under:

```text
final_project/experiments/sample200_t0/
final_project/experiments/local_llm_100/
final_project/experiments/presidio_rules_validation_seed7920/
final_project/experiments/report_diagnostics.json
```

These files are sufficient to inspect the reported metrics, raw/parsed detector outputs, error examples, timing summaries, and diagnostic analyses used in the paper.
