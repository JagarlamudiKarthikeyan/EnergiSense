---
tags: [energisense, recommendations]
---
# Recommendations Engine

Rule-based "energy optimization engine" from [[Architecture]]. Combines outputs of [[ML Pipeline]] with solar info to produce actions.

## Inputs
- Predicted demand -> [[ML Pipeline#Demand Prediction]]
- Flagged anomalies -> [[ML Pipeline#Anomaly Detection]]
- Solar generation window/capacity -> [[Data Schema#Helpful Optional Columns]]
- Tariff (INR/kWh) and campus operating hours/timetable

## Rule Categories
1. **Solar vs Grid:** if predicted solar high at time T and demand is flexible -> run loads on solar; reduce non-essential grid use.
2. **Action Planner:** e.g., "Shift water-pump operation to 11 AM–2 PM when solar generation is higher."
3. **Wastage Response:** if anomaly at after-hours/holiday -> alert facility manager with building + slot + likely cause.
4. **Peak Shaving:** if predicted peak -> suggest staggering high-load activities.
5. **Sustainability:** estimated emissions avoided from solar substitution.

## Output Format
- `building`, `time_slot`, `action`, `rationale`, `expected_saving` (estimated)
- Stored in `recommendations` table; shown in [[Features#5. Energy-Saving Action Planner]] and [[Features#4. Solar-Versus-Grid Recommendation]].

## Design Principle
Rules are transparent and editable by domain team ([[Team Roles]]) so recommendations are practical, not black-box.

## Linked
- [[Features]]
- [[Workflow]]
- [[Risks and Validation]]
