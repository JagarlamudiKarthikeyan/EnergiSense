"""CSV loading, validation, and summary computation for EnergiSense.

This module is intentionally lightweight and deterministic: it normalizes the
uploaded/default CSV into a predictable DataFrame and produces the exact
`/api/summary` response shape defined in app/CONTRACT.md.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

REQUIRED_COLUMNS = ("timestamp", "building", "kwh")
OPTIONAL_DEFAULTS: dict[str, Any] = {
    "meter_id": "unknown",
    "cost": 0.0,
    "occupancy": 0.0,
    "is_holiday": 0,
    "solar_kwh": 0.0,
    "grid_kwh": 0.0,
    "weather_temp": 0.0,
}
NUMERIC_COLUMNS = (
    "kwh",
    "cost",
    "occupancy",
    "is_holiday",
    "solar_kwh",
    "grid_kwh",
    "weather_temp",
)


def _to_plain(value: Any) -> Any:
    """Convert numpy/pandas scalars to plain Python types for JSON serialization."""
    if pd.isna(value):
        return None
    if hasattr(value, "item"):
        try:
            return value.item()
        except Exception:
            pass
    return value


def load_csv(path: str | Path) -> pd.DataFrame:
    """Load and normalize an EnergiSense CSV file.

    Required columns: timestamp, building, kwh.
    Optional columns are tolerated when missing and filled with sensible defaults.
    Timestamps are parsed to datetime; numeric columns are coerced.
    """
    csv_path = Path(path)
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")

    df = pd.read_csv(csv_path)

    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(missing)}")

    # Ensure optional columns exist so downstream code can rely on them.
    for col, default in OPTIONAL_DEFAULTS.items():
        if col not in df.columns:
            df[col] = default

    # Normalize core fields.
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    df["building"] = df["building"].astype(str).str.strip()
    df = df[df["building"] != ""].copy()

    # Coerce numeric columns; invalid values become NaN then filled.
    for col in NUMERIC_COLUMNS:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # Fill defaults for optional numeric columns after coercion.
    numeric_defaults = {k: v for k, v in OPTIONAL_DEFAULTS.items() if k in NUMERIC_COLUMNS}
    df = df.fillna(numeric_defaults)

    # Drop rows that are unusable for the MVP contract.
    df = df.dropna(subset=["timestamp", "kwh"]).copy()
    df["kwh"] = df["kwh"].clip(lower=0)
    if "cost" in df.columns:
        df["cost"] = df["cost"].clip(lower=0)

    # If cost is missing/zeroed in a way that leaves NaNs, keep it numeric.
    if "cost" in df.columns:
        df["cost"] = df["cost"].fillna(0.0)

    # Stable ordering helps deterministic peak-hour selection.
    df = df.sort_values(["timestamp", "building"]).reset_index(drop=True)
    return df


def _peak_hour_from_group(group: pd.DataFrame) -> int:
    """Return the hour (0-23) with the highest total kWh for a group."""
    if group.empty:
        return 0
    hourly = group.groupby(group["timestamp"].dt.hour)["kwh"].sum()
    if hourly.empty:
        return 0
    # idxmax() gives the hour label; ties pick the first max hour.
    return int(hourly.idxmax())


def summary(df: pd.DataFrame) -> dict[str, Any]:
    """Compute the exact `/api/summary` response shape.

    Returns:
        {
          "total_kwh": float,
          "estimated_cost": float,
          "peak_hour": int,
          "buildings": [
            {"building": str, "total_kwh": float, "estimated_cost": float, "peak_hour": int}
          ]
        }
    """
    if df is None or df.empty:
        return {
            "total_kwh": 0.0,
            "estimated_cost": 0.0,
            "peak_hour": 0,
            "buildings": [],
        }

    total_kwh = float(df["kwh"].sum())
    estimated_cost = float(df["cost"].sum()) if "cost" in df.columns else 0.0
    peak_hour = _peak_hour_from_group(df)

    buildings: list[dict[str, Any]] = []
    for building_name, group in df.groupby("building", dropna=False):
        buildings.append(
            {
                "building": str(building_name),
                "total_kwh": float(group["kwh"].sum()),
                "estimated_cost": float(group["cost"].sum()) if "cost" in group.columns else 0.0,
                "peak_hour": _peak_hour_from_group(group),
            }
        )

    # Sort for stable API output.
    buildings.sort(key=lambda item: item["building"])

    # Ensure plain Python types (no numpy scalars).
    return {
        "total_kwh": float(_to_plain(total_kwh)),
        "estimated_cost": float(_to_plain(estimated_cost)),
        "peak_hour": int(_to_plain(peak_hour)),
        "buildings": [
            {
                "building": str(item["building"]),
                "total_kwh": float(_to_plain(item["total_kwh"])),
                "estimated_cost": float(_to_plain(item["estimated_cost"])),
                "peak_hour": int(_to_plain(item["peak_hour"])),
            }
            for item in buildings
        ],
    }
