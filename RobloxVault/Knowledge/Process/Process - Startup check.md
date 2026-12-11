---
title: Process - Startup check
type: process
region: process
status: implemented
verified: 2026-12-11
tags: [setup, doctor, brain/frontal]
---
# Process - Startup check

1. Run `python3 Tools/doctor.py --write`. It records Claude Code, Blender and version, Roblox Studio, ffmpeg, sox, node, Python modules, Lua runtime and whether a Roblox MCP server is configured.
2. Read [[Tool Compatibility]]. Each capability marked **no** means workflows that need it are authored but unverified here.
3. Studio MCP check (needs Studio): list tools, then perform a small reversible operation, for example create a Part named `__vault_probe` in Workspace, read it back, delete it. Record the date and result in the project's `verification.md`. This has NOT been done on the machine that built this vault.
4. Setup instructions come from official docs: Roblox Creator Hub for Studio and its MCP integration, Blender manual for installation. Do not rely on memory for steps; read the current page.
5. Everything generated stays local. Uploads, publishing and credentials require the owner's explicit instruction.
