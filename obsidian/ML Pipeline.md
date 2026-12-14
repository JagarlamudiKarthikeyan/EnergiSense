---
tags: [energisense, ml]
---
# ML Pipeline

## Demand Prediction
- **Goal:** next-day (and later next-week) consumption per building.
- **Models:** Random Forest (baseline), optional XGBoost.
- **Features:** historical kwh (lags), hour/day/weekday, building, occupancy/timetable, holiday flag, optional weather.
- **Target:** kwh for next-day buckets (hourly or daily total).
- **Training:** split by time (train on older, test on recent) to avoid leakage.
- **Export:** `joblib` model file loaded by backend.
- **Eval:** MAE/RMSE vs demo dataset (success: predictions match demo dataset).
- **Output:** `predictions` table + API `/prediction`.
- **Linked:** [[Features#2. AI Energy-Demand Prediction]], [[Tech Stack#AI/ML]], [[Data Schema]]

## Anomaly Detection
- **Goal:** flag unusual usage patterns as *possible wastage*.
- **Model:** Isolation Forest (unsupervised).
- **Features:** kwh deviations from building's typical pattern, hour, holiday flag, after-hours flag.
- **Rules that complement model:** high usage on holidays; use after class hours; vacant-room signals.
- **Output:** anomaly score + reason -> `anomalies` table + API `/anomalies`.
- **Important:** label as *possible* unless sensor data confirms. See [[Risks and Validation]].
- **Linked:** [[Features#3. Energy Wastage Detection]]

## Feature Engineering Map
| Feature | Source | Used by |
|---|---|---|
| hour, weekday, is_holiday | timestamp + calendar | Prediction + Anomaly |
| lag kwh (1h, 24h, 7d) | historical readings | Prediction |
| occupancy / class_in_session | timetable/simulated | Prediction |
| kwh deviation vs building norm | aggregates | Anomaly |
| solar_kwh | meter/simulated | [[Recommendations Engine]] |

## Pipeline in Runtime
[[Workflow#Data Workflow (runtime)]] -> processing -> models -> [[Recommendations Engine]] -> [[Architecture#Web dashboard + reports]]

## Linked
- [[ML Pipeline#Demand Prediction]]
- [[ML Pipeline#Anomaly Detection]]
- [[MVP Scope]]
