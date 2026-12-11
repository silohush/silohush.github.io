---
title: Guide - Genre template Simulator
type: guide
region: design
status: assumption
verified: 2026-12-11
sources: []
tags: [design, guide, brain/design]
---
# Guide - Genre template Simulator

**Use when:** planning a game of this genre from the first prompt.

Design reasoning, not documentation: numbers are starting values (mine) to tune from playtest data. Roblox rules marked (recall) are unchecked; confirm in the current Roblox policy pages.

## Core loop
Collect a resource (click, swing, walk), sell it, buy upgrades, unlock the next zone.

## Required systems
- Player data and saving: [[Pattern - Player data module with session locking]]
- Currency and upgrade maths: Pattern - Currency, upgrades and rebirth maths (planned)
- Pets or followers: Pattern - Pets and followers (planned)
- Shop and purchases: [[Reference - Developer products and ProcessReceipt]]
- Rebirth (prestige) loop

## Map structure
A hub with sell and upgrade stations, then 5 to 8 zones in a line, each gated by price; zone width 150 to 250 studs (starting values). See [[Recipe - Simulator map structure]].

## UI screens
HUD (currency, backpack capacity), shop with tabs, inventory grid, rebirth, settings, daily reward (Recipe - Shop screen anatomy (planned)).

## First-release content
5 zones, 15 pets in 4 rarities, 3 upgrade lines, 2 passes, 3 products.

## Build order
1. gather and sell loop in one zone, 2. saving, 3. upgrades, 4. second zone with gate, 5. pets and eggs, 6. shop and purchases, 7. rebirth, 8. daily reward, 9. polish and sound, 10. playtest and tune.

Related: [[Guide - Economy design maths]], [[Guide - Progression and pacing]], [[Guide - Genre template RNG collect and upgrade]]
