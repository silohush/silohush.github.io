---
title: Recipe - Lane and runway maps
type: recipe
region: world
status: assumption
verified: 2026-12-11
sources: [Tools/data/roblox_api.json (Studio 0.750 API dump), https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Lighting.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/performance-optimization/design.md]
tags: [runway, lane, layout, landmarks, dressing, brain/world]
---
# Recipe - Lane and runway maps

**Use when:** the play space is one long straight or gently curved lane (runner, "steal a" style runway, boss approach, race), and when extending `Tools/runway_map.py`.

## Key facts
- Builds on [[Style - Runway biome map]]: lane 40 studs wide, 3-stud Neon edge strips, checker side floors (tiles 12 x 8) 36 studs deep, stepped skyline columns, props only beside the lane at about 14 per 100 studs, landmark every 150 studs alternating sides, fog in the sky colour.
- The generator checks: lane clear, density 8 to 24 per 100 studs, left/right balance, landmark gap 170 or less, under 6,000 parts.
- `Lighting.FogStart` (default 0) and `FogEnd` (default 100000) are distances from the camera in studs; the docs say they are hidden when an `Atmosphere` exists in Lighting (the Atmosphere then controls haze).
- Walking the 640-stud default lane takes 40 s at 16 studs/s.
- New numbers below are (starting value).

## Values
Cross-section, from the centre line outward (half-widths):
| Band | From | To | Rule |
|---|---|---|---|
| Lane | 0 | 20 | Empty, flat, lightest or darkest value in the scene. Width = 4 studs per side-by-side player plus 4; 40 suits 8 to 9 players abreast |
| Edge strip | 20 | 23 | Neon, the accent colour, continuous. Break it only at exits |
| Clear band | 23 | 28.5 | No props (prop radius + 1.5), keeps the edge readable |
| Near dressing | 28.5 | 41 | Low props under 8 studs tall, 30% of prop count |
| Far dressing | 41 | 59 | Tall props 14 to 34 studs, 70% of prop count, landmarks at 55% of the side depth |
| Terrace | 59 | 81 | Overflow props and first skyline step |
| Skyline | 59+ | | Columns 12 to 24 wide, 18 to 56 tall, 16 to 36 deep, lighter caps |

Along the lane:
- Landmark cadence 150 studs (9.4 s of walking), alternating sides, first at 60. Landmark height 30 to 34, scale 1.3, minimum 60 to 120 studs from the same kind.
- Micro-rhythm: a visible change (prop cluster, light, floor marking) every 30 to 40 studs.
- Lane markings: cross stripe every 80 studs or distance numbers every 160; chevrons 12 long pointing forward near the start.
- End-of-lane reveal: fog hides the final 25 to 35% of the lane from the start. Set `FogStart` to 0.25 x lane length and `FogEnd` to 0.7 x lane length: for a 640 lane, FogStart 160 and FogEnd 450. The end piece (gate, boss, vault) is 1.5 to 2 x the tallest landmark, centred on the lane, lit with the accent colour, and becomes fully visible at about 200 studs.
- Lane length: 480 to 800 for a 30 to 50 s walk. Beyond 800 add a speed mechanic or a midpoint event.
- Gentle curve option: bend 10 to 15° every 200 studs; keeps the reveal without fog.
- Side exits (shops, bases): gaps 16 wide in the edge strip, at most one per 120 studs, never opposite each other.

Part budget for 640 studs: 2 lane and strip slabs + about 320 tiles + about 70 skyline columns x 2 + about 93 props x 3 to 9 parts = 900 to 1,000 parts (matches the three examples).

## Steps
1. Pick theme (palette, 5 or 6 prop kinds, landmark kind) from [[Recipe - Biome kits]].
2. Run `python3 Tools/runway_map.py <outdir> --theme frost --length 640 --seed 3`.
3. Paste `build_runway.luau` into the command bar of an empty place.
4. Replace block props with real models; keep footprint radius equal or smaller.
5. Set fog or Atmosphere, then walk the lane and check each landmark appears before the previous one leaves view.

## Pitfalls
- Tiles as individual parts are the largest part count. If the count matters, replace each side's tiles with one slab carrying a checker `Texture`.
- Props leaning over the edge strip hide the lane boundary; clearance uses footprint radius, so tall tilted props still need a check.
- Symmetric left and right placement looks artificial. Balance counts, not positions.
- Fog set with FogStart/FogEnd does nothing if the place template already has an Atmosphere object.
- A lane wider than 60 studs loses the corridor feel and needs dressing on the lane itself, which breaks the rule that the lane is empty.

## Verify in Studio
The generated Luau has not been run in Studio. Check lane read on a phone, fog reveal distance, and frame time with all props.

Related: [[Workflow - Runway biome map]], [[Style - Runway biome map]], [[Technique - Prop scattering rules]], [[Guide - Skyline backdrop and world edges]]
