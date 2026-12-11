---
title: Recipe - Ice and frost
type: recipe
region: vfx
status: docs-read
verified: 2026-12-11
sources: ["Tools/data/roblox_api.json (Studio 0.750 API dump)", https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/ParticleEmitter.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/TweenService.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/Material.yaml]
tags: [vfx, ice, frost, crystal, tween, brain/vfx]
---
# Recipe - Ice and frost

**Use when:** an ice spell, freeze status or frozen prop needs shards, cold mist, glints and crystals that grow out of the ground.

## Key facts
- Cold palette (starting values): core blue 74,168,232; highlight 200,240,255; mist 200,236,255; shadow 40,90,150. The vault's `ice_burst` preset check failed contrast on a snow background with lighter cores; keep the core this dark and use white only for small glints.
- Additive particles (`LightEmission = 1`) vanish on snow and bright sky. Shards use `LightEmission = 0.3`; only glints are fully additive.
- Cold mist sinks: `Acceleration` Y is negative, the opposite of smoke.
- Shards point along travel with `Orientation = VelocityParallel`.
- Crystal growth is a tween of `Size` and `CFrame` with the same TweenInfo, so the base stays planted while the tip rises. Both are tweenable types (Vector3, CFrame).
- `Enum.Material.Ice` and `Enum.Material.Glass` exist. Glass refraction is not supported on mobile (docs enum note).
- Timeline: 0 ms shards + crystals start (staggered 30 ms each), 100 ms glints, 0 to 2 s mist, 1.5 s hold, then shatter over 0.25 s with a second shard burst.
- Budget at scale 1: 14 shards + 10 mist + 12 glints = 36 particles, plus 5 parts.

## Code
ModuleScript `IceVfx` in ReplicatedStorage, client only.

```lua
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")
local VfxKit = require(ReplicatedStorage:WaitForChild("VfxKit"))
local ns, cs = VfxKit.ns, VfxKit.cs
local rgb = Color3.fromRGB

local TEX = { shard = "", puff = "", glint = "" } -- owned asset ids
local CORE, HIGHLIGHT, MIST = rgb(74, 168, 232), rgb(200, 240, 255), rgb(200, 236, 255)

local LAYERS = {
	shards = { count = 14, props = {
		Texture = TEX.shard, -- long angular sliver pointing right, hard edges
		Lifetime = NumberRange.new(0.4, 0.7), Speed = NumberRange.new(18, 32), SpreadAngle = Vector2.new(55, 55),
		Size = ns({ { 0, 0.7, 0.2 }, { 0.7, 0.5 }, { 1, 0 } }),
		Transparency = ns({ { 0, 0 }, { 0.8, 0 }, { 1, 1 } }),
		Color = cs({ { 0, HIGHLIGHT }, { 0.3, CORE }, { 1, CORE } }),
		Drag = 1.5, Acceleration = Vector3.new(0, -45, 0),
		Orientation = Enum.ParticleOrientation.VelocityParallel,
		LightEmission = 0.3, LightInfluence = 0.3, ZOffset = 0.5,
	} },
	mist = { count = 10, props = {
		Texture = TEX.puff, -- soft puff
		Lifetime = NumberRange.new(1.2, 2), Speed = NumberRange.new(1, 3), SpreadAngle = Vector2.new(80, 80),
		Size = ns({ { 0, 2 }, { 1, 5 } }),
		Transparency = ns({ { 0, 0.6 }, { 0.5, 0.75 }, { 1, 1 } }),
		Color = ColorSequence.new(MIST),
		Drag = 2, Acceleration = Vector3.new(0, -1, 0),
		Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-15, 15),
		LightEmission = 0.2, LightInfluence = 0.8, ZOffset = -0.5,
	} },
	glints = { count = 12, delay = 0.1, props = {
		Texture = TEX.glint, -- 4-point star
		Lifetime = NumberRange.new(0.5, 1), Speed = NumberRange.new(2, 6), SpreadAngle = Vector2.new(90, 90),
		Size = ns({ { 0, 0 }, { 0.3, 0.3 }, { 1, 0 } }),
		Transparency = ns({ { 0, 0 }, { 1, 0.3 } }),
		Color = ColorSequence.new(Color3.new(1, 1, 1)),
		Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-90, 90),
		LightEmission = 1, LightInfluence = 0, ZOffset = 1,
	} },
}

-- template: spike MeshPart or Part, long axis +Y, origin at its centre.
local function growCrystal(template: BasePart, base: CFrame, height: number, width: number, hold: number)
	local spike = template:Clone()
	spike.Anchored, spike.CanCollide, spike.CanQuery, spike.CanTouch = true, false, false, false
	spike.Material = Enum.Material.Ice
	spike.Color, spike.Transparency, spike.Reflectance = CORE, 0.15, 0.1
	spike.Size = Vector3.new(width, 0.1, width)
	spike.CFrame = base * CFrame.new(0, 0.05, 0)
	spike.Parent = Workspace
	local goal = { Size = Vector3.new(width, height, width), CFrame = base * CFrame.new(0, height / 2, 0) }
	VfxKit.tween(spike, 0.18, goal, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
	task.delay(0.18 + hold, function()
		local shrink = { Size = Vector3.new(width * 0.2, 0.1, width * 0.2), CFrame = base, Transparency = 1 }
		VfxKit.tween(spike, 0.25, shrink, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
		VfxKit.destroyAfter(spike, 0.3)
	end)
end

local Ice = {}
Ice.LAYERS = LAYERS

function Ice.burst(position: Vector3, normal: Vector3, template: BasePart?)
	local ground = VfxKit.surface(position, normal)
	local att = VfxKit.oneShot(ground, LAYERS, 3.5)
	if template then
		local rng = Random.new()
		for i = 1, 5 do
			local yaw = (i / 5) * 2 * math.pi + rng:NextNumber(-0.3, 0.3)
			local lean = if i == 1 then 0 else math.rad(rng:NextNumber(10, 25))
			local offset = if i == 1 then 0 else rng:NextNumber(1, 1.8)
			local base = ground * CFrame.Angles(0, yaw, 0) * CFrame.new(0, 0, -offset) * CFrame.Angles(-lean, 0, 0)
			local height = if i == 1 then 5 else rng:NextNumber(2.5, 4)
			task.delay((i - 1) * 0.03, growCrystal, template, base, height, height * 0.3, 1.5)
		end
		task.delay(1.7, function() -- shatter burst as the crystals collapse
			local shards = att:FindFirstChild("shards")
			if shards and shards:IsA("ParticleEmitter") then
				VfxKit.emit(shards, 10)
			end
		end)
	end
end

return Ice
```
Freeze status on a character: one Highlight with FillColor 150,215,255, FillTransparency 0.55, OutlineColor white, plus a looping mist emitter (Rate 4) on the root part. See Reference - Highlight (planned).

## Pitfalls
- Crystals are visual. If they must block movement, the server owns a separate invisible collider; do not make client-only parts collidable.
- Tweening `Size` alone grows the spike from its centre and it sinks into the floor. Always pair with the CFrame goal.
- `Back` easing overshoots: the spike briefly exceeds `height`. Keep ceilings in mind or use `Quad`.
- Glass or Ice parts with Transparency above 0 are sorted as transparent geometry; many overlapping spikes add overdraw.
- White shards on snow maps are invisible; test against the snow biome background.

## Verify in Studio
Not run. Check the spike base stays on the ground during growth, lean direction points outward, the look on snow (216,226,234) and dark stone, and that the second shard burst fires at 1.7 s.

Related: [[Pattern - VfxKit emitter spec builder]], Technique - Mesh-based VFX (planned), [[Technique - Crystal glow]], [[Workflow - VFX preset check]], Technique - Attack telegraphs (planned)
