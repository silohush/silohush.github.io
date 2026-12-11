---
title: Guide - Level design principles for Roblox maps
type: guide
region: world
status: assumption
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/tutorials/curriculums/environmental-art/greybox-your-environment.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/StarterPlayer.yaml]
tags: [level-design, landmarks, sightlines, pacing, layout, brain/world]
---
# Guide - Level design principles for Roblox maps

**Use when:** planning a route, hub or arena before blockout, or reviewing a layout that feels confusing or flat.

## Key facts
- Default movement is 16 studs/s, so distance converts to time: 160 studs = 10 s of walking, 480 studs = 30 s.
- Roblox players are mostly on phones with a third-person camera about 10 to 15 studs behind the character. Readability at small screen size beats detail.
- All numbers below are design judgement, marked (starting value). Tune them in playtests.

## Rules with numbers
1. **Landmarks.** One unique tall shape per zone, at least 2x the height of surrounding props and 30 studs or taller. A player should see a landmark from any point on the main route; gap between landmarks 150 studs or less (starting value; the runway generator checks 170).
2. **Sightlines.** At each decision point the next goal or a hint of it (light, colour, silhouette) is visible. Long open sightlines: cap at 250 studs in PvP, break with a wall, bend or height change. Corners every 60 to 120 studs give reveals.
3. **Breadcrumbs.** Pickups, lights or path markings every 20 to 40 studs (1.5 to 2.5 s apart) along a route the player must find without UI.
4. **Loops and shortcuts.** Every area reachable by 2 routes. A loop should close in 20 to 40 s of travel. Unlockable shortcuts cut the return trip to under 10 s. Dead ends allowed only when they hold a reward and are 40 studs deep or less.
5. **Gating.** Hard gate (door, price, key) at a choke 8 to 12 studs wide so it is impossible to miss. Show the reward behind the gate before the player can pay for it. Soft gate with enemy strength or jump skill.
6. **Safe and danger space.** Mark safe space with warm light, enclosed shape and floor change; danger with open ground, red or dark accents and height above the player. Put 5 to 10 s of safe travel after each encounter. Never spawn into danger.
7. **Verticality.** Give each zone 2 or 3 usable height levels, 12 to 16 studs apart (one stair flight). High ground should have 1 obvious way up and 1 fast way down. Height advantage needs counter-routes within 6 s.
8. **Rhythm.** Alternate tight (8 to 12 wide) and open (40+ wide) spaces. Three beats of the same width in a row reads as monotone.
9. **Density of decisions.** One meaningful choice (left/right, climb/stay, fight/avoid) every 10 to 15 s. More is noise; fewer is a corridor.
10. **Scale for groups.** Multiply path width by expected crowd: 10 studs for 2 players, 20 for a server of 12 moving together.

## Steps
1. Write the route as a list: spawn, beats, goal, with target seconds for each leg.
2. Convert seconds to studs at 16 studs/s and draw a top-down graph (nodes = spaces, edges = paths).
3. Check each rule above on the graph before placing a part.
4. Block out ([[Guide - Blockout to art pass process]]) and time real runs.

## Pitfalls
- Designing from top-down only. The player sees from 5 studs up; a landmark hidden by a 12-stud wall does not exist.
- Symmetry with no landmarks: players cannot tell which side they are on. Add one asymmetric feature per side.
- Speed boosts and gamepasses change every distance. Re-check gaps and travel times at the fastest purchasable WalkSpeed.
- Mobile thumbstick players cut corners badly; keep required turns wider than 8 studs.

## Verify in Studio
Not playtested. Time each leg with a stopwatch, record where testers hesitate longer than 3 s, and confirm landmark visibility from character eye height with the default camera.

Related: [[Reference - Scale and metrics in studs]], Guide - Guiding the player without UI (planned), [[World building basics]], [[Workflow - Map blockout]]
