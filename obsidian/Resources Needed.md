---
tags: [energisense, resources]
---
# Resources Needed

## 1. Data
- Sample energy CSV (synthetic 30-60 days, hourly, few buildings) -> [[Data Schema]]
- Real validation: campus meter exports/bills, solar inverter logs
- Public datasets: UCI household power, Kaggle building energy, NREL/PVWatts solar sample

## 2. Tech Stack & Libraries
See [[Tech Stack]] for full list. Key installs:
- Frontend: Node.js LTS, React (Vite), Tailwind, Recharts/Chart.js
- Backend: Python 3.10+, FastAPI, uvicorn, pandas, numpy, python-multipart, pydantic
- DB: SQLite (MVP), PostgreSQL later (SQLAlchemy)
- ML: scikit-learn, optional xgboost, joblib, Jupyter
- Pitch script: `python-pptx`

## 3. Dev Tools
- Git + GitHub, VS Code, venv/uv, Postman/curl, (Docker optional)

## 4. Hosting / Demo
- Local for demo; optional Vercel/Netlify + Render/Railway/Fly.io + Neon/Supabase

## 5. Domain / Reference Inputs
- Building list, operating hours, timetable, holidays
- Solar capacity/generation window
- Tariff (INR/kWh)
- India emission factor for *estimated* emissions avoided
- Domain/practicality self-validation -> [[Team Roles]], [[Risks and Validation]]

## Minimum Starter Kit
1. CSV schema + sample dataset -> [[Data Schema]]
2. Backend endpoints (upload/summary/predict/anomalies/recommendations) -> [[Architecture]]
3. Baseline model + rules -> [[ML Pipeline]], [[Recommendations Engine]]
4. React dashboard -> [[Tech Stack#Frontend]]
5. README + demo -> [[Roadmap]]

## Linked
- [[Workflow]]
- [[MVP Scope]]
