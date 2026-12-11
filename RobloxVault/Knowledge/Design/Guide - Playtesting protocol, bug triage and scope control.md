---
title: Guide - Playtesting protocol, bug triage and scope control
type: guide
region: design
status: assumption
verified: 2026-12-11
sources: []
tags: [design, guide, brain/design]
---
# Guide - Playtesting protocol, bug triage and scope control

**Use when:** testing a build with people and deciding what to cut.

Design reasoning, not documentation: numbers are starting values (mine) to tune from playtest data. Roblox rules marked (recall) are unchecked; confirm in the current Roblox policy pages.

## Protocol
1. Pick 3 tasks (first reward, first purchase, a mid-game goal) and write them down.
2. Watch 5 new players, silent, in the real client on phone and PC; note where they stop, ask, or misread UI.
3. Record time to first reward and first confusion.
4. After each run, list issues and sort by severity.

## Severity
| Level | Meaning | Action |
|---|---|---|
| S1 | data loss, crash, exploit | fix before any release |
| S2 | progression blocked, purchase broken | fix this update |
| S3 | confusing UI, wrong text | fix this or next update |
| S4 | cosmetic | batch later |

## Bug report template
Build id, device, steps, expected, actual, screenshot, frequency.

## Scope control
Define MVP as: one loop, one zone, one currency, one purchase, saving works. Everything else goes on a cut list ordered by value over cost.

Related: [[Guide - Live operations]], [[Guide - First five minutes and onboarding funnels]], [[Guide - Core loop design and one-page concept]]
