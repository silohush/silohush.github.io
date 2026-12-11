---
title: Example - Blockout maps
type: example
region: world
status: checked off-engine
verified: 2026-12-11
tags: [brain/parietal]
---
# Example - Blockout maps

Produced by [[Workflow - Map blockout]]. Each folder has `layout.json`, `overview.png`, `build_blockout.luau`.

| Map | Route | Result |
|---|---|---|
| `procedural_cave` seed 4 | 412 studs | passes after one carve repair |
| `crypt` (dungeon) seed 9 | 480 studs | passes after one carve repair |
| `arena` seed 2 | 228 studs | passes after one carve repair |

Not tested in Studio. The first version of the clearance check always failed because the shortest route hugs walls: see [[Lessons]].
