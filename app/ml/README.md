# EnergiSense ML

This folder contains the EnergiSense MVP machine-learning stack.

## Files

- `features.py` — feature engineering (`build_features`, `prepare_target`).
- `train.py` — trains models on `data/sample_energy.csv` and saves artifacts.
- `inference.py` — contract interface used by the backend (`load_models`, `predict_next_day`, `detect_anomalies`).
- `models/` — saved model artifacts (`predictor.joblib`, `anomaly.joblib`, `metadata.json`).

## Notes

- Training uses a **time-based holdout** (last 7 days as test) to avoid leakage.
- Predictor: `RandomForestRegressor` for next-day kWh forecasting.
- Anomaly detector: `IsolationForest` over kWh/time/deviation features.
- Inference is defensive: if model artifacts are missing, it returns valid empty contract responses with a note.

## Run training (after dependencies are installed)

From project root:

```bash
python -m app.ml.train
```

This reads `data/sample_energy.csv` and writes model artifacts to `app/ml/models/`.
