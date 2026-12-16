---
tags: [energisense, portfolio, github]
aliases: [Portfolio, GitHub Page]
---
# GitHub and Portfolio

Repo: https://github.com/JagarlamudiKarthikeyan/EnergiSense

## What's in the repo
- **Backend:** FastAPI + pandas + SQLite, 6 API endpoints (`/api/upload`, `/api/summary`, `/api/prediction`, `/api/anomalies`, `/api/recommendations`, `/api/sustainability`)
- **ML:** Random Forest predictor + Isolation Forest anomaly detector, trained with `scikit-learn`, saved with `joblib`
- **Frontend:** No-build React 18 + Tailwind CDN + Chart.js dashboard
- **Data:** 5,760-row synthetic campus CSV (60 days, hourly, 4 buildings)
- **CI:** GitHub Actions smoke test (`.github/workflows/smoke-test.yml`)
- **Docs:** Architecture (`docs/ARCHITECTURE.md`), demo script (`docs/DEMO.md`), API examples (`docs/API_EXAMPLES.md`), deployment guide (`docs/DEPLOYMENT.md`)
- **Pitch deck:** `EnergiSense_Pitch_Deck.pptx` generated from `scripts/make_ppt.py`

## Portfolio checklist
- [x] GitHub repo public
- [x] README with badges, Mermaid architecture, demo walkthrough, results
- [x] Dashboard screenshot (`docs/images/dashboard.png`)
- [x] API examples (`docs/API_EXAMPLES.md`)
- [x] CI smoke test workflow
- [x] MIT license
- [x] Honest scope notes (simulated data, estimated claims)
- [ ] Deploy live demo (Render/Railway + Netlify/Vercel)
- [ ] Demo video / GIF

## Quick links
- [[README.md]] — main portfolio landing page
- [[Graph Map]] — Obsidian knowledge graph
- [[Roadmap]] — Phase 2/3 enhancement items
- [[To Do]] — remaining task checklist

## Deploy notes
See `docs/DEPLOYMENT.md` for backend (Render/Railway/Fly.io) and frontend (static hosting) deployment instructions.
