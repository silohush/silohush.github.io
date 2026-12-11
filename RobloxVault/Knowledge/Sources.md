---
title: Sources
type: sources
region: process
status: living
verified: 2026-12-11
tags: [sources, provenance, brain/temporal]
---
# Sources

Records of what was read and how it was used. Dates are when the page was read. Claims in notes say `docs-read`, `observed` (we ran it) or `assumption`.

| Source | Used for | Read |
|---|---|---|
| create.roblox.com/docs/art/modeling/specifications | 20,000 triangle limit, 4 influences, frozen transforms | 2026-12-11 |
| create.roblox.com/docs/art/modeling/texture-specifications | texture formats, UV rules, conflicting max sizes | 2026-12-11 |
| create.roblox.com/docs/art/modeling/surface-appearance | PBR map set and formats | 2026-12-11 |
| create.roblox.com/docs/art/modeling/export-requirements | FBX settings | 2026-12-11 |
| create.roblox.com/docs/avatar/character-bodies/specifications | avatar triangle budgets | 2026-12-11 |
| Roblox ParticleEmitter, Beam, Trail, TweenInfo, AnimationTrack, Animation Editor, UI class pages | see [[00 VFX Index]], [[AnimationTrack and Animator - reference]], [[UI styling classes - reference]] | earlier in this build |
| docs.blender.org manual | refused automated fetch (HTTP 403) on 2026-12-11. Blender facts here are from memory: **recheck** | not read |
| User-supplied reference images and clips | style and pattern notes in [[Intake log - batch 1]], [[Intake log - batch 2]], [[Intake log - batch 3]] | 2026-12 |

## Provenance and reuse
Third-party files added to the vault need a row here with owner, license and allowed use. None have been added. The user's references are inputs to jobs; the vault stores observations about them, not copies.

One third-party data file is stored: `Tools/data/roblox_api.json`, a compacted copy of Roblox's `Full-API-Dump.json` for Studio 0.750.0.7502041 (build version-1c723b482cbb4ba4), downloaded from setup.rbxcdn.com on 2026-12-11. Owner: Roblox. It holds API names, types, defaults and tags, and is used only by `Tools/api.py` on this machine. Refresh with `python3 Tools/api.py update`.
