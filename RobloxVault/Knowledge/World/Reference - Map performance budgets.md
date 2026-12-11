---
title: Reference - Map performance budgets
type: reference
region: world
status: docs-read
verified: 2026-12-11
sources: [Tools/data/roblox_api.json (Studio 0.750 API dump), https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/performance-optimization/improve.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/performance-optimization/identify.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/performance-optimization/design.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/performance-optimization/microprofiler/index.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/performance-optimization/scene-analysis.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Stats.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/art/modeling/specifications.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/parts/solid-modeling.md]
tags: [performance, budgets, mobile, drawcalls, profiling, brain/world]
---
# Reference - Map performance budgets

**Use when:** setting limits for a map generator or art pass, and measuring whether a built map is inside them.

## Key facts
From the docs:
- Default client frame cap 60 FPS: 16.67 ms per frame for everything.
- Draw calls matter more than triangles. Identical meshes with identical materials or textures batch into one draw call (instancing). Decals, textures and particles do not batch well.
- The docs' worked example of a device limit: under 1,000 draw calls and 1,000,000 triangles for a baseline device. It is an example of how to find a limit, not a platform rule.
- Shadows degrade with the quality level and switch off below level 4. Lowest quality still draws at least 500 studs.
- One mesh may not exceed 20,000 triangles; a solid-modelling result above 20,000 is simplified to 20,000.
- `RenderFidelity.Automatic`: highest under 250 studs, medium 250 to 500, lowest beyond.
- Partial transparency near other transparent objects causes overdraw; prefer 0 or 1.
- Collision: `PreciseConvexDecomposition` is the most expensive fidelity; use `Box` for small anchored props, `Hull` for medium. Collision geometry uses memory even when `CanCollide` is false unless fidelity is Box or Hull.
- Anchor everything that does not need physics. Too many parts in one Model can cause more frequent cluster rebuilds when any part changes.
- Studio numbers are skewed (it runs client and server); measure on a real device.

## Values
Budgets for what is in view at once, labelled (starting value). The vault has not measured them; replace with numbers from a baseline device.

| Item | Low-end phone | Desktop |
|---|---|---|
| Scene draw calls (`Stats.SceneDrawcallCount`) | 300 to 500 | 1,000 to 2,000 |
| Scene triangles (`Stats.SceneTriangleCount`) | 150k to 300k | 1M to 2M |
| Parts in the whole map (anchored, streaming on) | 15k to 30k | 50k to 100k |
| Parts within 250 studs of the player | 3k to 5k | 10k to 20k |
| Unique meshes in a zone | 30 to 50 | 100 to 200 |
| Unions (PartOperation) in a zone | under 50; convert repeats to MeshParts | under 300 |
| Dynamic lights in view | 6 to 10, shadows on 0 to 2 | 20 to 40, shadows on 4 to 8 |
| Light range | 16 to 24 studs | up to 40 |
| Semi-transparent surfaces overlapping in view | 2 layers | 4 layers |
| Physics-simulated (unanchored, awake) parts | under 100 | under 500 |
| ParticleEmitters active in view | 10 to 20 | 40 to 60 |
| Client memory (`Stats:GetTotalMemoryUsageMb()`) | under 1,000 to 1,300 MB | under 3,000 MB |
| Frame time | 33 ms (30 FPS) worst case | 16.7 ms |

Generator rule of thumb: the runway generator's 6,000-part cap for a 640-stud map sits inside the phone row.

## How to measure
| Tool | Shortcut | Shows |
|---|---|---|
| Debug stats summary | Shift+F5 in the client (Shift+Ctrl+F5 in Studio) | FPS, frame time |
| Render stats | Shift+F2 (Shift+Ctrl+F2 in Studio) | draw calls, triangles ("Draw (scene)") |
| Network stats | Shift+F3, then Shift+1 cycles panels | ping, streaming panel |
| Developer Console | F9 | memory by category, server stats, script performance |
| MicroProfiler | Ctrl+F6 (the tools table lists Ctrl+Alt+F6; docs disagree) | per-frame task timings; Ctrl+P pauses; works against phones through the web UI |
| Performance stats bar | Ctrl+Alt+F7 | memory, CPU, GPU, network |
| Scene Analysis | Studio: Window, Performance Summary, Scene Analysis (during a play session) | which instances own triangles and memory |

```lua
-- LocalScript in StarterPlayerScripts: log scene cost every 5 s while testing
local Stats = game:GetService("Stats")
local RunService = game:GetService("RunService")
if RunService:IsStudio() then
	task.spawn(function()
		while true do
			print(string.format("draw %d  tris %d  shadowDraw %d  frame %.1f ms  mem %.0f MB  moving %d",
				Stats.SceneDrawcallCount, Stats.SceneTriangleCount, Stats.ShadowsDrawcallCount,
				Stats.FrameTime * 1000, Stats:GetTotalMemoryUsageMb(), Stats.MovingPrimitivesCount))
			task.wait(5)
		end
	end)
end
```
Remove the `IsStudio` guard to log on a device through the F9 console.

## Pitfalls
- Counting parts alone misleads: 5,000 identical blocks can be cheaper than 300 unique meshes with textures.
- Batching needs the same mesh plus the same SurfaceAppearance or texture, or the same `Material` when untextured (docs). Whether colour-only differences split batches is not stated; treat material variety as the cost and colour variety as free (recall).
- Turning off `CastShadow` on large parts creates light leaks; restrict it to small and distant parts.
- A fine blockout converted 1:1 into detailed modules multiplies part count by the parts per module.
- Budgets apply to the worst view (highest point, looking across the map), not the average.
- Do not branch visuals on the player's saved quality level; the docs warn this fights the engine's own scaling.

## Verify in Studio
None of the budget numbers are measured. First project to use them: record draw calls, triangles, frame time and memory on one named phone in the densest view and write the real limits back here.

Related: [[Reference - StreamingEnabled for map builders]], [[Reference - Part properties for building]], [[Particle performance rules]], [[Roblox mesh, rig and texture limits - reference]], Checklist - Map QA (planned)
