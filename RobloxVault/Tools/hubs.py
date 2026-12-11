#!/usr/bin/env python3
"""Topic hubs: one hub note per discipline that links every note of that discipline, grouped by kind.
Usage: python3 Tools/hubs.py            (rewrites Knowledge/Hubs/Hub - *.md and Knowledge/Hubs/Hubs Index.md)
Also imported by Tools/brain.py and Tools/find.py for the note scan and the grouping rules."""
import os, re, sys, json
V = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP = {".obsidian", ".git", ".claude", "_template", "node_modules", "__pycache__"}

# slug: (hub title, colour, brain centre x,y, regions, one-line scope, start-here lines)
GROUPS = {
 "luau":      ("Luau", "#d9ccff", (20, 40), {"luau"}, "The language and scripting craft: types, modules, tasks, events, memory, performance.",
               ["Skill: `/make` routes script work through `gameplay-build`.", "Tests off-engine: `python3 Tools/lua_test.py <dir>` (plain Lua, not Luau)."]),
 "gameplay":  ("Gameplay", "#7c5cff", (27, 25), {"gameplay"}, "Systems, networking, data, combat, NPCs, economy code.",
               ["Skill: `gameplay-build`.", "Read [[Secure remotes checklist]] and [[DataStore safety checklist]] before any remote or save code."]),
 "animation": ("Animation", "#36d6ff", (37, 50), {"animation"}, "Rigs, clips, timing, blending, procedural motion, cutscenes.",
               ["Skill: `animate`.", "Tool: `python3 Tools/anim_pose.py <clip.json> <outdir>` ([[Workflow - R15 pose animation]])."]),
 "blender":   ("Blender", "#ff6ad5", (55, 46), {"blender", "3d"}, "Modelling, UVs, rigs, export, import, budgets, voxel and procedural meshes.",
               ["Skill: `model-3d`.", "Tools: `Tools/voxel_forge.py` ([[Workflow - Voxel forge]]), `Tools/shard_creature.py`, `Tools/mesh_audit.py`."]),
 "audio":     ("Audio", "#4dc3ff", (86, 29), {"audio"}, "Sound instances, mixing, music systems, synthesis recipes.",
               ["Skill: `audio-build`.", "Tools: `Tools/audio_synth.py`, `Tools/audio_check.py` ([[Workflow - Audio synthesis]])."]),
 "vfx":       ("VFX", "#c77dff", (58, 27), {"vfx", "lighting"}, "Particles, beams, trails, camera feel, lighting and post effects.",
               ["Skill: `vfx-build`.", "Tool: `python3 Tools/vfx_check.py` ([[Workflow - VFX preset check]])."]),
 "world":     ("World Building", "#ff7a59", (42, 13), {"world"}, "Scale, level design, terrain, biomes, map generators, performance.",
               ["Skill: `world-build`.", "Tools: `Tools/runway_map.py` ([[Workflow - Runway biome map]]), `Tools/map_blockout.py` ([[Workflow - Map blockout]])."]),
 "ui":        ("UI", "#5b8cff", (71, 52), {"ui"}, "Layout, input, motion, screens, styles, accessibility.",
               ["Skill: `ui-build`.", "Tools: `Tools/ui_build.py` ([[Workflow - UI build]]), `Tools/ui_check.py` ([[Workflow - UI spec check]])."]),
 "studio":    ("Studio", "#5fffd0", (72, 17), {"studio"}, "Studio, MCP, external tooling, testing, profiling, publishing.",
               ["Run `python3 Tools/doctor.py` first: it says which tools exist on this machine ([[Tool Compatibility]])."]),
 "design":    ("Design", "#ffd166", (12, 29), {"design"}, "Core loops, progression, economy maths, monetisation, live operations, genre templates.",
               ["Use with `/make` for full experiences; pair with the Gameplay hub for the code."]),
 "styles":    ("Styles", "#ff9de2", (46, 34), {"styles"}, "Decoded visual styles and their rules.", ["Skill: `style-research`. Template: [[Style Profile Template]]."]),
 "memory":    ("Memory", "#e04dff", (89, 44), {"references"}, "Reference intake, research logs, sources, lessons.", ["Add lessons with `python3 Tools/learn.py add ...`."]),
 "process":   ("Process", "#ff7a45", (86, 8), {"process", "benchmarks"}, "The make loop, startup check, benchmarks.", ["Entry points: `/make`, `/research`, `/learn`, `/benchmark`."]),
 "core":      ("Core", "#f2efff", (67, -3), set(), "Home, tools, projects.", []),
}
TYPE2GROUP = {"ledger": "memory", "sources": "memory", "log": "memory", "research": "memory"}
DIRREGION = {"Knowledge/Animation": "animation", "Knowledge/VFX": "vfx", "Knowledge/UI": "ui", "Knowledge/3D": "3d", "Knowledge/Audio": "audio", "Knowledge/World": "world",
             "Knowledge/Gameplay": "gameplay", "Knowledge/Luau": "luau", "Knowledge/Blender": "blender", "Knowledge/Lighting": "lighting", "Knowledge/Studio": "studio", "Knowledge/Design": "design"}
REGION2GROUP = {r: g for g, v in GROUPS.items() for r in v[3]}
KIND_ORDER = ["workflow", "reference", "guide", "pattern", "recipe", "technique", "checklist", "pitfalls", "pipeline", "style", "example", "index", "other"]
KIND_TITLE = {"workflow": "Workflows (tools that run)", "reference": "References", "guide": "Guides", "pattern": "Patterns (code)", "recipe": "Recipes", "technique": "Techniques",
              "checklist": "Checklists", "pitfalls": "Pitfalls", "pipeline": "Pipelines", "style": "Styles", "example": "Examples (with evidence)", "index": "Indexes", "other": "Other"}

def fm_get(fm, k):
    m = re.search(rf"^{k}:\s*(.+)$", fm, re.M)
    return m.group(1).strip().strip('"') if m else ""

def scan():
    """stem -> dict(path, rel, region, type, status, group, links, title, use, tags, text)"""
    notes = {}
    for root, dirs, files in os.walk(V):
        dirs[:] = [d for d in dirs if d not in SKIP]
        for f in sorted(files):
            if not f.endswith(".md") or f == "CLAUDE.md": continue
            p = os.path.join(root, f); t = open(p, encoding="utf-8").read(); stem = f[:-3]
            m = re.match(r"^---\n(.*?)\n---\n", t, re.S); fm = m.group(1) if m else ""
            rel = os.path.relpath(p, V); region, typ = fm_get(fm, "region"), fm_get(fm, "type").lower()
            if not region: region = DIRREGION.get(os.path.dirname(rel), "core")
            group = TYPE2GROUP.get(typ) or REGION2GROUP.get(region, "core")
            if typ == "hub": group = REGION2GROUP.get(region, group)
            body = re.sub(r"```.*?```", "", t, flags=re.S)
            links = {os.path.basename(x.strip()) for x in re.findall(r"\[\[([^\]|#]+)", body)}
            use = re.search(r"\*\*Use when:\*\*\s*(.+)", t)
            if use: use = re.match(r"(.*)", re.sub(r"\[\[([^\]|]+)(?:\|[^\]]*)?\]\]", r"\1", use.group(1)))
            notes[stem] = {"path": p, "rel": rel, "region": region, "type": typ, "status": fm_get(fm, "status") or fm_get(fm, "evidence"), "group": group, "links": links,
                           "title": stem, "use": use.group(1).strip() if use else "", "tags": fm_get(fm, "tags"), "text": t}
    return notes

def kind_of(stem, typ):
    s = stem.lower()
    for k in ("workflow", "reference", "guide", "pattern", "recipe", "technique", "checklist", "pitfalls", "pipeline", "style", "example"):
        if s.startswith(k + " ") or s.startswith(k + "s ") or typ == k: return k
    if s.endswith("reference"): return "reference"
    if s.endswith("checklist"): return "checklist"
    if typ in ("index",): return "index"
    return "other"

def main():
    notes = scan(); out = os.path.join(V, "Knowledge", "Hubs"); os.makedirs(out, exist_ok=True)
    counts = {}
    for g, (title, col, _, regions, scope, start) in GROUPS.items():
        if g == "core": continue
        hub = f"Hub - {title}"
        members = sorted(s for s, n in notes.items() if n["group"] == g and n["type"] != "hub")
        counts[title] = len(members)
        by = {}
        for s in members: by.setdefault(kind_of(s, notes[s]["type"]), []).append(s)
        L = ["---", f"title: {hub}", "type: hub", f"region: {sorted(regions)[0]}", "status: generated", "verified: 2026-12-11", f"tags: [hub, {g}]", "---", f"# {hub}", "",
             f"{scope} **{len(members)} notes.** Written by `Tools/hubs.py`; do not edit by hand.", ""]
        if start: L += ["## Start here"] + [f"- {x}" for x in start] + [f"- Search: `python3 Tools/find.py \"<words>\" --hub {g}`", ""]
        for k in KIND_ORDER:
            if k not in by: continue
            L.append(f"## {KIND_TITLE[k]}")
            for s in by[k]:
                n = notes[s]; tail = f" - {n['use']}" if n["use"] else ""
                st = f" `{n['status']}`" if n["status"] and k not in ("workflow", "example") else ""
                L.append(f"- [[{s}]]{st}{tail[:150]}")
            L.append("")
        L.append("Back to [[Hubs Index]] and [[Home]].")
        open(os.path.join(out, hub + ".md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    L = ["---", "title: Hubs Index", "type: index", "region: core", "status: generated", "verified: 2026-12-11", "tags: [index]", "---", "# Hubs Index", "",
         "One hub per discipline. Each hub lists every note of that discipline. Written by `Tools/hubs.py`.", "", "| Hub | Notes | Scope |", "|---|---|---|"]
    for g, (title, col, _, regions, scope, start) in GROUPS.items():
        if g != "core": L.append(f"| [[Hub - {title}]] | {counts[title]} | {scope} |")
    L += ["", "Backlog of unwritten topics: [[Planned notes]].", "", "Find a note by words: `python3 Tools/find.py \"camera shake\"`.", "", "Back to [[Home]]."]
    open(os.path.join(out, "Hubs Index.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print(json.dumps({"hubs": counts, "total_notes": len(notes)}))

if __name__ == "__main__": main()
