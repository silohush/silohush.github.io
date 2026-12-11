---
title: Guide - Skyline backdrop and world edges
type: guide
region: world
status: docs-read
verified: 2026-12-11
sources: [Tools/data/roblox_api.json (Studio 0.750 API dump), https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Workspace.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Lighting.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Atmosphere.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/performance-optimization/design.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/RenderFidelity.yaml]
tags: [skyline, backdrop, boundaries, fog, kill-plane, brain/world]
---
# Guide - Skyline backdrop and world edges

**Use when:** deciding what the player sees beyond the playable area and what stops them leaving it.

## Key facts
- `Workspace.FallenPartsDestroyHeight`: parts (and then their models) that fall below this Y are removed. Readable by scripts; settable only in Studio properties, the command bar or plugins. Clamped to -50,000..50,000. Default -500 (recall).
- `Workspace.FallHeightEnabled` (default true): false disables that kill plane entirely.
- Fog: `Lighting.FogStart` (default 0), `Lighting.FogEnd` (default 100000), `Lighting.FogColor`, measured from the camera. The docs say these properties are hidden when Lighting contains an `Atmosphere`; then use `Atmosphere.Density` (default 0.395), `Haze`, `Color`, `Offset`.
- Even at the lowest graphics level the draw distance is at least 500 studs (docs), so anything within 500 studs can be seen by every player unless fog or geometry hides it.
- Meshes and unions with `RenderFidelity.Automatic` drop to medium detail at 250 studs and lowest at 500.
- With streaming, parts beyond `StreamingTargetRadius` (default 1024) are not present at all unless a model LOD is set ([[Reference - StreamingEnabled for map builders]]).

## How to do it
Backdrop in three depth layers (starting value):
| Layer | Distance beyond playable edge | Height | Value and detail |
|---|---|---|---|
| Near rim | 0 to 40 studs | 18 to 56 (stepped columns, cliffs, tree wall) | full palette, real collision on the inner face |
| Mid silhouettes | 100 to 250 | 80 to 200 | 1 or 2 flat colours, shifted 30% toward fog colour, no collision, no shadows |
| Far silhouettes | 400 to 900 | 200 to 500 | single colour 60% toward fog colour, 5 to 15 very large parts |

- Silhouette rule: vary heights in a 1 : 1.6 : 2.5 rhythm, never a flat top line; one tallest shape off-centre.
- Fog to hide the edge: set fog end at or just beyond the far side of the mid layer (300 to 500 studs for a hub, 0.7 x lane length for a runway). Fog colour equals the sky colour at the horizon.
- Backdrop parts: `Anchored`, `CanCollide = false`, `CanTouch = false`, `CanQuery = false`, `CastShadow = false`. Budget 50 to 150 parts for the whole backdrop.

Boundaries, strongest to weakest preference:
1. **Natural barrier**: cliff or wall 16 or more studs tall (above jump apex 6.37 and any stacking), water, a drop into a kill plane, dense prop wall. Reads as part of the world.
2. **Soft barrier**: slope steeper than `CharacterMaxSlopeAngle` (only works if that property is lowered from the default 89), fog plus nothing of interest.
3. **Invisible wall**: `Transparency = 1`, `CanCollide = true`, 1 to 4 thick, 60 or more tall or closed with an invisible ceiling. Place it 2 to 4 studs behind a visible hint (fence, rope, hedge) so players understand it.
4. **Kill plane**: below floating or island maps. Use your own plane 40 to 100 studs under the lowest floor; do not wait for -500.

## Code
```lua
-- Script in ServerScriptService: kill plane and out-of-bounds check
local Players = game:GetService("Players")

local KILL_Y = -60                                  -- 40 to 100 studs under the lowest walkable floor
local BOUNDS_MIN = Vector3.new(-400, KILL_Y, -400)   -- playable box
local BOUNDS_MAX = Vector3.new(400, 600, 400)

while true do
	for _, player in Players:GetPlayers() do
		local character = player.Character
		local root = character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		if root and humanoid and humanoid.Health > 0 then
			local p = root.Position
			if p.Y < BOUNDS_MIN.Y or p.X < BOUNDS_MIN.X or p.X > BOUNDS_MAX.X
				or p.Z < BOUNDS_MIN.Z or p.Z > BOUNDS_MAX.Z or p.Y > BOUNDS_MAX.Y then
				humanoid.Health = 0   -- or character:PivotTo(lastSafeCFrame) for a softer reset
			end
		end
	end
	task.wait(0.25)
end
```

## Pitfalls
- Invisible walls with no visible hint feel like bugs and block the camera unpredictably. Always pair with a cue.
- A 10-stud invisible wall is jumpable from a prop or another player's head. Go tall or add a ceiling.
- Unanchored props knocked off the map fall for seconds before removal at -500; a higher own kill check or anchoring avoids physics waste.
- Characters falling toward a very low destroy height keep the player waiting; kill at your own plane.
- Fog properties silently do nothing if an Atmosphere exists (new Studio templates include one, recall).
- Huge far-silhouette parts still cost shadow rendering if `CastShadow` is left on.
- Skybox horizon colour that differs from fog colour draws a hard line where geometry fades.

## Verify in Studio
Not run. Stand at each map edge and look outward at lowest and highest graphics; try to climb or stack over every boundary; fall off the map and time the reset.

Related: [[Reference - StreamingEnabled for map builders]], [[Recipe - Lane and runway maps]], Checklist - Map QA (planned), [[Reference - Part properties for building]]
