# Recommendations (EnergiSense)

Rule-based, transparent recommendation engine for the EnergiSense MVP.

## File
- `engine.py` — exposes `generate_recommendations(df, anomalies, prediction) -> dict`

## How the backend calls it

The backend imports this module lazily inside the `/api/recommendations` endpoint (so the API can start even if this stack is still evolving).

Example:

```python
from app.recommendations.engine import generate_recommendations

# df is a pandas DataFrame (or a list of dict records)
# anomalies is the dict returned by the ML anomaly detector (/api/anomalies shape)
# prediction is the dict returned by the ML predictor (/api/prediction shape)
result = generate_recommendations(df, anomalies, prediction)
# result -> {"recommendations": [ ... ]}
```

## Input tolerance
- `df` may be a pandas DataFrame **or** a plain list of dicts. The helper `_records(df)` normalizes this.
- Missing/odd fields are sanitized with safe `str()`/`float()` defaults.
- The function never raises on bad input; it returns a contract-compliant shape.

## Output shape (contract)
Returns exactly:

```json
{
  "recommendations": [
    {
      "building": "string",
      "time_slot": "string",
      "action": "string",
      "rationale": "string",
      "estimated_saving_kwh": 0.0
    }
  ]
}
```

- Returns at least **3 recommendations** when `df` has data.
- Returns `{"recommendations": []}` only when `df` is empty.

## Rules (transparent, no black box)

1. **Solar window** — Finds daylight hours with available solar generation (default window 11:00-14:00, where `solar_kwh > 0`). For each building with solar data in that window, suggests shifting flexible/high loads (e.g., water pumping/deferrable tasks) into the solar window. Includes an estimated kWh saving and an approximate CO2 note.

2. **Wastage response** — For each item in `anomalies["anomalies"]`, emits an "Investigate {building} at {timestamp}" recommendation. The rationale is derived from the anomaly's `reason` and is labeled as a possible anomaly (not verified wastage).

3. **Peak shaving** — Finds each building's highest average-kWh hour from the data and recommends staggering non-essential loads away from that peak hour. The saving estimate is a small, stated fraction of peak load (approximate).

4. **Sustainability note (prediction-aware)** — If `prediction["by_building"]` is present, adds a sustainability note translating an estimated kWh saving into approximate CO2e using an assumed factor of **0.82 kg CO2/kWh**. All figures are labeled as estimated.

## Honesty
Wording uses "possible", "estimated", "suggest", "approximate" and never claims verified wastage or verified savings.
