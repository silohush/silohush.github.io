#!/usr/bin/env python3
"""Startup check: what can this machine actually use? Writes Knowledge/Tool Compatibility.md.
Usage: python3 Tools/doctor.py [--write]
Every probe is read-only and reversible. Missing tools are recorded, never faked."""
import json, os, shutil, subprocess, sys, datetime, platform
VAULT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def run(cmd, timeout=15):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return (r.stdout + r.stderr).strip().splitlines()[:1] or [""]
    except Exception as e:
        return [f"error: {e.__class__.__name__}"]

def probe_bin(name, ver_args=("--version",), alts=()):
    for n in (name, *alts):
        p = shutil.which(n)
        if p:
            return {"found": True, "path": p, "version": run([p, *ver_args])[0]}
    return {"found": False}

def studio_paths():
    cands = [
        "/Applications/RobloxStudio.app",
        os.path.expandvars(r"%LOCALAPPDATA%\Roblox\Versions"),
        os.path.expanduser("~/.var/app/org.vinegarhq.Vinegar"),
    ]
    return [c for c in cands if os.path.exists(c)]

def pymod(name):
    try:
        m = __import__(name)
        return {"found": True, "version": getattr(m, "__version__", getattr(m, "LUA_VERSION", "?"))}
    except Exception:
        return {"found": False}

def main():
    out = {
        "date": datetime.date.today().isoformat(),
        "platform": platform.platform(),
        "claude_code": probe_bin("claude"),
        "blender": probe_bin("blender", ("--version",), ("Blender",)),
        "roblox_studio": {"found": bool(studio_paths()), "paths": studio_paths()},
        "ffmpeg": probe_bin("ffmpeg", ("-version",)),
        "sox": probe_bin("sox"),
        "node": probe_bin("node"),
        "python": {"found": True, "version": platform.python_version()},
        "luau": probe_bin("luau", ("--version",), ("luau-analyze",)),
        "stylua": probe_bin("stylua"),
        "selene": probe_bin("selene"),
        "py_numpy": pymod("numpy"), "py_matplotlib": pymod("matplotlib"),
        "py_PIL": pymod("PIL"), "py_lupa": pymod("lupa"),
    }
    mcp = {"found": False, "note": "claude CLI missing"}
    if out["claude_code"]["found"]:
        lines = subprocess.run(["claude", "mcp", "list"], capture_output=True, text=True, timeout=30).stdout.lower() if True else ""
        mcp = {"found": "roblox" in lines, "note": "name match in `claude mcp list`; connection still needs a live read-only Studio call"}
    out["studio_mcp_configured"] = mcp
    out["capabilities"] = {
        "audio_synthesis_and_checks": out["py_numpy"]["found"] and out["ffmpeg"]["found"],
        "mesh_generation_and_audit": out["py_numpy"]["found"],
        "lua_logic_tests (Lua 5.x, not Luau)": out["py_lupa"]["found"],
        "blender_render_and_export": out["blender"]["found"],
        "studio_import_and_playtest": out["roblox_studio"]["found"] and mcp["found"],
        "luau_typecheck": out["luau"]["found"],
    }
    print(json.dumps(out, indent=2))
    if "--write" in sys.argv:
        rows = "\n".join(f"| {k} | {'yes' if v else '**no**'} |" for k, v in out["capabilities"].items())
        tools = "\n".join(f"| {k} | {'yes' if isinstance(v, dict) and v.get('found') else '**no**'} | {(v.get('version') or v.get('path') or '') if isinstance(v, dict) else ''} |" for k, v in out.items() if isinstance(v, dict) and k not in ("capabilities",))
        md = f"""---
title: Tool Compatibility
type: compatibility
region: tools
status: measured
verified: {out['date']}
---
# Tool Compatibility (measured {out['date']})

Produced by `Tools/doctor.py --write`. Platform: {out['platform']}.

## What this machine can do
| Capability | Available |
|---|---|
{rows}

## Probes
| Tool | Found | Version or path |
|---|---|---|
{tools}

## Rules
- A capability marked **no** means workflows that need it are *authored but unverified* here. Rerun on the machine that has Blender and Studio.
- Studio verification needs the official Studio MCP connection plus a small reversible call (create then delete a Part). That call has not run unless a project report says so.
- Setup: see [[Process - Startup check]].
"""
        open(os.path.join(VAULT, "Knowledge", "Tool Compatibility.md"), "w").write(md)

if __name__ == "__main__":
    main()
