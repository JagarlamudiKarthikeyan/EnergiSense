# EnergiSense

![Python](https://img.shields.io/badge/Python-3.12+-blue?logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-0.135-green?logo=fastapi)
![React](https://img.shields.io/badge/React-18-61dafb?logo=react)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.8-orange?logo=scikit-learn)
![MIT License](https://img.shields.io/badge/License-MIT-yellow)

EnergiSense is a campus energy intelligence dashboard that turns raw electricity CSV data into **demand forecasts**, **possible wastage alerts**, and **actionable solar/grid recommendations**.

Built as a solo end-to-end project: data schema, backend API, ML pipeline, rule engine, and frontend dashboard.

![EnergiSense dashboard](docs/images/dashboard.png)

## What it does
- **Upload energy data** (CSV) and get building-wise insights in minutes.
- **Forecast next-day demand** using a Random Forest baseline (time-based holdout).
- **Flag possible wastage** using Isolation Forest + transparent after-hours/holiday rules.
- **Recommend actions** (solar-window load shifting, peak shaving, investigation alerts) with honest *estimated* savings.
- **Sustainability report** — solar vs grid share, estimated CO2 emissions and avoided emissions.
- **Persist results** in SQLite for the current dataset.

## Tech stack
- **Frontend:** React 18 (no-build UMD) + Tailwind CDN + Chart.js
- **Backend:** Python, FastAPI, pandas, SQLite
- **ML:** scikit-learn (Random Forest Regressor, Isolation Forest), joblib
- **Data:** synthetic campus dataset generator (60 days, hourly, 4 buildings)

## Architecture

```mermaid
flowchart TD
    CSV[Energy CSV / sample data] --> API[FastAPI Backend]
    API --> PROC[pandas Cleaning & Aggregation]
    PROC --> DB[(SQLite Storage)]
    PROC --> ML[ML Pipeline<br/>Random Forest + Isolation Forest]
    ML --> REC[Rule-Based<br/>Recommendations]
    ML --> SUST[Sustainability Report]
    REC --> DASH[React + Tailwind Dashboard]
    SUST --> DASH
    DB --> DASH
```

## Project structure
```text
EnergiSense/
├── app/
│   ├── backend/          # FastAPI API, CSV processing, SQLite storage
│   ├── ml/               # Feature engineering, training, inference
│   ├── recommendations/  # Transparent rule-based recommendation engine
│   └── frontend/         # No-build dashboard (index.html + app.jsx)
├── data/                 # Sample CSV + generator
├── docs/                 # Project brief, architecture, demo, API examples
├── scripts/              # Dev runner, smoke test, pitch deck generator
├── obsidian/             # Project notes / planning vault
├── app/CONTRACT.md       # API + data contract
├── .github/workflows/    # CI smoke test
└── README.md
```

## Quick start
> Python 3.10+ required. The frontend uses CDN scripts (internet needed on first load).

```bash
# Clone
git clone https://github.com/JagarlamudiKarthikeyan/EnergiSense.git
cd EnergiSense

# 1) Create env + install deps
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

# 2) (Optional) regenerate data / retrain models
.venv/bin/python data/generate_sample.py
.venv/bin/python -m app.ml.train

# 3) Run API + dashboard
bash scripts/run_dev.sh
```

- Dashboard: `http://localhost:3000`
- API docs: `http://localhost:8000/docs`

Windows (PowerShell), single-service mode:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m app.ml.train   # only if models/ is empty
.\.venv\Scripts\python.exe -m uvicorn app.backend.main:app --host 127.0.0.1 --port 8000
.\.venv\Scripts\python.exe scripts\smoke_test.py
```

Or use the helper script: `powershell -ExecutionPolicy Bypass -File scripts/run_dev.ps1`

Single-service mode (same URL for dashboard + API, useful for deployment):

```bash
.venv/bin/python -m uvicorn app.backend.main:app --host 127.0.0.1 --port 8000
# open http://127.0.0.1:8000
```

Manual split run (API + static frontend):
```bash
ROOT="$(pwd)"
.venv/bin/python -m uvicorn app.backend.main:app --app-dir "$ROOT" --host 127.0.0.1 --port 8000
python3 -m http.server 3000 --directory "$ROOT/app/frontend"
```

## API (contract)
| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/upload` | Upload CSV (`file` multipart field) and set active dataset |
| GET | `/api/summary` | Building-wise totals, estimated cost, peak hour |
| GET | `/api/prediction` | Next-day demand forecast (estimated) |
| GET | `/api/forecast` | 7-day recursive daily outlook (estimated) |
| GET | `/api/anomalies` | Possible wastage/anomaly flags |
| GET | `/api/recommendations` | Rule-based energy-saving actions |
| GET | `/api/sustainability` | Solar vs grid share, estimated CO2 emissions |

See [`app/CONTRACT.md`](app/CONTRACT.md) for exact response shapes.

## Data schema (CSV)
Required: `timestamp, building, kwh`  
Optional: `meter_id, cost, occupancy, is_holiday, solar_kwh, grid_kwh, weather_temp`

Sample dataset: `data/sample_energy.csv` (5,760 rows, 2026-08-01 to 2026-09-29, 4 buildings).

## Model notes
- **Prediction:** Random Forest trained on engineered time/lag/rolling features plus optional `weather_temp` (neutral 24 °C fallback when absent), with a 7-day time-based holdout. Next-day forecasts carry forward the last observed temperature.
- **Demo metrics:** MAE **0.4669 kWh**, RMSE **1.0747 kWh** (on the synthetic demo dataset; baseline without weather: 0.4805 / 1.1123).
- **7-day outlook:** recursive extension of the same predictor; repeats the last day's occupancy/holiday schedule and carries forward the last observed temperature, so later days are rougher estimates (no weather forecast feed).
- **Anomalies:** Isolation Forest + readable reasons (after-hours spike, holiday usage, statistical outlier). Outputs are labeled **possible** until verified.
- **Recommendations:** transparent rules (not a black box). Solar-vs-grid advice is surplus-aware and claims 0 kWh saving when solar is already fully used on site. Savings/emissions are **estimated**.
- **Sustainability:** Emission factor 0.82 kg CO2/kWh. All figures are estimated.

## Verify
```bash
# ML feature/inference contract (no server needed, after training):
.venv/bin/python scripts/test_ml_contract.py
.venv/bin/python scripts/test_recommendations.py

# start API first, then:
.venv/bin/python scripts/smoke_test.py
# or against a deployed URL:
ENERGISENSE_BASE_URL=https://your-app.example.com .venv/bin/python scripts/smoke_test.py
```

For a manual UI demo with richer anomaly/wastage signals, generate a test dataset:
```bash
python scripts/make_test_csv.py   # writes data/test_upload.csv
```
Then upload `data/test_upload.csv` in the dashboard.

## Deploy
- See [`docs/DEPLOYMENT.md`](docs/DEPLOYMENT.md) for Render/Railway/Docker deployment.
- `render.yaml` is included for one-click Render Blueprint deploy (single service serving dashboard + API).
- Health check: `GET /api/health`

## Portfolio notes
This repo is intentionally honest about scope:
- Uses simulated data (real meter/solar data can replace the CSV).
- Recommendations are rule-based and explainable.
- Forecasts/anomalies are baseline models meant for a clear demo, not production-grade billing decisions.

## License
MIT — see [LICENSE](LICENSE).
