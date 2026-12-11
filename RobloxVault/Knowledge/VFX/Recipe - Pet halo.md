---
title: Recipe - Pet halo
type: recipe
region: vfx
status: docs-read
verified: 2026-12-11
sources: ["Tools/data/roblox_api.json (Studio 0.750 API dump)", https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/ParticleEmitter.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Attachment.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Trail.yaml]
tags: [vfx, pet, halo, orbit, budget, brain/vfx]
---
# Recipe - Pet halo

**Use when:** small creatures (about 2 studs) need orbiting wisps, sparkles and a ground ring, with 30 pets on screen on a phone.

## Key facts
- Two ways to orbit:
  1. **Particle trick, zero script cost.** One flat sprite whose texture holds 2 or 3 wisp dots near its rim, `Orientation = VelocityPerpendicular`, `Speed = 0.01`, `LockedToPart = true`, `RotSpeed = 120`. The sprite spins in the horizontal plane, so the dots circle the pet. The official waterfall foam uses Rotation and RotSpeed with this orientation.
  2. **Real orbiters.** A hub Attachment on the pet root with child Attachments at the orbit radius (an Attachment may be relative to another Attachment, per the docs). Rotating the hub moves every child: one CFrame write per pet per frame. Each child carries a short Trail. Use for the nearest or rarest pets only.
- Trick budget per pet: orbit sprite 2 + ring 2 + sparkles 3 = about 7 live particles and 3 emitters. 30 pets = 210 particles. Low tier keeps orbit and ring only: 120.
- Overlap fade: a looping single sprite is two particles cross-fading. Rate = 1 / (Lifetime * 0.6) and a transparency ramp that fades in and out over the first and last 20%.
- Cull by distance on the client: disable emitters beyond 60 studs, checked twice a second, not per frame.

## Values
For a 2 stud pet. Scale Size values with the pet.

| Layer | Rate | Lifetime | Speed | Size | Transparency (t:v) | Other |
|---|---|---|---|---|---|---|
| orbit sprite | 0.55 | 3 | 0.01 | 3.6 | 0:1, 0.2:0.1, 0.8:0.1, 1:1 | RotSpeed 120, Rotation 0 to 360, VelocityPerpendicular, LockedToPart, LightEmission 1, texture 3 soft dots on a circle near the rim |
| ground ring | 0.7 | 2.4 | 0.01 | 3.2 | 0:1, 0.2:0.35, 0.8:0.35, 1:1 | RotSpeed 20, VelocityPerpendicular, LockedToPart, LightEmission 0.8, texture thin ring |
| sparkles | 3 | 0.6 to 1 | 0.5 to 1.5 | 0:0, 0.3:0.22, 1:0 | 0:0, 1:0.2 | SpreadAngle 180,180, RotSpeed -90 to 90, LockedToPart, LightEmission 1, texture 4-point star |
| orbiter Trail (real version) | - | 0.35 | - | gap 0.25 studs | 0:0, 1:1 | WidthScale 0:1, 1:0, FaceCamera true, LightEmission 1, hub speed 150 deg/s |

## Code
ModuleScript `PetHaloVfx` in ReplicatedStorage, client only.

```lua
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")
local VfxKit = require(ReplicatedStorage:WaitForChild("VfxKit"))
local ns = VfxKit.ns
local TEX = { orbitDots = "", ring = "", star = "" }
local WHITE = Color3.new(1, 1, 1)
local FADE = ns({ { 0, 1 }, { 0.2, 0.1 }, { 0.8, 0.1 }, { 1, 1 } })
local FLAT = Enum.ParticleOrientation.VelocityPerpendicular

local halos: { [BasePart]: { ParticleEmitter } } = {}
local hubs: { [Attachment]: number } = {} -- hub -> degrees per second

local PetHalo = {}

function PetHalo.attach(root: BasePart, color: Color3, tier: string)
	local mid = Instance.new("Attachment")
	mid.Parent = root
	local feet = Instance.new("Attachment")
	feet.Position = Vector3.new(0, -root.Size.Y / 2 + 0.05, 0)
	feet.Parent = root
	local list = {
		VfxKit.emitter(mid, {
			Texture = TEX.orbitDots, Enabled = true, Rate = 0.55, Lifetime = NumberRange.new(3),
			Speed = NumberRange.new(0.01), Size = NumberSequence.new(3.6), Transparency = FADE,
			Color = ColorSequence.new(WHITE, color), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(120),
			Orientation = FLAT, LockedToPart = true, LightEmission = 1, LightInfluence = 0,
		}),
		VfxKit.emitter(feet, {
			Texture = TEX.ring, Enabled = true, Rate = 0.7, Lifetime = NumberRange.new(2.4),
			Speed = NumberRange.new(0.01), Size = NumberSequence.new(3.2),
			Transparency = ns({ { 0, 1 }, { 0.2, 0.35 }, { 0.8, 0.35 }, { 1, 1 } }),
			Color = ColorSequence.new(color), RotSpeed = NumberRange.new(20),
			Orientation = FLAT, LockedToPart = true, LightEmission = 0.8, LightInfluence = 0,
		}),
	}
	if tier ~= "low" then
		table.insert(list, VfxKit.emitter(root, {
			Texture = TEX.star, Enabled = true, Rate = 3, Lifetime = NumberRange.new(0.6, 1),
			Speed = NumberRange.new(0.5, 1.5), SpreadAngle = Vector2.new(180, 180),
			Size = ns({ { 0, 0 }, { 0.3, 0.22 }, { 1, 0 } }), Transparency = ns({ { 0, 0 }, { 1, 0.2 } }),
			Color = ColorSequence.new(WHITE, color), RotSpeed = NumberRange.new(-90, 90),
			LockedToPart = true, LightEmission = 1, LightInfluence = 0,
		}))
	end
	halos[root] = list
	root.Destroying:Once(function()
		halos[root] = nil
	end)
end

-- Real orbiters with trails, for the few pets that deserve it.
function PetHalo.attachOrbiters(root: BasePart, color: Color3, count: number, radius: number)
	local hub = Instance.new("Attachment")
	hub.Parent = root
	for i = 1, count do
		local angle = (i / count) * 2 * math.pi
		local a0, a1 = Instance.new("Attachment"), Instance.new("Attachment")
		a0.Position = Vector3.new(math.cos(angle) * radius, 0.125, math.sin(angle) * radius)
		a1.Position = a0.Position - Vector3.new(0, 0.25, 0)
		a0.Parent, a1.Parent = hub, hub
		local trail = Instance.new("Trail")
		trail.Attachment0, trail.Attachment1 = a0, a1
		trail.Lifetime, trail.MinLength, trail.FaceCamera = 0.35, 0.02, true
		trail.WidthScale = ns({ { 0, 1 }, { 1, 0 } })
		trail.Transparency = ns({ { 0, 0 }, { 1, 1 } })
		trail.Color = ColorSequence.new(WHITE, color)
		trail.LightEmission, trail.LightInfluence = 1, 0
		trail.Parent = hub
	end
	hubs[hub] = 150
	hub.Destroying:Once(function()
		hubs[hub] = nil
	end)
end

RunService.PreRender:Connect(function(dt: number)
	for hub, speed in hubs do
		hub.CFrame *= CFrame.Angles(0, math.rad(speed * dt), 0)
	end
end)

task.spawn(function() -- distance cull, twice a second
	while true do
		local camPos = Workspace.CurrentCamera.CFrame.Position
		for root, list in halos do
			local on = (root.Position - camPos).Magnitude < 60
			for _, e in list do
				e.Enabled = on
			end
		end
		task.wait(0.5)
	end
end)

return PetHalo
```

## Pitfalls
- A ParticleEmitter per wisp with a per-frame script per pet is the expensive version; 30 pets means 90 scripts' worth of updates. Use the sprite trick by default.
- The orbit sprite is one quad as wide as the orbit: at 3.6 studs it is cheap, at 12 studs on 30 pets it is serious overdraw. Keep halos small.
- Flat sprites tilt with the pet's root part. If the pet model bobs or rolls, attach to an upright anchor part instead.
- Rate below 1 with a long Lifetime takes seconds to appear after enabling; call `Emit(1)` once when the pet spawns or comes back into range.
- Trails under an attachment that teleports (pet recall) streak across the map; call `trail:Clear()` after teleports.
- Create halos on each client from a replicated attribute (pet rarity), not on the server.

## Verify in Studio
Not run. Check the dots visibly circle (not just spin in place: the dots must sit near the texture rim), the cross-fade has no visible pop, particle count with 30 pets, and frame time at Editor Quality Level 1.

Related: [[Pattern - VfxKit emitter spec builder]], [[Recipe - Rarity tiers and egg hatch reveal]], [[Technique - Character aura]], [[Particle performance rules]], Checklist - VFX readability and budget review (planned)
