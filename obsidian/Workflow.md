---
tags: [energisense, workflow]
---
# Workflow

End-to-end data and development workflow for [[MVP Scope]].

## Data Workflow (runtime)
```mermaid
flowchart LR
    A[Energy meter / CSV / simulated data] --> B[Data processing layer]
    B --> C[AI prediction + anomaly model]
    C --> D[Energy optimization engine]
    D --> E[Web dashboard + alerts + reports]
```

## Step-by-Step (runtime)
1. **Data source:** CSV upload (MVP) or meter/simulated data. See [[Data Schema]].
2. **Ingestion:** FastAPI endpoint receives multipart file; `pandas` reads/validates. See [[Tech Stack#Backend]].
3. **Processing:** clean timestamps, aggregate hourly/daily, building-wise rollups, cost calc.
4. **Storage:** SQLite tables; query aggregated views. See [[Tech Stack#Database]].
5. **Prediction:** load saved model, build features (history/timetable/occupancy/weather), predict next-day. See [[ML Pipeline#Demand Prediction]].
6. **Anomaly detection:** Isolation Forest flags unusual slots -> *possible wastage*. See [[ML Pipeline#Anomaly Detection]].
7. **Recommendations:** rule engine combines prediction + anomaly + solar window -> actions. See [[Recommendations Engine]].
8. **Presentation:** React charts, prediction card, anomaly list, recommendation panel. See [[Tech Stack#Frontend]].
9. **Reporting:** sustainability summary with estimated emissions avoided. See [[Features#6. Sustainability Report]].

## Dev Workflow (build order)
1. Define [[Data Schema]] + generate sample CSV (30-60 days, hourly, few buildings).
2. Set up [[Tech Stack#Backend]] skeleton: upload endpoint + summary endpoints.
3. Train baseline models in notebook ([[ML Pipeline]]), export with `joblib`.
4. Implement [[Recommendations Engine]] rules.
5. Build [[Tech Stack#Frontend]] dashboard components + charts.
6. Integrate API + models; end-to-end demo.
7. Test with demo dataset; write README; optionally generate deck via `scripts/make_ppt.py`.

## Feedback Loops
- Prediction error -> retrain/model tuning -> [[ML Pipeline]]
- False positives in anomaly -> tune thresholds -> [[Risks and Validation]]
- Recommendation impractical -> adjust rules with mechanical validation -> [[Team Roles]]

## Related
- [[Architecture]]
- [[MVP Scope]]
- [[Roadmap]]
