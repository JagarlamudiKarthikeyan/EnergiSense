"""Feature engineering for EnergiSense ML models.

All functions are defensive about missing optional columns and are
designed to work on the CSV schema defined in app/CONTRACT.md.
"""

from __future__ import annotations

from typing import List, Tuple

import numpy as np
import pandas as pd

# Features used by the next-day predictor. Keep order stable because it is
# persisted in models/metadata.json and reused at inference time.
FEATURE_COLUMNS: List[str] = [
    "hour",
    "weekday",
    "is_holiday",
    "occupancy",
    "building_code",
    "lag_1h",
    "lag_24h",
    "rolling_24h_mean",
    "weather_temp",
]

# Neutral temperature fallback when the optional weather column is absent.
DEFAULT_WEATHER_TEMP = 24.0


def _ensure_datetime(df: pd.DataFrame) -> pd.DataFrame:
    """Return a copy with a parsed ``timestamp`` column."""
    out = df.copy()
    if "timestamp" not in out.columns:
        raise ValueError("Missing required column: timestamp")
    out["timestamp"] = pd.to_datetime(out["timestamp"], errors="coerce")
    if out["timestamp"].isna().any():
        # Drop rows that cannot be placed on a timeline; they cannot be
        # used for time-series features or time-based splitting.
        out = out.dropna(subset=["timestamp"])
    return out


def _coerce_numeric(series: pd.Series, default: float = 0.0) -> pd.Series:
    """Coerce a series to numeric, filling invalid/missing values."""
    return pd.to_numeric(series, errors="coerce").fillna(default)


def prepare_target(df: pd.DataFrame) -> pd.Series:
    """Return the numeric ``kwh`` target series.

    Args:
        df: Input dataframe containing a ``kwh`` column.

    Returns:
        Numeric pandas Series for the target.
    """
    if "kwh" not in df.columns:
        raise ValueError("Missing required column: kwh")
    return _coerce_numeric(df["kwh"], default=0.0).astype(float)


def build_features(df: pd.DataFrame) -> Tuple[pd.DataFrame, List[str]]:
    """Build numeric, JSON-safe model features from raw energy data.

    The function is tolerant of missing optional columns. It sorts by
    timestamp and computes lag/rolling features per building to avoid
    cross-building leakage.

    Args:
        df: Raw dataframe following the EnergiSense CSV contract.

    Returns:
        Tuple of (X, feature_columns) where ``X`` is a numeric DataFrame
        and ``feature_columns`` is the ordered list of feature names.
    """
    if "building" not in df.columns:
        raise ValueError("Missing required column: building")

    work = _ensure_datetime(df)
    work = work.sort_values(["building", "timestamp"]).reset_index(drop=True)

    # Required/optional base columns.
    work["kwh"] = prepare_target(work)
    work["hour"] = work["timestamp"].dt.hour.astype(int)
    work["weekday"] = work["timestamp"].dt.day_of_week.astype(int)

    if "is_holiday" in work.columns:
        work["is_holiday"] = _coerce_numeric(work["is_holiday"], default=0.0)
    else:
        work["is_holiday"] = 0.0

    if "occupancy" in work.columns:
        work["occupancy"] = _coerce_numeric(work["occupancy"], default=0.2)
    else:
        work["occupancy"] = 0.2

    if "weather_temp" in work.columns:
        work["weather_temp"] = _coerce_numeric(work["weather_temp"], default=DEFAULT_WEATHER_TEMP)
    else:
        work["weather_temp"] = DEFAULT_WEATHER_TEMP

    # Stable numeric building encoding. Factorize is deterministic for a
    # given ordering; we sort buildings to make codes stable across runs.
    building_order = sorted(work["building"].astype(str).unique().tolist())
    building_map = {name: idx for idx, name in enumerate(building_order)}
    work["building_code"] = work["building"].astype(str).map(building_map).astype(int)

    # Time-series features per building.
    grouped = work.groupby("building", sort=False)["kwh"]
    work["lag_1h"] = grouped.shift(1)
    work["lag_24h"] = grouped.shift(24)
    # Rolling mean of previous 24 observations (excludes current row).
    work["rolling_24h_mean"] = grouped.transform(
        lambda s: s.shift(1).rolling(window=24, min_periods=1).mean()
    )

    # Safe fallbacks for short groups / initial rows.
    work["lag_1h"] = work["lag_1h"].fillna(work["kwh"])
    work["lag_24h"] = work["lag_24h"].fillna(work["lag_1h"])
    work["rolling_24h_mean"] = work["rolling_24h_mean"].fillna(work["lag_1h"])

    # Ensure numeric, finite, JSON-safe float/int values.
    for col in FEATURE_COLUMNS:
        work[col] = pd.to_numeric(work[col], errors="coerce").replace([np.inf, -np.inf], np.nan)
    work[FEATURE_COLUMNS] = work[FEATURE_COLUMNS].fillna(0.0)

    # Cast to plain Python-friendly dtypes.
    work["hour"] = work["hour"].astype(int)
    work["weekday"] = work["weekday"].astype(int)
    work["building_code"] = work["building_code"].astype(int)
    for col in ["is_holiday", "occupancy", "lag_1h", "lag_24h", "rolling_24h_mean", "weather_temp"]:
        work[col] = work[col].astype(float)

    return work[FEATURE_COLUMNS].copy(), list(FEATURE_COLUMNS)
