# Demo Script (2 minutes)

EnergiSense is a campus energy intelligence dashboard. This script walks through the full MVP flow.

## Prerequisites
- Python deps installed and models trained (`python -m app.ml.train`)
- Start the app (single service): `python -m uvicorn app.backend.main:app --host 127.0.0.1 --port 8000`
- Open: `http://127.0.0.1:8000` (dashboard + API). API docs: `http://127.0.0.1:8000/docs`
- Sample data: `data/sample_energy.csv` (5,760 rows, 60 days, 4 buildings)
- Optional anomaly-rich demo data: `python scripts/make_test_csv.py` (creates `data/test_upload.csv`)

## Walkthrough

### 0:00–0:15 — Open the dashboard
Open `http://127.0.0.1:8000`. The dashboard loads with the default sample dataset.
- **Header:** EnergiSense + subtitle "AI-Based Energy Demand Prediction, Wastage Detection and Renewable Energy Optimization"
- **Stat cards:** Total energy, Estimated cost, Peak hour
- **Chart:** Building-wise usage bar chart (Block-A, Block-B, Hostel-1, Library)

### 0:15–0:30 — Prediction card
Scroll to the **Next-day prediction** card.
- Shows target date (tomorrow) and total predicted kWh
- Per-building breakdown
- Labelled **"estimated"** — not metered consumption

### 0:30–0:45 — Possible wastage
Scroll to **Possible wastage / anomalies** table.
- Each row: building, timestamp, kWh, reason, status ("possible")
- Example reasons: "after-hours spike", "high usage on holiday", "statistical outlier"
- Labelled **"possible"** — not verified wastage

### 0:45–1:00 — Recommendations
Scroll to **Optimization recommendations**.
- Each card: building, time slot, action, rationale, estimated saving
- Rules: solar-window load shifting, peak shaving, wastage investigation

### 1:00–1:15 — Sustainability report
Scroll to **Sustainability report**.
- Total kWh, estimated cost, solar vs grid kWh
- Renewable share percentage
- Estimated CO2 emissions and avoided emissions (0.82 kg CO2/kWh factor)
- Labelled **"estimated"**

### 1:15–1:30 — Upload custom CSV
Click **Upload energy data**, choose `data/sample_energy.csv`.
- Dashboard refreshes with new data
- All sections update: stats, chart, prediction, anomalies, recommendations, sustainability

### 1:30–2:00 — Q&A / close
- API docs available at `http://127.0.0.1:8000/docs`
- All endpoints return contract-shaped JSON
- Source: `app/CONTRACT.md`, `docs/API_EXAMPLES.md`

## Honest Claims
Throughout the demo, emphasis is placed on:
- **"Estimated"** — predictions, costs, emissions, savings
- **"Possible"** — anomaly flags not yet sensor-verified
- Simulated data — real campus meter data can replace the CSV
