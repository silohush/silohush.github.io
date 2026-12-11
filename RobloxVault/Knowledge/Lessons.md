---
title: Lessons
type: ledger
region: process
status: living
tags: [brain/temporal]
---
# Lessons

Each row: cause class -> smallest durable fix. `open` = not yet confirmed on a different task.

| # | Date | Class | Workflow | Lesson | Fix | Run | Status |
|---|---|---|---|---|---|---|---|
| 1 | 2026-12-11 | preventable_defect | [[Workflow - Procedural mesh and audit]] | Paws extended 0.05 stud below the ground plane; the visual turnaround looked fine. | `feet_on_ground_origin` check in `Tools/mesh_audit.py` | build session | verified: serpent archetype passes the same check |
| 2 | 2026-12-11 | preventable_defect | [[Workflow - VFX preset check]] | Pale core colors vanished on a light snow background. | contrast check against four backgrounds in `Tools/vfx_check.py` | build session | verified: rain preset caught and fixed by the same check |
| 3 | 2026-12-11 | preventable_defect | [[Workflow - Map blockout]] | Shortest path always hugs corners, so a clearance check on it always failed. | clearance-weighted route plus carve and recheck | build session | verified: cave, dungeon and arena pass |
| 4 | 2026-12-11 | tool_change | [[Workflow - Gameplay logic tests]] | Luau `+=` is a syntax error in the Lua runner. | keep tested logic in portable syntax | build session | open |
| 5 | 2026-12-11 | preventable_defect | [[Workflow - Voxel forge]] | Thin diagonal capsule tips left floating voxels; a strap added as a box stuck out as a slab. | island removal with a count; `op: recolor` for markings | batch 4 | verified: props and ram pass `single_piece` |
| 6 | 2026-12-11 | preventable_defect | [[Workflow - UI build]] | Price buttons were 28 to 31 px tall on phone; the tag red failed contrast. | touch and contrast checks run inside `ui_build.py`; cards are the targets | batch 4 | open |
| 7 | 2026-12-11 | missing_knowledge | [[Workflow - R15 pose animation]] | Rotation signs were backwards (Roblox forward is -Z) and crouches floated. Only the pose sheet showed it. | sign convention in the tool and note; root fit repair; feet checks | batch 4 | open (needs a Studio run) |
