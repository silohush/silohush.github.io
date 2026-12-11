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
