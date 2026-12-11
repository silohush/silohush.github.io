---
title: Guide - Set dressing
type: guide
region: world
status: assumption
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/performance-optimization/improve.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/BasePart.yaml]
tags: [set-dressing, props, composition, storytelling, density, brain/world]
---
# Guide - Set dressing

**Use when:** a blocked-out, lit map needs props placed so it reads as a designed place without hurting play or performance.

## Key facts
- Dressing happens after layout, gameplay positions and lighting are locked ([[Guide - Blockout to art pass process]]).
- Engine cost drivers named in the docs: object density in view (draw calls), decals/textures/particles (do not batch well), partial transparency (overdraw), shadow-casting small parts. Identical meshes and parts batch; variety costs.
- Decorative parts: `Anchored`, `CanCollide = false`, `CanTouch = false`, `CanQuery = false`, small ones `CastShadow = false`.
- All numbers are (starting value).

## The three layers
| Layer | What | Count per zone (about 150 x 150 studs) | Size |
|---|---|---|---|
| Hero prop | The one object the zone is remembered by; usually the landmark | 1 | 30+ studs tall or 2x anything nearby |
| Supporting clusters | Groups that frame the hero and the paths | 6 to 12 clusters of 3 to 5 props | 5 to 20 studs |
| Ground scatter | Small pieces that break flat ground | 40 to 120, no collision | under 3 studs |

## Rules
1. **Rule of three.** Build clusters as large + medium + small, at different heights, touching or overlapping in plan. Triangular outline, never a row. Odd counts.
2. **Size ratio.** Within a cluster each piece is 50 to 65% of the next larger one.
3. **Rotation and scale.** Random yaw; scale 0.8 to 1.35; reuse 2 or 3 base props per cluster type rather than many unique ones.
4. **Frame, do not fill.** Dress the edges of spaces and both sides of entrances. Leave the middle of rooms and lanes empty. Target 60 to 70% of floor area visibly open.
5. **Density gradient.** Sparse near the player path, dense toward the boundary. Dressing doubles as the world edge.
6. **Lead the eye.** Clusters step up in height toward the hero prop or the exit. Long props (logs, fences, pipes) point along the intended route.
7. **Vignettes.** Every 80 to 120 studs, one small scene that tells a story in 3 to 7 props: a campfire with two seats and a dropped pack; a broken cart and scattered crates; a desk with a spilled cup. Something happened here, shown not written. One vignette per sightline.
8. **Grounding.** Sink organic props 0.2 to 0.5 studs. Put a darker patch, scatter ring or shadow blob under large props so they do not look placed on a table.
9. **Repetition with offset.** Repeated man-made props (lamps, pillars) at a fixed cadence of 16 to 32 studs give rhythm; break one in ten (tilted, broken, missing).
10. **Colour.** Dressing stays inside the kit palette and below the accent's saturation. Nothing decorative uses the accent or danger colours.

## Where not to dress
- Lanes, jump landings, run-ups: keep the full width plus 2 studs clear.
- Within 12 studs of spawns, doors, portals, shops, buttons and pickups.
- Behind interactives from the main approach angle (visual noise hides them).
- Camera path: nothing taller than 6 studs within 10 studs behind a point where the player must stop and look forward; no low ceilings or branches under 12 studs over paths.
- Sightlines to the next landmark.
- Anywhere a prop makes a ledge between 2 and 5 studs high beside a wall: that is an unintended climb route.

## Steps
1. Place the hero prop; check it from the zone's entrances.
2. Place supporting clusters at entrances, corners and around the hero. Walk the route.
3. Add vignettes.
4. Run ground scatter by rule ([[Technique - Prop scattering rules]]) with the path mask.
5. Switch off collision and shadows per the table in [[Reference - Part properties for building]]; give collision only to props the player can reach and that are 4 studs or larger.
6. Re-run the route timing and the QA checklist.

## Pitfalls
- Even spacing everywhere reads as wallpaper. Cluster, then leave gaps.
- Collidable small props catch feet and stop thumbstick players. Under 4 studs: no collision, or a single simplified invisible box.
- Unique meshes for every rock destroy batching. Three rock meshes rotated and scaled look like thirty.
- Particles and lights on every vignette add up; budget them per zone ([[Reference - Map performance budgets]]).
- Dressing that looks interactive (chests, levers, glowing things) frustrates players when it is not. Keep fake interactives dull or make them real.

## Verify in Studio
Not applied to a map yet. After dressing, compare route times against the blockout, check the open-floor share from a top-down screenshot, and measure draw calls in the densest view.

Related: [[Technique - Prop scattering rules]], [[Guide - Blockout to art pass process]], Guide - Guiding the player without UI (planned), [[Recipe - Biome kits]]
