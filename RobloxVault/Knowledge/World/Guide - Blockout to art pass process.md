---
title: Guide - Blockout to art pass process
type: guide
region: world
status: assumption
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/tutorials/curriculums/environmental-art/greybox-your-environment.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/tutorials/curriculums/environmental-art/index.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/performance-optimization/design.md]
tags: [blockout, greybox, process, art-pass, playtest, brain/world]
---
# Guide - Blockout to art pass process

**Use when:** taking a map from idea to shippable, and deciding what may still change at each stage.

## Key facts
- Roblox's own environment-art curriculum follows the same order: greybox, asset library, construct the world, optimise.
- The official greybox sample snaps to 5 studs and 90°, keeps halls and doors 10 studs wide and walls 10 studs tall. This vault's generators use a 4-stud cell; pick one grid and keep it.
- A cheap change in stage 1 costs minutes; the same change in stage 4 costs hours. Lock decisions in order.

## Steps
| Stage | Build | Measure | Lock when done |
|---|---|---|---|
| 0 Paper | Route graph, beats in seconds, landmark list | Legs sum to target session length | Loop structure, zone count |
| 1 Grey box | Anchored grey Parts on the grid, SpawnLocation, goal marker, kill plane | Route time, gap sizes vs jump envelope, widths, sightlines, stuck spots | Footprint, heights, door and lane widths, spawn positions |
| 2 Gameplay pass | Interactives, pickups, enemies, checkpoints as plain parts | Completion rate, deaths per section, time to first reward (under 60 s, starting value) | Positions of everything the player touches |
| 3 Lighting pass | Lighting, Atmosphere, fog, key lights at goals, colour blocking with flat colours | Readability on a phone at lowest graphics, landmark visibility at 150 studs | Palette, time of day, fog distances |
| 4 Art pass | Replace blocks with kit modules and props, keep collision equal or simpler than the blockout | Part count, draw calls, triangles against budget | Kit, materials |
| 5 Set dressing | Hero props, clusters, ground scatter, VFX, audio | Lanes still clear, no new stuck spots, frame time | Density per zone |
| 6 Polish and QA | Edges, seams, z-fighting, streaming, mobile | Checklist - Map QA (planned) passes | Ship |

Playtest metrics to record in stages 1 and 2 (starting value targets):
- First-time completion of the main route without help: 80% of testers.
- Longest hesitation: under 5 s at any junction.
- Deaths per obstacle: under 3 on the critical path for a casual audience.
- Travel between any two key stations: under 20 s.

## How to do it
- Blockout colours carry meaning: grey walkable, darker grey wall, yellow interactive, red hazard, green spawn or safe, blue water or out of bounds.
- Keep the blockout in its own Folder (`Map/Blockout`) and the art in `Map/Art`. During stage 4, set blockout parts `Transparency = 1` rather than deleting them; they stay as simple collision under detailed visuals.
- When a generator produced the blockout ([[Workflow - Map blockout]]), store its seed and layout JSON beside the place so the footprint can be rebuilt.
- After stage 1, any footprint change must go back through the stage 1 measurements.

## Pitfalls
- Dressing before timing the route. Props hide layout problems and then have to be moved twice.
- Art collision that differs from blockout collision: a prop corner 1 stud into a lane breaks a tuned jump. Use invisible blockout parts for collision and set decorative parts `CanCollide = false`.
- Lighting chosen last: dark art built for bright light is unreadable. Lock the palette in stage 3 with flat colours.
- Testing only in Studio on desktop. Studio stats are skewed; test on a phone client before locking stage 4.

## Verify in Studio
This process has not been executed end to end in this vault. On first use, record the measurements per stage in the project folder and compare against the targets above.

Related: [[World building basics]], [[Guide - Level design principles for Roblox maps]], [[Reference - Map performance budgets]], [[Guide - Set dressing]]
