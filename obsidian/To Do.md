---
tags: [energisense, todo, workflow, solo]
---
# To Do

> **Solo build:** you own every task. Estimates are **focused solo hours only** (no 6-person parallelism). See [[Team Roles]] for how the original roles collapse into your work.

Master action checklist for [[MVP Scope]]. See also [[Resources Needed]] and [[Roadmap]].

## Reality check
- **Pure solo:** ~38–54 h focused work for the MVP.
- **With AI-assisted scaffolding:** ~10–14 h to a working demo.
- Biggest risk is context switching — follow the order below.

## Suggested solo order (avoid context switching)
1. [[Data Schema]] + sample CSV (Phase 0)
2. Backend + storage (Phase 1.1)
3. ML models + endpoints (Phase 1.2)
4. Recommendation rules (Phase 1.3)
5. Frontend dashboard (Phase 1.4)
6. Integrate, test, document, PPT (Phase 1.5)
7. Only then Phase 2 / Phase 3

See full [[Workflow#Dev Workflow (build order)]].

## Phase 0 — Setup
- [x] Init repo + `venv` + install [[Tech Stack]] dependencies — You — 1–2 h
- [x] Finalize [[Data Schema]] (CSV columns) — You — 1 h
- [x] Generate sample CSV (30–60 days, hourly, few buildings, holidays, solar) — You — 2–3 h
- [x] Add `.gitignore` + env template (no secrets committed) — You — 0.5 h

## Phase 1 — MVP (build first)

### 1. Backend + data pipeline
- [x] FastAPI skeleton + `POST /upload` multipart — You — 3–4 h
- [x] `GET /summary` building-wise usage, peaks, cost — You — 2–3 h
- [x] pandas cleaning/aggregation + SQLite write — You — 2–3 h

### 2. ML pipeline
- [x] Notebook: train Random Forest next-day predictor on sample CSV — You — 4–6 h
- [x] Evaluate MAE/RMSE vs held-out demo data — You — 1–2 h (MAE 0.48, RMSE 1.11)
- [x] Isolation Forest anomaly detector + after-hours/holiday rules — You — 3–4 h
- [x] Export models with `joblib` + `/prediction`, `/anomalies` endpoints — You — 2 h

### 3. Recommendations engine
- [x] Rule engine (solar window, peak shaving, wastage alerts) — You — 4–6 h
- [x] `GET /recommendations` endpoint — You — 1 h

### 4. Frontend dashboard
- [x] No-build React + Tailwind + Chart.js scaffold — You — 1–2 h
- [x] CSV upload component + API wiring — You — 2–3 h
- [x] Building-wise usage chart (Chart.js) — You — 4–5 h
- [x] Prediction card, anomaly list, recommendation panel — You — 4–5 h

### 5. Integrate & demo
- [x] End-to-end test: upload → insights in minutes — You — 2–3 h (smoke test passed)
- [x] Fix integration bugs + honest "estimated" labels — You — 2 h
- [x] README + demo script — You — 2 h
- [x] Generate pitch deck with `scripts/make_ppt.py` — You — 1 h (EnergiSense_Pitch_Deck.pptx)

**MVP total:** ~38–54 h focused solo (~10–14 h with AI-assisted scaffolding).

## Phase 2 — Strengthen (after MVP)
- [x] XGBoost experiment + weather feature — You — 3–4 h (`weather_temp` added to RF: MAE 0.4805 → 0.4669; XGBoost 0.4686 did not beat RF on 7-day holdout, so RF kept)
- [x] Next-week forecast — You — 3 h (`/api/forecast` recursive 7-day outlook, labeled estimated)
- [x] Full solar-vs-grid logic + action planner polish — You — 4 h (surplus-aware solar window, honest 0-saving notes when no curtailment)
- [x] Sustainability report (estimated emissions avoided) — You — 3 h (`/api/sustainability` + dashboard card)
- [ ] PostgreSQL migration (SQLAlchemy) — You — 4 h

## Phase 3 — Pilot / Deploy
- [ ] Real campus meter data validation — You — 1–2 weeks part-time
- [ ] Deploy frontend + backend + DB — You — 4–6 h
- [ ] Optional IoT sensor ingestion design (keep optional) — You — research

## Phase 4 — Presentation / audit
- [ ] Success criteria audit — [[Success Criteria]] — 1 h
- [ ] Risks / honest-claims audit — [[Risks and Validation]] — 1 h

## Quick Reference
- Build order: [[Workflow#Dev Workflow (build order)]]
- Solo roles: [[Team Roles]]
- Resources: [[Resources Needed]]
- Graph: [[Graph Map]]
- Hub: [[EnergiSense - Home]]

## Local dev / QA notes (Windows)
- [x] Windows venv + local smoke test verified (Python 3.12.10, 14/14 checks pass)
- [x] Reproducible demo test CSV generator (`scripts/make_test_csv.py` -> `data/test_upload.csv`)
