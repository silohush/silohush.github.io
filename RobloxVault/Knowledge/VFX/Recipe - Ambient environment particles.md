---
title: Recipe - Ambient environment particles
type: recipe
region: vfx
status: docs-read
verified: 2026-12-11
sources: ["Tools/data/roblox_api.json (Studio 0.750 API dump)", https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/effects/particle-emitters.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/ParticleEmitter.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/environment/global-wind.md]
tags: [vfx, ambient, weather, snow, budget, brain/vfx]
---
# Recipe - Ambient environment particles

**Use when:** a biome needs air: snowfall, drifting embers, fireflies, dust motes or falling leaves, everywhere the player goes, at a fixed particle budget.

## Key facts
- Do not cover the map with emitters. Use one invisible box that follows the camera on the client; particles are not `LockedToPart`, so they stay in world space while the box moves.
- A single emitter is limited to 400 particles/s (100/s on mobile) and 20 s Lifetime. Live count is about Rate times average Lifetime.
- Docs advice for weather: keep emitter parts low and lifetimes short so particles die near the ground, lower Rate before anything else, cover a smaller area.
- `WindAffectsDrag = true` plus `Drag > 0` makes particles follow `Workspace.GlobalWind`.
- Leaf variety without extra emitters: a 2x2 flipbook with `FlipbookStartRandom = true` and `FlipbookFramerate = 0` gives each particle one random static frame (use case named in the docs).
- Budgets (live particles; vault tiers are assumptions of 150 / 400 / 1200 total on screen):

| Preset | Rate low / mid / high | Avg life | Live low / mid / high |
|---|---|---|---|
| snow | 20 / 45 / 80 | 5.5 s | 110 / 250 / 440 |
| embers | 4 / 8 / 14 | 4 s | 16 / 32 / 56 |
| fireflies | 2 / 3 / 5 | 5.5 s | 11 / 17 / 28 |
| dust motes | 3 / 6 / 10 | 6.5 s | 20 / 39 / 65 |
| leaves | 2 / 4 / 6 | 7 s | 14 / 28 / 42 |

## Code
LocalScript in StarterPlayerScripts (or a ModuleScript required by one). Values are starting values.

```lua
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")
local VfxKit = require(ReplicatedStorage:WaitForChild("VfxKit"))
local ns = VfxKit.ns
local rgb = Color3.fromRGB
local TEX = { flake = "", softDot = "", leafSheet = "" } -- owned asset ids
local IN_OUT = ns({ { 0, 1 }, { 0.1, 0.15 }, { 0.9, 0.15 }, { 1, 1 } })

local PRESETS = {
	snow = { size = Vector3.new(70, 1, 70), offset = Vector3.new(0, 22, 0), roofCheck = true,
		rate = { low = 20, mid = 45, high = 80 }, props = {
			Texture = TEX.flake, EmissionDirection = Enum.NormalId.Bottom,
			Lifetime = NumberRange.new(5, 6), Speed = NumberRange.new(6, 9), SpreadAngle = Vector2.new(12, 12),
			Size = ns({ { 0, 0.18, 0.06 }, { 1, 0.18, 0.06 } }), Transparency = IN_OUT,
			Color = ColorSequence.new(rgb(255, 255, 255)), RotSpeed = NumberRange.new(-40, 40),
			Drag = 0.3, WindAffectsDrag = true, LightEmission = 0, LightInfluence = 0.9,
		} },
	embers = { size = Vector3.new(50, 12, 50), offset = Vector3.zero, roofCheck = false,
		rate = { low = 4, mid = 8, high = 14 }, props = {
			Texture = TEX.softDot, Lifetime = NumberRange.new(3, 5), Speed = NumberRange.new(1, 3),
			SpreadAngle = Vector2.new(30, 30), Size = ns({ { 0, 0 }, { 0.15, 0.14 }, { 1, 0 } }),
			Transparency = NumberSequence.new(0), Color = ColorSequence.new(rgb(255, 170, 60), rgb(255, 70, 20)),
			Drag = 0.5, WindAffectsDrag = true, Acceleration = Vector3.new(0, 1.5, 0),
			LightEmission = 1, LightInfluence = 0,
		} },
	fireflies = { size = Vector3.new(50, 8, 50), offset = Vector3.zero, roofCheck = false,
		rate = { low = 2, mid = 3, high = 5 }, props = {
			Texture = TEX.softDot, Lifetime = NumberRange.new(4, 7), Speed = NumberRange.new(0.5, 1.5),
			SpreadAngle = Vector2.new(180, 180),
			Size = ns({ { 0, 0 }, { 0.2, 0.16 }, { 0.5, 0.05 }, { 0.8, 0.16 }, { 1, 0 } }), -- blink
			Transparency = NumberSequence.new(0), Color = ColorSequence.new(rgb(200, 255, 120)),
			LightEmission = 1, LightInfluence = 0,
		} },
	dust = { size = Vector3.new(30, 12, 30), offset = Vector3.zero, roofCheck = false,
		rate = { low = 3, mid = 6, high = 10 }, props = {
			Texture = TEX.softDot, Lifetime = NumberRange.new(5, 8), Speed = NumberRange.new(0.2, 0.6),
			SpreadAngle = Vector2.new(180, 180), Size = NumberSequence.new(0.06),
			Transparency = ns({ { 0, 1 }, { 0.2, 0.5 }, { 0.8, 0.5 }, { 1, 1 } }),
			Color = ColorSequence.new(rgb(255, 245, 225)), LightEmission = 0.6, LightInfluence = 0.4,
		} },
	leaves = { size = Vector3.new(60, 1, 60), offset = Vector3.new(0, 18, 0), roofCheck = true,
		rate = { low = 2, mid = 4, high = 6 }, props = {
			Texture = TEX.leafSheet, -- 2x2 sheet of four leaf shapes
			FlipbookLayout = Enum.ParticleFlipbookLayout.Grid2x2, FlipbookStartRandom = true,
			FlipbookFramerate = NumberRange.new(0),
			EmissionDirection = Enum.NormalId.Bottom,
			Lifetime = NumberRange.new(6, 8), Speed = NumberRange.new(2, 4), SpreadAngle = Vector2.new(25, 25),
			Size = ns({ { 0, 0.5, 0.15 }, { 1, 0.5, 0.15 } }), Transparency = IN_OUT,
			Squash = ns({ { 0, 0 }, { 0.25, -0.6 }, { 0.5, 0 }, { 0.75, 0.6 }, { 1, 0 } }), -- fake tumbling
			Color = ColorSequence.new(rgb(205, 125, 45)),
			Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-120, 120),
			Drag = 0.6, WindAffectsDrag = true, Acceleration = Vector3.new(0, -1, 0),
			LightEmission = 0, LightInfluence = 1,
		} },
}

local box = Instance.new("Part")
box.Name = "AmbientBox"
box.Anchored, box.CanCollide, box.CanQuery, box.CanTouch = true, false, false, false
box.Transparency, box.CastShadow = 1, false
box.Parent = Workspace

local Ambient = {}
local current, emitter, tier = nil, nil, "mid"

function Ambient.set(name: string?, newTier: string?)
	tier = newTier or tier
	if emitter then
		local old = emitter
		old.Enabled = false
		VfxKit.destroyAfter(old, 8) -- let existing particles finish
		emitter = nil
	end
	current = name and PRESETS[name]
	if current then
		box.Size = current.size
		emitter = VfxKit.emitter(box, current.props)
		emitter.Rate = current.rate[tier]
		emitter.Enabled = true
	end
end

local roofTimer, underRoof = 0, false
local params = RaycastParams.new()
RunService.PreRender:Connect(function(dt: number)
	if not current or not emitter then
		return
	end
	local camPos = Workspace.CurrentCamera.CFrame.Position
	box.CFrame = CFrame.new(camPos + current.offset)
	roofTimer += dt
	if current.roofCheck and roofTimer > 0.5 then
		roofTimer = 0
		underRoof = Workspace:Raycast(camPos, Vector3.new(0, 60, 0), params) ~= nil
		emitter.Enabled = not underRoof
	end
end)

return Ambient
```
Call `Ambient.set("snow", "low")` when entering a zone, `Ambient.set(nil)` indoors. Zone changes pair with Pattern - Day-night cycle and zone lighting transitions (planned).

## Pitfalls
- The roof check only tests above the camera; snow still falls inside a building seen through a window. For interiors, switch the preset off by zone.
- Snow at Rate 80 on a phone exceeds nothing per emitter (cap 100/s) but 440 live particles alone breaks the low-tier budget. Low tier uses 20.
- Fast camera movement outruns slow particles (dust, fireflies): the box moves away and the air looks empty. Larger boxes or higher Speed help; do not raise Rate.
- Leaves use a flipbook; low-memory clients disable flipbooks and show the whole sheet. Provide a single-leaf texture fallback on low tier.
- Running this on the server would replicate a part moving every frame. Client only.

## Verify in Studio
Not run. Check particle count per preset against the table (MicroProfiler or the Render stats), behaviour while sprinting and while standing under a roof, and that `Ambient.set` swaps presets without popping.

Related: [[Pattern - VfxKit emitter spec builder]], [[Recipe - Smoke dust and fog puffs]], Recipe - Lighting mood presets (planned), [[Particle performance rules]], [[Workflow - VFX preset check]]
