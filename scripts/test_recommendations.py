#!/usr/bin/env python3
"""Contract checks for the transparent recommendation engine.

Run from the project root:
    python scripts/test_recommendations.py
Uses only project dependencies; no test runner required.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.recommendations.engine import generate_recommendations  # noqa: E402
from app.ml.train import _load_data  # noqa: E402


REQUIRED_KEYS = {"building", "time_slot", "action", "rationale", "estimated_saving_kwh"}


def check(condition: bool, label: str) -> None:
    print(f"{'PASS' if condition else 'FAIL'}  {label}")
    if not condition:
        raise AssertionError(label)


def main() -> None:
    print("EnergiSense recommendation engine contract test")
    df = _load_data()
    anomalies = {"anomalies": []}
    prediction = {
        "by_building": [
            {"building": b, "predicted_kwh": 100.0} for b in sorted(df["building"].unique().tolist())
        ]
    }

    empty = generate_recommendations(None, anomalies, prediction)
    check(empty == {"recommendations": []}, "empty input returns contract shape")

    result = generate_recommendations(df, anomalies, prediction)
    json.dumps(result)
    recs = result["recommendations"]
    check(isinstance(recs, list) and len(recs) >= 3, "has at least 3 actionable recommendations")
    check(all(set(r) == REQUIRED_KEYS for r in recs), "every recommendation has exact contract keys")
    check(all(isinstance(r["estimated_saving_kwh"], float) for r in recs), "saving estimates are plain floats")
    check(all(r["estimated_saving_kwh"] >= 0 for r in recs), "saving estimates are non-negative")

    # Honest solar-vs-grid: buildings without solar surplus must not claim kWh savings.
    solar_recs = [r for r in recs if "solar" in r["action"].lower()]
    check(bool(solar_recs), "solar-vs-grid suggestions are present")
    for r in solar_recs:
        check(
            r["estimated_saving_kwh"] > 0 or "no kWh saving is claimed" in r["rationale"],
            f"solar saving claim is supported for {r['building']}",
        )

    # No solar column at all: still safe, no false solar savings.
    no_solar = df.drop(columns=["solar_kwh"])
    result_no_solar = generate_recommendations(no_solar, anomalies, prediction)
    check(len(result_no_solar["recommendations"]) >= 3, "missing solar_kwh still produces recommendations")
    check(
        all(
            r["estimated_saving_kwh"] == 0.0 or "solar" not in r["action"].lower()
            for r in result_no_solar["recommendations"]
        ),
        "missing solar_kwh yields no claimed solar savings",
    )

    print("ALL RECOMMENDATION CONTRACT CHECKS PASSED")


if __name__ == "__main__":
    try:
        main()
    except AssertionError as exc:
        print(f"RECOMMENDATION CONTRACT TEST FAILED: {exc}")
        raise SystemExit(1)
