---
title: "2026-12-11-vault-bootstrap verification"
type: project
region: projects
tags: [brain/core]
---
# Verification report

| Check | Result | Evidence |
|---|---|---|
| File inspection | ran (turnaround and map overview PNGs viewed) | `Examples/` |
| Static or syntax check | Python ran; Luau files NOT checked (no Luau analyzer) | `Tools/` |
| Import into target tool | **not run** (no Studio, no Blender on this machine) | [[Tool Compatibility]] |
| Playback or playtest | **not run**; audio not listened to | evidence JSON `listened: false` |
| Quality grade (rubric) | not run; no scored benchmark | [[Benchmark Summary]] |
| Tool versions | Python 3.13, numpy, matplotlib, Pillow, lupa (Lua 5.5), ffmpeg 6.1.1, Claude Code 2.1.345 | [[Tool Compatibility]] |
| Logic tests | 17 passed under Lua 5.x | `Examples/Gameplay/evidence.json` |
