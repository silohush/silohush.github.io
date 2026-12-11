---
title: Research Log
type: log
region: process
status: living
verified: 2026-12-11
tags: [research, brain/temporal]
---
# Research Log

Newest first. Each entry: decision, method, evidence, status. See [[Research - Initial cross-discipline pass]].

| Date | Question | Decision | Evidence | Status |
|---|---|---|---|---|
| 2026-12-11 | Can mesh budgets be verified without Blender? | Yes for geometry: generate or read GLB, audit in Python. Studio import remains unverified. | `Examples/Mesh/*.audit.json` | partial |
| 2026-12-11 | Can foot slide be caught automatically? | Yes on keyframe data: planted foot speed against root speed. | `Examples/Animation/*.evidence.json` | verified on synthetic clips |
| 2026-12-11 | Can Luau logic be tested here? | Only as Lua 5.x via lupa, with services injected. | `Examples/Gameplay/evidence.json` | partial |
| 2026-12-11 | Blender manual fetch | HTTP 403. Needs another route (local manual source or a machine with Blender). | [[Sources]] | blocked |
| 2026-12-11 | Official texture size limit | Roblox pages disagree: 4096 vs 1024. Test in Studio. | [[Roblox mesh, rig and texture limits - reference]] | open |
