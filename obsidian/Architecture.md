---
tags: [energisense, architecture]
---
# Architecture

## Layered View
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

## Layer Details
| Layer | Responsibility | Tech / Notes |
|---|---|---|
| Data sources | Meter exports, CSV uploads, simulated data | [[Data Schema]] |
| Data processing layer | Validate, clean, aggregate, feature engineering | `pandas`, `numpy` -> [[Tech Stack#Backend]] |
| AI prediction + anomaly model | Next-day forecast + unusual usage flags | `scikit-learn`, `xgboost` -> [[ML Pipeline]] |
| Energy optimization engine | Rules combining demand, anomalies, solar window | [[Recommendations Engine]] |
| Web dashboard + reports | Charts, cards, alerts, sustainability summary | React + Recharts -> [[Tech Stack#Frontend]] |

## Storage
- SQLite for MVP (simple, file-based). See [[Tech Stack#Database]].
- Tables (suggested): `readings`, `buildings`, `predictions`, `anomalies`, `recommendations`.

## APIs (suggested)
- `POST /upload` -> accept CSV
- `GET /summary` -> building-wise usage, peaks, cost
- `GET /prediction` -> next-day forecast
- `GET /anomalies` -> flagged slots
- `GET /recommendations` -> action list

## Cross-Cutting
- **Honesty:** label predictions/wastage/emissions as *estimated* until validated -> [[Risks and Validation]]
- **Optional IoT:** keep sensor integration out of MVP; design data layer so streams can be added later -> [[Roadmap]]

## Related
- [[Workflow]]
- [[Solution]]
- [[Tech Stack]]
