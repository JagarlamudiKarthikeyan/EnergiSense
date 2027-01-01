#!/usr/bin/env python3
"""Contract checks for ML feature engineering and inference.

Run from the project root (after `python -m app.ml.train`):
    python scripts/test_ml_contract.py
Uses only project dependencies; no test runner required.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.ml import inference  # noqa: E402
from app.ml.features import DEFAULT_WEATHER_TEMP, FEATURE_COLUMNS, build_features  # noqa: E402
from app.ml.train import _load_data, _time_based_split  # noqa: E402


def check(condition: bool, label: str) -> None:
    print(f"{'PASS' if condition else 'FAIL'}  {label}")
    if not condition:
        raise AssertionError(label)


def check_json_safe(value: object, label: str) -> None:
    json.dumps(value)
    check(isinstance(value, dict), label)


def main() -> None:
    print("EnergiSense ML contract test")
    df = _load_data()
    train_df, test_df = _time_based_split(df, holdout_days=7)
    check(train_df["timestamp"].max() <= test_df["timestamp"].min(), "time-based holdout has no leakage")

    X, cols = build_features(train_df)
    check(cols == FEATURE_COLUMNS, "feature column order matches FEATURE_COLUMNS")
    check(list(X.columns) == FEATURE_COLUMNS, "feature matrix columns match contract")
    check(np.isfinite(X.to_numpy(dtype=float)).all(), "feature values are finite")
    check("weather_temp" in cols, "weather_temp is an active predictor feature")

    minimal = df[["timestamp", "building", "kwh"]].copy()
    X_min, cols_min = build_features(minimal)
    check(cols_min == FEATURE_COLUMNS, "optional columns tolerated by build_features")
    check((X_min["weather_temp"] == DEFAULT_WEATHER_TEMP).all(), "missing weather_temp uses neutral fallback")

    inference.load_models()
    prediction = inference.predict_next_day(df)
    check_json_safe(prediction, "predict_next_day returns JSON-safe dict")
    check(
        set(prediction) >= {"target_date", "predicted_kwh", "by_building", "note"}
        and prediction["note"] == "estimated"
        and prediction["predicted_kwh"] > 0,
        "predict_next_day matches /api/prediction contract",
    )
    check(len(prediction["by_building"]) == df["building"].nunique(), "predict_next_day covers every building")

    prediction_no_weather = inference.predict_next_day(df.drop(columns=["weather_temp"]))
    check_json_safe(prediction_no_weather, "predict_next_day tolerates missing weather_temp")
    check(prediction_no_weather["predicted_kwh"] > 0, "predict_next_day with fallback produces positive estimate")

    forecast = inference.predict_next_week(df)
    check_json_safe(forecast, "predict_next_week returns JSON-safe dict")
    check(
        set(forecast) >= {"start_date", "days", "total_kwh", "note"}
        and forecast["note"] == "estimated"
        and len(forecast["days"]) == 7,
        "predict_next_week matches /api/forecast contract",
    )
    check(
        forecast["start_date"] == prediction["target_date"]
        and abs(float(forecast["days"][0]["predicted_kwh"]) - float(prediction["predicted_kwh"])) < 0.001,
        "7-day forecast day 1 matches next-day prediction",
    )
    check(
        abs(float(forecast["total_kwh"]) - sum(d["predicted_kwh"] for d in forecast["days"])) < 0.01,
        "7-day total equals sum of daily estimates",
    )

    anomalies = inference.detect_anomalies(df)
    check_json_safe(anomalies, "detect_anomalies returns JSON-safe dict")
    check("anomalies" in anomalies and isinstance(anomalies["anomalies"], list), "detect_anomalies matches contract")
    if anomalies["anomalies"]:
        check(
            all(a.get("status") == "possible" for a in anomalies["anomalies"]),
            "anomalies are labeled 'possible'",
        )

    # Missing artifacts must still return valid empty structures.
    orig = (inference._PREDICTOR, inference._ANOMALY_MODEL, inference._METADATA, inference._MODELS_LOADED)
    orig_available = inference._models_available
    try:
        inference._models_available = lambda: False
        inference._MODELS_LOADED = False
        empty_pred = inference.predict_next_day(df)
        empty_forecast = inference.predict_next_week(df)
        empty_anom = inference.detect_anomalies(df)
        check(empty_pred.get("note") == "models not trained yet", "untrained prediction returns honest note")
        check(empty_forecast.get("note") == "models not trained yet", "untrained forecast returns honest note")
        check(empty_anom.get("note") == "models not trained yet", "untrained anomalies return honest note")
    finally:
        inference._models_available = orig_available
        inference._PREDICTOR, inference._ANOMALY_MODEL, inference._METADATA, inference._MODELS_LOADED = orig

    print("ALL ML CONTRACT CHECKS PASSED")


if __name__ == "__main__":
    try:
        main()
    except AssertionError as exc:
        print(f"ML CONTRACT TEST FAILED: {exc}")
        raise SystemExit(1)
