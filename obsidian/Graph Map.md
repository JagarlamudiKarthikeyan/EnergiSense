---
tags: [energisense, graph, moc]
---
# Graph Map

Use this note to see the knowledge graph in Obsidian: **Graph view** (Ctrl/Cmd+G) with "Show attachments" off. Every note below is linked via `[[wikilinks]]`.

## All Notes (graph nodes)
- [[EnergiSense - Home]]  (hub)
- [[Problem]]
- [[Solution]]
- [[Features]]
- [[MVP Scope]]
- [[To Do]]
- [[Workflow]]
- [[Architecture]]
- [[Tech Stack]]
- [[Data Schema]]
- [[ML Pipeline]]
- [[Recommendations Engine]]
- [[Team Roles]]
- [[Resources Needed]]
- [[Risks and Validation]]
- [[Roadmap]]
- [[Success Criteria]]
- [[Graph Map]] (this note)
- [[GitHub and Portfolio]]

## Central Connections (how aspects map)
- [[EnergiSense - Home]] connects to all core notes
- [[Problem]] -> [[Solution]] -> [[Features]] -> [[MVP Scope]]
- [[MVP Scope]] -> [[Workflow]] -> [[Architecture]] -> [[Tech Stack]]
- [[Workflow]] -> [[Data Schema]] -> [[ML Pipeline]] -> [[Recommendations Engine]]
- [[ML Pipeline]] -> [[Features]] (prediction + anomaly)
- [[Recommendations Engine]] -> [[Features]] (solar/grid + action planner)
- [[Team Roles]] -> [[Roadmap]] -> [[Risks and Validation]] -> [[Success Criteria]]
- [[Resources Needed]] -> [[Data Schema]], [[Tech Stack]], [[Risks and Validation]]
- [[To Do]] -> [[MVP Scope]], [[Workflow]], [[Team Roles]], [[Roadmap]]
- [[GitHub and Portfolio]] -> [[README.md]], [[Roadmap]]

## Mermaid Overview
```mermaid
graph TD
    H[EnergiSense Home] --> P[Problem]
    H --> S[Solution]
    H --> TD[To Do]
    S --> F[Features]
    F --> M[MVP Scope]
    TD --> M
    M --> W[Workflow]
    W --> A[Architecture]
    W --> D[Data Schema]
    A --> T[Tech Stack]
    D --> ML[ML Pipeline]
    ML --> R[Recommendations Engine]
    R --> F
    ML --> F
    T --> A
    T --> W
    TD --> Team
    Team[Team Roles] --> Road[Roadmap]
    Road --> Risk[Risks and Validation]
    Risk --> SC[Success Criteria]
    Res[Resources Needed] --> D
    Res --> T
    Res --> Risk
    GP[GitHub and Portfolio]
```

## Visual Graph Tip
In Obsidian: open **Graph view**, set **Local graph** on `EnergiSense - Home` to see the hub, or use global graph with tags `[energisense]` to filter only project notes.
