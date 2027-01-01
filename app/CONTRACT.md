# EnergiSense — Shared Contract

**Read-only for all stack agents.** Project root: repository root (this file's parent's parent).

## 1. CSV schema (`data/sample_energy.csv`)
Columns (required marked `*`):
```
timestamp*,building*,meter_id,kwh*,cost,occupancy,is_holiday,solar_kwh,grid_kwh,weather_temp
```
Optional columns must be tolerated if missing. `timestamp` is ISO `YYYY-MM-DD HH:MM:SS`.

## 2. API contract (FastAPI, prefix `/api`, CORS `*`)

| Method | Path | Response shape |
|---|---|---|
| `POST` | `/api/upload` | `{"message": str, "rows": int, "buildings": [str]}` — multipart field name `file` |
| `GET` | `/api/summary` | `{"total_kwh": float, "estimated_cost": float, "peak_hour": int, "buildings": [{"building": str, "total_kwh": float, "estimated_cost": float, "peak_hour": int}]}` |
| `GET` | `/api/prediction` | `{"target_date": str, "predicted_kwh": float, "by_building": [{"building": str, "predicted_kwh": float}], "note": "estimated"}` |
| `GET` | `/api/forecast` | `{"start_date": str, "days": [{"date": str, "predicted_kwh": float}], "total_kwh": float, "note": "estimated"}` (7-day recursive outlook) |
| `GET` | `/api/anomalies` | `{"anomalies": [{"building": str, "timestamp": str, "kwh": float, "score": float, "reason": str, "status": "possible"}]}` |
| `GET` | `/api/recommendations` | `{"recommendations": [{"building": str, "time_slot": str, "action": str, "rationale": str, "estimated_saving_kwh": float}]}` |
| `GET` | `/api/sustainability` | `{"total_kwh": float, "estimated_cost": float, "solar_kwh": float, "grid_kwh": float, "renewable_share_pct": float, "estimated_emissions_kg": float, "estimated_emissions_avoided_kg": float, "note": "estimated"}` |

All numbers must be JSON-serializable plain `float`/`int`. Empty results must still return the exact keys above.

## 3. ML module interface (`app/ml/inference.py`)
- `load_models() -> None` — idempotent; loads `app/ml/models/predictor.joblib` and `anomaly.joblib`
- `predict_next_day(df) -> dict` — matches `/api/prediction` body
- `predict_next_week(df) -> dict` — matches `/api/forecast` body (optional extension)
- `detect_anomalies(df) -> dict` — matches `/api/anomalies` body
If model files are absent, return valid empty structures with `"note": "models not trained yet"`.

## 4. Recommendations interface (`app/recommendations/engine.py`)
- `generate_recommendations(df, anomalies: dict, prediction: dict) -> dict` — matches `/api/recommendations` body

## 5. Stack ownership — do not edit outside your folder
| Stack | Owns |
|---|---|
| Backend | `app/backend/**` |
| ML | `app/ml/**` |
| Recommendations | `app/recommendations/**` |
| Frontend | `app/frontend/**` |
| Main (me) | `app/CONTRACT.md`, `data/**`, root `README.md`, `.gitignore`, integration |

## 6. Runtime notes
- Backend imports ML/recommendation modules **lazily inside endpoints** (so the app starts even before those stacks finish).
- CORS must allow `*` so the static frontend can call the API.
- Frontend is **no-build**: React 18 UMD + Babel standalone + Tailwind CDN + Chart.js CDN in `app/frontend/index.html`, logic in `app/frontend/app.jsx`. Serve with `python3 -m http.server 3000` from `app/frontend`.
- Backend run: `uvicorn app.backend.main:app --reload --port 8000` from project root.
