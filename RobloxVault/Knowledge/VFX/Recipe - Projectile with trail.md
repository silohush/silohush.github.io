---
title: Recipe - Projectile with trail
type: recipe
region: vfx
status: docs-read
verified: 2026-12-11
sources: ["Tools/data/roblox_api.json (Studio 0.750 API dump)", https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Trail.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/ParticleEmitter.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/RunService.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/datatypes/RaycastParams.yaml]
tags: [vfx, projectile, trail, pooling, client, brain/vfx]
---
# Recipe - Projectile with trail

**Use when:** a magic bolt, bullet tracer or thrown orb needs a core, glow, trail and a clean hand-off to an impact effect, reused from a pool.

## Key facts
- The visual projectile is client-only: an anchored part moved every frame on `RunService.PreRender` (the docs name it the replacement for `RenderStepped`). The server decides hits separately; never trust this raycast for damage.
- Trail defaults (API dump): Lifetime 2, MinLength 0.1, MaxLength 0 (no cap), FaceCamera false, Transparency 0.5, TextureMode Stretch. Lifetime range 0.01 to 20.
- Changing a trail's attachments or teleporting its part while enabled draws a streak across the map. On reuse: move the part, `trail:Clear()`, then `Enabled = true`.
- `Enabled = false` on emitters and trail stops new output; existing particles and segments finish on their own. Wait the longest lifetime (0.5 s here) before returning the visual to the pool.
- `LockedToPart = true` keeps glow particles on the core; trailing sparks leave it false so they stay behind.
- Per projectile at scale 1: about 3 glow + 8 spark particles alive. 20 projectiles on screen is about 220 particles.

## Values
| Piece | Settings |
|---|---|
| core Part | Ball, Size 0.6, Material Neon, Anchored, CanCollide/CanQuery/CanTouch false, CastShadow false |
| glow | Rate 12, Lifetime 0.25, Speed 0, Size 0:2.2, 1:1.6, Transparency 0:0.5, 1:1, LightEmission 1, LightInfluence 0, LockedToPart true, ZOffset -0.5, texture soft dot |
| sparks | Rate 25, Lifetime 0.2 to 0.4, Speed 1 to 3, SpreadAngle 180,180, Size 0:0.25, 1:0, Transparency 0:0, 1:1, Drag 2, LightEmission 1, LightInfluence 0, texture soft dot |
| Trail | attachments at Y +0.3 and -0.3, Lifetime 0.25, MinLength 0.05, WidthScale 0:1, 1:0, Transparency 0:0, 1:1, Color white to theme, LightEmission 1, LightInfluence 0, FaceCamera true |

## Code
ModuleScript `ProjectileVfx` in ReplicatedStorage, client only.

```lua
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")
local VfxKit = require(ReplicatedStorage:WaitForChild("VfxKit"))
local Impact = require(ReplicatedStorage:WaitForChild("ImpactVfx"))
local ns = VfxKit.ns

local TEX = { softDot = "" }
local PARK = CFrame.new(0, -500, 0)
local WHITE = Color3.new(1, 1, 1)
local pool, active = {}, {}

local function build()
	local part = Instance.new("Part")
	part.Shape = Enum.PartType.Ball
	part.Size = Vector3.new(0.6, 0.6, 0.6)
	part.Material = Enum.Material.Neon
	part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch = true, false, false, false
	part.CastShadow = false
	part.CFrame = PARK
	local a0, a1 = Instance.new("Attachment"), Instance.new("Attachment")
	a0.Position, a1.Position = Vector3.new(0, 0.3, 0), Vector3.new(0, -0.3, 0)
	a0.Parent, a1.Parent = part, part
	local trail = Instance.new("Trail")
	trail.Attachment0, trail.Attachment1 = a0, a1
	trail.Lifetime, trail.MinLength = 0.25, 0.05
	trail.WidthScale = ns({ { 0, 1 }, { 1, 0 } })
	trail.Transparency = ns({ { 0, 0 }, { 1, 1 } })
	trail.LightEmission, trail.LightInfluence, trail.FaceCamera = 1, 0, true
	trail.Enabled = false
	trail.Parent = part
	local glow = VfxKit.emitter(part, {
		Texture = TEX.softDot, Rate = 12, Lifetime = NumberRange.new(0.25), Speed = NumberRange.new(0),
		Size = ns({ { 0, 2.2 }, { 1, 1.6 } }), Transparency = ns({ { 0, 0.5 }, { 1, 1 } }),
		LightEmission = 1, LightInfluence = 0, LockedToPart = true, ZOffset = -0.5,
	})
	local sparks = VfxKit.emitter(part, {
		Texture = TEX.softDot, Rate = 25, Lifetime = NumberRange.new(0.2, 0.4), Speed = NumberRange.new(1, 3),
		SpreadAngle = Vector2.new(180, 180), Size = ns({ { 0, 0.25 }, { 1, 0 } }),
		Transparency = ns({ { 0, 0 }, { 1, 1 } }), Drag = 2, LightEmission = 1, LightInfluence = 0,
	})
	part.Parent = Workspace
	return { part = part, trail = trail, glow = glow, sparks = sparks }
end

local function finish(p, position: Vector3?, normal: Vector3?)
	p.part.Transparency = 1
	p.glow.Enabled, p.sparks.Enabled, p.trail.Enabled = false, false, false
	if position and normal then
		p.part.CFrame = CFrame.new(position)
		Impact.play(position, normal) -- hand-off: the impact owns the screen from here
	end
	task.delay(0.5, function()
		p.trail:Clear()
		p.part.CFrame = PARK
		table.insert(pool, p)
	end)
end

local Projectile = {}

function Projectile.fire(origin: Vector3, direction: Vector3, speed: number, range: number,
	color: Color3, ignore: { Instance })
	local p = table.remove(pool) or build()
	p.part.Color = color
	p.trail.Color = ColorSequence.new(WHITE, color)
	p.glow.Color = ColorSequence.new(color)
	p.sparks.Color = ColorSequence.new(WHITE, color)
	p.part.CFrame = CFrame.lookAlong(origin, direction)
	p.part.Transparency = 0
	p.trail:Clear()
	p.trail.Enabled, p.glow.Enabled, p.sparks.Enabled = true, true, true
	p.dir, p.speed, p.range, p.travelled = direction.Unit, speed, range, 0
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = ignore
	p.params = params
	table.insert(active, p)
end

RunService.PreRender:Connect(function(dt: number)
	for i = #active, 1, -1 do
		local p = active[i]
		local step = p.dir * p.speed * dt
		local hit = Workspace:Raycast(p.part.Position, step, p.params)
		p.travelled += step.Magnitude
		if hit or p.travelled >= p.range then
			active[i] = active[#active]
			active[#active] = nil
			finish(p, hit and hit.Position, hit and hit.Normal)
		else
			p.part.CFrame += step
		end
	end
end)

return Projectile
```
Pre-warm with a loop that builds 8 visuals and inserts them into `pool` at startup so the first shots do not allocate.

## Pitfalls
- Unanchored projectiles with physics replicate and stutter under network ownership. Keep visuals anchored and local.
- Speed above about 300 studs/s leaves gaps between trail samples at low frame rates; lengthen the trail Lifetime or draw a single tracer Beam instead.
- If the server reports the real hit point later, do not replay the impact; let the local impact stand unless the difference is large.
- The core is Neon: with bloom on, a white core blows out. Use a saturated colour. See Guide - Glow done right (planned).
- Forgetting `trail:Clear()` on reuse shows the old trail for one frame at the new origin.

## Verify in Studio
Not run. Fire 20 in a second: no streaks from the park position, trail tapers to nothing, impact appears on the surface, pool size stops growing.

Related: [[Pattern - VfxKit emitter spec builder]], [[Recipe - Impact stack]], Pattern - VFX replication and pooling (planned), [[Beam and Trail - property reference]], [[Recipe - Laser beam]]
