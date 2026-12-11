---
title: Guide - Difficulty and balance
type: guide
region: design
status: assumption
verified: 2026-12-11
sources: []
tags: [design, guide, brain/design]
---
# Guide - Difficulty and balance

**Use when:** setting enemy stats, wave sizes and drop rates.

Design reasoning, not documentation: numbers are starting values (mine) to tune from playtest data. Roblox rules marked (recall) are unchecked; confirm in the current Roblox policy pages.

## Stat curves
Enemy health at level n: `base * growth^(n-1)`, growth 1.12 to 1.2 (starting value). Player damage per upgrade should grow slightly faster or equal so each tier feels one step stronger, not flat.

## EHP and DPS
- EHP = health / (1 - damage_reduction). Check time to kill = EHP / DPS against the TTK targets in [[Guide - Combat and game feel design]].

## Wave budget (tower defence)
Wave n budget = `b0 * 1.15^n`; spend it on unit types by cost, with a boss every 10 waves at 4x the local budget (starting values).

## Drop rates with pity
A rare drop at `p = 1%` has median 69 rolls; add a pity counter that raises `p` by 0.5% after every 30 misses and resets on a drop. Show the odds to players (recall: disclosure rules apply to paid random items).

## Pitfalls
- Players adapt faster than you expect; keep a hard difficulty option rather than inflating normal.
- PvP fairness depends on identical power for equal spend or skill; avoid purchased damage.

Related: [[Guide - Economy design maths]], [[Guide - Combat and game feel design]], [[Guide - Genre template Tower defence]]
