"""FastAPI application for the EnergiSense MVP backend.

Endpoints (contract):
- POST /api/upload
- GET /api/summary
- GET /api/prediction
- GET /api/anomalies
- GET /api/recommendations

The app loads the default sample dataset at startup. Uploaded CSVs are saved to
app/backend/uploads/current.csv and become the active in-memory dataset.
ML/recommendation modules are imported lazily inside endpoints so this app can
start even when those stacks are not implemented yet.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from . import storage
from .processing import load_csv, summary as build_summary

APP_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = APP_DIR.parent.parent
DEFAULT_CSV_PATH = PROJECT_ROOT / "data" / "sample_energy.csv"
UPLOADS_DIR = APP_DIR / "uploads"
CURRENT_UPLOAD_PATH = UPLOADS_DIR / "current.csv"

app = FastAPI(title="EnergiSense API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Simple single-process in-memory state.
_state: dict[str, Any] = {
    "df": pd.DataFrame(),
    "source": None,
}


def _empty_prediction(note: str = "ML prediction module unavailable") -> dict[str, Any]:
    """Return a contract-valid empty prediction response."""
    return {
        "target_date": "",
        "predicted_kwh": 0.0,
        "by_building": [],
        "note": note,
    }


def _empty_anomalies() -> dict[str, Any]:
    """Return a contract-valid empty anomalies response."""
    return {"anomalies": []}


def _empty_recommendations() -> dict[str, Any]:
    """Return a contract-valid empty recommendations response."""
    return {"recommendations": []}


def _get_df() -> pd.DataFrame:
    """Return the current dataset, loading the default dataset if needed."""
    df = _state.get("df")
    if isinstance(df, pd.DataFrame) and not df.empty:
        return df
    # Attempt lazy/default load as a safety net.
    if DEFAULT_CSV_PATH.exists():
        df = load_csv(DEFAULT_CSV_PATH)
        _state["df"] = df
        _state["source"] = str(DEFAULT_CSV_PATH)
        return df
    return pd.DataFrame()


def _set_df(df: pd.DataFrame, source: str) -> None:
    _state["df"] = df
    _state["source"] = source


def _safe_save(call_name: str, func, *args) -> None:
    """Run a storage function without allowing failures to break API responses."""
    try:
        func(*args)
    except Exception as exc:
        # storage functions already swallow errors, but keep this extra guard.
        print(f"[storage] {call_name} call failed: {exc}")


@app.on_event("startup")
def on_startup() -> None:
    """Initialize storage and load the default dataset into memory."""
    UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
    storage.init_db()
    try:
        df = load_csv(DEFAULT_CSV_PATH)
        _set_df(df, str(DEFAULT_CSV_PATH))
        _safe_save("save_readings", storage.save_readings, df, "default")
        print(f"[startup] Loaded default dataset: {DEFAULT_CSV_PATH} ({len(df)} rows)")
    except Exception as exc:
        # App should still start; endpoints will return empty/explicit errors as appropriate.
        print(f"[startup] Failed to load default dataset: {exc}")
        _set_df(pd.DataFrame(), None)


@app.get("/")
def root() -> dict[str, str]:
    """Basic service info."""
    return {"service": "EnergiSense API", "status": "ok"}


@app.post("/api/upload")
async def upload_csv(file: UploadFile = File(...)) -> dict[str, Any]:
    """Upload a CSV file, make it the active dataset, and return upload metadata."""
    if not file.filename:
        raise HTTPException(status_code=400, detail="A CSV file is required (field name: file).")

    filename = file.filename.lower()
    if not filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only .csv files are supported.")

    UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    try:
        CURRENT_UPLOAD_PATH.write_bytes(content)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to save uploaded file: {exc}") from exc

    try:
        df = load_csv(CURRENT_UPLOAD_PATH)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Could not parse CSV: {exc}") from exc

    _set_df(df, str(CURRENT_UPLOAD_PATH))
    _safe_save("save_readings", storage.save_readings, df, "upload")

    buildings = sorted(df["building"].dropna().astype(str).unique().tolist()) if "building" in df.columns else []
    return {
        "message": "Upload successful. Dataset replaced.",
        "rows": int(len(df)),
        "buildings": buildings,
    }


@app.get("/api/summary")
def get_summary() -> dict[str, Any]:
    """Return summary metrics for the current dataset."""
    df = _get_df()
    result = build_summary(df)
    # No dedicated storage table for summary; readings are persisted on load/upload.
    return result


@app.get("/api/prediction")
def get_prediction() -> dict[str, Any]:
    """Return next-day prediction from the ML stack, or a valid empty fallback."""
    df = _get_df()
    try:
        from app.ml.inference import predict_next_day  # lazy import by contract
    except Exception as exc:
        print(f"[prediction] ML module unavailable: {exc}")
        return _empty_prediction(note="ML prediction module unavailable")

    try:
        result = predict_next_day(df)
        if not isinstance(result, dict):
            result = _empty_prediction(note="ML prediction returned invalid response")
        # Ensure required keys exist (defensive, without duplicating ML logic).
        result.setdefault("target_date", "")
        result.setdefault("predicted_kwh", 0.0)
        result.setdefault("by_building", [])
        result.setdefault("note", "estimated")
        _safe_save("save_prediction", storage.save_prediction, result)
        return result
    except Exception as exc:
        print(f"[prediction] ML prediction failed: {exc}")
        return _empty_prediction(note="ML prediction failed")


@app.get("/api/anomalies")
def get_anomalies() -> dict[str, Any]:
    """Return anomaly detection results from the ML stack, or a valid empty fallback."""
    df = _get_df()
    try:
        from app.ml.inference import detect_anomalies  # lazy import by contract
    except Exception as exc:
        print(f"[anomalies] ML module unavailable: {exc}")
        return _empty_anomalies()

    try:
        result = detect_anomalies(df)
        if not isinstance(result, dict) or "anomalies" not in result:
            result = _empty_anomalies()
        if not isinstance(result.get("anomalies"), list):
            result["anomalies"] = []
        _safe_save("save_anomalies", storage.save_anomalies, result)
        return result
    except Exception as exc:
        print(f"[anomalies] ML anomaly detection failed: {exc}")
        return _empty_anomalies()


@app.get("/api/recommendations")
def get_recommendations() -> dict[str, Any]:
    """Return recommendations from the recommendations stack, or a valid empty fallback.

    Prediction/anomaly inputs are gathered best-effort using the same lazy imports;
    if unavailable, empty contract-shaped structures are passed.
    """
    df = _get_df()

    # Gather optional inputs without duplicating ML logic.
    prediction = _empty_prediction(note="ML prediction module unavailable")
    anomalies = _empty_anomalies()
    try:
        from app.ml.inference import predict_next_day  # lazy import
        prediction = predict_next_day(df)
    except Exception:
        pass
    try:
        from app.ml.inference import detect_anomalies  # lazy import
        anomalies = detect_anomalies(df)
    except Exception:
        pass

    try:
        from app.recommendations.engine import generate_recommendations  # lazy import by contract
    except Exception as exc:
        print(f"[recommendations] module unavailable: {exc}")
        return _empty_recommendations()

    try:
        result = generate_recommendations(df, anomalies, prediction)
        if not isinstance(result, dict) or "recommendations" not in result:
            result = _empty_recommendations()
        if not isinstance(result.get("recommendations"), list):
            result["recommendations"] = []
        _safe_save("save_recommendations", storage.save_recommendations, result)
        return result
    except Exception as exc:
        print(f"[recommendations] generation failed: {exc}")
        return _empty_recommendations()
