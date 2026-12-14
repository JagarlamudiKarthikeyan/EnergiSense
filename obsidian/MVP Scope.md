---
tags: [energisense, mvp]
---
# MVP Scope

Build only these five things first.

## The 5 MVP Deliverables
1. **Upload energy-consumption CSV** -> [[Data Schema]]
2. **Display building-wise energy usage** -> [[Features#1. Energy Consumption Dashboard]]
3. **Predict next-day consumption** -> [[Features#2. AI Energy-Demand Prediction]]
4. **Detect abnormal usage** -> [[Features#3. Energy Wastage Detection]]
5. **Generate energy-saving recommendations** -> [[Features#5. Energy-Saving Action Planner]]

## MVP User Flow
1. User uploads CSV
2. Backend parses + stores/aggregates ([[Architecture#Data Processing Layer]])
3. Dashboard shows building-wise usage + peaks
4. Model predicts next-day usage
5. Anomaly detector flags suspicious slots
6. Rule engine emits recommendations

See full [[Workflow]].

## Explicitly Out of MVP (for now)
- Live IoT sensor streaming
- Real-time meter integration
- Complex auth/multi-tenant SaaS
- Fully validated carbon accounting (use *estimated* only)
- Auto-control of devices

## MVP Success Criteria
- Upload CSV -> see live insights in minutes.
- Predictions for next-day usage that match the demo dataset.
- Clear, actionable recommendations tied to specific buildings and time slots.
- Honest claims: use "estimated" wording until validated on real campus data.

## Supports
- [[Roadmap]]
- [[Risks and Validation]]
