---
tags: [energisense, features]
---
# Features

## 1. Energy Consumption Dashboard
- Building-wise usage, peak hours, estimated cost.
- Inputs: [[Data Schema]] (consumption CSV)
- Built with: [[Tech Stack#Frontend]] (Recharts/Chart.js)
- Part of: [[MVP Scope]]

## 2. AI Energy-Demand Prediction
- Next-day/week usage from historical data, timetable, occupancy, and optional weather data.
- Model: [[ML Pipeline#Demand Prediction]] (Random Forest / XGBoost)
- Part of: [[MVP Scope]]

## 3. Energy Wastage Detection
- Flags unusual patterns (e.g., high usage on holidays, use after class hours).
- Reported as *possible* wastage unless sensor data confirms it.
- Model: [[ML Pipeline#Anomaly Detection]] (Isolation Forest)
- Part of: [[MVP Scope]]

## 4. Solar-Versus-Grid Recommendation
- When to use solar, when to reduce non-essential loads.
- Logic: [[Recommendations Engine]]
- Uses: solar generation window/capacity + predicted demand

## 5. Energy-Saving Action Planner
- Actionable suggestions (e.g., "Shift water-pump operation to 11 AM–2 PM when solar generation is higher.").
- Logic: [[Recommendations Engine]]
- Output style: specific building + time slot + action

## 6. Sustainability Report
- Consumption, cost, renewable usage, possible wastage, carbon-emission estimate.
- Phrased as "estimated emissions avoided" until validated on real campus data. See [[Risks and Validation]].

## Feature -> MVP Mapping
| Feature | In MVP? |
|---|---|
| Dashboard (building-wise) | Yes |
| Next-day prediction | Yes |
| Abnormal usage detection | Yes |
| Recommendations | Yes |
| Solar-vs-grid (full) | Partial (rule-based) |
| Sustainability report | Later / basic |
| Real-time IoT ingestion | No (optional later) |
