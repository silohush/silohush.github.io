---
name: vfx-build
description: Design staged Roblox VFX (abilities, impacts, weather, auras) with quality tiers and budgets. Use when a brief needs particles, beams, trails or lighting effects.
argument-hint: ""
---
# vfx-build
Read `Knowledge/VFX/00 VFX Index.md`, `Knowledge/VFX/Particle performance rules.md` and `Knowledge/Workflows/Workflow - VFX preset check.md`.
- Break the effect into anticipation, core and cleanup stages with readable silhouette. Write a preset JSON; `Tools/vfx_check.py check` then `luau`.
- Test visibility on light and dark backgrounds, stacking, cleanup, low tier. Profile in Studio when available (not yet done).
- Knowledge first: open `Knowledge/Hubs/Hub - VFX.md`, or run `python3 Tools/find.py "<words from the brief>" --hub vfx`, and read the best matches (their Key facts and Pitfalls) before producing anything.
