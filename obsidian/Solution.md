---
tags: [energisense, solution]
---
# Solution

EnergiSense turns scattered energy data into useful decisions via **prediction + anomaly detection + recommendations** — not just visualization.

## Core Idea
- Ingest energy data (CSV / meters / simulated) -> process -> run AI models -> generate recommendations -> show on dashboard. See [[Workflow]].

## What Makes It Different
| Typical dashboard | EnergiSense |
|---|---|
| Shows past usage | Predicts future demand ([[Features#2. AI Energy-Demand Prediction]]) |
| Manual spotting of issues | Auto-detects possible wastage ([[Features#3. Energy Wastage Detection]]) |
| Charts only | Actionable recommendations ([[Features#5. Energy-Saving Action Planner]]) |
| Ignores solar timing | Solar-vs-grid guidance ([[Features#4. Solar-Versus-Grid Recommendation]]) |

## Decision Outputs
- When to use solar vs grid -> [[Recommendations Engine]]
- Which building/slot is wasting energy -> [[ML Pipeline#Anomaly Detection]]
- What to do next (action plan) -> [[Features#5. Energy-Saving Action Planner]]
- Sustainability impact -> [[Features#6. Sustainability Report]]

## Depends On
- [[Data Schema]]
- [[Architecture]]
- [[Tech Stack]]
- [[ML Pipeline]]

## Constrained By
- [[Risks and Validation]] (data availability, model reliability, honest "estimated" claims)
