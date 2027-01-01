#!/usr/bin/env python3
"""Smoke-test the EnergiSense API against the contract.

Run while the backend is up:
    python3 scripts/smoke_test.py
Uses only the standard library.
"""

import json
import os
import urllib.error
import urllib.request
from pathlib import Path

BASE = os.environ.get("ENERGISENSE_BASE_URL", "http://127.0.0.1:8000").rstrip("/")
ROOT = Path(__file__).resolve().parents[1]
CSV = ROOT / "data" / "sample_energy.csv"


def get_json(path: str) -> dict:
    with urllib.request.urlopen(f"{BASE}{path}", timeout=10) as response:
        return json.loads(response.read().decode("utf-8"))


def post_csv(path: str, csv_path: Path) -> dict:
    boundary = "----EnergiSenseBoundary"
    content = csv_path.read_bytes()
    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="file"; filename="{csv_path.name}"\r\n'
        "Content-Type: text/csv\r\n\r\n"
    ).encode("utf-8") + content + f"\r\n--{boundary}--\r\n".encode("utf-8")

    request = urllib.request.Request(
        f"{BASE}{path}",
        data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def check(condition: bool, label: str) -> None:
    print(f"{'PASS' if condition else 'FAIL'}  {label}")
    if not condition:
        raise AssertionError(label)


def main() -> None:
    print("EnergiSense API smoke test")
    root = get_json("/api/health")
    check(root.get("status") == "ok", "GET /api/health service status")

    upload = post_csv("/api/upload", CSV)
    check(isinstance(upload.get("rows"), int) and upload["rows"] > 0, "POST /api/upload rows")
    check(len(upload.get("buildings", [])) >= 1, "POST /api/upload buildings")

    summary = get_json("/api/summary")
    check(set(summary) >= {"total_kwh", "estimated_cost", "peak_hour", "buildings"}, "GET /api/summary keys")
    check(summary["total_kwh"] > 0 and len(summary["buildings"]) >= 1, "GET /api/summary values")

    prediction = get_json("/api/prediction")
    check(
        set(prediction) >= {"target_date", "predicted_kwh", "by_building", "note"},
        "GET /api/prediction keys",
    )
    check(prediction["target_date"] != "" and prediction["predicted_kwh"] > 0, "GET /api/prediction values")
    check(len(prediction["by_building"]) >= 1, "GET /api/prediction by_building")

    forecast = get_json("/api/forecast")
    check(
        set(forecast) >= {"start_date", "days", "total_kwh", "note"}
        and len(forecast["days"]) == 7
        and forecast["start_date"] == prediction["target_date"],
        "GET /api/forecast 7-day shape",
    )
    check(
        abs(forecast["total_kwh"] - sum(day["predicted_kwh"] for day in forecast["days"])) < 0.05,
        "GET /api/forecast total consistency",
    )

    anomalies = get_json("/api/anomalies")
    check("anomalies" in anomalies and isinstance(anomalies["anomalies"], list), "GET /api/anomalies shape")
    print(f"       anomalies flagged: {len(anomalies['anomalies'])}")

    recs = get_json("/api/recommendations")
    check("recommendations" in recs and isinstance(recs["recommendations"], list), "GET /api/recommendations shape")
    check(len(recs["recommendations"]) >= 3, "GET /api/recommendations has >=3 actions")
    check(
        all(
            set(rec) == {"building", "time_slot", "action", "rationale", "estimated_saving_kwh"}
            for rec in recs["recommendations"]
        ),
        "recommendation keys",
    )
    print(f"       recommendations shown: {len(recs['recommendations'])}")

    sust = get_json("/api/sustainability")
    check(
        set(sust) >= {
            "total_kwh",
            "estimated_cost",
            "solar_kwh",
            "grid_kwh",
            "renewable_share_pct",
            "estimated_emissions_kg",
            "estimated_emissions_avoided_kg",
            "note",
        },
        "GET /api/sustainability keys",
    )
    check(
        0 <= sust["renewable_share_pct"] <= 100,
        "GET /api/sustainability renewable_share_pct range",
    )
    print(f"       sustainability: solar={sust['solar_kwh']}kWh grid={sust['grid_kwh']}kWh share={sust['renewable_share_pct']}%")
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    try:
        main()
    except (urllib.error.URLError, AssertionError) as exc:
        print(f"SMOKE TEST FAILED: {exc}")
        raise SystemExit(1)
