# EnergiSense — Project Brief

## One-line idea
A software platform that helps colleges and hostels predict electricity demand, detect energy wastage, and recommend the best use of solar and grid power.

## Problem
- Lights and fans remain ON in empty rooms.
- Electricity demand varies throughout the day.
- Solar generation changes with sunlight.
- Management doesn't know where energy is wasted.
- Energy data is scattered across meters, buildings, and departments.

## Solution
EnergiSense turns scattered energy data into useful decisions via **prediction + anomaly detection + recommendations** — not just visualization.

## Key features
1. **Energy consumption dashboard** — building-wise usage, peak hours, estimated cost.
2. **AI energy-demand prediction** — next-day/week usage from historical data, timetable, occupancy, and optional weather data.
3. **Energy wastage detection** — flags unusual patterns (e.g., high usage on holidays, use after class hours). Reported as *possible* wastage unless sensor data confirms it.
4. **Solar-versus-grid recommendation** — when to use solar, when to reduce non-essential loads.
5. **Energy-saving action planner** — actionable suggestions (e.g., "Shift water-pump operation to 11 AM–2 PM when solar generation is higher.").
6. **Sustainability report** — consumption, cost, renewable usage, possible wastage, carbon-emission estimate (phrased as "estimated emissions avoided"), improvement actions.

## MVP scope
Build only these five things first:
1. Upload energy-consumption CSV.
2. Display building-wise energy usage.
3. Predict next-day consumption.
4. Detect abnormal usage.
5. Generate energy-saving recommendations.

## Architecture
```
Energy meter data / CSV / simulated data
                 ↓
        Data processing layer
                 ↓
      AI prediction + anomaly model
                 ↓
       Energy optimization engine
                 ↓
 Web dashboard + alerts + reports
```

## Tech stack
- **Frontend:** React, Tailwind CSS, Chart.js / Recharts
- **Backend:** Python, FastAPI or Flask, PostgreSQL or SQLite
- **AI/ML:** Random Forest / XGBoost (prediction), Isolation Forest (anomaly detection), rule-based recommendations

## Solo build roles
Built as a solo project, covering:
- System architecture and backend integration
- AI prediction and anomaly detection
- Frontend dashboard and charts
- Energy-domain rule validation
- Database, testing, and documentation
- UI/UX, data preparation, and deployment

## Success criteria
- Upload CSV → see live insights in minutes.
- Predictions for next-day usage that match the demo dataset.
- Clear, actionable recommendations tied to specific buildings and time slots.
- Honest claims: use "estimated" wording until validated on real campus data.

## Risks
- Getting real energy data.
- Making AI predictions reliable.
- Complexity/cost if IoT is added too early (keep optional).

## Final project title
**EnergiSense: AI-Based Energy Demand Prediction, Wastage Detection and Renewable Energy Optimization Platform for Educational Campuses**