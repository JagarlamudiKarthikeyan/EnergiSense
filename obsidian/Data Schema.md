---
tags: [energisense, data]
---
# Data Schema

## Input CSV (MVP) — suggested
| Column | Type | Required | Purpose |
|---|---|---|---|
| `timestamp` | datetime | Yes | Time bucket (hourly/daily) |
| `building` | string | Yes | Building-wise grouping |
| `meter_id` | string | No | Meter-level detail |
| `kwh` | float | Yes | Consumption |
| `cost` | float | No | Cost estimates if bill data exists |

## Helpful Optional Columns
| Column | Purpose |
|---|---|
| `occupancy` / `class_in_session` | Feature for [[ML Pipeline#Demand Prediction]] |
| `is_holiday` | Feature + anomaly rule (high usage on holiday) |
| `solar_kwh` / `grid_kwh` | For [[Features#4. Solar-Versus-Grid Recommendation]] |
| `weather_temp` / `weather` | Optional external feature (prediction) |

## Internal Storage (SQLite, suggested)
- `readings(timestamp, building, meter_id, kwh, cost)`
- `buildings(id, name, type, operating_hours)`
- `predictions(building, target_date, predicted_kwh, generated_at)`
- `anomalies(building, timestamp, score, reason, confirmed)`
- `recommendations(building, time_slot, action, rationale)`

## Data Quality Checks
- Parse timestamps; handle missing/duplicate rows
- Negative/zero kwh sanity checks
- Consistent building names
- Align time zone / academic calendar (holidays)

## Sources
- Real: campus meter exports, electricity bills, solar inverter logs
- Simulated: generate 30-60 days hourly, few buildings, realistic day/night + holiday patterns
- Public practice: UCI household power, Kaggle building energy, NREL/PVWatts solar sample

## Linked
- [[Workflow]]
- [[Resources Needed]]
- [[Risks and Validation]]
