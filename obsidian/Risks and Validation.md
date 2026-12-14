---
tags: [energisense, risks]
---
# Risks and Validation

## Risks (from brief)
- **Getting real energy data** -> mitigate with simulated CSV first; swap later. See [[Resources Needed]]
- **Making AI predictions reliable** -> evaluate on demo dataset; use MAE/RMSE; keep baseline simple. See [[ML Pipeline#Demand Prediction]]
- **Complexity/cost if IoT added too early** -> keep optional, out of MVP. See [[MVP Scope]]

## Honest Claims
- Use *estimated* wording until validated on real campus data:
  - "estimated cost" -> [[Features#1. Energy Consumption Dashboard]]
  - "possible wastage" -> [[Features#3. Energy Wastage Detection]]
  - "estimated emissions avoided" -> [[Features#6. Sustainability Report]]
- Wastage is *possible* unless sensor data confirms it.

## Validation Plan
| Item | How to validate | Owner |
|---|---|---|
| Predictions | Compare next-day forecast to held-out demo data | You |
| Anomalies | Manual review of flagged slots vs known holidays/events | You |
| Recommendations | Practicality self-check against campus operating hours | You |
| Dashboard | Timed self-walkthrough (upload -> insights in minutes) | You |
| Data quality | Missing/duplicate/negative check on CSV | You |

## Feedback Loops
Prediction error -> tune [[ML Pipeline]]; false positives -> tune thresholds; impractical rules -> update [[Recommendations Engine]].

## Linked
- [[MVP Scope]]
- [[Success Criteria]]
- [[ML Pipeline]]
- [[Recommendations Engine]]
