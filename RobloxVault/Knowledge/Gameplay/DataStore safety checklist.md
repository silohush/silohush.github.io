---
title: DataStore safety checklist
type: checklist
region: gameplay
status: assumption
verified: 2026-12-11
tags: [datastore, persistence, brain/gameplay]
---
# DataStore safety checklist

- Use `UpdateAsync` for read-modify-write. Return nil to cancel the write.
- Session lock with a job id and a timeout so two servers never write one player.
- Retry with exponential backoff; give up with a reason; never kick a player silently.
- Version every record. Keep migration steps forever. Test a v1 record against current code.
- Autosave on an interval and on `PlayerRemoving`; save and release on `BindToClose`.
- Deep copy defaults. Keep session data out of the replicated tree.

Tested off-engine in `Examples/Gameplay/DataSession/`: see [[Workflow - Gameplay logic tests]]. Roblox-side behaviors (budgets, throttling, `BindToClose` timing) are not verified here.
