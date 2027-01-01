"""Inference interface for EnergiSense ML models.

This module exposes the contract-required functions:
- load_models() -> None
- predict_next_day(df) -> dict
- detect_anomalies(df) -> dict

It is defensive: missing model artifacts return valid empty structures
with a note, and outputs contain only plain Python types.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

import joblib
import numpy as np
import pandas as pd

from .features import DEFAULT_WEATHER_TEMP, FEATURE_COLUMNS, build_features

ROOT = Path(__file__).resolve().parents[2]
MODELS_DIR = Path(__file__).resolve().parent / "models"
PREDICTOR_PATH = MODELS_DIR / "predictor.joblib"
ANOMALY_PATH = MODELS_DIR / "anomaly.joblib"
METADATA_PATH = MODELS_DIR / "metadata.json"

_PREDICTOR: Any = None
_ANOMALY_MODEL: Any = None
_METADATA: Dict[str, Any] = {}
_MODELS_LOADED: bool = False

# Keep the demo focused: report only the most anomalous slots.
MAX_ANOMALIES = 15


def _safe_float(value: Any, default: float = 0.0) -> float:
    """Convert value to a plain Python float."""
    try:
        if value is None or (isinstance(value, float) and np.isnan(value)):
            return float(default)
        return float(value)
    except Exception:
        return float(default)


def _safe_int(value: Any, default: int = 0) -> int:
    """Convert value to a plain Python int."""
    try:
        return int(value)
    except Exception:
        return int(default)


def _models_available() -> bool:
    return PREDICTOR_PATH.exists() and ANOMALY_PATH.exists() and METADATA_PATH.exists()


def load_models() -> None:
    """Load predictor/anomaly models and metadata.

    Idempotent: repeated calls reuse already-loaded artifacts. Safe no-op
    when model files are missing.
    """
    global _PREDICTOR, _ANOMALY_MODEL, _METADATA, _MODELS_LOADED

    if _MODELS_LOADED and _PREDICTOR is not None and _ANOMALY_MODEL is not None:
        return

    if not _models_available():
        # Safe no-op when artifacts are absent.
        _PREDICTOR = None
        _ANOMALY_MODEL = None
        _METADATA = {}
        _MODELS_LOADED = False
        return

    _PREDICTOR = joblib.load(PREDICTOR_PATH)
    _ANOMALY_MODEL = joblib.load(ANOMALY_PATH)
    with METADATA_PATH.open("r", encoding="utf-8") as f:
        _METADATA = json.load(f)
    _MODELS_LOADED = True


def _prepare_df(df: pd.DataFrame) -> pd.DataFrame:
    """Normalize input dataframe for inference."""
    out = df.copy()
    if "timestamp" not in out.columns:
        raise ValueError("Missing required column: timestamp")
    if "building" not in out.columns:
        raise ValueError("Missing required column: building")
    if "kwh" not in out.columns:
        raise ValueError("Missing required column: kwh")

    out["timestamp"] = pd.to_datetime(out["timestamp"], errors="coerce")
    out = out.dropna(subset=["timestamp"]).copy()
    out["building"] = out["building"].astype(str)
    out["kwh"] = pd.to_numeric(out["kwh"], errors="coerce").fillna(0.0).astype(float)

    if "is_holiday" in out.columns:
        out["is_holiday"] = pd.to_numeric(out["is_holiday"], errors="coerce").fillna(0.0)
    else:
        out["is_holiday"] = 0.0
    if "occupancy" in out.columns:
        out["occupancy"] = pd.to_numeric(out["occupancy"], errors="coerce").fillna(0.2)
    else:
        out["occupancy"] = 0.2
    if "weather_temp" in out.columns:
        out["weather_temp"] = pd.to_numeric(out["weather_temp"], errors="coerce").fillna(DEFAULT_WEATHER_TEMP)
    else:
        out["weather_temp"] = DEFAULT_WEATHER_TEMP

    out = out.sort_values(["building", "timestamp"]).reset_index(drop=True)
    return out


def _feature_columns() -> List[str]:
    cols = _METADATA.get("feature_columns") if isinstance(_METADATA, dict) else None
    if isinstance(cols, list) and cols:
        return [str(c) for c in cols]
    return list(FEATURE_COLUMNS)


def _building_code_map(df: pd.DataFrame) -> Dict[str, int]:
    """Build a stable building->code map using metadata when available."""
    buildings: List[str] = []
    meta_buildings = _METADATA.get("buildings") if isinstance(_METADATA, dict) else None
    if isinstance(meta_buildings, list):
        buildings.extend([str(b) for b in meta_buildings])
    for b in sorted(df["building"].astype(str).unique().tolist()):
        if b not in buildings:
            buildings.append(b)
    # Preserve metadata order first, then unseen buildings in sorted order.
    meta_set = [str(b) for b in meta_buildings] if isinstance(meta_buildings, list) else []
    unseen = sorted([b for b in buildings if b not in meta_set])
    ordered = meta_set + unseen
    return {name: idx for idx, name in enumerate(ordered)}


def _empty_prediction(note: str = "models not trained yet") -> Dict[str, Any]:
    return {
        "target_date": "",
        "predicted_kwh": 0.0,
        "by_building": [],
        "note": note,
    }


def predict_next_day(df: pd.DataFrame) -> Dict[str, Any]:
    """Predict next-day total kWh, overall and per building.

    Args:
        df: Historical energy dataframe.

    Returns:
        Dict matching the /api/prediction contract.
    """
    try:
        load_models()
    except Exception:
        # If loading fails for any reason, keep API response valid.
        return _empty_prediction("models not trained yet")

    if _PREDICTOR is None or not isinstance(_METADATA, dict):
        return _empty_prediction("models not trained yet")

    try:
        work = _prepare_df(df)
    except Exception:
        return _empty_prediction("models not trained yet")

    if work.empty:
        return _empty_prediction("models not trained yet")

    max_ts = work["timestamp"].max()
    target_date = (max_ts.normalize() + pd.Timedelta(days=1)).date().isoformat()
    feature_cols = _feature_columns()
    bmap = _building_code_map(work)

    by_building: List[Dict[str, Any]] = []
    total_pred = 0.0

    for building in sorted(work["building"].unique().tolist()):
        bdf = work[work["building"] == building].sort_values("timestamp").copy()
        if bdf.empty:
            continue

        # Use last 24 rows as a template for hourly occupancy/holiday patterns.
        tail = bdf.tail(24).copy()
        if len(tail) < 24:
            # Pad by repeating the last known row to get 24 hourly templates.
            last_row = tail.iloc[-1]
            pad_count = 24 - len(tail)
            pad = pd.DataFrame([last_row.to_dict()] * pad_count)
            tail = pd.concat([pad, tail], ignore_index=True)

        # Recent history for lag/rolling computation.
        history_kwh = bdf["kwh"].astype(float).tolist()
        # Seed lags from actual history.
        last_kwh = _safe_float(history_kwh[-1], 0.0)
        lag_24 = _safe_float(history_kwh[-24], last_kwh) if len(history_kwh) >= 24 else last_kwh
        rolling_window = history_kwh[-24:] if len(history_kwh) >= 24 else history_kwh[:]
        if not rolling_window:
            rolling_window = [0.0]

        building_pred_total = 0.0
        next_day_start = max_ts.normalize() + pd.Timedelta(days=1)

        # Build 24 hourly rows for the target day.
        for i in range(24):
            hour_ts = next_day_start + pd.Timedelta(hours=i)
            template = tail.iloc[i] if i < len(tail) else tail.iloc[-1]

            occupancy = _safe_float(template.get("occupancy", 0.2), 0.2)
            is_holiday = _safe_float(template.get("is_holiday", 0.0), 0.0)
            # No weather forecast is available: carry forward the most recent
            # observed temperature as a constant for the estimated target day.
            weather_temp = _safe_float(
                tail["weather_temp"].mean() if "weather_temp" in tail.columns else DEFAULT_WEATHER_TEMP,
                DEFAULT_WEATHER_TEMP,
            )
            # If template came from a different hour, prefer the generated hour.
            hour = int(hour_ts.hour)
            weekday = int(hour_ts.weekday())
            # For next-day forecast, keep holiday flag from latest known day pattern;
            # if history includes same weekday/holiday signals we just carry template value.
            rolling_mean = float(sum(rolling_window[-24:]) / max(1, len(rolling_window[-24:])))

            row = {
                "hour": hour,
                "weekday": weekday,
                "is_holiday": float(is_holiday),
                "occupancy": float(occupancy),
                "building_code": int(bmap.get(building, 0)),
                "lag_1h": float(last_kwh),
                "lag_24h": float(lag_24),
                "rolling_24h_mean": float(rolling_mean),
                "weather_temp": float(weather_temp),
            }
            X = pd.DataFrame([{c: row.get(c, 0.0) for c in feature_cols}], columns=feature_cols)
            try:
                pred = float(_PREDICTOR.predict(X)[0])
            except Exception:
                # Fallback: use rolling mean if model prediction fails.
                pred = float(rolling_mean)
            if not np.isfinite(pred):
                pred = float(rolling_mean)
            pred = max(0.0, pred)

            building_pred_total += pred

            # Roll forward lags using the prediction.
            # For lag_24h, use the value from 24 hours ago in the combined
            # history+prediction stream.
            history_kwh.append(pred)
            last_kwh = pred
            lag_24 = _safe_float(history_kwh[-24], pred) if len(history_kwh) >= 24 else pred
            rolling_window.append(pred)
            if len(rolling_window) > 24:
                rolling_window = rolling_window[-24:]

        by_building.append(
            {
                "building": str(building),
                "predicted_kwh": round(_safe_float(building_pred_total, 0.0), 3),
            }
        )
        total_pred += building_pred_total

    return {
        "target_date": str(target_date),
        "predicted_kwh": round(_safe_float(total_pred, 0.0), 3),
        "by_building": by_building,
        "note": "estimated",
    }


def _anomaly_reason(row: pd.Series, deviation: float, building_hour_mean: float) -> str:
    """Build a human-readable anomaly reason."""
    hour = _safe_int(row.get("hour", 0), 0)
    is_holiday = _safe_float(row.get("is_holiday", 0.0), 0.0) >= 0.5
    kwh = _safe_float(row.get("kwh", 0.0), 0.0)
    occ = _safe_float(row.get("occupancy", 0.0), 0.0)

    # Priority-based reason selection.
    if is_holiday and kwh > max(1.5 * building_hour_mean, building_hour_mean + 2.0):
        return "high usage on holiday"
    if (hour >= 22 or hour <= 5) and kwh > max(1.5 * building_hour_mean, building_hour_mean + 1.5):
        return "after-hours spike"
    if is_holiday and occ >= 0.5 and kwh > building_hour_mean:
        return "unexpected occupancy on holiday"
    if deviation > max(2.0, 0.5 * building_hour_mean):
        return "usage well above normal for building-hour"
    if deviation < -max(2.0, 0.5 * building_hour_mean) and kwh >= 0:
        return "unusually low usage for building-hour"
    return "statistical outlier"


def detect_anomalies(df: pd.DataFrame) -> Dict[str, Any]:
    """Detect anomalous energy readings.

    Args:
        df: Energy dataframe.

    Returns:
        Dict matching the /api/anomalies contract.
    """
    try:
        load_models()
    except Exception:
        return {"anomalies": [], "note": "models not trained yet"}

    if _ANOMALY_MODEL is None or not isinstance(_METADATA, dict):
        return {"anomalies": [], "note": "models not trained yet"}

    try:
        work = _prepare_df(df)
    except Exception:
        return {"anomalies": [], "note": "models not trained yet"}

    if work.empty:
        return {"anomalies": []}

    # Feature engineering for anomaly model.
    work["hour"] = work["timestamp"].dt.hour.astype(int)
    work["weekday"] = work["timestamp"].dt.day_of_week.astype(int)
    baseline = work.groupby(["building", "hour"])["kwh"].transform("mean")
    work["building_hour_mean"] = baseline.fillna(work["kwh"])
    work["deviation_from_building_hour_mean"] = (work["kwh"] - work["building_hour_mean"]).astype(float)

    anom_features = _METADATA.get("anomaly_features") if isinstance(_METADATA, dict) else None
    if not isinstance(anom_features, list) or not anom_features:
        anom_features = ["kwh", "hour", "weekday", "is_holiday", "deviation_from_building_hour_mean"]

    X = work[anom_features].astype(float).fillna(0.0)

    try:
        preds = _ANOMALY_MODEL.predict(X)  # -1 anomaly, 1 normal
        scores = _ANOMALY_MODEL.decision_function(X)  # lower = more anomalous
    except Exception:
        return {"anomalies": [], "note": "models not trained yet"}

    work = work.copy()
    work["_pred"] = preds
    work["_score"] = scores

    anomalies: List[Dict[str, Any]] = []
    flagged = work[work["_pred"] == -1].copy()
    # Sort most anomalous first.
    flagged = flagged.sort_values("_score", ascending=True).head(MAX_ANOMALIES)

    for _, row in flagged.iterrows():
        deviation = _safe_float(row.get("deviation_from_building_hour_mean", 0.0), 0.0)
        bh_mean = _safe_float(row.get("building_hour_mean", row.get("kwh", 0.0)), 0.0)
        reason = _anomaly_reason(row, deviation, bh_mean)
        ts = row.get("timestamp")
        ts_str = ""
        if isinstance(ts, pd.Timestamp):
            ts_str = ts.strftime("%Y-%m-%d %H:%M:%S")
        else:
            ts_str = str(ts)

        anomalies.append(
            {
                "building": str(row.get("building", "")),
                "timestamp": ts_str,
                "kwh": round(_safe_float(row.get("kwh", 0.0), 0.0), 3),
                "score": round(_safe_float(row.get("_score", 0.0), 0.0), 6),
                "reason": str(reason),
                "status": "possible",
            }
        )

    return {"anomalies": anomalies}
