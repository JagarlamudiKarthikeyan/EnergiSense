# Deployment Guide

This document describes how to run EnergiSense locally and deploy the MVP.

## Local development

### Prerequisites
- Python 3.12 (matches CI)
- `pip`

### Setup and run

From the project root:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m app.ml.train
python -m uvicorn app.backend.main:app --host 127.0.0.1 --port 8000
```

The API will be available at `http://127.0.0.1:8000/`.

### Smoke test

With the backend running:

```bash
python scripts/smoke_test.py
```

The smoke test uploads `data/sample_energy.csv` and checks the core API endpoints (`/`, `/api/upload`, `/api/summary`, `/api/prediction`, `/api/anomalies`, `/api/recommendations`).

### Frontend (local)

The frontend is static files in `app/frontend/`. You can open `app/frontend/index.html` directly in a browser, or serve the folder with a simple static server. The frontend calls the backend using `API_BASE` in `app/frontend/app.jsx` (default: `http://127.0.0.1:8000`).

## Backend deployment (Render / Railway / Fly.io)

EnergiSense is a small FastAPI app. It can be deployed to common Python hosts.

### General settings
- **Python version:** 3.12
- **Install command:** `python -m pip install -r requirements.txt`
- **Build step (recommended):** `python -m app.ml.train`
- **Start command:** `python -m uvicorn app.backend.main:app --host 0.0.0.0 --port $PORT`
- **Health check:** `GET /` (returns service status)

### Notes for PaaS providers
- **Render (Web Service):** Use the install/build/start commands above. Render provides `$PORT`; bind to `0.0.0.0`.
- **Railway:** Configure the same install/build/start commands. Ensure the service listens on `$PORT`.
- **Fly.io:** Use a Dockerfile or a Python builder that runs the same commands. Expose the internal port and run uvicorn on `0.0.0.0:$PORT`.

### Model artifacts
The prediction/anomaly endpoints rely on trained model artifacts produced by `python -m app.ml.train` (saved under `app/ml/models/`). For deployment, either:
- run the training step during build/release, or
- include the generated model artifacts in the deployed image/artifact.

If models are missing, the API may return empty/fallback ML responses depending on endpoint behavior.

## Frontend deployment

The frontend is a static app (`app/frontend/index.html`, `app/frontend/app.jsx`).

- It can be hosted on static hosting (e.g., GitHub Pages, Netlify, Vercel static, S3/CloudFront) as long as the files in `app/frontend/` are served.
- **Important:** `API_BASE` in `app/frontend/app.jsx` is currently hardcoded to `http://127.0.0.1:8000`. For a deployed environment, change it to the deployed backend URL (HTTPS).
- The frontend loads React/Babel/Tailwind and font CDNs from the internet, so CDN access is required at runtime.
- If frontend and backend are hosted on different origins, CORS must allow the frontend origin (the backend currently enables permissive CORS for the MVP).

## Environment variables

- **None required for the MVP.** The app runs with default settings.

## Data/storage limitations (MVP)

- The backend uses a **local SQLite** database/file-based storage for MVP persistence.
- On most ephemeral hosts (Render/Railway/Fly.io containers), local filesystem state can be lost on redeploy/restart or may not be shared across instances.
- Uploaded CSVs and local state should be treated as **ephemeral** in this setup.
- For persistent production use, replace SQLite/local file storage with a managed database such as **Postgres** and store uploads in durable object storage if needed.
