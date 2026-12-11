---
title: Hub - World Building
type: hub
region: world
status: generated
verified: 2026-12-11
tags: [hub, world, brain/world]
---
# Hub - World Building

Scale, level design, terrain, biomes, map generators, performance. **30 notes.** Written by `Tools/hubs.py`; do not edit by hand.

## Start here
- Skill: `world-build`.
- Tools: `Tools/runway_map.py` ([[Workflow - Runway biome map]]), `Tools/map_blockout.py` ([[Workflow - Map blockout]]).
- Search: `python3 Tools/find.py "<words>" --hub world`

## Workflows (tools that run)
- [[Workflow - Map blockout]]
- [[Workflow - Runway biome map]]

## References
- [[Reference - Map performance budgets]] `docs-read` - setting limits for a map generator or art pass, and measuring whether a built map is inside them.
- [[Reference - Materials MaterialVariant and part colour]] `docs-read` - choosing `Enum.Material` values and colours for generated Parts, or adding a custom material.
- [[Reference - Part properties for building]] `docs-read` - a builder script creates Parts and must decide which switches to set for floors, walls, triggers and decoration.
- [[Reference - Scale and metrics in studs]] `docs-read` - sizing doors, corridors, gaps, stairs, ramps and ceilings before any map generator or blockout runs.
- [[Reference - StreamingEnabled for map builders]] `docs-read` - structuring a map into models and chunks so it streams well, and choosing per-model streaming and LOD settings.
- [[Reference - Terrain API and noise hills]] `docs-read` - a script must create or edit smooth terrain: hills, water, craters, material swaps.

## Guides
- [[Guide - Blockout to art pass process]] `assumption` - taking a map from idea to shippable, and deciding what may still change at each stage.
- [[Guide - Colour and value planning for maps]] `assumption` - choosing or checking a map palette so paths, props, interactives and teams read at a glance on a phone.
- [[Guide - Level design principles for Roblox maps]] `assumption` - planning a route, hub or arena before blockout, or reviewing a layout that feels confusing or flat.
- [[Guide - Modular building kits with Parts]] `docs-read` - building walls, floors, trims and props as reusable modules that snap together, by hand or from a generator.
- [[Guide - Set dressing]] `assumption` - a blocked-out, lit map needs props placed so it reads as a designed place without hurting play or performance.
- [[Guide - Skyline backdrop and world edges]] `docs-read` - deciding what the player sees beyond the playable area and what stops them leaving it.
- [[Guide - Studio building toolkit and solid modelling]] `docs-read` - building by hand in Studio or in code and choosing between plain Parts, unions, meshes, Models and Folders.
- [[World building basics]] `assumption`

## Recipes
- [[Recipe - Arena and PvP map layout]] `assumption` - laying out a combat map: team arena, free-for-all, sword or shooter, boss arena.
- [[Recipe - Biome kits]] `assumption` - a generator or builder needs a ready theme: palette, prop list, materials, lighting direction and one signature landmark per biome.
- [[Recipe - Cave generation with cellular automata]] `assumption` - an organic cave or island outline is needed from a seed, in Luau at runtime or to mirror `Tools/map_blockout.py cave`.
- [[Recipe - Dungeon rooms and corridors]] `assumption` - a seeded dungeon, crypt or facility layout is needed: rectangular rooms joined by corridors, guaranteed connected, with a few loops.
- [[Recipe - Lane and runway maps]] `assumption` - the play space is one long straight or gently curved lane (runner, "steal a" style runway, boss approach, race), and when extending `Tools/runway_m
- [[Recipe - Lobby and spawn design]] `docs-read` - building the place players land in: spawn points, spawn protection, queue pads, leaderboards, shops and what the first camera view shows.
- [[Recipe - Obby design numbers]] `docs-read` - generating or reviewing obstacle-course stages: gap sizes, platform sizes, checkpoints, kill parts, difficulty curve.
- [[Recipe - Simulator map structure]] `assumption` - laying out a collect-upgrade-unlock game (pet simulator, clicker, "grow a" style): hub, stations, gated zones, egg areas.
- [[Recipe - Tycoon plot layout]] `assumption` - building tycoon plots: plot footprint, the dropper to conveyor to collector line, button pads, claim door, and how plots sit on the map.

## Techniques
- [[Technique - Fast building in code]] `docs-read` - a Luau builder creates hundreds or thousands of parts or models and must stay fast, replicate cleanly and leave hooks for gameplay scripts.
- [[Technique - Procedural generation with noise]] `docs-read` - a map needs seeded, repeatable height, biome or density variation without hand placement.
- [[Technique - Prop scattering rules]] `docs-read` - placing trees, rocks, crystals or clutter by rule so the result looks natural and never blocks play.

## Examples (with evidence)
- [[Example - Blockout maps]]
- [[Example - Runway biomes]]

Back to [[Hubs Index]] and [[Home]].
