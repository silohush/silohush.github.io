---
title: Recipe - Sword slash arc
type: recipe
region: vfx
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Beam.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Trail.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/ParticleEmitter.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AnimationTrack.yaml]
tags: [vfx, slash, beam, trail, melee]
---
# Recipe - Sword slash arc

**Use when:** a melee swing needs a readable arc, a blade trail and contact sparks timed to the hit frame.

## Key facts
- Beam curve: control point P1 sits `CurveSize0` studs along Attachment0's +X; P2 sits `CurveSize1` studs along Attachment1's -X. Rotating the attachments aims the bulge.
- `Width0`, `Width1` are plain numbers, so TweenService can animate them. `Color` and `Transparency` are sequences along the beam length, not over time, and need at least keypoints-1 `Segments` to display.
- Trail: `Lifetime` 0.01 to 20 s (default 2). Width is the distance between its two attachments times `WidthScale` (0 to 1). `Enabled = false` stops new segments; old ones fade by Lifetime.
- `AnimationTrack.KeyframeReached` is deprecated. Use `GetMarkerReachedSignal(name)` with animation event markers.
- Timing (starting values, 0 ms = hit frame): trail on at swing start (about -80 ms), arc grows -33 to 0 ms, sparks and impact at 0 ms, arc fades 0 to +140 ms, trail off at +60 ms.

## Values
| Object | Settings |
|---|---|
| Arc glow Beam | CurveSize0 4, CurveSize1 4, Segments 16, FaceCamera false, LightEmission 1, LightInfluence 0, Brightness 2, TextureMode Stretch, TextureLength 1, TextureSpeed 0, Transparency 0:1, 0.15:0.1, 0.8:0, 1:1, ZOffset 0, widths 0 to 1.2/3.2 to 0. Texture: crescent streak, opaque centre band, soft edges |
| Arc core Beam | same, colour white, ZOffset 0.05, widths 0 to 0.4/1.2 to 0 |
| Blade Trail | Lifetime 0.15, MinLength 0.05, WidthScale 0:1, 1:0.2, Transparency 0:0.2, 1:1, LightEmission 0.8, LightInfluence 0, FaceCamera false, TextureMode Stretch, TextureLength 1. Texture: horizontal gradient streak |
| Sparks emitter | see `SPARKS` in code; Emit 14 at the contact point |

## Code
ModuleScript `SlashVfx` in ReplicatedStorage, required by client code.

```lua
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local VfxKit = require(ReplicatedStorage:WaitForChild("VfxKit"))
local ns, cs = VfxKit.ns, VfxKit.cs

local TEX = { arc = "", streak = "" } -- owned asset ids go here

local SPARKS = {
	sparks = { count = 14, props = {
		Texture = TEX.streak, -- thin bright streak on transparent
		Lifetime = NumberRange.new(0.15, 0.3),
		Speed = NumberRange.new(25, 45),
		SpreadAngle = Vector2.new(35, 35),
		Size = ns({ { 0, 0.35 }, { 1, 0 } }),
		Squash = NumberSequence.new(-1.5), -- negative stretches along travel with VelocityParallel
		Transparency = ns({ { 0, 0 }, { 0.7, 0 }, { 1, 1 } }),
		Color = cs({ { 0, Color3.new(1, 1, 1) }, { 0.3, Color3.fromRGB(255, 220, 150) }, { 1, Color3.fromRGB(255, 140, 40) } }),
		LightEmission = 1, LightInfluence = 0,
		Drag = 3, Acceleration = Vector3.new(0, -40, 0),
		Rotation = NumberRange.new(0), RotSpeed = NumberRange.new(0),
		Orientation = Enum.ParticleOrientation.VelocityParallel,
		ZOffset = 0.5,
	} },
}

local Slash = {}

local function arcBeam(a0: Attachment, a1: Attachment, color: Color3, zOffset: number): Beam
	local b = Instance.new("Beam")
	b.Attachment0, b.Attachment1 = a0, a1
	b.CurveSize0, b.CurveSize1 = 4, 4
	b.Segments = 16
	b.Width0, b.Width1 = 0, 0
	b.FaceCamera = false
	b.LightEmission, b.LightInfluence, b.Brightness = 1, 0, 2
	b.Texture = TEX.arc
	b.TextureMode, b.TextureLength, b.TextureSpeed = Enum.TextureMode.Stretch, 1, 0
	b.Color = ColorSequence.new(color)
	b.Transparency = ns({ { 0, 1 }, { 0.15, 0.1 }, { 0.8, 0 }, { 1, 1 } })
	b.ZOffset = zOffset
	b.Parent = a0
	return b
end

-- rootCFrame: HumanoidRootPart.CFrame at the hit frame. tiltDeg rolls the swing plane.
function Slash.arc(rootCFrame: CFrame, tiltDeg: number, color: Color3)
	local base = rootCFrame * CFrame.Angles(0, 0, math.rad(tiltDeg))
	-- +X of a0 and -X of a1 both point forward, so the arc bulges about 3 studs ahead
	local a0 = VfxKit.attachment(base * CFrame.new(-4, 0.5, -2) * CFrame.Angles(0, math.rad(90), 0))
	local a1 = VfxKit.attachment(base * CFrame.new(4, 0.5, -2) * CFrame.Angles(0, math.rad(-90), 0))
	local glow = arcBeam(a0, a1, color, 0)
	local core = arcBeam(a0, a1, Color3.new(1, 1, 1), 0.05)
	VfxKit.tween(glow, 0.033, { Width0 = 1.2, Width1 = 3.2 })
	VfxKit.tween(core, 0.033, { Width0 = 0.4, Width1 = 1.2 })
	task.delay(0.033, function()
		VfxKit.tween(glow, 0.14, { Width0 = 0, Width1 = 0 }, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
		VfxKit.tween(core, 0.10, { Width0 = 0, Width1 = 0 }, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
	end)
	VfxKit.destroyAfter(a0, 0.3)
	VfxKit.destroyAfter(a1, 0.3)
end

function Slash.sparks(position: Vector3, normal: Vector3)
	-- attachment +Y along the surface normal so sparks leave the surface
	local cf = CFrame.lookAlong(position, normal) * CFrame.Angles(math.rad(-90), 0, 0)
	VfxKit.oneShot(cf, SPARKS, 0.5)
end

-- blade: long axis assumed +Y. Call once when the tool is equipped.
function Slash.attachTrail(blade: BasePart, color: Color3): Trail
	local base, tip = Instance.new("Attachment"), Instance.new("Attachment")
	base.Position = Vector3.new(0, 0.5, 0)
	tip.Position = Vector3.new(0, blade.Size.Y / 2, 0)
	base.Parent, tip.Parent = blade, blade
	local trail = Instance.new("Trail")
	trail.Attachment0, trail.Attachment1 = base, tip
	trail.Lifetime, trail.MinLength = 0.15, 0.05
	trail.WidthScale = ns({ { 0, 1 }, { 1, 0.2 } })
	trail.Transparency = ns({ { 0, 0.2 }, { 1, 1 } })
	trail.Color = ColorSequence.new(Color3.new(1, 1, 1), color)
	trail.LightEmission, trail.LightInfluence = 0.8, 0
	trail.FaceCamera = false
	trail.Texture = TEX.streak
	trail.TextureMode, trail.TextureLength = Enum.TextureMode.Stretch, 1
	trail.Enabled = false
	trail.Parent = blade
	return trail
end

-- Animation needs markers "SwingStart", "Arc" (2 frames before contact) and "SwingEnd".
function Slash.bind(track: AnimationTrack, root: BasePart, trail: Trail, color: Color3)
	local conns = {
		track:GetMarkerReachedSignal("SwingStart"):Connect(function() trail.Enabled = true end),
		track:GetMarkerReachedSignal("Arc"):Connect(function() Slash.arc(root.CFrame, -20, color) end),
		track:GetMarkerReachedSignal("SwingEnd"):Connect(function() trail.Enabled = false end),
	}
	track.Stopped:Once(function()
		trail.Enabled = false
		for _, c in conns do c:Disconnect() end
	end)
end

return Slash
```
Call `Slash.sparks(hitPosition, hitNormal)` from the hit handler and pair it with [[Recipe - Impact stack]] and hit-stop.

## Pitfalls
- With `FaceCamera = false` the ribbon can be edge-on. Which attachment axis the width follows is not stated in the docs (recall: local Z). If the arc looks like a line from above, roll both attachments 90 degrees about their X axis, or set `FaceCamera = true` for top-down cameras.
- Do not wait for the server to show the arc for the local attacker; play it from the animation marker and let other clients play it from the replicated remote.
- A trail left enabled while the weapon idles draws constantly. Always disable on `Stopped`.
- Empty `Texture` gives a solid ribbon; acceptable as a stand-in only.

## Verify in Studio
Not run. Check arc orientation at tilt 0 and -20, that the arc peak lands on the contact frame, and that the trail does not smear when the character teleports (call `trail:Clear()` after teleports).

Related: [[Pattern - VfxKit emitter spec builder]], [[Recipe - Impact stack]], [[Technique - Camera shake and hit-stop]], [[Beam and Trail - property reference]], [[Recipe - Paired attacker and victim with hit marker]]
