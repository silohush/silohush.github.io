---
name: startup-check
description: Check what this machine can use (Claude Code skills, Blender, Roblox Studio and its MCP connection, ffmpeg and Python tools) and record it. Use at the start of a session or when a tool seems missing.
argument-hint: ""
---
# startup-check

1. `python3 Tools/doctor.py --write` updates `Knowledge/Tool Compatibility.md`.
2. If Studio is present: confirm the official Studio MCP connection with a small reversible operation (create then delete a Part named `__vault_probe`). Setup steps come from the current Roblox Creator Hub documentation, not memory.
3. If Blender is present, record `blender --version` and run `Tools/blender/export_roblox_fbx.py` on a tiny scene.
4. Report each missing tool and which workflows stay unverified because of it. Details: `Knowledge/Process/Process - Startup check.md`.
