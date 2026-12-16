"""SQLite persistence for EnergiSense backend.

Uses stdlib sqlite3 only. Storage is best-effort: functions log/print errors and
never raise to the API layer, so API responses remain available even if DB writes fail.
"""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd

DB_PATH = Path(__file__).resolve().parent / "energisense.db"


def _connect() -> sqlite3.Connection:
    """Create a SQLite connection with row factory enabled."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Create tables if they do not exist. Idempotent and safe to call repeatedly."""
    try:
        DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        with _connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS readings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT,
                    building TEXT,
                    meter_id TEXT,
                    kwh REAL,
                    cost REAL,
                    occupancy REAL,
                    is_holiday INTEGER,
                    solar_kwh REAL,
                    grid_kwh REAL,
                    weather_temp REAL,
                    source TEXT,
                    created_at TEXT
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS predictions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    target_date TEXT,
                    predicted_kwh REAL,
                    payload_json TEXT,
                    note TEXT,
                    created_at TEXT
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS anomalies (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    building TEXT,
                    timestamp TEXT,
                    kwh REAL,
                    score REAL,
                    reason TEXT,
                    status TEXT,
                    payload_json TEXT,
                    created_at TEXT
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS recommendations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    building TEXT,
                    time_slot TEXT,
                    action TEXT,
                    rationale TEXT,
                    estimated_saving_kwh REAL,
                    payload_json TEXT,
                    created_at TEXT
                )
                """
            )
            conn.execute("CREATE INDEX IF NOT EXISTS idx_readings_building_ts ON readings(building, timestamp)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_anomalies_building_ts ON anomalies(building, timestamp)")
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS sustainability (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    total_kwh REAL,
                    estimated_cost REAL,
                    solar_kwh REAL,
                    grid_kwh REAL,
                    renewable_share_pct REAL,
                    estimated_emissions_kg REAL,
                    estimated_emissions_avoided_kg REAL,
                    note TEXT,
                    created_at TEXT
                )
                """
            )
            conn.commit()
    except Exception as exc:
        print(f"[storage] init_db failed: {exc}")


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _safe_float(value: Any, default: float = 0.0) -> float:
    try:
        if value is None or (isinstance(value, float) and pd.isna(value)):
            return default
        return float(value)
    except Exception:
        return default


def _safe_int(value: Any, default: int = 0) -> int:
    try:
        if value is None or (isinstance(value, float) and pd.isna(value)):
            return default
        return int(value)
    except Exception:
        return default


def save_readings(df: pd.DataFrame, source: str = "upload") -> None:
    """Persist normalized readings. Replaces previous rows for simplicity/idempotency.

    This keeps the local DB small and aligned with the current in-memory dataset.
    """
    try:
        if df is None:
            return
        init_db()
        created_at = _utc_now()
        records: list[tuple[Any, ...]] = []
        for _, row in df.iterrows():
            ts = row.get("timestamp")
            ts_str = ts.isoformat() if hasattr(ts, "isoformat") else str(ts)
            records.append(
                (
                    ts_str,
                    str(row.get("building", "")),
                    str(row.get("meter_id", "unknown")),
                    _safe_float(row.get("kwh", 0.0)),
                    _safe_float(row.get("cost", 0.0)),
                    _safe_float(row.get("occupancy", 0.0)),
                    _safe_int(row.get("is_holiday", 0)),
                    _safe_float(row.get("solar_kwh", 0.0)),
                    _safe_float(row.get("grid_kwh", 0.0)),
                    _safe_float(row.get("weather_temp", 0.0)),
                    source,
                    created_at,
                )
            )

        with _connect() as conn:
            conn.execute("DELETE FROM readings")
            if records:
                conn.executemany(
                    """
                    INSERT INTO readings (
                        timestamp, building, meter_id, kwh, cost, occupancy, is_holiday,
                        solar_kwh, grid_kwh, weather_temp, source, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    records,
                )
            conn.commit()
    except Exception as exc:
        print(f"[storage] save_readings failed: {exc}")


def save_prediction(prediction: dict[str, Any]) -> None:
    """Persist a prediction response payload. Never raises."""
    try:
        if not isinstance(prediction, dict):
            return
        init_db()
        with _connect() as conn:
            conn.execute(
                """
                INSERT INTO predictions (target_date, predicted_kwh, payload_json, note, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    str(prediction.get("target_date", "")),
                    _safe_float(prediction.get("predicted_kwh", 0.0)),
                    json.dumps(prediction, default=str),
                    str(prediction.get("note", "")),
                    _utc_now(),
                ),
            )
            conn.commit()
    except Exception as exc:
        print(f"[storage] save_prediction failed: {exc}")


def save_anomalies(anomalies: dict[str, Any]) -> None:
    """Persist anomaly response payload and individual anomaly rows. Never raises."""
    try:
        if not isinstance(anomalies, dict):
            return
        init_db()
        items = anomalies.get("anomalies", [])
        if not isinstance(items, list):
            items = []
        created_at = _utc_now()
        payload_json = json.dumps(anomalies, default=str)
        with _connect() as conn:
            # Keep table representative of latest detection result.
            conn.execute("DELETE FROM anomalies")
            for item in items:
                if not isinstance(item, dict):
                    continue
                conn.execute(
                    """
                    INSERT INTO anomalies (
                        building, timestamp, kwh, score, reason, status, payload_json, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        str(item.get("building", "")),
                        str(item.get("timestamp", "")),
                        _safe_float(item.get("kwh", 0.0)),
                        _safe_float(item.get("score", 0.0)),
                        str(item.get("reason", "")),
                        str(item.get("status", "possible")),
                        payload_json,
                        created_at,
                    ),
                )
            # Store an empty-marker row only via absence; payload is not needed when empty.
            conn.commit()
    except Exception as exc:
        print(f"[storage] save_anomalies failed: {exc}")


def save_recommendations(recommendations: dict[str, Any]) -> None:
    """Persist recommendation response payload and individual rows. Never raises."""
    try:
        if not isinstance(recommendations, dict):
            return
        init_db()
        items = recommendations.get("recommendations", [])
        if not isinstance(items, list):
            items = []
        created_at = _utc_now()
        payload_json = json.dumps(recommendations, default=str)
        with _connect() as conn:
            conn.execute("DELETE FROM recommendations")
            for item in items:
                if not isinstance(item, dict):
                    continue
                conn.execute(
                    """
                    INSERT INTO recommendations (
                        building, time_slot, action, rationale, estimated_saving_kwh, payload_json, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        str(item.get("building", "")),
                        str(item.get("time_slot", "")),
                        str(item.get("action", "")),
                        str(item.get("rationale", "")),
                        _safe_float(item.get("estimated_saving_kwh", 0.0)),
                        payload_json,
                        created_at,
                    ),
                )
            conn.commit()
    except Exception as exc:
        print(f"[storage] save_recommendations failed: {exc}")


def save_sustainability(payload: dict[str, Any]) -> None:
    """Persist sustainability response payload. Never raises."""
    try:
        if not isinstance(payload, dict):
            return
        init_db()
        with _connect() as conn:
            conn.execute("DELETE FROM sustainability")
            conn.execute(
                """
                INSERT INTO sustainability (
                    total_kwh, estimated_cost, solar_kwh, grid_kwh,
                    renewable_share_pct, estimated_emissions_kg,
                    estimated_emissions_avoided_kg, note, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    _safe_float(payload.get("total_kwh", 0.0)),
                    _safe_float(payload.get("estimated_cost", 0.0)),
                    _safe_float(payload.get("solar_kwh", 0.0)),
                    _safe_float(payload.get("grid_kwh", 0.0)),
                    _safe_float(payload.get("renewable_share_pct", 0.0)),
                    _safe_float(payload.get("estimated_emissions_kg", 0.0)),
                    _safe_float(payload.get("estimated_emissions_avoided_kg", 0.0)),
                    str(payload.get("note", "")),
                    _utc_now(),
                ),
            )
            conn.commit()
    except Exception as exc:
        print(f"[storage] save_sustainability failed: {exc}")
