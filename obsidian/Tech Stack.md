---
tags: [energisense, tech-stack]
---
# Tech Stack

## Frontend
- **React** (Vite template is fine), **Tailwind CSS**
- **Recharts** or **Chart.js** for charts
- CSV upload component + table view
- Maps to: [[Features#1. Energy Consumption Dashboard]], [[Architecture#Web dashboard + reports]]

## Backend
- **Python 3.10+**
- **FastAPI** (recommended) or Flask + Uvicorn
- **pandas**, **numpy** for processing
- `python-multipart` (file upload), Pydantic (validation)
- Maps to: [[Workflow#Step-by-Step (runtime)]], [[Architecture#Data processing layer]]

## Database
- **SQLite** (MVP, zero setup)
- **PostgreSQL** later (SQLAlchemy ORM)
- Maps to: [[Architecture#Storage]]

## AI/ML
- **scikit-learn**: Random Forest (prediction baseline), Isolation Forest (anomaly detection)
- **xgboost**: optional stronger predictor
- **joblib**: save/load trained models
- Notebook: Jupyter for experiments
- Maps to: [[ML Pipeline]], [[Features#2. AI Energy-Demand Prediction]], [[Features#3. Energy Wastage Detection]]

## Dev Tools
- Git + GitHub, VS Code
- venv / uv / poetry
- Postman / curl for API testing
- Docker (optional, later)
- `python-pptx` for the existing pitch script (`scripts/make_ppt.py`)

## Hosting / Demo
- Local for demo (frontend + FastAPI + SQLite)
- Optional deploy: Vercel/Netlify (frontend), Render/Railway/Fly.io (backend), Neon/Supabase (Postgres)

## Stack -> Aspect Mapping
| Aspect | Technology | Note |
|---|---|---|
| Parse/aggregate CSV | pandas, numpy | [[Workflow]] |
| Serve API | FastAPI | [[Architecture]] |
| Store data | SQLite | MVP |
| Predict demand | Random Forest / XGBoost | [[ML Pipeline#Demand Prediction]] |
| Flag wastage | Isolation Forest | [[ML Pipeline#Anomaly Detection]] |
| Recommend actions | Rule-based Python | [[Recommendations Engine]] |
| Visualize | React + Recharts | [[Features]] |
