---
title: Tool Compatibility
type: compatibility
region: tools
status: measured
verified: 2026-12-11
tags: [brain/core]
---
# Tool Compatibility (measured 2026-12-11)

Produced by `Tools/doctor.py --write`. Platform: Linux-6.18.44-fc-v1523-x86_64-with-glibc2.39.

## What this machine can do
| Capability | Available |
|---|---|
| audio_synthesis_and_checks | yes |
| mesh_generation_and_audit | yes |
| lua_logic_tests (Lua 5.x, not Luau) | yes |
| blender_render_and_export | **no** |
| studio_import_and_playtest | **no** |
| luau_typecheck | **no** |

## Probes
| Tool | Found | Version or path |
|---|---|---|
| claude_code | yes | 2.1.345 (Claude Code) |
| blender | **no** |  |
| roblox_studio | **no** |  |
| ffmpeg | yes | ffmpeg version 6.1.1-3ubuntu5 Copyright (c) 2000-2023 the FFmpeg developers |
| sox | **no** |  |
| node | yes | v22.23.5 |
| python | yes | 3.13.18 |
| luau | **no** |  |
| stylua | **no** |  |
| selene | **no** |  |
| py_numpy | yes | 2.5.3 |
| py_matplotlib | yes | 3.11.2 |
| py_PIL | yes | 13.0.0 |
| py_lupa | yes | 2.8 |
| studio_mcp_configured | **no** |  |

## Rules
- A capability marked **no** means workflows that need it are *authored but unverified* here. Rerun on the machine that has Blender and Studio.
- Studio verification needs the official Studio MCP connection plus a small reversible call (create then delete a Part). That call has not run unless a project report says so.
- Setup: see [[Process - Startup check]].
