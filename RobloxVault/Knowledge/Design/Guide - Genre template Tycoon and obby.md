---
title: Guide - Genre template Tycoon and obby
type: guide
region: design
status: assumption
verified: 2026-12-11
sources: []
tags: [design, guide, brain/design]
---
# Guide - Genre template Tycoon and obby

**Use when:** planning a game of this genre from the first prompt.

Design reasoning, not documentation: numbers are starting values (mine) to tune from playtest data. Roblox rules marked (recall) are unchecked; confirm in the current Roblox policy pages.

## Core loop
Tycoon: a dropper earns cash, buttons unlock more droppers and upgrades on your own plot. Obby: reach the end through stages of rising difficulty with checkpoints.

## Required systems
- Saving of owned buttons or stage reached
- Plot claim (tycoon) or checkpoint and respawn (obby)
- Currency and purchase
- Anti-exploit checks on money and teleports (Checklist - Anti-exploit sanity checks by system (planned))

## Map structure
Tycoon: a plot of about 120 by 120 studs with a claim door, dropper line, conveyor, collector and a button path. Obby: 30 to 50 stages with gaps scaled to the jump distance in [[Reference - Scale and metrics in studs]]; checkpoint every 5 stages.

## UI screens
HUD, shop, stage counter or plot menu, settings.

## First-release content
Tycoon: 20 buttons, 5 droppers, 2 passes. Obby: 40 stages, 3 skip products.

## Build order
1. one dropper loop or 10 stages, 2. saving, 3. gating buttons or checkpoints, 4. upgrades or difficulty curve, 5. purchases, 6. polish and sound, 7. playtest.

Related: [[Guide - Genre template Simulator]], [[Guide - Progression and pacing]], [[Guide - Playtesting protocol, bug triage and scope control]]
