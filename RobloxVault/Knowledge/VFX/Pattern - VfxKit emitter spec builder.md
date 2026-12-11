---
title: Pattern - VfxKit emitter spec builder
type: pattern
region: vfx
status: docs-read
verified: 2026-12-11
sources: ["Tools/data/roblox_api.json (Studio 0.750 API dump)", https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/ParticleEmitter.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/effects/particle-emitters.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Debris.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/datatypes/NumberSequence.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/datatypes/ColorSequence.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/TweenService.yaml]
tags: [vfx, particleemitter, module, builder, brain/vfx]
---
# Pattern - VfxKit emitter spec builder

**Use when:** any recipe in this vault gives an emitter stack as a `LAYERS` table. This module turns those tables into emitters and plays them. Every VFX recipe note requires it.

## Key facts
- A ParticleEmitter only renders when parented to a BasePart or to an Attachment inside one. Emission from an Attachment starts at the attachment position and travels along its +Y (EmissionDirection Top) unless changed.
- `Emit(particleCount)` defaults to 16 and ignores `Enabled`. `Rate` is capped at 400/s (100/s on mobile); `Lifetime` is capped at 20 s and 0 emits nothing.
- `Instance.new("ParticleEmitter")` defaults (API dump): Enabled true, Rate 20, Lifetime 5 to 10, Speed 5, Size 1, Transparency 0, SpreadAngle 0,0, Drag 0, LightEmission 0, LightInfluence 0, Orientation FacingCamera, EmissionDirection Top, Texture `rbxasset://textures/particles/sparkles_main.dds`. A fresh emitter therefore starts streaming 20 particles per second; the kit sets `Enabled = false` first.
- `LightInfluence` is 0 from `Instance.new` and 1 when inserted with Studio tools. The kit sets 0 explicitly; override per layer.
- NumberSequence: at most 20 keypoints, first at time 0, last at time 1. ColorSequence: 2 to 20 keypoints. Keypoint envelope adds per-particle random variance.
- TweenService cannot tween NumberSequence, ColorSequence or NumberRange (supported: number, boolean, CFrame, Rect, Color3, UDim, UDim2, Vector2, Vector2int16, Vector3, EnumItem). Animate emitter curves by assigning new sequences in code.
- `Debris:AddItem` holds at most 1,000 objects and its lifetime is a maximum, not exact. The kit uses `task.delay` plus `Destroy`.
- An empty `Texture` string in a layer is skipped so the built-in sparkle texture shows as a stand-in until an owned asset id is filled in.

## Code
ModuleScript `VfxKit` in ReplicatedStorage. Require it from client scripts only.

```lua
--!strict
local TweenService = game:GetService("TweenService")
local Workspace = game:GetService("Workspace")

export type Layer = { props: { [string]: any }, count: number?, delay: number? }
export type Layers = { [string]: Layer }

local VfxKit = {}
VfxKit.scale = 1 -- particle count multiplier; set by the quality tier (0.35 low, 0.7 mid, 1 high)

function VfxKit.ns(points: { { number } }): NumberSequence
	local keys = table.create(#points)
	for i, p in points do
		keys[i] = NumberSequenceKeypoint.new(p[1], p[2], p[3] or 0) -- time, value, envelope
	end
	return NumberSequence.new(keys)
end

function VfxKit.cs(points: { { any } }): ColorSequence
	local keys = table.create(#points)
	for i, p in points do
		keys[i] = ColorSequenceKeypoint.new(p[1], p[2]) -- time, Color3
	end
	return ColorSequence.new(keys)
end

local host: Part? = nil
local function getHost(): Part
	if host and host.Parent then
		return host
	end
	local p = Instance.new("Part")
	p.Name = "VfxHost"
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = false
	p.Transparency = 1
	p.Size = Vector3.one
	p.CFrame = CFrame.identity
	p.Parent = Workspace
	host = p
	return p
end

function VfxKit.attachment(cframe: CFrame, parent: Instance?): Attachment
	local a = Instance.new("Attachment")
	a.Parent = parent or getHost()
	a.WorldCFrame = cframe
	return a
end

-- CFrame at `position` whose +Y is the surface normal (emitters fire along +Y).
function VfxKit.surface(position: Vector3, normal: Vector3): CFrame
	local up = normal.Unit
	local right = up:Cross(Vector3.zAxis)
	if right.Magnitude < 0.01 then
		right = up:Cross(Vector3.xAxis)
	end
	return CFrame.fromMatrix(position, right.Unit, up)
end

function VfxKit.emitter(parent: Instance, props: { [string]: any }): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	e.Enabled = false
	e.LightInfluence = 0
	for name, value in props do
		if name == "Texture" and value == "" then
			continue
		end
		(e :: any)[name] = value
	end
	e.Parent = parent
	return e
end

function VfxKit.build(parent: Instance, layers: Layers): { [string]: ParticleEmitter }
	local made = {}
	for name, layer in layers do
		local e = VfxKit.emitter(parent, layer.props)
		e.Name = name
		made[name] = e
	end
	return made
end

function VfxKit.emit(e: ParticleEmitter, count: number)
	e:Emit(math.max(1, math.round(count * VfxKit.scale)))
end

-- Fire every layer that has a count, honouring its delay (seconds).
function VfxKit.play(made: { [string]: ParticleEmitter }, layers: Layers)
	for name, layer in layers do
		local e, count = made[name], layer.count
		if not e or not count then
			continue
		end
		if layer.delay and layer.delay > 0 then
			task.delay(layer.delay, VfxKit.emit, e, count)
		else
			VfxKit.emit(e, count)
		end
	end
end

function VfxKit.destroyAfter(inst: Instance, seconds: number)
	task.delay(seconds, function()
		inst:Destroy()
	end)
end

-- Unpooled convenience: build at a CFrame, play, destroy after `life` seconds.
function VfxKit.oneShot(cframe: CFrame, layers: Layers, life: number): Attachment
	local att = VfxKit.attachment(cframe)
	local made = VfxKit.build(att, layers)
	task.spawn(function()
		task.wait() -- one frame so new emitters register before Emit
		VfxKit.play(made, layers)
	end)
	VfxKit.destroyAfter(att, life)
	return att
end

function VfxKit.tween(inst: Instance, seconds: number, goal: { [string]: any },
	style: Enum.EasingStyle?, dir: Enum.EasingDirection?): Tween
	local info = TweenInfo.new(seconds, style or Enum.EasingStyle.Quad, dir or Enum.EasingDirection.Out)
	local t = TweenService:Create(inst, info, goal)
	t:Play()
	return t
end

function VfxKit.lightPulse(parent: Instance, color: Color3, brightness: number, range: number, seconds: number)
	local light = Instance.new("PointLight")
	light.Color = color
	light.Brightness = brightness
	light.Range = range
	light.Shadows = false
	light.Parent = parent
	VfxKit.tween(light, seconds, { Brightness = 0 })
	VfxKit.destroyAfter(light, seconds + 0.05)
end

return VfxKit
```

Layer shape used by every recipe: `name = { count = 12, delay = 0.03, props = { Lifetime = NumberRange.new(0.2, 0.4), ... } }`. Layers without `count` are continuous: set `Rate` in props and toggle `Enabled`.

## Pitfalls
- `oneShot` waits one frame because an `Emit` in the same frame the emitter is created can produce nothing (recall, community reports). The pooled path in Pattern - VFX replication and pooling (planned) has no such delay; use it for anything that fires often.
- `life` must cover the longest `delay` plus the longest `Lifetime.Max`, or particles vanish when the attachment is destroyed.
- The host part sits at the origin. If off-screen culling by parent bounds shows up, parent the attachment to a nearby part instead (not verified either way).
- Never run this on the server: emitters created there replicate to every client and cost network and server time.

## Verify in Studio
Not run. Check that a `oneShot` burst appears on the first call, that `VfxKit.scale = 0.35` visibly thins a burst, and that no `VfxHost` attachments remain after effects end.

Related: [[ParticleEmitter - property reference]], Pattern - VFX replication and pooling (planned), [[Workflow - VFX preset check]], [[Particle performance rules]]
