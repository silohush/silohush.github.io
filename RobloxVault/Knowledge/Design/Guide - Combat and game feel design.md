---
title: Guide - Combat and game feel design
type: guide
region: design
status: assumption
verified: 2026-12-11
sources: []
tags: [design, guide, brain/design]
---
# Guide - Combat and game feel design

**Use when:** tuning hits, damage and feedback so combat feels good.

Design reasoning, not documentation: numbers are starting values (mine) to tune from playtest data. Roblox rules marked (recall) are unchecked; confirm in the current Roblox policy pages.

## Time to kill (starting values)
Fast arena 1.5 to 3 s, action RPG enemy 3 to 8 s, boss 60 to 180 s. Pick the target, then set `health / dps` to match.

## Juice layers per hit
Order and timing, all on the impact frame of the animation marker:
1. animation hit-stop 40 to 70 ms (set the track speed to 0 briefly),
2. sound layers ([[Recipe - Combat sound layering]]),
3. impact VFX ([[Technique - Camera shake and hit-stop]]),
4. small camera shake, 1 frame later, scaled by damage,
5. damage number popping up and fading in 0.6 s.

## Tuning table
| Knob | Light | Heavy |
|---|---|---|
| Wind-up | 0.1 to 0.15 s | 0.3 to 0.5 s |
| Active frames | 0.08 s | 0.12 s |
| Recovery | 0.2 s | 0.5 s |
| Stagger on hit | 0.15 s | 0.4 s |
| Knockback | 4 studs | 10 studs |

## Pitfalls
- Hits that register server-side with no client feedback feel late; predict feedback on the client, confirm on the server.
- Long stagger on everything makes combat feel like stun-lock.

Related: [[Guide - Difficulty and balance]], [[Recipe - Melee attack timing]], Pattern - Melee hitbox with server validation (planned)
