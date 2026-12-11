---
title: Reference - Developer Console and performance tools
type: reference
region: studio
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/studio/developer-console.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/studio/optimization/memory-usage.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/studio/optimization/scriptprofiler.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/performance-optimization/microprofiler/index.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/performance-optimization/microprofiler/use-microprofiler.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/performance-optimization/identify.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Stats.yaml, Tools/data/roblox_api.json (Studio 0.750 API dump)]
tags: [performance, profiler, memory, console, stats, brain/studio]
---
# Reference - Developer Console and performance tools

**Use when:** something is slow, memory grows, or you need numbers from a running client or server.

## Key facts
**Opening things**
| Tool | How |
|---|---|
| Developer Console | F9, or type `/console` in chat, or Roblox menu, Settings, Developer Console. Works in Studio tests and in the live game for people with edit access. |
| MicroProfiler | Ctrl+Alt+F6 (Cmd+Option+F6) per most doc pages; the MicroProfiler overview page prints Ctrl+F6. Try both. Pause with Ctrl+P. |
| Performance Stats overlay | Ctrl+Alt+F7 |
| Debug stats | Shift+F5 summary, Shift+F3 network, Shift+F2 render (one page lists them as Shift+Ctrl+F1 to F5) |

**Developer Console tabs**
- Log: client and server output. The server view has a command bar that runs Luau on the live server.
- Memory: usage by category, client or server.
- LuauHeap: heap snapshots; views Graph, Object Tags, Memory Categories, Object Classes, Unique References. Compare two snapshots to find a leak.
- ScriptProfiler: samples Luau at 1 kHz (default) or 10 kHz, for 1, 5 or 10 minutes or manually; views Callgraph and Functions; exports JSON. Sleeping threads are not recorded.
- MicroProfiler: capture frames from the **server** (up to 60 frames, start delay up to 4 s).
- Network: web calls. Server Jobs: step rates such as Heartbeat. Server Stats: average ping.

**Memory categories worth knowing** (under PlaceMemory): `Instances`, `Signals`, `LuaHeap`, `Script`, `PhysicsCollision`, `PhysicsParts`, `GraphicsMeshParts`, `GraphicsParts`, `GraphicsParticles`, `GraphicsTexture`, `GraphicsTextureCharacter`, `GraphicsTerrain`, `Sounds`, `StreamingSounds`, `TerrainVoxels`, `Gui`, `Animation`, `Navigation`. Top-level groups: CoreMemory, PlaceMemory, PlaceScriptMemory, CoreScriptMemory, UntrackedMemory.

**MicroProfiler basics**
- Each bar is a frame. Orange: script and physics jobs took longer than rendering. Blue: rendering took longer. Red: rendering took longer and the GPU wait passed 2.5 ms.
- Pause, hover a tall bar, read the labels under the Main, Worker and Render threads.
- Label your own code with `debug.profilebegin("Name")` and `debug.profileend()`.
- Dumps are HTML files named `microprofile-<date>-<time>.html`, saved under `%LOCALAPPDATA%\Roblox\logs` (Windows) or `~/Library/Logs/Roblox` (macOS). The web view has a flame graph and can diff two dumps.
- On a phone: enable the MicroProfiler in the in-game settings, then open the shown IP address and port from a computer on the same network.

**Stats service** (read-only, seconds unless named otherwise): `FrameTime` (client), `HeartbeatTime`, `PhysicsStepTime`, `RenderCPUFrameTime`, `RenderGPUFrameTime`, `DataReceiveKbps`, `DataSendKbps`, `PhysicsReceiveKbps`, `PhysicsSendKbps`, `InstanceCount`, `PrimitivesCount`, `MovingPrimitivesCount`, `ContactsCount`, `SceneDrawcallCount`, `SceneTriangleCount`, `ShadowsDrawcallCount`, `UI2DDrawcallCount`. Methods: `GetTotalMemoryUsageMb()`, `GetMemoryUsageMbForTag(Enum.DeveloperMemoryTag.X)`. `HeartbeatTimeMs` and `PhysicsStepTimeMs` are deprecated.

## Code
```lua
-- LocalScript in StarterPlayerScripts: print a client health line every 10 s.
local Stats = game:GetService("Stats")

local function expensiveUpdate()
	debug.profilebegin("MyGame_ExpensiveUpdate") -- shows up as a MicroProfiler label
	-- work goes here
	debug.profileend()
end

while true do
	expensiveUpdate()
	print(string.format(
		"frame %.1f ms | mem %.0f MB | instances %d | draw calls %d | tris %d | lua heap %.0f MB",
		Stats.FrameTime * 1000,
		Stats:GetTotalMemoryUsageMb(),
		Stats.InstanceCount,
		Stats.SceneDrawcallCount,
		Stats.SceneTriangleCount,
		Stats:GetMemoryUsageMbForTag(Enum.DeveloperMemoryTag.LuaHeap)
	))
	task.wait(10)
end
```

## Pitfalls
- Studio numbers are your development machine. Measure on the weakest phone you support.
- Client and server memory are separate; a leak on one does not show on the other. Pick the right side in the Memory and LuauHeap tabs.
- `debug.profilebegin` without a matching `profileend` (for example after an early return or error) corrupts the label stack. Keep the pair in one straight-line block.
- The Script Profiler shows where Luau time goes, not engine time. A frame can be slow with little script cost: check the MicroProfiler.
- `Instances` memory climbing with a flat player count usually means objects are parented to nil but still referenced, or connections were never disconnected.

## Verify in Studio
Nothing here has been run. On first use confirm the two MicroProfiler shortcuts and which debug-stat shortcut your Studio version uses.

Related: [[Guide - Performance budgets and diagnosis playbook]], [[Reference - Studio testing modes]], [[Particle performance rules]]
