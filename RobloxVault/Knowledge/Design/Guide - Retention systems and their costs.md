---
title: Guide - Retention systems and their costs
type: guide
region: design
status: assumption
verified: 2026-12-11
sources: []
tags: [design, guide, brain/design]
---
# Guide - Retention systems and their costs

**Use when:** choosing which return-hooks to build and what each costs to run.

Design reasoning, not documentation: numbers are starting values (mine) to tune from playtest data. Roblox rules marked (recall) are unchecked; confirm in the current Roblox policy pages.

| System | Return driver | Build cost | Running cost |
|---|---|---|---|
| Daily reward with streak | habit | low (server time, one data field) | low; design the reset rule and a grace day |
| Quests (daily/weekly) | goals | medium | content refresh needed |
| Collection book | completion | medium | new items per update |
| Limited-time event | urgency | high | calendar and art every 2 to 4 weeks |
| Friends/social boosts | invites | medium | moderation and abuse checks |
| Leaderboards | competition | low to medium | seasons and resets |

## Rules
- Use `os.time()` on the server for streaks; never trust client time (see Pattern - Currency, upgrades and rebirth maths (planned)).
- Reward size should feel like 10 to 20% of a play session (starting value), not a replacement for play.
- Streak loss should be soft: a grace window or a cheap repair, never a harsh wipe.
- Every hook needs a notification-free path; do not rely on push reminders.

## Pitfalls
- Too many daily tasks become a chore and cause churn.
- Events that require a purchase to take part split the player base.

Related: [[Guide - Progression and pacing]], [[Guide - Live operations]], [[Guide - Metrics that matter on Roblox]]
