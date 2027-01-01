---
tags: [energisense, roadmap]
---
# Roadmap

## Phase 0 — Setup
- Repo, venv, [[Tech Stack]] installs, [[Data Schema]] finalized
- Sample CSV generated -> [[Resources Needed]]

## Phase 1 — MVP (see [[MVP Scope]])
- [x] CSV upload + processing -> [[Workflow]]
- [x] Building-wise dashboard -> [[Features#1. Energy Consumption Dashboard]]
- [x] Next-day predictor -> [[ML Pipeline#Demand Prediction]]
- [x] Anomaly detector -> [[ML Pipeline#Anomaly Detection]]
- [x] Recommendation rules -> [[Recommendations Engine]]
- [x] Integrate + demo -> [[Team Roles]]

## Phase 2 — Strengthen
- Better model (XGBoost), weather data, next-week forecast
- [x] Sustainability report with estimated emissions avoided (shipped in MVP API/UI) -> [[Features#6. Sustainability Report]]
- Solar-vs-grid full logic + action planner polish -> [[Features#4. Solar-Versus-Grid Recommendation]]
- Sustainability report with estimated emissions avoided -> [[Features#6. Sustainability Report]]
- PostgreSQL migration -> [[Tech Stack#Database]]

## Phase 3 — Pilot / Deploy
- Real campus meter data validation -> [[Risks and Validation]]
- Hosting: Vercel/Netlify + Render/Railway + Neon/Supabase -> [[Tech Stack#Hosting / Demo]]
- Optional IoT sensor ingestion (keep optional) -> [[Architecture]]

## Phase 4 — Presentation
- Pitch deck via `scripts/make_ppt.py` -> [[Tech Stack#Dev Tools]]
- README, demo script, success criteria check -> [[Success Criteria]]

## Linked
- [[MVP Scope]]
- [[To Do]]
- [[Workflow]]
- [[Team Roles]]
