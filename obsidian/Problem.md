---
tags: [energisense, problem]
---
# Problem

The campus energy problem EnergiSense targets.

## Pain Points
- Lights and fans remain ON in empty rooms. -> [[Features#3. Energy Wastage Detection]]
- Electricity demand varies throughout the day. -> [[Features#2. AI Energy-Demand Prediction]]
- Solar generation changes with sunlight. -> [[Features#4. Solar-Versus-Grid Recommendation]]
- Management doesn't know where energy is wasted. -> [[Features#1. Energy Consumption Dashboard]]
- Energy data is scattered across meters, buildings, and departments. -> [[Architecture]]

## Impact
- High electricity bills and avoidable cost
- Wasted renewable (solar) energy when not aligned with load
- No clear, actionable plan for facility managers
- Reactive decisions instead of predictive planning

## Who Feels It
- College/hostel facility management
- Administration (cost/budget)
- Sustainability/green campus goals
- Students/staff indirectly (comfort, outages)

## Root Cause
Data exists (meters, bills, solar logs) but is **scattered and not decision-oriented**. Dashboards alone show what happened; they don't predict, flag wastage, or recommend actions.

## Leads To
- [[Solution]]
- [[MVP Scope]]
