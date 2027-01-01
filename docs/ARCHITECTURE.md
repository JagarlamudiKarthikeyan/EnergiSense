# Architecture

## System Overview

```mermaid
flowchart TD
    CSV[Energy CSV / sample data] --> API[FastAPI Backend]
    API --> PROC[pandas Cleaning & Aggregation]
    PROC --> DB[(SQLite Storage)]
    PROC --> ML[ML Pipeline<br/>Random Forest + Isolation Forest]
    ML --> REC[Rule-Based<br/>Recommendations]
    ML --> SUST[Sustainability Report<br/>CO2 Emissions]
    REC --> DASH[React + Tailwind Dashboard]
    SUST --> DASH
    DB --> DASH
```

## Layers

| Layer | Responsibility | Technology |
|---|---|---|
| Data source | CSV upload or default sample dataset | `pandas` |
| API layer | 6 REST endpoints, CORS, lazy module imports | FastAPI |
| Processing | CSV validation, aggregation, summary stats | `pandas`, `numpy` |
| Storage | SQLite persistence (readings, predictions, anomalies, recommendations, sustainability) | `sqlite3` |
| ML pipeline | Demand prediction + anomaly detection | `scikit-learn`, `joblib` |
| Recommendations | Rule-based: solar window, peak shaving, wastage response, sustainability notes | Python stdlib |
| Frontend | No-build dashboard, charts, stat cards, tables | React 18 UMD, Tailwind CDN, Chart.js CDN |

## Endpoints

| Method | Path | Purpose |
|---|---|---|
| POST | `/api/upload` | Upload CSV (`file` field), replace active dataset |
| GET | `/api/summary` | Building-wise totals, estimated cost, peak hour |
| GET | `/api/prediction` | Next-day demand forecast |
| GET | `/api/forecast` | 7-day recursive daily outlook (estimated) |
| GET | `/api/anomalies` | Possible wastage flags |
| GET | `/api/recommendations` | Rule-based energy-saving actions |
| GET | `/api/sustainability` | Solar vs grid share, estimated CO2 emissions |

## Data Flow

1. User uploads CSV via dashboard → `POST /api/upload`
2. Backend validates, cleans, aggregates with `pandas` → stores in SQLite
3. Frontend fetches `GET /api/summary` → renders stat cards + building bar chart
4. Frontend fetches `GET /api/prediction` → Random Forest next-day forecast
5. Frontend fetches `GET /api/forecast` → 7-day recursive daily outlook
6. Frontend fetches `GET /api/anomalies` → Isolation Forest flagged slots
7. Frontend fetches `GET /api/recommendations` → Rule-based actions
8. Frontend fetches `GET /api/sustainability` → CO2 emissions + renewable share
9. All results labeled **estimated** / **possible** for honest claims

## Storage Schema

- `readings` — timestamp, building, meter_id, kwh, cost, occupancy, solar_kwh, grid_kwh, etc.
- `predictions` — target_date, predicted_kwh, payload, note
- `anomalies` — building, timestamp, kwh, score, reason, status
- `recommendations` — building, time_slot, action, rationale, estimated_saving_kwh
- `sustainability` — total_kwh, solar_kwh, grid_kwh, renewable_share_pct, emissions, avoided
