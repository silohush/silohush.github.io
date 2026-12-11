---
title: Guide - Genre template RNG collect and upgrade
type: guide
region: design
status: assumption
verified: 2026-12-11
sources: []
tags: [design, guide, brain/design]
---
# Guide - Genre template RNG collect and upgrade

**Use when:** planning a game of this genre from the first prompt.

Design reasoning, not documentation: numbers are starting values (mine) to tune from playtest data. Roblox rules marked (recall) are unchecked; confirm in the current Roblox policy pages.

## Core loop
Roll for an item with weighted rarity, keep or sell it, spend on better luck and auto-roll, chase the rarest.

## Required systems
- Weighted random with luck multipliers and pity ([[Guide - Difficulty and balance]])
- Odds disclosure for paid rolls (Reference - Random item rules and policy checks (planned))
- Inventory and index
- Auras or effects per rarity ([[Recipe - Rarity tiers and egg hatch reveal]])

## Map structure
A lobby with a roll station, index wall and shop; a few biomes that change odds.

## UI screens
Roll screen with reveal and skip, inventory, index, shop, settings ([[Recipe - Egg hatch and reward reveal screen]]).

## First-release content
60 items in 8 rarities, 5 luck upgrades, 4 biomes, 3 passes.

## Build order
1. roll and reveal, 2. inventory and saving, 3. luck and auto-roll, 4. index, 5. biomes, 6. purchases with disclosure, 7. rarity effects and sound, 8. playtest the odds.

Related: [[Guide - Genre template Simulator]], [[Guide - Economy design maths]], [[Guide - Monetisation design within Roblox rules]]
