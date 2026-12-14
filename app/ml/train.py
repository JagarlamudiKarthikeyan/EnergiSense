"""Training script for EnergiSense prediction and anomaly models.

Usage (from project root, after dependencies are installed):
    python -m app.ml.train

This script reads the sample CSV, performs a time-based holdout split,
trains models, prints metrics, and saves artifacts to app/ml/models/.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, Tuple

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest, RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error

from .features import FEATURE_COLUMNS, build_features, prepare_target

ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = ROOT / "data" / "sample_energy.csv"
MODELS_DIR = Path(__file__).resolve().parent / "models"
PREDICTOR_PATH = MODELS_DIR / "predictor.joblib"
ANOMALY_PATH = MODELS_DIR / "anomaly.joblib"
METADATA_PATH = MODELS_DIR / "metadata.json"


def _load_data(csv_path: Path = DATA_PATH) -> pd.DataFrame:
    """Load and minimally validate the energy CSV."""
    df = pd.read_csv(csv_path)
    if "timestamp" not in df.columns or "kwh" not in df.columns or "building" not in df.columns:
        raise ValueError("CSV must contain timestamp, building, and kwh columns")
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    df = df.dropna(subset=["timestamp"]).copy()
    df["kwh"] = pd.to_numeric(df["kwh"], errors="coerce")
    df = df.dropna(subset=["kwh"]).copy()
    df = df.sort_values("timestamp").reset_index(drop=True)
    return df


def _time_based_split(df: pd.DataFrame, holdout_days: int = 7) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Split dataframe by time: last ``holdout_days`` are test.

    This avoids leakage from future observations into training.
    """
    max_ts = df["timestamp"].max()
    cutoff = max_ts - pd.Timedelta(days=holdout_days)
    train_df = df[df["timestamp"] <= cutoff].copy()
    test_df = df[df["timestamp"] > cutoff].copy()
    if train_df.empty or test_df.empty:
        # Fallback for small datasets: keep chronological order and split 80/20.
        split_idx = max(1, int(len(df) * 0.8))
        split_idx = min(split_idx, len(df) - 1)
        train_df = df.iloc[:split_idx].copy()
        test_df = df.iloc[split_idx:].copy()
    return train_df, test_df


def _add_anomaly_features(df: pd.DataFrame) -> pd.DataFrame:
    """Add features used by the anomaly detector.

    Adds ``deviation_from_building_hour_mean`` computed per building and hour.
    The computation uses only the provided dataframe (for training, pass the
    training set; for inference, the caller computes on available history).
    """
    out = df.copy()
    out["timestamp"] = pd.to_datetime(out["timestamp"], errors="coerce")
    out["kwh"] = pd.to_numeric(out["kwh"], errors="coerce").fillna(0.0)
    out["hour"] = out["timestamp"].dt.hour.astype(int)
    out["weekday"] = out["timestamp"].dt.day_of_week.astype(int)
    if "is_holiday" in out.columns:
        out["is_holiday"] = pd.to_numeric(out["is_holiday"], errors="coerce").fillna(0.0)
    else:
        out["is_holiday"] = 0.0
    baseline = out.groupby(["building", "hour"])["kwh"].transform("mean")
    out["deviation_from_building_hour_mean"] = (out["kwh"] - baseline).astype(float)
    return out


def train(csv_path: Path = DATA_PATH) -> Dict[str, object]:
    """Train predictor and anomaly models and persist artifacts.

    Returns:
        Metadata dictionary that was saved to disk.
    """
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    df = _load_data(csv_path)
    train_df, test_df = _time_based_split(df, holdout_days=7)

    # --- Predictor ---
    X_train, feature_cols = build_features(train_df)
    y_train = prepare_target(train_df.loc[X_train.index]) if len(X_train) == len(train_df) else prepare_target(train_df)
    # build_features sorts internally; align target to the same rows/order.
    train_sorted = train_df.copy()
    train_sorted["timestamp"] = pd.to_datetime(train_sorted["timestamp"], errors="coerce")
    train_sorted = train_sorted.dropna(subset=["timestamp"]).sort_values(["building", "timestamp"]).reset_index(drop=True)
    X_train, feature_cols = build_features(train_sorted)
    y_train = prepare_target(train_sorted)

    test_sorted = test_df.copy()
    test_sorted["timestamp"] = pd.to_datetime(test_sorted["timestamp"], errors="coerce")
    test_sorted = test_sorted.dropna(subset=["timestamp"]).sort_values(["building", "timestamp"]).reset_index(drop=True)
    X_test, _ = build_features(test_sorted)
    y_test = prepare_target(test_sorted)

    predictor = RandomForestRegressor(
        n_estimators=200,
        random_state=42,
        n_jobs=-1,
        min_samples_leaf=2,
    )
    predictor.fit(X_train, y_train)
    preds = predictor.predict(X_test)
    mae = float(mean_absolute_error(y_test, preds))
    # Compute RMSE explicitly: `squared=False` is deprecated/removed in newer scikit-learn.
    rmse = float(np.sqrt(mean_squared_error(y_test, preds)))

    # --- Anomaly detector ---
    # Train on training period only to avoid leaking test-period patterns.
    train_anom = _add_anomaly_features(train_sorted)
    anom_features = ["kwh", "hour", "weekday", "is_holiday", "deviation_from_building_hour_mean"]
    X_anom = train_anom[anom_features].astype(float).fillna(0.0)
    anomaly_model = IsolationForest(
        n_estimators=200,
        contamination=0.03,
        random_state=42,
    )
    anomaly_model.fit(X_anom)

    # Persist artifacts.
    joblib.dump(predictor, PREDICTOR_PATH)
    joblib.dump(anomaly_model, ANOMALY_PATH)

    metadata = {
        "feature_columns": list(feature_cols),
        "buildings": sorted(df["building"].astype(str).unique().tolist()),
        "max_timestamp": df["timestamp"].max().strftime("%Y-%m-%d %H:%M:%S"),
        "metrics": {
            "mae": round(mae, 6),
            "rmse": round(rmse, 6),
            "holdout_days": 7,
            "train_rows": int(len(train_sorted)),
            "test_rows": int(len(test_sorted)),
        },
        "anomaly_features": anom_features,
        "model_type": {
            "predictor": "RandomForestRegressor",
            "anomaly": "IsolationForest",
        },
    }
    with METADATA_PATH.open("w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)

    print(f"Training complete. Rows train={len(train_sorted)} test={len(test_sorted)}")
    print(f"MAE:  {mae:.4f}")
    print(f"RMSE: {rmse:.4f}")
    print(f"Saved: {PREDICTOR_PATH}")
    print(f"Saved: {ANOMALY_PATH}")
    print(f"Saved: {METADATA_PATH}")
    return metadata


if __name__ == "__main__":
    train()
