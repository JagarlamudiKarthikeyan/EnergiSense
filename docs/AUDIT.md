# EnergiSense MVP Audit

Date: 2026-12-28 (local Windows verification)

## Success criteria (from project brief)

| Criterion | Status | Evidence |
|---|---|---|
| Upload CSV -> see live insights in minutes | PASS | `POST /api/upload` + dashboard refresh; local smoke test uploads `data/sample_energy.csv` and validates all endpoints (14/14 pass). |
| Predictions for next-day usage that match the demo dataset | PASS (baseline demo) | Random Forest predictor using `weather_temp` when present (neutral 24 °C fallback otherwise); 7-day holdout metrics: MAE 0.4669 kWh, RMSE 1.0747 kWh (baseline without weather: 0.4805 / 1.1123); `python -m app.ml.train`. Output labeled `estimated`. |
| Clear, actionable recommendations tied to buildings/time slots | PASS | Rule-based engine returns building + time_slot + action + rationale + estimated_saving_kwh; recommendations endpoint returns >=3 actions in smoke test. |
| Honest claims: "estimated" wording until validated on real campus data | PASS | UI labels show "estimated"/"possible"; prediction note is `estimated`; anomalies marked `possible`; sustainability and savings described as estimated. |

## Honest-claims / risk checks

- **Data:** sample + synthetic demo data only; real campus meter/solar data not yet validated.
- **Prediction:** baseline model for demo, not production-grade billing/dispatch. Next-day forecast carries forward the last observed temperature (no weather forecast feed) and uses a neutral 24 °C fallback when `weather_temp` is absent. The 7-day `/api/forecast` outlook rolls predictions forward day by day, repeating the last observed occupancy/holiday schedule and constant temperature; it is explicitly labeled `estimated`.
- **7-day horizon error (walk-forward on synthetic demo):** 7 rolling origins × 24 h × 4 buildings gave MAE **2.219 kWh**, RMSE **5.247 kWh**, versus one-day holdout MAE 0.4669 / RMSE 1.0747. Hourly predictions within each day are batched (20× faster: ~1.1 s vs ~26 s for fully recursive) with nearly identical accuracy (recursive: 2.1814 / 5.221). Horizon error grows quickly; treat later days as rough planning estimates only.
- **Model selection (Phase 2 experiment):** on the same 7-day holdout with `weather_temp`, RandomForest MAE 0.4669 / RMSE 1.0747 beat XGBoost (0.4686 / 1.0842) and sklearn HistGradientBoosting (0.4835 / 1.1060), so RandomForest remains the predictor and no extra dependency was added.
- **Anomalies:** "possible" wastage flags (Isolation Forest + rules), require human/sensor verification.
- **Recommendations/Sustainability:** transparent rules and fixed emission factor (0.82 kg CO2/kWh); savings/emissions are estimates. Solar-vs-grid suggestions are surplus-aware: when observed solar is fully consumed on site, the engine explicitly claims 0 kWh saving rather than inflating estimates.
- **Persistence:** SQLite/local files are MVP/ephemeral on many hosts (per deployment guide).

## Local verification (this machine)

- Python 3.12.10 (Windows venv) with pinned `requirements.txt`.
- Models retrained locally with pinned scikit-learn 1.8.0 for compatibility.
- `scripts/smoke_test.py`: **ALL CHECKS PASSED** (health, upload, summary, prediction, forecast, anomalies, recommendations, sustainability).
- `scripts/test_ml_contract.py`: **21/21 PASS** (feature order, optional-column tolerance, weather fallback, JSON-safe inference shapes, honest untrained notes); runs in CI alongside the API smoke test.
- `scripts/test_recommendations.py`: **12/12 PASS** (contract keys/types, surplus-aware solar savings, missing-column tolerance); runs in CI.
- Manual demo dataset generator: `scripts/make_test_csv.py` -> `data/test_upload.csv` (holiday + after-hours spikes) loads successfully.

## Remaining (post-MVP)

- Real weather/calendar forecast feed to improve the 7-day outlook.
- PostgreSQL + durable storage for real deployment.
- Real campus data validation and pilot.
