---
title: Guide - Metrics that matter on Roblox
type: guide
region: design
status: assumption
verified: 2026-12-11
sources: []
tags: [design, guide, brain/design]
---
# Guide - Metrics that matter on Roblox

**Use when:** deciding what to measure after launch.

Design reasoning, not documentation: numbers are starting values (mine) to tune from playtest data. Roblox rules marked (recall) are unchecked; confirm in the current Roblox policy pages.

| Metric | Meaning | Rough healthy range (assumption) |
|---|---|---|
| D1 retention | players who return the next day | 20 to 30% fair, above 35% strong |
| D7 retention | return after a week | 5 to 10% fair, above 12% strong |
| Average session time | minutes per visit | 15 to 30 for simulator-style games |
| Icon click-through | clicks per impression on the Discover page | compare against your own earlier icons |
| Payer conversion | share of players who buy | 1 to 3% typical |
| ARPDAU | revenue per daily active user | track trend, not a fixed target |

- Read these in the Creator Dashboard analytics (recall: exact chart names change).
- Use `AnalyticsService` funnel and economy events to measure first-session drop-off (see [[Guide - First five minutes and onboarding funnels]]).
- Change one thing per update so you can attribute a metric move.

## Pitfalls
- Chasing session time with grind makes D7 fall.
- Small samples: below about 500 players per variant, differences are noise.

Related: [[Guide - Retention systems and their costs]], [[Guide - Live operations]], [[Guide - Economy design maths]]
