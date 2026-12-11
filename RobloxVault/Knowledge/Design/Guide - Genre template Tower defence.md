---
title: Guide - Genre template Tower defence
type: guide
region: design
status: assumption
verified: 2026-12-11
sources: []
tags: [design, guide, brain/design]
---
# Guide - Genre template Tower defence

**Use when:** planning a game of this genre from the first prompt.

Design reasoning, not documentation: numbers are starting values (mine) to tune from playtest data. Roblox rules marked (recall) are unchecked; confirm in the current Roblox policy pages.

## Core loop
Place defenders, survive waves, earn currency, upgrade, beat bosses.

## Required systems
- Placement and validation on the server
- Enemy movement along a path (Reference - Pathfinding and NPC movement (planned))
- Wave director ([[Guide - Difficulty and balance]])
- Currency, saving, unlocks

## Map structure
One or two lanes, 6 to 10 turns, placement grid or free placement on valid surfaces, spawn and base at opposite ends.

## UI screens
HUD (wave, health, cash), unit shop bar, upgrade panel, lobby with map vote.

## First-release content
6 defenders with 3 upgrades each, 8 enemy types, 1 map, 30 waves with 3 bosses.

## Build order
1. one lane and one enemy, 2. placement, 3. waves, 4. upgrades, 5. bosses, 6. saving and unlocks, 7. lobby and purchases, 8. balance with simulation, 9. polish.

Related: [[Guide - Difficulty and balance]], [[Guide - Economy design maths]], [[Guide - Genre template Simulator]]
