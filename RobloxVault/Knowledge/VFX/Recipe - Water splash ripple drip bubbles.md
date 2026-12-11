---
title: Recipe - Water splash ripple drip bubbles
type: recipe
region: vfx
status: docs-read
verified: 2026-12-11
sources: ["Tools/data/roblox_api.json (Studio 0.750 API dump)", https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/ParticleEmitter.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/effects/particle-emitters.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/datatypes/RaycastResult.yaml]
tags: [vfx, water, splash, ripple, bubbles, brain/vfx]
---
# Recipe - Water splash ripple drip bubbles

**Use when:** something enters water (splash and ripples), water drips from a ceiling or pipe, or bubbles rise underwater. Complements [[Recipe - Waterfall]].

## Key facts
- Water particles are lit and mostly normal-blended: `LightEmission` 0.2 to 0.4, `LightInfluence` 0.5 to 0.8. Fully additive water looks like sparks.
- Ripples are flat rings: `Orientation = VelocityPerpendicular`, `Speed = 0.01`, attachment +Y up, 0.05 studs above the surface.
- Droplets stretch along travel: `VelocityParallel` with negative `Squash` (docs rain note). Camera-facing falling drips use positive `Squash` to become vertical streaks.
- Fall time under `Acceleration = (0, -g, 0)` from rest is `sqrt(2h / g)`. With g = 50 and a 6 stud drop: 0.49 s. Set the drip Lifetime to that so the drop dies at the floor, then fire the landing ring from code.
- Finding the surface: `Workspace:Raycast` returns a `RaycastResult` with `Material`; terrain water reports `Enum.Material.Water` when `RaycastParams.IgnoreWater` is false (the default).
- Budget at scale 1: splash 14 droplets + 3 sheets + 3 rings + 4 mist = 24; drip 1 + 4 per landing; bubbles about 12 live.

## Values
| Layer | Emit / Rate | Lifetime | Speed | Spread | Size (t:v) | Transparency | Other |
|---|---|---|---|---|---|---|---|
| droplets | Emit 14 | 0.35 to 0.6 | 14 to 24 | 35,35 | 0:0.35, 1:0.1 | 0:0.1, 0.8:0.2, 1:1 | Acceleration 0,-60,0, VelocityParallel, Squash -0.8, LE 0.3, LI 0.6, texture round droplet |
| sheet | Emit 3 | 0.3 to 0.45 | 6 to 10 | 10,10 | 0:1, 1:3 | 0:0.3, 1:1 | Squash 0:0.6, 1:0, Acceleration 0,-25,0, LE 0.3, LI 0.6, texture soft splash plume |
| ripple | Emit 1 at 0, 120, 260 ms | 0.9 | 0.01 | 0,0 | 0:0.6, 1:6 | 0:0.3, 1:1 | VelocityPerpendicular, LE 0.2, LI 0.8, texture thin ring |
| mist | Emit 4 | 0.5 to 0.8 | 2 to 5 | 60,60 | 0:1, 1:3 | 0:0.7, 1:1 | Drag 2, LE 0.2, LI 0.8, texture soft puff |
| drip | Emit 1 every 1.2 s | sqrt(2h/50) | 0 | 0,0 | 0.18 | 0:0.2, 1:0.2 | Acceleration 0,-50,0, Squash 1.2, LE 0, LI 1 |
| bubbles | Rate 6 | 1.5 to 2.5 | 1 to 2 | 15,15 | 0:0.1, 0.5:0.3, 1:0.35 | 0:0.3, 0.9:0.3, 1:1 | Acceleration 0,3,0, Drag 1, RotSpeed -40 to 40, LE 0.4, LI 0.5, texture ring with highlight |

Colour for all: 230,245,255, tinted toward the water colour by 30%.

## Code
ModuleScript `WaterVfx` in ReplicatedStorage, client only.

```lua
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local VfxKit = require(ReplicatedStorage:WaitForChild("VfxKit"))
local ns = VfxKit.ns
local TEX = { droplet = "", plume = "", ring = "", puff = "", bubble = "" }
local WATER = ColorSequence.new(Color3.fromRGB(230, 245, 255))
local FLAT = Enum.ParticleOrientation.VelocityPerpendicular

local RIPPLE = {
	Texture = TEX.ring, Lifetime = NumberRange.new(0.9), Speed = NumberRange.new(0.01),
	Size = ns({ { 0, 0.6 }, { 1, 6 } }), Transparency = ns({ { 0, 0.3 }, { 1, 1 } }),
	Color = WATER, Orientation = FLAT, LightEmission = 0.2, LightInfluence = 0.8,
}

local SPLASH = {
	droplets = { count = 14, props = {
		Texture = TEX.droplet, Lifetime = NumberRange.new(0.35, 0.6), Speed = NumberRange.new(14, 24),
		SpreadAngle = Vector2.new(35, 35), Size = ns({ { 0, 0.35 }, { 1, 0.1 } }),
		Transparency = ns({ { 0, 0.1 }, { 0.8, 0.2 }, { 1, 1 } }), Color = WATER,
		Acceleration = Vector3.new(0, -60, 0), Orientation = Enum.ParticleOrientation.VelocityParallel,
		Squash = NumberSequence.new(-0.8), LightEmission = 0.3, LightInfluence = 0.6, ZOffset = 0.3,
	} },
	sheet = { count = 3, props = {
		Texture = TEX.plume, Lifetime = NumberRange.new(0.3, 0.45), Speed = NumberRange.new(6, 10),
		SpreadAngle = Vector2.new(10, 10), Size = ns({ { 0, 1 }, { 1, 3 } }),
		Squash = ns({ { 0, 0.6 }, { 1, 0 } }), Transparency = ns({ { 0, 0.3 }, { 1, 1 } }), Color = WATER,
		Acceleration = Vector3.new(0, -25, 0), LightEmission = 0.3, LightInfluence = 0.6,
	} },
	mist = { count = 4, delay = 0.05, props = {
		Texture = TEX.puff, Lifetime = NumberRange.new(0.5, 0.8), Speed = NumberRange.new(2, 5),
		SpreadAngle = Vector2.new(60, 60), Size = ns({ { 0, 1 }, { 1, 3 } }),
		Transparency = ns({ { 0, 0.7 }, { 1, 1 } }), Color = WATER, Drag = 2,
		LightEmission = 0.2, LightInfluence = 0.8, ZOffset = -0.3,
	} },
}

local Water = {}

-- surfacePoint: where the object crossed the water surface. strength 0.5 (foot) to 2 (cannonball).
function Water.splash(surfacePoint: Vector3, strength: number)
	local cf = CFrame.new(surfacePoint + Vector3.new(0, 0.05, 0))
	local att = VfxKit.oneShot(cf, SPLASH, 2)
	local ripple = VfxKit.emitter(att, RIPPLE)
	task.spawn(function()
		task.wait()
		for _, pause in { 0.12, 0.14, 0 } do
			ripple:Emit(1)
			if pause > 0 then task.wait(pause) end
		end
	end)
	for _, e in att:GetChildren() do
		if e:IsA("ParticleEmitter") and e ~= ripple then
			e.Speed = NumberRange.new(e.Speed.Min * strength, e.Speed.Max * strength)
		end
	end
end

-- Drip from `source` to the floor `height` studs below. Returns a stop function.
function Water.drip(source: Attachment, height: number): () -> ()
	local fall = math.sqrt(2 * height / 50)
	local drop = VfxKit.emitter(source, {
		Texture = TEX.droplet, Lifetime = NumberRange.new(fall), Speed = NumberRange.new(0),
		Size = NumberSequence.new(0.18), Squash = NumberSequence.new(1.2),
		Transparency = NumberSequence.new(0.2), Color = WATER,
		Acceleration = Vector3.new(0, -50, 0), LightEmission = 0, LightInfluence = 1,
	})
	local floor = VfxKit.attachment(CFrame.new(source.WorldPosition - Vector3.new(0, height - 0.05, 0)))
	local ring = VfxKit.emitter(floor, RIPPLE)
	ring.Size = ns({ { 0, 0.2 }, { 1, 1.6 } })
	ring.Lifetime = NumberRange.new(0.6)
	local running = true
	task.spawn(function()
		task.wait()
		while running and source.Parent do
			drop:Emit(1)
			task.delay(fall, function()
				if running then ring:Emit(1) end
			end)
			task.wait(1.2 + math.random() * 0.6)
		end
		drop:Destroy()
		floor:Destroy()
	end)
	return function()
		running = false
	end
end

-- Underwater bubbles. depth: studs to the surface, so bubbles die there.
function Water.bubbles(source: Attachment, depth: number): ParticleEmitter
	local life = depth / 3 -- average rise speed is about 3 studs/s with these values
	return VfxKit.emitter(source, {
		Texture = TEX.bubble, Enabled = true, Rate = 6,
		Lifetime = NumberRange.new(life * 0.8, life), Speed = NumberRange.new(1, 2), SpreadAngle = Vector2.new(15, 15),
		Size = ns({ { 0, 0.1 }, { 0.5, 0.3 }, { 1, 0.35 } }),
		Transparency = ns({ { 0, 0.3 }, { 0.9, 0.3 }, { 1, 1 } }), Color = WATER,
		Acceleration = Vector3.new(0, 3, 0), Drag = 1, RotSpeed = NumberRange.new(-40, 40),
		LightEmission = 0.4, LightInfluence = 0.5,
	})
end

return Water
```
Detect entry on the client by comparing a foot or root height with the water surface each frame, or by a downward raycast whose `result.Material == Enum.Material.Water`; fire `Water.splash` once per crossing with a 0.3 s cooldown.

## Pitfalls
- Ripples on moving or wavy water (terrain waves up to 1 stud) float or sink; lift them 0.1 to 0.2 studs or skip them on rough water.
- A drip thread per pipe across a whole map is hundreds of threads; drive drips only for sources within 50 studs of the camera.
- Bubble Lifetime is capped at 20 s by the engine and is a guess here; the bubble speed is not constant because of Drag. Tune `life` by eye per depth.
- Splash droplets with `LightInfluence = 0` glow in dark caves.
- Scaling Speed after `oneShot` works because emission happens one frame later; if the kit is changed to emit immediately, scale before emitting.

## Verify in Studio
Not run. Check the drip ring fires as the drop reaches the floor, ripples lie flat on the surface, droplets arc and fall back, and bubbles vanish at the surface rather than above it.

Related: [[Recipe - Waterfall]], [[Pattern - VfxKit emitter spec builder]], [[Recipe - Smoke dust and fog puffs]], [[Recipe - Ambient environment particles]], [[Recipe - Shockwave ground ring]]
