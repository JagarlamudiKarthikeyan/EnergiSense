"""Rule-based recommendation engine for EnergiSense.

This module produces transparent, human-readable energy recommendations based on
simple, explainable rules. It is intentionally not a black box: each
recommendation carries a rationale describing which rule triggered it.

The backend imports and calls this module lazily inside endpoints, so it must be
safe to import even when optional dependencies are missing. Only the Python
standard library is used.

Public interface (per app/CONTRACT.md):
    generate_recommendations(df, anomalies, prediction) -> dict
"""

from __future__ import annotations

from typing import Any

# Emission factor used for a rough, honest sustainability note.
# Units: kg CO2 per kWh (estimated, grid-average style figure).
EMISSION_FACTOR_KG_PER_KWH = 0.82

# Solar window heuristic: daylight hours where solar generation is typically high.
# Used as a fallback when the uploaded CSV has no usable solar_kwh data.
SOLAR_WINDOW_START_HOUR = 11
SOLAR_WINDOW_END_HOUR = 14  # inclusive end of the recommended window
SOLAR_MIN_KWH = 0.05  # ignore near-zero noise when deciding solar availability
SOLAR_TOP_HOURS = 4  # number of highest-solar hours to form the suggested window

# Peak-shaving heuristic: suggest shifting a small fraction of peak-hour load.
PEAK_SHIFT_FRACTION = 0.10

# Keep the dashboard readable: show the most useful actions only.
MAX_RECOMMENDATIONS = 12


def _records(df: Any) -> list[dict]:
    """Normalize input data to a list of plain dict records.

    Accepts:
    - a pandas DataFrame (or any object exposing ``to_dict("records")``)
    - a plain list of dicts
    - anything else -> returns an empty list

    This keeps the engine tolerant of how the backend loads/holds data.
    """
    if df is None:
        return []
    # pandas DataFrame (or compatible) path.
    to_dict = getattr(df, "to_dict", None)
    if callable(to_dict):
        try:
            records = to_dict("records")
            if isinstance(records, list):
                return [r for r in records if isinstance(r, dict)]
        except Exception:
            return []
    # Plain list-of-dicts path.
    if isinstance(df, list):
        return [r for r in df if isinstance(r, dict)]
    return []


def _safe_float(value: Any, default: float = 0.0) -> float:
    """Convert a value to a finite float, falling back to default on failure."""
    try:
        if value is None or value == "":
            return default
        result = float(value)
        # Reject NaN/inf without importing math in many places; simple check.
        if result != result or result in (float("inf"), float("-inf")):
            return default
        return result
    except Exception:
        return default


def _safe_str(value: Any, default: str = "") -> str:
    """Convert a value to a string, falling back to default on failure."""
    try:
        if value is None:
            return default
        text = str(value).strip()
        return text if text else default
    except Exception:
        return default


def _parse_hour(timestamp: Any) -> int | None:
    """Extract the hour (0-23) from an ISO-like timestamp string.

    Expected format: ``YYYY-MM-DD HH:MM:SS`` but tolerates ``YYYY-MM-DDTHH:MM:SS``
    and missing/odd values by returning None.
    """
    text = _safe_str(timestamp)
    if not text:
        return None
    # Normalize 'T' separator to space.
    text = text.replace("T", " ")
    try:
        # Take the time portion after the date.
        parts = text.split(" ")
        if len(parts) < 2:
            # Maybe only a time was provided.
            time_part = parts[0]
        else:
            time_part = parts[1]
        hour_str = time_part.split(":")[0]
        hour = int(hour_str)
        if 0 <= hour <= 23:
            return hour
    except Exception:
        return None
    return None


def _format_hour_range(start_hour: int, end_hour: int) -> str:
    """Format an hour range as 'HH:00-HH:00'."""
    start = max(0, min(23, int(start_hour)))
    end = max(0, min(23, int(end_hour)))
    return f"{start:02d}:00-{end:02d}:00"


def _time_slot_from_timestamp(timestamp: Any) -> str:
    """Derive a 1-hour time slot label from a timestamp, or 'unknown'."""
    hour = _parse_hour(timestamp)
    if hour is None:
        return "unknown"
    end = (hour + 1) % 24
    # Keep it readable; for the 23->00 wrap just show 23:00-00:00.
    return f"{hour:02d}:00-{end:02d}:00"


def _empty_result() -> dict:
    """Return the contract-compliant empty recommendations payload."""
    return {"recommendations": []}


def _co2_note_kwh(kwh: float) -> float:
    """Round a kWh saving estimate to a plain float with stable precision."""
    # Keep as plain float (JSON-serializable) with sensible rounding.
    return float(round(max(0.0, kwh), 3))


def _build_solar_recommendations(records: list[dict]) -> list[dict]:
    """Rule: SOLAR WINDOW (solar-vs-grid action planning).

    Learn each building's highest-solar hours from the observed ``solar_kwh``
    column (falling back to the 11:00-14:00 heuristic if solar data is absent
    or too weak). Suggest shifting flexible load into that window, capping the
    estimated saving by both available solar and a modest share of the load in
    those hours. All savings are explicitly estimates.
    """
    # Per-building, per-hour averages of solar_kwh, kwh, grid_kwh, and surplus.
    buckets: dict[tuple[str, int], dict[str, float]] = {}
    has_solar_data = False
    for rec in records:
        building = _safe_str(rec.get("building"), "Unknown building")
        hour = _parse_hour(rec.get("timestamp"))
        if hour is None:
            continue
        solar = _safe_float(rec.get("solar_kwh"), 0.0)
        kwh = _safe_float(rec.get("kwh"), 0.0)
        if solar > SOLAR_MIN_KWH:
            has_solar_data = True
        key = (building, hour)
        bucket = buckets.setdefault(
            key, {"solar": 0.0, "kwh": 0.0, "grid": 0.0, "surplus": 0.0, "surplus_count": 0.0, "count": 0.0}
        )
        bucket["solar"] += solar
        bucket["kwh"] += kwh
        bucket["grid"] += _safe_float(rec.get("grid_kwh"), 0.0)
        surplus = solar - kwh
        if surplus > SOLAR_MIN_KWH:
            bucket["surplus"] += surplus
            bucket["surplus_count"] += 1.0
        bucket["count"] += 1.0

    by_building: dict[str, list[dict[str, Any]]] = {}
    for (building, hour), bucket in buckets.items():
        count = bucket["count"] or 1.0
        by_building.setdefault(building, []).append(
            {
                "hour": hour,
                "solar": bucket["solar"] / count,
                "kwh": bucket["kwh"] / count,
                "grid": bucket["grid"] / count,
                "surplus_sum": bucket["surplus"],
                "surplus_count": bucket["surplus_count"],
                "count": count,
            }
        )

    recommendations: list[dict] = []
    for building in sorted(by_building.keys()):
        hourly = by_building[building]
        usable = [h for h in hourly if h["solar"] > SOLAR_MIN_KWH]
        if has_solar_data and usable:
            top = sorted(usable, key=lambda h: h["solar"], reverse=True)[:SOLAR_TOP_HOURS]
            hours = sorted(h["hour"] for h in top)
            time_slot = _format_hour_range(hours[0], hours[-1])
            # Only hours in the suggested window can absorb shifted load.
            window = [h for h in hourly if hours[0] <= h["hour"] <= hours[-1]]
            basis = "observed in this dataset"
        else:
            window = [h for h in hourly if SOLAR_WINDOW_START_HOUR <= h["hour"] <= SOLAR_WINDOW_END_HOUR]
            if not window:
                continue
            time_slot = _format_hour_range(SOLAR_WINDOW_START_HOUR, SOLAR_WINDOW_END_HOUR)
            basis = "assumed from daylight hours (no usable solar_kwh readings)"

        total_count = sum(h["count"] for h in window) or 1.0
        avg_solar = sum(h["solar"] * h["count"] for h in window) / total_count
        avg_kwh = sum(h["kwh"] * h["count"] for h in window) / total_count
        avg_grid = sum(h["grid"] * h["count"] for h in window) / total_count
        total_surplus = sum(h["surplus_sum"] for h in window)
        avg_surplus = total_surplus / total_count

        if avg_surplus > 0.02:
            # Solar can exceed local demand here: shifting flexible load can use
            # generation that would otherwise be exported or curtailed.
            estimated_shift = _co2_note_kwh(min(avg_surplus * 0.50, avg_kwh * PEAK_SHIFT_FRACTION))
            co2 = float(round(estimated_shift * EMISSION_FACTOR_KG_PER_KWH, 3))
            action = f"Shift flexible loads into solar-surplus hours ({time_slot})"
            rationale = (
                f"Solar generation averages about {avg_solar:.2f} kWh and grid draw about "
                f"{avg_grid:.2f} kWh around {time_slot} ({basis}); some readings show solar "
                f"exceeding building demand (avg surplus about {avg_surplus:.2f} kWh). "
                f"Shifting flexible loads (e.g., water pumping or deferrable tasks) into this "
                f"window may use otherwise exported/curtailed solar and reduce grid draw. "
                f"Estimated saving is approximate (~{co2:.2f} kg CO2e at "
                f"{EMISSION_FACTOR_KG_PER_KWH} kg/kWh) and should be verified on site."
            )
        else:
            # No clear surplus: do not claim kWh savings from shifting load.
            estimated_shift = 0.0
            action = f"Align discretionary loads with peak solar window ({time_slot})"
            rationale = (
                f"Solar generation averages about {avg_solar:.2f} kWh and grid draw about "
                f"{avg_grid:.2f} kWh around {time_slot} ({basis}). Observed solar appears "
                f"mostly consumed on site (no clear export/curtailment), so no kWh saving is "
                f"claimed. Aligning discretionary loads with peak solar hours may still help "
                f"with peak-demand scheduling if site tariffs or equipment schedules allow."
            )

        recommendations.append(
            {
                "building": building,
                "time_slot": time_slot,
                "action": action,
                "rationale": rationale,
                "estimated_saving_kwh": estimated_shift,
            }
        )
    return recommendations


def _build_wastage_recommendations(anomalies: dict) -> list[dict]:
    """Rule: WASTAGE RESPONSE.

    For each anomaly reported by the ML layer, emit a recommendation to
    investigate the flagged building/timestamp. The rationale is derived from
    the anomaly's own reason so the suggestion stays traceable and honest.
    """
    recommendations: list[dict] = []
    if not isinstance(anomalies, dict):
        return recommendations
    items = anomalies.get("anomalies")
    if not isinstance(items, list):
        return recommendations

    for item in items:
        if not isinstance(item, dict):
            continue
        building = _safe_str(item.get("building"), "Unknown building")
        timestamp = _safe_str(item.get("timestamp"), "unknown time")
        time_slot = _time_slot_from_timestamp(timestamp)
        reason = _safe_str(item.get("reason"), "an unusual usage pattern was detected")
        kwh = _safe_float(item.get("kwh"), 0.0)
        # Conservative estimated saving: assume investigating could avoid a small
        # portion of the flagged usage; this is only an estimate.
        estimated_saving = _co2_note_kwh(kwh * 0.15) if kwh > 0 else 0.0
        rationale = (
            f"Possible issue flagged at {timestamp}: {reason}. "
            f"This is an automated, possible anomaly (not verified wastage). "
            f"Inspect equipment schedules, occupancy, and meter health for this period."
        )
        recommendations.append(
            {
                "building": building,
                "time_slot": time_slot,
                "action": f"Investigate {building} at {timestamp}",
                "rationale": rationale,
                "estimated_saving_kwh": estimated_saving,
            }
        )
    return recommendations


def _build_peak_shaving_recommendations(records: list[dict]) -> list[dict]:
    """Rule: PEAK SHAVING.

    For each building, find the hour with the highest average kWh usage and
    recommend staggering non-essential loads away from that peak hour. This is a
    simple, transparent heuristic based on observed data.
    """
    # Aggregate kwh by (building, hour).
    totals: dict[tuple[str, int], dict[str, float]] = {}
    for rec in records:
        building = _safe_str(rec.get("building"), "Unknown building")
        hour = _parse_hour(rec.get("timestamp"))
        if hour is None:
            continue
        kwh = _safe_float(rec.get("kwh"), 0.0)
        key = (building, hour)
        bucket = totals.setdefault(key, {"sum": 0.0, "count": 0.0})
        bucket["sum"] += kwh
        bucket["count"] += 1.0

    # Pick peak hour per building by average kwh.
    peak_by_building: dict[str, dict[str, float]] = {}
    for (building, hour), bucket in totals.items():
        count = bucket["count"] if bucket["count"] > 0 else 1.0
        avg_kwh = bucket["sum"] / count
        current = peak_by_building.get(building)
        if current is None or avg_kwh > current["avg_kwh"]:
            peak_by_building[building] = {"hour": float(hour), "avg_kwh": avg_kwh}

    recommendations: list[dict] = []
    for building in sorted(peak_by_building.keys()):
        info = peak_by_building[building]
        peak_hour = int(info["hour"])
        avg_kwh = float(info["avg_kwh"])
        # Suggest shifting a small fraction of peak load; estimated only.
        estimated_saving = _co2_note_kwh(avg_kwh * PEAK_SHIFT_FRACTION)
        time_slot = _format_hour_range(peak_hour, peak_hour)
        next_hour = (peak_hour + 1) % 24
        alt_slot = _format_hour_range((peak_hour - 1) % 24, peak_hour) if peak_hour > 0 else _format_hour_range(next_hour, next_hour)
        rationale = (
            f"Observed peak usage for {building} is around {time_slot} "
            f"(avg about {avg_kwh:.2f} kWh in sample). "
            f"Staggering non-essential loads to an adjacent off-peak slot "
            f"(for example {alt_slot}) may reduce peak demand. "
            f"Estimated saving is approximate and assumes about {int(PEAK_SHIFT_FRACTION * 100)}% of peak load can be shifted."
        )
        recommendations.append(
            {
                "building": building,
                "time_slot": time_slot,
                "action": f"Stagger non-essential loads away from the {time_slot} peak",
                "rationale": rationale,
                "estimated_saving_kwh": estimated_saving,
            }
        )
    return recommendations


def _build_sustainability_recommendations(prediction: dict, existing: list[dict]) -> list[dict]:
    """Rule: SUSTAINABILITY (prediction-aware note).

    If the prediction contains by_building totals, add a transparent,
    estimated CO2-impact note. This does not claim verified savings; it
    translates an estimated kWh figure into an approximate CO2 figure using a
    fixed emission factor (0.82 kg CO2/kWh).
    """
    recommendations: list[dict] = []
    if not isinstance(prediction, dict):
        return recommendations
    by_building = prediction.get("by_building")
    if not isinstance(by_building, list) or not by_building:
        return recommendations

    # Build a small lookup of existing estimated saving per building so we can
    # make the note concrete but still honest.
    existing_saving: dict[str, float] = {}
    for rec in existing:
        if not isinstance(rec, dict):
            continue
        b = _safe_str(rec.get("building"), "")
        if not b:
            continue
        existing_saving[b] = existing_saving.get(b, 0.0) + _safe_float(rec.get("estimated_saving_kwh"), 0.0)

    # Add a sustainability note for the top predicted-load building(s) to keep
    # output useful but not noisy. Pick up to 2 buildings with highest predicted_kwh.
    candidates: list[tuple[str, float]] = []
    for item in by_building:
        if not isinstance(item, dict):
            continue
        building = _safe_str(item.get("building"), "")
        if not building:
            continue
        predicted_kwh = _safe_float(item.get("predicted_kwh"), 0.0)
        candidates.append((building, predicted_kwh))
    candidates.sort(key=lambda x: x[1], reverse=True)

    for building, predicted_kwh in candidates[:2]:
        # Use existing estimated saving if we have it; otherwise suggest a small
        # conservative planning figure (1% of predicted) as an estimate.
        saving_kwh = existing_saving.get(building, 0.0)
        if saving_kwh <= 0 and predicted_kwh > 0:
            saving_kwh = predicted_kwh * 0.01
        saving_kwh = _co2_note_kwh(saving_kwh)
        co2 = float(round(saving_kwh * EMISSION_FACTOR_KG_PER_KWH, 3))
        predicted_kwh_plain = float(round(max(0.0, predicted_kwh), 3))
        rationale = (
            f"Predicted usage for {building} is about {predicted_kwh_plain:.2f} kWh (estimated). "
            f"If the suggested actions are applied, an estimated {saving_kwh:.2f} kWh could be avoided, "
            f"which is roughly {co2:.2f} kg CO2e using an assumed factor of {EMISSION_FACTOR_KG_PER_KWH} kg CO2/kWh. "
            f"This is an approximate sustainability note, not a verified measurement."
        )
        recommendations.append(
            {
                "building": building,
                "time_slot": "next day (estimated)",
                "action": f"Track sustainability impact for {building}",
                "rationale": rationale,
                "estimated_saving_kwh": saving_kwh,
            }
        )
    return recommendations


def _dedupe_recommendations(recommendations: list[dict]) -> list[dict]:
    """Remove exact duplicate recommendations while preserving order."""
    seen: set[tuple[str, str, str]] = set()
    unique: list[dict] = []
    for rec in recommendations:
        if not isinstance(rec, dict):
            continue
        key = (
            _safe_str(rec.get("building")),
            _safe_str(rec.get("time_slot")),
            _safe_str(rec.get("action")),
        )
        if key in seen:
            continue
        seen.add(key)
        unique.append(rec)
    return unique


def _ensure_minimum_recommendations(recommendations: list[dict], records: list[dict]) -> list[dict]:
    """Ensure at least 3 recommendations when data exists.

    If rule-based generation yields fewer than 3 items (for example, sparse
    data), add honest, generic-but-actionable suggestions derived from the
    buildings present in the data. These are clearly labeled as estimated.
    """
    if not records:
        return []
    if len(recommendations) >= 3:
        return recommendations

    # Determine buildings to reference; fall back to a generic label.
    buildings: list[str] = []
    seen: set[str] = set()
    for rec in records:
        b = _safe_str(rec.get("building"), "")
        if b and b not in seen:
            seen.add(b)
            buildings.append(b)
    if not buildings:
        buildings = ["Building"]

    # A small pool of honest fallback suggestions.
    fallback_templates = [
        {
            "time_slot": "08:00-18:00",
            "action": "Review baseline loads during occupied hours",
            "rationale": (
                "Usage data is available but limited for specific rules. "
                "Reviewing baseline loads during occupied hours may reveal equipment left running unnecessarily. "
                "Any saving is estimated and should be verified on site."
            ),
            "saving_factor": 0.02,
        },
        {
            "time_slot": "18:00-22:00",
            "action": "Check end-of-day shutdown routine",
            "rationale": (
                "A simple end-of-day shutdown check can reduce possible after-hours consumption. "
                "This is a general suggestion based on available data and should be confirmed with actual schedules."
            ),
            "saving_factor": 0.01,
        },
        {
            "time_slot": "12:00-14:00",
            "action": "Consider scheduling flexible tasks in a consistent window",
            "rationale": (
                "Grouping flexible tasks into a consistent window can make peaks easier to manage and may align with solar availability when present. "
                "This is an estimated planning suggestion."
            ),
            "saving_factor": 0.01,
        },
    ]

    # Compute a rough per-building kwh average to size estimates.
    totals: dict[str, dict[str, float]] = {}
    for rec in records:
        b = _safe_str(rec.get("building"), buildings[0])
        bucket = totals.setdefault(b, {"sum": 0.0, "count": 0.0})
        bucket["sum"] += _safe_float(rec.get("kwh"), 0.0)
        bucket["count"] += 1.0

    def avg_kwh(building: str) -> float:
        bucket = totals.get(building)
        if not bucket or bucket["count"] <= 0:
            # Fall back to overall average.
            all_sum = sum(v["sum"] for v in totals.values())
            all_count = sum(v["count"] for v in totals.values())
            return (all_sum / all_count) if all_count > 0 else 0.0
        return bucket["sum"] / bucket["count"]

    idx = 0
    while len(recommendations) < 3 and idx < 10:
        building = buildings[idx % len(buildings)]
        template = fallback_templates[idx % len(fallback_templates)]
        est = _co2_note_kwh(avg_kwh(building) * float(template["saving_factor"]))
        candidate = {
            "building": building,
            "time_slot": template["time_slot"],
            "action": template["action"],
            "rationale": template["rationale"],
            "estimated_saving_kwh": est,
        }
        # Avoid adding an exact duplicate of something we already have.
        key = (candidate["building"], candidate["time_slot"], candidate["action"])
        existing_keys = {
            (_safe_str(r.get("building")), _safe_str(r.get("time_slot")), _safe_str(r.get("action")))
            for r in recommendations
            if isinstance(r, dict)
        }
        if key not in existing_keys:
            recommendations.append(candidate)
        idx += 1

    return recommendations


def _normalize_recommendation(rec: dict) -> dict:
    """Ensure a recommendation has the exact contract keys and safe types."""
    building = _safe_str(rec.get("building"), "Unknown building")
    time_slot = _safe_str(rec.get("time_slot"), "unknown")
    action = _safe_str(rec.get("action"), "Review energy usage")
    rationale = _safe_str(rec.get("rationale"), "Estimated suggestion based on available data.")
    estimated_saving_kwh = _co2_note_kwh(_safe_float(rec.get("estimated_saving_kwh"), 0.0))
    return {
        "building": building,
        "time_slot": time_slot,
        "action": action,
        "rationale": rationale,
        "estimated_saving_kwh": float(estimated_saving_kwh),
    }


def generate_recommendations(df: Any, anomalies: dict, prediction: dict) -> dict:
    """Generate transparent, rule-based energy recommendations.

    Args:
        df: Energy data as a pandas DataFrame or a list of dict records.
            Expected columns/keys include timestamp, building, kwh, and
            optionally solar_kwh.
        anomalies: Dict matching the /api/anomalies response shape, e.g.
            {"anomalies": [{"building": ..., "timestamp": ..., "kwh": ...,
                            "reason": ..., ...}, ...]}
        prediction: Dict matching the /api/prediction response shape, e.g.
            {"by_building": [{"building": ..., "predicted_kwh": ...}, ...], ...}

    Returns:
        Dict matching the /api/recommendations response shape:
        {"recommendations": [{"building": str, "time_slot": str, "action": str,
                              "rationale": str, "estimated_saving_kwh": float}, ...]}

    Behavior:
        - Returns {"recommendations": []} when df has no usable records.
        - Returns at least 3 recommendations when df has data.
        - Never raises on missing/odd input; values are sanitized.
    """
    try:
        records = _records(df)
        if not records:
            return _empty_result()

        safe_anomalies = anomalies if isinstance(anomalies, dict) else {}
        safe_prediction = prediction if isinstance(prediction, dict) else {}

        recommendations: list[dict] = []

        # Rule 1: SOLAR WINDOW
        recommendations.extend(_build_solar_recommendations(records))

        # Rule 2: WASTAGE RESPONSE (from anomalies)
        recommendations.extend(_build_wastage_recommendations(safe_anomalies))

        # Rule 3: PEAK SHAVING
        recommendations.extend(_build_peak_shaving_recommendations(records))

        # Rule 4: SUSTAINABILITY (prediction-aware CO2 note)
        recommendations.extend(_build_sustainability_recommendations(safe_prediction, recommendations))

        # Normalize, dedupe, and ensure minimum count.
        normalized = [_normalize_recommendation(r) for r in recommendations if isinstance(r, dict)]
        normalized = _dedupe_recommendations(normalized)
        normalized = _ensure_minimum_recommendations(normalized, records)
        # Final safety: if somehow still empty but we had records, add fallbacks.
        if not normalized and records:
            normalized = _ensure_minimum_recommendations([], records)
        normalized = [_normalize_recommendation(r) for r in normalized]

        return {"recommendations": normalized[:MAX_RECOMMENDATIONS]}
    except Exception:
        # Never raise on odd input. If we can detect records, return safe fallbacks;
        # otherwise return the empty contract shape.
        try:
            records = _records(df)
        except Exception:
            records = []
        if not records:
            return _empty_result()
        try:
            fallback = _ensure_minimum_recommendations([], records)
            return {"recommendations": [_normalize_recommendation(r) for r in fallback]}
        except Exception:
            return _empty_result()
