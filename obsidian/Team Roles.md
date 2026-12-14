---
tags: [energisense, team, solo]
aliases: [Solo Roles, My Roles]
---
# Team Roles (Solo)

> The original brief assumed 6 members. **You are building alone**, so every role below is yours. All checkboxes in [[To Do]] are owned by you.

| Original role | What you now handle | Maps to |
|---|---|---|
| CSN (system/backend) | Architecture, networking, API design, backend integration | [[Architecture]], [[Tech Stack#Backend]], [[Workflow]] |
| CSD 1 (ML) | Demand prediction, anomaly detection, model export | [[ML Pipeline]], [[Features#2. AI Energy-Demand Prediction]] |
| CSD 2 (frontend) | Dashboard, charts, upload UI | [[Tech Stack#Frontend]], [[Features#1. Energy Consumption Dashboard]] |
| Mechanical (domain) | Solar-usage rules, energy-systems sanity checks, practicality review | [[Features#4. Solar-Versus-Grid Recommendation]], [[Recommendations Engine]], [[Risks and Validation]] |
| Other (DB/QA/docs) | SQLite schema, testing, documentation | [[Tech Stack#Database]], [[Data Schema]] |
| Sixth (UI/deploy/data) | UI/UX, sample data prep, deployment, presentation | [[Resources Needed]], [[Roadmap]], `scripts/make_ppt.py` |

## Solo collaboration points (with yourself)
- **API contract:** fix endpoints in [[Architecture]] *before* writing frontend code — avoids rework.
- **Single source of truth:** keep [[Data Schema]] authoritative for DB columns, ML features, and CSV upload.
- **Self-review gates:**
  - After models → check [[Success Criteria]] (predictions match demo dataset).
  - After rules → check [[Risks and Validation]] ("estimated" / "possible" wording).
  - After UI → timed upload-to-insights demo.
- **Timebox rule:** if a task exceeds its estimate in [[To Do]], cut scope back to [[MVP Scope]] instead of perfecting it.
- **Use AI assistance** for scaffolding/boilerplate to compress ~38–54 h into ~10–14 h.

## Linked
- [[To Do]]
- [[Roadmap]]
- [[MVP Scope]]
