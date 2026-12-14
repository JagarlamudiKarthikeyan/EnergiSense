# EnergiSense

EnergiSense is a campus energy intelligence dashboard that turns raw electricity CSV data into **demand forecasts**, **possible wastage alerts**, and **actionable solar/grid recommendations**.

Built as a solo end-to-end project: data schema, backend API, ML pipeline, rule engine, and frontend dashboard.

![EnergiSense dashboard](docs/images/dashboard.png)

## What it does
- **Upload energy data** (CSV) and get building-wise insights in minutes.
- **Forecast next-day demand** using a Random Forest baseline (time-based holdout).
- **Flag possible wastage** using Isolation Forest + transparent after-hours/holiday rules.
- **Recommend actions** (solar-window load shifting, peak shaving, investigation alerts) with honest *estimated* savings.
- **Persist results** in SQLite for the current dataset.

## Tech stack
- **Frontend:** React 18 (no-build UMD) + Tailwind CDN + Chart.js
- **Backend:** Python, FastAPI, pandas, SQLite
- **ML:** scikit-learn (Random Forest Regressor, Isolation Forest), joblib
- **Data:** synthetic campus dataset generator (60 days, hourly, 4 buildings)

## Project structure
```text
EnergiSense/
├── app/
│   ├── backend/          # FastAPI API, CSV processing, SQLite storage
│   ├── ml/               # Feature engineering, training, inference
│   ├── recommendations/  # Transparent rule-based recommendation engine
│   └── frontend/         # No-build dashboard (index.html + app.jsx)
├── data/                 # Sample CSV + generator
├── docs/                 # Project brief + dashboard screenshot
├── scripts/              # Dev runner, smoke test, pitch deck generator
├── obsidian/             # Project notes / planning vault
├── app/CONTRACT.md       # API + data contract
└── README.md
```

## Quick start
> Python 3.10+ required. The frontend uses CDN scripts (internet needed on first load).

```bash
cd "/media/karthik/New Volume/Projects/EnergiSense"

# 1) Create env + install deps (if .venv is not present)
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

Manual run:
```bash
ROOT="/media/karthik/New Volume/Projects/EnergiSense"
"$ROOT/.venv/bin/python" -m uvicorn app.backend.main:app --app-dir "$ROOT" --host 127.0.0.1 --port 8000
python3 -m http.server 3000 --directory "$ROOT/app/frontend"
```

## API (contract)
| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/upload` | Upload CSV (`file` multipart field) and set active dataset |
| GET | `/api/summary` | Building-wise totals, estimated cost, peak hour |
| GET | `/api/prediction` | Next-day demand forecast (estimated) |
| GET | `/api/anomalies` | Possible wastage/anomaly flags |
| GET | `/api/recommendations` | Rule-based energy-saving actions |

See [`app/CONTRACT.md`](app/CONTRACT.md) for exact response shapes.

## Data schema (CSV)
Required: `timestamp, building, kwh`  
Optional: `meter_id, cost, occupancy, is_holiday, solar_kwh, grid_kwh, weather_temp`

Sample dataset: `data/sample_energy.csv` (5,760 rows, 2026-08-01 to 2026-09-29, 4 buildings).

## Model notes
- **Prediction:** Random Forest trained on engineered time/lag/rolling features with a 7-day time-based holdout.
- **Current demo metrics:** MAE **0.48 kWh**, RMSE **1.11 kWh** (on the synthetic demo dataset).
- **Anomalies:** Isolation Forest + readable reasons (after-hours spike, holiday usage, statistical outlier). Outputs are labeled **possible** until verified.
- **Recommendations:** transparent rules (not a black box). Savings/emissions are **estimated**.

## Verify
```bash
cd "/media/karthik/New Volume/Projects/EnergiSense"
# start API first, then:
.venv/bin/python scripts/smoke_test.py
```

## Portfolio notes
This repo is intentionally honest about scope:
- Uses simulated data (real meter/solar data can replace the CSV).
- Recommendations are rule-based and explainable.
- Forecasts/anomalies are baseline models meant for a clear demo, not production-grade billing decisions.

## License
MIT — see [LICENSE](LICENSE).
