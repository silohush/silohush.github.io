---
title: Capability Index
type: index
region: process
status: living
verified: 2026-12-11
tags: [index, capabilities, brain/process]
---
# Capability Index

Status words: **verified** = run with evidence on this machine; **checked off-engine** = automated checks ran but the target tool did not; **authored** = written, not run; **gap** = not built. Nothing here has been imported into Studio or playtested.

| Workflow | Produces | Needs | Run | Verification | Examples |
|---|---|---|---|---|---|
| [[Workflow - Audio synthesis]] | WAV sets, loops | Python, numpy, ffmpeg | `Tools/audio_synth.py`, `Tools/audio_check.py` | checked off-engine (not listened) | `Examples/Audio/` |
| [[Workflow - Procedural mesh and audit]] | GLB, OBJ, turnaround, audit | Python, numpy, matplotlib | `Tools/shard_creature.py`, `Tools/mesh_audit.py` | checked off-engine (not imported) | `Examples/Mesh/` |
| [[Workflow - Blender export]] | FBX | Blender | `Tools/blender/export_roblox_fbx.py` | authored | none |
| [[Workflow - Animation playback checks]] | clip JSON, reports | Python | `Tools/anim_check.py` | checked on synthetic clips | `Examples/Animation/` |
| [[Workflow - UI spec check]] | wireframes, reports | Python, Pillow | `Tools/ui_check.py` | checked on wireframes | `Examples/UI/gamepad_inventory/` |
| [[Workflow - VFX preset check]] | preset, Luau | Python | `Tools/vfx_check.py` | checked off-engine; Luau authored | `Examples/VFX/` |
| [[Workflow - Map blockout]] | layout, overview, Luau | Python, numpy, matplotlib | `Tools/map_blockout.py` | checked off-engine; Luau authored | `Examples/Map/` |
| [[Workflow - Gameplay logic tests]] | tested modules | Python, lupa | `Tools/lua_test.py` | 17 tests pass on Lua 5.x | `Examples/Gameplay/` |
| [[Workflow - Voxel forge]] | voxel creatures and props: GLB, Luau, render | Python, numpy, Pillow | `Tools/voxel_forge.py` | checked off-engine | `Examples/Voxel/` |
| [[Workflow - Runway biome map]] | themed lane map, Luau builder | Python, numpy, matplotlib | `Tools/runway_map.py` | checked off-engine; Luau authored | `Examples/Runway/` |
| [[Workflow - Polearm forge]] | spear and polearm set, GLB per weapon | Python, numpy, matplotlib | `Tools/polearm_forge.py` | mesh_audit pass; not imported | `Examples/Mesh/polearms/` |
| [[Workflow - UI build]] | ScreenGui Luau, styled mocks | Python, Pillow | `Tools/ui_build.py` | checked on mocks; Luau authored | `Examples/UI/star_shop/` |
| [[Workflow - R15 pose animation]] | KeyframeSequence Luau, pose sheet | Python, numpy, Pillow | `Tools/anim_pose.py` | checked off-engine; Luau authored | `Examples/Animation/r15/` |
| [[Workflow - API lookup and Luau name check]] | offline Roblox API lookup (types, defaults, deprecations); name check of Luau | Python | `Tools/api.py` | implemented; names only | `Tools/data/roblox_api.json` |
| [[Workflow - Vault operations]] | jobs, lessons, benchmarks | Python | `Tools/new_project.py`, `Tools/learn.py`, `Tools/benchmark.py` | run | `Projects/_template/` |

## Whole production stack, early view
| Area | State |
|---|---|
| Hard-surface, organic, sculpted modelling in Blender | gap |
| Rigging in Blender (humanoid, quadruped, serpent) | gap (documented limits only) |
| KeyframeSequence authoring for R15 | implemented, unverified ([[Workflow - R15 pose animation]]); Blender import still a gap |
| Face and avatar accessories | gap |
| HUD, shop, menu Luau generation | implemented, unverified in Studio ([[Workflow - UI build]]) |
| Music | gap |
| Lighting, terrain, foliage | gap |
| Full playable experience, onboarding, multiplayer | gap |
| Studio import, playtest, MCP loop | gap (blocks everything above) |
| Benchmarks | scaffolded, no scored runs ([[Benchmark Summary]]) |

Priorities: see [[Research - Initial cross-discipline pass]].
