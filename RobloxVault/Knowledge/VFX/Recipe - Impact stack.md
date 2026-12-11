---
title: Recipe - Impact stack
type: recipe
region: vfx
status: docs-read
verified: 2026-12-11
sources: ["Tools/data/roblox_api.json (Studio 0.750 API dump)", https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/ParticleEmitter.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Decal.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Light.yaml]
tags: [vfx, impact, hit, particles, layering, brain/vfx]
---
# Recipe - Impact stack

**Use when:** a hit, landing or bullet strike needs to read instantly: one bright frame, a shape, flying bits, lingering dust, a mark and a light.

## Key facts
- Layer order and timing (starting values, 0 ms = contact):

| ms | Layer | Count | Lives | Job |
|---|---|---|---|---|
| 0 | flash | 1 | 80 ms | one bright additive frame, largest element |
| 0 | core burst | 6 | 120 to 180 ms | the hit shape (spikes) |
| 0 | light pulse | 1 PointLight | 180 ms | lights nearby surfaces |
| 20 | sparks | 16 | 150 to 350 ms | direction and energy |
| 40 | dust | 10 | 400 to 700 ms | weight, lingers after the bright part |
| 0 | ground mark | 1 Decal | 1.5 s hold + 2.5 s fade | aftermath |

- Draw order comes from `ZOffset` (studs toward the camera, fractional allowed): flash 1, core 0.8, sparks 0.5, dust 0.
- Bright layers use `LightEmission = 1` (additive) and `LightInfluence = 0`. Dust uses `LightEmission = 0`, `LightInfluence = 1` so it darkens in shade. With additive blending, darker colours render more transparent.
- `LightEmission` never lights the scene; the PointLight does that.
- `Decal.Texture` is flagged deprecated in the docs; set `ColorMapContent` with `Content.fromUri`. Decal default ZIndex is 1, Transparency 0.
- Worst case at scale 1: 33 particles, all gone by 0.75 s.

## Code
ModuleScript `ImpactVfx` in ReplicatedStorage, client only.

```lua
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")
local VfxKit = require(ReplicatedStorage:WaitForChild("VfxKit"))
local ns, cs = VfxKit.ns, VfxKit.cs

local TEX = { softDot = "", spike = "", streak = "", puff = "", crack = "" } -- owned asset ids
local WHITE = Color3.new(1, 1, 1)

local LAYERS = {
	flash = { count = 1, props = {
		Texture = TEX.softDot, -- soft round dot
		Lifetime = NumberRange.new(0.08), Speed = NumberRange.new(0),
		Size = ns({ { 0, 2 }, { 0.3, 6 }, { 1, 3 } }),
		Transparency = ns({ { 0, 0.2 }, { 1, 1 } }),
		Color = ColorSequence.new(Color3.fromRGB(255, 250, 230)),
		LightEmission = 1, LightInfluence = 0, ZOffset = 1,
	} },
	core = { count = 6, props = {
		Texture = TEX.spike, -- radial spike burst
		Lifetime = NumberRange.new(0.12, 0.18), Speed = NumberRange.new(0),
		Size = ns({ { 0, 1.5 }, { 1, 4, 0.5 } }),
		Transparency = ns({ { 0, 0 }, { 0.5, 0.2 }, { 1, 1 } }),
		Color = cs({ { 0, WHITE }, { 1, Color3.fromRGB(255, 190, 80) } }),
		Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-90, 90),
		LightEmission = 1, LightInfluence = 0, ZOffset = 0.8,
	} },
	sparks = { count = 16, delay = 0.02, props = {
		Texture = TEX.streak, -- thin streak
		Lifetime = NumberRange.new(0.15, 0.35), Speed = NumberRange.new(20, 45),
		SpreadAngle = Vector2.new(60, 60),
		Size = ns({ { 0, 0.3 }, { 1, 0 } }), Squash = NumberSequence.new(-1.5),
		Transparency = ns({ { 0, 0 }, { 0.7, 0 }, { 1, 1 } }),
		Color = cs({ { 0, WHITE }, { 0.3, Color3.fromRGB(255, 220, 150) }, { 1, Color3.fromRGB(255, 120, 30) } }),
		Drag = 3, Acceleration = Vector3.new(0, -50, 0),
		Orientation = Enum.ParticleOrientation.VelocityParallel,
		LightEmission = 1, LightInfluence = 0, ZOffset = 0.5,
	} },
	dust = { count = 10, delay = 0.04, props = {
		Texture = TEX.puff, -- soft irregular puff
		Lifetime = NumberRange.new(0.4, 0.7), Speed = NumberRange.new(8, 14),
		SpreadAngle = Vector2.new(80, 80),
		Size = ns({ { 0, 0.8 }, { 1, 3, 0.5 } }),
		Transparency = ns({ { 0, 0.35 }, { 0.6, 0.6 }, { 1, 1 } }),
		Color = ColorSequence.new(Color3.fromRGB(150, 140, 125)),
		Drag = 4, Acceleration = Vector3.new(0, 2, 0),
		Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-40, 40),
		LightEmission = 0, LightInfluence = 1, ZOffset = 0,
	} },
}

local function groundMark(position: Vector3, normal: Vector3)
	local part = Instance.new("Part")
	part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch = true, false, false, false
	part.CastShadow, part.Transparency = false, 1
	part.Size = Vector3.new(4, 0.05, 4)
	part.CFrame = VfxKit.surface(position + normal * 0.03, normal)
	local decal = Instance.new("Decal")
	decal.Face = Enum.NormalId.Top
	if TEX.crack ~= "" then
		decal.ColorMapContent = Content.fromUri(TEX.crack) -- crack or scorch, alpha edges
	end
	decal.Transparency = 0.15
	decal.Parent = part
	part.Parent = Workspace
	task.delay(1.5, function()
		VfxKit.tween(decal, 2.5, { Transparency = 1 }, Enum.EasingStyle.Linear)
	end)
	VfxKit.destroyAfter(part, 4.1)
end

local Impact = {}
Impact.LAYERS = LAYERS

-- position and normal come from the hit raycast. tier: "low" | "mid" | "high".
function Impact.play(position: Vector3, normal: Vector3, tier: string?)
	local att = VfxKit.oneShot(VfxKit.surface(position, normal), LAYERS, 1)
	if tier ~= "low" then
		VfxKit.lightPulse(att, Color3.fromRGB(255, 200, 120), 6, 14, 0.18)
		groundMark(position, normal)
	end
end

return Impact
```

Scale the whole stack by multiplying every Size value and Speed range by the same factor; keep lifetimes.

## Pitfalls
- All layers at 0 ms reads as one blob. Keep the 20 and 40 ms offsets; the eye needs the flash to end before the dust matters.
- A flash longer than about 100 ms looks like a lingering sphere, not a flash.
- A decal on a part with `Transparency = 1` still draws (recall). The mark part must not block raycasts: `CanQuery = false`.
- Ground marks on moving platforms stay behind; skip them there.
- A PointLight per impact in a fight of many players is the first thing to cut. Low tier gets particles only.

## Verify in Studio
Not run. Fire it on a white floor and a black floor; the core must be visible on both. Fire 10 per second and watch particle count and frame time in the MicroProfiler.

Related: [[Pattern - VfxKit emitter spec builder]], [[Recipe - Shockwave ground ring]], [[Technique - Camera shake and hit-stop]], Checklist - VFX readability and budget review (planned), [[Particle performance rules]]
