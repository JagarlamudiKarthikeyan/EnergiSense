# Deployment Guide

This document describes how to run EnergiSense locally and deploy the MVP.

## Local development

### Prerequisites
- Python 3.12+ (CI uses 3.12)
- `pip`

### Setup and run

From the project root:

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m app.ml.train
.venv/bin/python -m uvicorn app.backend.main:app --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000/` (the backend serves the dashboard) or `http://127.0.0.1:8000/docs` for API docs.

For the split dev workflow (separate static server), use:

```bash
bash scripts/run_dev.sh
```

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m app.ml.train
.\.venv\Scripts\python.exe -m uvicorn app.backend.main:app --host 127.0.0.1 --port 8000
# or: powershell -ExecutionPolicy Bypass -File scripts/run_dev.ps1
```

### Smoke test

With the backend running:

```bash
python scripts/smoke_test.py
# or against a deployed URL:
ENERGISENSE_BASE_URL=https://your-app.example.com python scripts/smoke_test.py
```

The smoke test uploads `data/sample_energy.csv` and checks `/api/health`, `/api/upload`, `/api/summary`, `/api/prediction`, `/api/forecast`, `/api/anomalies`, `/api/recommendations`, and `/api/sustainability`. CI also runs `scripts/test_ml_contract.py` and `scripts/test_recommendations.py`.

## Recommended deployment (single service)

The easiest MVP deployment is **one Python web service** that serves both the API and the dashboard.

- Dashboard: `GET /`
- Health check: `GET /api/health`
- API: `/api/*`

### Render (Blueprint / Web Service)

This repo includes `render.yaml`.

1. Push the repo to GitHub.
2. In Render, create a **Blueprint** (or Web Service) from the repo.
3. Render will use:
   - **Build:** `python -m pip install -r requirements.txt && python -m app.ml.train`
   - **Start:** `python -m uvicorn app.backend.main:app --host 0.0.0.0 --port $PORT`
   - **Health check:** `/api/health`

No environment variables are required.

### Railway

Use the included `Procfile` or set:

- **Build command:** `python -m pip install -r requirements.txt && python -m app.ml.train`
- **Start command:** `python -m uvicorn app.backend.main:app --host 0.0.0.0 --port $PORT`

Ensure the service listens on `$PORT`.

### Docker / Fly.io / any container platform

This repo includes a `Dockerfile` (it trains demo models during image build).

```bash
docker build -t energisense .
docker run --rm -p 8000:8000 energisense
# open http://localhost:8000
```

For Fly.io, deploy the Docker image and make sure the app listens on `0.0.0.0:$PORT` (the Docker CMD already does).

## Split deployment (static frontend + API)

You can also host `app/frontend/` as static files and the FastAPI backend separately.

- Frontend hosting: Netlify/Vercel static/GitHub Pages/S3 (serve `app/frontend/`).
- Backend hosting: Render/Railway/Fly.io (run uvicorn).

**Important:** when frontend and backend are on different origins, set the API base before `app.jsx` loads:

```html
<script>
  window.ENERGISENSE_API_BASE = "https://your-backend.example.com/api";
</script>
```

You can use `app/frontend/config.example.js` as a reference. The frontend defaults to same-origin `/api` when not on localhost.

CORS is permissive in the MVP backend (`allow_origins=["*"]`).

## Environment variables

- **None required for the MVP.**
- `PORT` is provided automatically by most PaaS providers.
- `ENERGISENSE_BASE_URL` is optional for `scripts/smoke_test.py`.

## Model artifacts

Prediction/anomaly endpoints rely on trained model artifacts produced by `python -m app.ml.train` (saved under `app/ml/models/`). For deployment, either:

- run the training step during build/release (recommended; configured in `render.yaml`/`Dockerfile`), or
- include generated model artifacts in the deployed image.

If models are missing, ML endpoints may return empty/fallback responses.

## Data/storage limitations (MVP)

- The backend uses a **local SQLite** database/file-based storage for MVP persistence.
- On most ephemeral hosts (Render/Railway/Fly containers), local filesystem state can be lost on redeploy/restart or may not be shared across instances.
- Uploaded CSVs and local state should be treated as **ephemeral** in this setup.
- For persistent production use, replace SQLite/local file storage with a managed database such as **Postgres** and store uploads in durable object storage if needed.
