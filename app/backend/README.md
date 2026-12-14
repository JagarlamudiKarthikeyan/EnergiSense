# EnergiSense Backend

FastAPI backend for the EnergiSense MVP. It serves the contract-defined `/api/*` endpoints, loads the default sample dataset at startup, accepts CSV uploads, computes summary metrics with pandas, and persists data/results to a local SQLite DB.

## Owned scope

This folder only: `app/backend/**`. It follows `app/CONTRACT.md` (read-only).

## Files

- `main.py` — FastAPI app, CORS, endpoints, lazy ML/recommendation imports.
- `processing.py` — CSV loading/validation and `/api/summary` computation.
- `storage.py` — stdlib `sqlite3` persistence (`energisense.db`).
- `uploads/current.csv` — last uploaded dataset (created at runtime).
- `requirements.txt` — backend Python dependencies.

## Run (from project root)

```bash
uvicorn app.backend.main:app --reload --port 8000
```

## Notes

- Default dataset loaded at startup: `data/sample_energy.csv` (read-only).
- `POST /api/upload` expects multipart field name `file` and replaces the active dataset.
- ML (`app.ml.inference`) and recommendations (`app.recommendations.engine`) are imported lazily inside endpoints. If unavailable or failing, the API returns contract-valid empty/fallback responses.
- Storage errors are logged and never break API responses.
