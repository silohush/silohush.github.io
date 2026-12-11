---
name: world-build
description: Plan and verify maps and levels: routes, encounters, landmarks, blockout, then dressing. Use when a brief needs an environment.
argument-hint: ""
---
# world-build
Read `Knowledge/World/World building basics.md` and `Knowledge/Workflows/Workflow - Map blockout.md`.
- Route first, blockout second, art last. `Tools/map_blockout.py` verifies reachability and passage width; add gates and loops in the layout when the brief needs them.
- Review from player eye level and an overview; check spawn, collision, camera clearance, streaming and mobile performance in Studio when available.
- Lane or runway maps: `Tools/runway_map.py` (`Knowledge/Workflows/Workflow - Runway biome map.md`), props from `Tools/voxel_forge.py`.
