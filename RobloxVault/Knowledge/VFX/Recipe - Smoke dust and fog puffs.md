---
title: Recipe - Smoke dust and fog puffs
type: recipe
region: vfx
status: docs-read
verified: 2026-12-11
sources: ["Tools/data/roblox_api.json (Studio 0.750 API dump)", https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/ParticleEmitter.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/effects/particle-emitters.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/environment/global-wind.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/performance-optimization/improve.md]
tags: [vfx, smoke, dust, fog, particles, brain/vfx]
---
# Recipe - Smoke dust and fog puffs

**Use when:** footsteps, landings, chimneys, vents or low ground fog need soft, lit, non-glowing particles.

## Key facts
- Smoke and dust are normal-blended: `LightEmission = 0`, `LightInfluence = 1`. At LightInfluence 1 particles go black in full darkness (docs); for night scenes use 0.6 to 0.8.
- Transparency ramps must start high and end at 1. Peak opacity for soft layers is 0.5 to 0.85 transparency, never 0; opaque puffs stack into a solid blob.
- Colour over life sells the material: smoke goes dark to light as it thins, dust stays one earth tone, fog stays near the Atmosphere colour.
- Wind: either a fixed lean with `Acceleration` (world axes, studs/s squared), or `WindAffectsDrag = true` with `Drag > 0` to follow `Workspace.GlobalWind`. Drag also slows the rise, so raise Speed to compensate.
- Cost is screen area, not count (docs: size costs fill rate, overlap costs overdraw). One 14 stud fog quad near the camera costs more than 50 sparks.
- Particles are flat quads with no depth fade (recall): large puffs cut a hard line where they cross floors and walls. Spawn them above the surface and use `ZOffset` 0.5 to 1 to pull them toward the camera.

## Values
| Preset | Emit / Rate | Lifetime | Speed | Spread | Size (t:v:env) | Transparency | Color (RGB) | Motion | Live |
|---|---|---|---|---|---|---|---|---|---|
| dust puff (step, landing) | Emit 8 | 0.4 to 0.7 | 3 to 7 | 70,70 | 0:0.6, 1:2.2:0.4 | 0:0.5, 0.4:0.6, 1:1 | 175,160,140 | Drag 3, Acceleration 0,1.5,0, RotSpeed -50 to 50 | 8 |
| chimney smoke | Rate 6 | 3 to 4.5 | 3 to 4 | 6,6 | 0:1, 0.5:3, 1:5.5 | 0:1, 0.1:0.55, 0.6:0.75, 1:1 | 60,58,56 to 140,138,135 | Drag 0.4, WindAffectsDrag true, RotSpeed -15 to 15 | 27 |
| ground fog (30 x 1 x 30 part) | Rate 3 | 6 to 9 | 0.3 to 0.8 | 90,90 | 0:8, 1:14 | 0:1, 0.25:0.85, 0.75:0.85, 1:1 | 200,210,220 | Acceleration 0.4,0,0.2, RotSpeed -5 to 5, ZOffset 1 | 27 |

All three: Rotation 0 to 360, LightEmission 0, LightInfluence 1, texture soft irregular puff (see [[Technique - Flipbook particles and texture design]]).

## Code
ModuleScript `SmokeVfx` in ReplicatedStorage, client only.

```lua
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local VfxKit = require(ReplicatedStorage:WaitForChild("VfxKit"))
local ns = VfxKit.ns
local rgb = Color3.fromRGB
local TEX = { puff = "" }

local DUST = { dust = { count = 8, props = {
	Texture = TEX.puff,
	Lifetime = NumberRange.new(0.4, 0.7), Speed = NumberRange.new(3, 7), SpreadAngle = Vector2.new(70, 70),
	Size = ns({ { 0, 0.6 }, { 1, 2.2, 0.4 } }),
	Transparency = ns({ { 0, 0.5 }, { 0.4, 0.6 }, { 1, 1 } }),
	Color = ColorSequence.new(rgb(175, 160, 140)),
	Drag = 3, Acceleration = Vector3.new(0, 1.5, 0),
	Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-50, 50),
	LightEmission = 0, LightInfluence = 1,
} } }

local Smoke = {}

-- One-shot puff. groundColor: sample the floor colour so dust matches the surface.
function Smoke.puff(position: Vector3, normal: Vector3, groundColor: Color3?)
	local att = VfxKit.oneShot(VfxKit.surface(position + normal * 0.3, normal), DUST, 1)
	if groundColor then
		local e = att:FindFirstChildOfClass("ParticleEmitter")
		if e then
			e.Color = ColorSequence.new(groundColor:Lerp(Color3.new(1, 1, 1), 0.25))
		end
	end
end

-- Looping chimney. Returns the emitter; set Enabled = false to stop, destroy after 4.5 s.
function Smoke.chimney(top: Attachment): ParticleEmitter
	return VfxKit.emitter(top, {
		Texture = TEX.puff, Enabled = true, Rate = 6,
		Lifetime = NumberRange.new(3, 4.5), Speed = NumberRange.new(3, 4), SpreadAngle = Vector2.new(6, 6),
		Size = ns({ { 0, 1 }, { 0.5, 3 }, { 1, 5.5 } }),
		Transparency = ns({ { 0, 1 }, { 0.1, 0.55 }, { 0.6, 0.75 }, { 1, 1 } }),
		Color = ColorSequence.new(rgb(60, 58, 56), rgb(140, 138, 135)),
		Drag = 0.4, WindAffectsDrag = true,
		Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-15, 15),
		LightEmission = 0, LightInfluence = 1,
	})
end

-- Ground fog. volume: anchored invisible part, about 30 x 1 x 30, sitting 1 stud above the floor.
function Smoke.groundFog(volume: BasePart, tint: Color3): ParticleEmitter
	return VfxKit.emitter(volume, {
		Texture = TEX.puff, Enabled = true, Rate = 3,
		Lifetime = NumberRange.new(6, 9), Speed = NumberRange.new(0.3, 0.8), SpreadAngle = Vector2.new(90, 90),
		Size = ns({ { 0, 8 }, { 1, 14 } }),
		Transparency = ns({ { 0, 1 }, { 0.25, 0.85 }, { 0.75, 0.85 }, { 1, 1 } }),
		Color = ColorSequence.new(tint),
		Acceleration = Vector3.new(0.4, 0, 0.2),
		Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-5, 5),
		LightEmission = 0, LightInfluence = 1, ZOffset = 1,
	})
end

return Smoke
```
Footsteps: call `Smoke.puff` from the foot-plant animation marker with the floor hit from a short downward raycast (`result.Instance.Color`), at most one puff per 0.25 s per character, and only for characters within 60 studs.

## Pitfalls
- The default emitter (Rate 20, Lifetime 5 to 10) is about 200 live particles. Never leave a smoke emitter on defaults.
- Fog made of particles disappears when the particle budget is hit on low devices. Use Reference - Atmosphere Sky and Clouds (planned) for the scene-wide haze and particles only for local patches.
- Fog patches that overlap each other in view multiply overdraw; space volumes so at most two are in front of the camera.
- A puff per footstep per player on the server is wasted replication. Trigger from animation markers on each client.
- `WindAffectsDrag` with `Drag = 0` does nothing.

## Verify in Studio
Not run. Look at each preset at noon and at night, on bright and dark floors. Walk the camera through the fog volume and watch for hard intersection lines and for frame time at Editor Quality Level 1.

Related: [[Pattern - VfxKit emitter spec builder]], [[Recipe - Fire torch and brazier]], [[Recipe - Ambient environment particles]], Reference - Atmosphere Sky and Clouds (planned), [[Particle performance rules]]
