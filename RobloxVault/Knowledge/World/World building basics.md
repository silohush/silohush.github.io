---
title: World building basics
type: guide
region: world
status: assumption
verified: 2026-12-11
tags: [maps, blockout, level-design, brain/parietal]
---
# World building basics

Method, with numbers marked (assumption) until measured with the real character.

1. **Route first.** Define spawn, goal, and two or three landmarks on the route. `Tools/map_blockout.py` verifies reachability and spacing.
2. **Blockout before art.** Grey Parts at real scale. Passage width at least 8 studs for the default character (assumption: the avatar is about 2 wide and 5 tall).
3. **Sightlines.** From each landmark the next one should be visible or hinted (light, sound, silhouette).
4. **Rhythm.** Alternate tight and open spaces. Put a rest area after each encounter.
5. **Kits.** One kit per biome with 5 to 10 modules on a fixed grid (4 studs). Reuse pivots at the base corner.
6. **Then dress.** Terrain, foliage, lighting, audio, last.
7. **Verify** from player eye level, mobile performance, camera clearance, collision. Studio is required for these.

Related: [[Workflow - Map blockout]], [[Style - Voxel snow biome]].
