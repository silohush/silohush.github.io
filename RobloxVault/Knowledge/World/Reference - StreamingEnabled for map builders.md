---
title: Reference - StreamingEnabled for map builders
type: reference
region: world
status: docs-read
verified: 2026-12-11
sources: [Tools/data/roblox_api.json (Studio 0.750 API dump), https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/workspace/streaming/index.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/workspace/streaming/slim.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/ModelStreamingMode.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/ModelLevelOfDetail.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/StreamOutBehavior.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/StreamingIntegrityMode.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Workspace.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Player.yaml]
tags: [streaming, lod, models, chunking, performance, brain/world]
---
# Reference - StreamingEnabled for map builders

**Use when:** structuring a map into models and chunks so it streams well, and choosing per-model streaming and LOD settings.

## Key facts
Workspace (set in Studio; not changeable by game scripts):
- `StreamingEnabled`: on by default for new places. Applies only to descendants of Workspace.
- `StreamingMinRadius` default 64: highest priority, never streamed out. Docs recommend keeping 64.
- `StreamingTargetRadius` default 1024: maximum stream-in distance; also the farthest full-detail view. Must be larger than the min radius.
- `StreamOutBehavior`: `LowMemory` (default; removes far regions only under memory pressure) or `Opportunistic` (removes regions beyond the target radius at any time; recommended by the docs).
- `StreamingIntegrityMode`: `Disabled`, `MinimumRadiusPause`, `PauseOutsideLoadedArea` (recommended: pauses the player only when their bounding box is in an unloaded area).
- `ModelStreamingBehavior`: `Legacy` (default: model containers sent at join, parts streamed) or `Improved` (recommended: models with parts are not sent at join and can stream out).

`Model.ModelStreamingMode`:
| Value | Behaviour | Use for |
|---|---|---|
| `Default` / `Nonatomic` | Container and non-part children replicate, parts stream individually | Scenery |
| `Atomic` | All descendants arrive together when any part is eligible; leave when all are eligible | Interactive props, vehicles, anything a LocalScript indexes into |
| `Persistent` | Sent soon after join, before `Workspace.PersistentLoaded` fires, never streamed out | A very small number of must-exist models. Not for whole maps |
| `PersistentPerPlayer` | Persistent for players added with `Model:AddPersistentPlayer(player)`, Atomic for others | Per-player plots |

`Model.LevelOfDetail` (`Enum.ModelLevelOfDetail`): `Automatic` (currently same as `Disabled`), `Disabled`, `StreamingMesh` (coarse coloured imposter mesh outside the streaming radius, no textures), `SLIM` (composite meshes at several resolutions; needs streaming on, the place saved to Roblox and Team Create; static models only, no Humanoid, nothing modified at runtime).

Other:
- Stream-out parents instances to nil (not Destroy); `ChildRemoved` fires on the parent. Client-only property changes are lost when the instance returns.
- Unanchored assemblies stream as whole units. Anchored parts stream individually by distance.
- `Player:RequestStreamAroundAsync(position, timeOut?)` pre-loads an area before a teleport. `Player.ReplicationFocus` moves the streaming centre; `Player:AddReplicationFocus(part)` adds one.
- Debug: Shift+F3 (Shift+Ctrl+F3 in Studio), then Shift+1 to the Streaming panel; red = inside min radius, yellow = between, blue/green = at or beyond target.

## How to do it
Map chunking (starting value):
1. Top level `Workspace/Map/<Zone>` as Folders; inside, one Model per chunk about 64 to 128 studs across (one room, one building, one prop cluster). Chunk size near the min radius lets whole chunks arrive together.
2. Never wrap the whole map in one Model with `Atomic` or `Persistent`: it defeats streaming.
3. Gameplay-critical floors under spawns: keep spawn areas compact so they fall inside the 64-stud min radius; use `PauseOutsideLoadedArea`.
4. Landmarks and skyline that must be seen from far away: put each in its own Model and set `LevelOfDetail` to `StreamingMesh` (or `SLIM` when its requirements are met). Imposters show flat colours only, which suits block styles.
5. Interactives: one `Atomic` Model each, logic on the server, client scripts driven by CollectionService tags and `GetInstanceAddedSignal` so they survive stream in and out.
6. Teleports longer than the target radius: call `RequestStreamAroundAsync` on the server, then move the character.

```lua
-- Script in ServerScriptService: teleport with pre-streaming
local function teleport(player: Player, destination: CFrame)
	local ok, err = pcall(function()
		player:RequestStreamAroundAsync(destination.Position, 5)  -- yields up to 5 s
	end)
	if not ok then warn("stream request failed:", err) end
	local character = player.Character
	if character then character:PivotTo(destination) end
end
return teleport
```

## Pitfalls
- LocalScripts that do `workspace.Map.Zone3.Door` at start fail: the part may not be streamed in. Use tags and added signals, or `WaitForChild` on an Atomic model.
- Imposter meshes are generated per Model; a Model containing parts spread over 500 studs gives a useless blob. Keep LOD models compact.
- Raising `StreamingMinRadius` to "fix" pop-in costs memory and bandwidth on every device.
- `Persistent` on large models sends them to everyone at join and they never leave memory.
- Server scripts always see everything; bugs appear only on clients, so test with a real client and the streaming debug panel.

## Verify in Studio
Not run. Walk the map with the streaming panel open on a phone-sized client; check pop-in at chunk borders, that landmarks show imposters beyond the radius, and that teleports land on loaded ground.

Related: [[Reference - Map performance budgets]], Guide - Workspace organisation and naming (planned), Guide - Map loading and swapping at runtime (planned), [[Guide - Skyline backdrop and world edges]]
