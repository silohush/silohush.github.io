---
title: Guide - Live operations
type: guide
region: design
status: assumption
verified: 2026-12-11
sources: []
tags: [design, guide, brain/design]
---
# Guide - Live operations

**Use when:** keeping a game updated without breaking it.

Design reasoning, not documentation: numbers are starting values (mine) to tune from playtest data. Roblox rules marked (recall) are unchecked; confirm in the current Roblox policy pages.

## Cadence (starting values)
- Small update every 1 to 2 weeks (balance, fixes, one feature slice), big update every 4 to 8 weeks, event every 2 to 4 weeks.
- Announce in-game on the lobby board and the experience page; keep a changelog note per release.

## Safe rollout
1. Test in a private place copy; run the vault checks and your unit tests.
2. Ship behind a flag: an attribute on `Workspace` or a MemoryStore key read at server start, so you can disable the feature without publishing.
3. Publish at a low-traffic hour; watch the Developer Console error log for 30 minutes.
4. Roll back by reverting to the previous version in Version History if error rate spikes.
- Use soft shutdown so players are not kicked mid-save: Pattern - Soft shutdown and server updates (planned).

## Event calendar template
| Week | Event | Content needed | Reward type |
|---|---|---|---|
| 1 | launch | banner, 3 new items | limited cosmetic |
| 2 | quiet | balance pass | none |
| 3 | event two | new zone variant | boost |

## Pitfalls
- Changing data schemas without a migration function loses saves; see [[DataStore safety checklist]].
- Time-limited items need a visible countdown and a plan for the next window.

Related: [[Guide - Retention systems and their costs]], [[Guide - Metrics that matter on Roblox]], [[Guide - Playtesting protocol, bug triage and scope control]]
