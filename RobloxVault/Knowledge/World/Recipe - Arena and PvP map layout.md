---
title: Recipe - Arena and PvP map layout
type: recipe
region: world
status: assumption
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/tutorials/curriculums/environmental-art/greybox-your-environment.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/SpawnLocation.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/performance-optimization/design.md]
tags: [arena, pvp, lanes, cover, symmetry, brain/world]
---
# Recipe - Arena and PvP map layout

**Use when:** laying out a combat map: team arena, free-for-all, sword or shooter, boss arena.

## Key facts
- Roblox's official greybox tutorial teaches the three-lane layout: one spawn zone per team at opposite ends, three primary lanes between them, cross lanes joining the lanes, and "combat pockets" where cross lanes meet the middle lane. Its sample uses 5 cross lanes, mirrored across the map centre, doors and halls 10 or more studs wide, walls 10 or more tall, 5-stud snapping.
- At 16 studs/s, spawn-to-first-contact time = half the spawn separation / 16.
- Lowest graphics level still draws at least 500 studs (docs), so a sightline under 500 studs is never hidden by quality scaling; fog and geometry must do it.
- Numbers below are (starting value).

## Values
| Element | Number |
|---|---|
| Players to footprint | 2 to 4: 120 x 120; 6 to 12: 200 x 280; 16 to 24: 300 x 400 |
| Spawn separation (teams) | 220 to 320 studs: first contact at 7 to 10 s |
| Lanes | 3; outer lanes 16 to 24 wide, middle 24 to 40 wide; lane centres 60 to 90 apart |
| Cross lanes | every 50 to 80 studs along the length; 3 minimum, odd count keeps a centre cross |
| Sightline cap | melee: 80; mixed: 150; ranged: 250. No straight view from one spawn zone to the other |
| Cover spacing | piece every 20 to 30 studs on a path; never more than 3 s (48 studs) of forced open ground |
| Cover size | low: 3 to 4 tall x 6 to 8 wide (jumpable, shoot over); full: 7 or more tall x 8 to 12 wide |
| Cover gap from walls | 6 or more studs so nobody is wedged |
| Spawn zone | 30 x 30 or larger, 2 or 3 exits each 10 or more wide, not visible from any lane beyond 40 studs |
| Spawn protection | `SpawnLocation.Duration` 3 to 5 s plus a server flag; see [[Recipe - Lobby and spawn design]] |
| Height levels | 2 or 3, 12 to 16 apart; every high position has 2 or more access routes and can be hit from 2 or more directions |
| Pickups | power weapon or objective at the exact centre; health on outer lanes 60% of the way to the enemy; equal path length from both spawns within 5% |
| Pickup respawn | health 15 to 20 s, power item 45 to 60 s, on a pad 6 x 6 with a light |
| Kill zone under map | 40 or more studs below the lowest floor |
| Boss arena | circle radius 60 to 90, 4 to 6 pillars for cover at 50 to 60% of radius, no dead corners |

Symmetry types:
| Type | How | Use for |
|---|---|---|
| Rotational 180° | build half, copy rotated 180° about Y at the centre | 2 teams; left/right are equal for both sides. Default choice |
| Mirror | reflect across the centre line | 2 teams; one team gets right-hand corners where the other gets left-hand. Slight imbalance for third-person shoulder cameras |
| Rotational 90° or 120° | copy rotated around the centre | 4 or 3 teams, free-for-all |
| Asymmetric | attack and defend sides differ | swap sides each round |

## Steps
1. Mark both spawn zones and the centre objective. Draw the three lanes, then cross lanes.
2. Block out one half on the grid, including cover and heights.
3. Produce the other half by code: clone the half Model and `PivotTo(CFrame.Angles(0, math.pi, 0))` about the map centre (model pivot at the map centre).
4. Walk each lane from spawn to centre with a stopwatch; times within 1 s of each other across lanes, or the slower lane must offer better cover.
5. Stand in every spawn exit and check that no enemy position 40 or more studs away sees the pad.
6. Add one asymmetric landmark per side (colour and shape) so players know which half they are in.

## Pitfalls
- Perfectly symmetric maps with no landmarks disorient players after respawn. Colour the halves with team accents.
- Long diagonal sightlines appear across cross lanes even when each lane is capped; check diagonals from the top view.
- High ground with one ladder becomes a fortress. Two routes, or make it exposed.
- Spawn rooms with one exit get camped. Two exits minimum, not visible from each other.
- Small cover parts with complex collision trap characters; cover is a box.
- Free-for-all spawns: 8 or more spread at the edge, each at least 60 studs from the next, pick the one farthest from all enemies at respawn time.

## Verify in Studio
Not built or played. Measure spawn-to-contact time, check spawn exits from enemy positions, and test with at least 4 players before locking cover.

Related: [[Recipe - Lobby and spawn design]], [[Guide - Level design principles for Roblox maps]], [[Workflow - Map blockout]], [[Reference - Scale and metrics in studs]]
