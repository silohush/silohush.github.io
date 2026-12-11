---
title: Recipe - Shockwave ground ring
type: recipe
region: vfx
status: docs-read
verified: 2026-12-11
sources: ["Tools/data/roblox_api.json (Studio 0.750 API dump)", https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/ParticleEmitter.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/effects/particle-emitters.md]
tags: [vfx, shockwave, ring, ground, aoe, brain/vfx]
---
# Recipe - Shockwave ground ring

**Use when:** a slam, landing or explosion needs an expanding ring flat on the ground plus dust pushed outward.

## Key facts
- Flat sprite trick: `Orientation = VelocityPerpendicular` with a tiny `Speed` (0.01) along the surface normal makes the quad lie in the surface plane. The official waterfall foam uses the same setup.
- Particle `Size` is the quad width in studs. If the ring fills the texture edge to edge, ring diameter equals Size, so radius R needs a final Size of 2R.
- `SpreadAngle` axes: with EmissionDirection Top the X and Y components spread around the emitter's X and Z axes. One component at 360 gives a full circle. To spray dust in the ground plane, turn the attachment so +Y lies in the plane and its Z is the normal, then use `Vector2.new(0, 360)`.
- Sphere and Cylinder emitter shapes do not display correctly on an Attachment (docs); they need a BasePart parent. This recipe avoids shapes.
- `Drag`: the docs call it the rate at which particles lose half their speed. Recall: speed halves every 1/Drag seconds, so travel distance is about Speed / (0.69 * Drag).
- Budget at scale 1: 2 ring quads + 18 dust. The ring quads are large (overdraw); never stack more than 2.

## Values
Authored for radius 7 studs; `play` rescales.

| Layer | Emit | Lifetime | Speed | SpreadAngle | Size (t:v) | Transparency | Color | LE / LI | Other |
|---|---|---|---|---|---|---|---|---|---|
| ring | 1 at 0 ms, 1 at 60 ms | 0.35 | 0.01 | 0,0 | 0:1, 0.25:8, 1:14 | 0:0, 0.6:0.3, 1:1 | 255,240,210 | 1 / 0 | Orientation VelocityPerpendicular, Rotation 0 to 360, texture thin ring |
| dust | 18 at 0 ms | 0.5 to 0.9 | 14 to 20 | 0,360 | 0:1.2, 1:3.5 | 0:0.4, 0.5:0.6, 1:1 | 150,140,125 | 0 / 1 | Drag 3.5, Acceleration 0,3,0, RotSpeed -40 to 40, texture soft puff |

## Code
ModuleScript `ShockwaveVfx` in ReplicatedStorage, client only.

```lua
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local VfxKit = require(ReplicatedStorage:WaitForChild("VfxKit"))
local ns = VfxKit.ns

local TEX = { ring = "", puff = "" } -- owned asset ids

local RING = {
	Texture = TEX.ring, -- thin ring touching the texture edges, soft outer falloff
	Lifetime = NumberRange.new(0.35), Speed = NumberRange.new(0.01),
	Size = ns({ { 0, 1 }, { 0.25, 8 }, { 1, 14 } }),
	Transparency = ns({ { 0, 0 }, { 0.6, 0.3 }, { 1, 1 } }),
	Color = ColorSequence.new(Color3.fromRGB(255, 240, 210)),
	Rotation = NumberRange.new(0, 360),
	Orientation = Enum.ParticleOrientation.VelocityPerpendicular,
	LightEmission = 1, LightInfluence = 0,
}
local DUST = {
	Texture = TEX.puff,
	Lifetime = NumberRange.new(0.5, 0.9), Speed = NumberRange.new(14, 20),
	SpreadAngle = Vector2.new(0, 360),
	Size = ns({ { 0, 1.2 }, { 1, 3.5 } }),
	Transparency = ns({ { 0, 0.4 }, { 0.5, 0.6 }, { 1, 1 } }),
	Color = ColorSequence.new(Color3.fromRGB(150, 140, 125)),
	Drag = 3.5, Acceleration = Vector3.new(0, 3, 0),
	Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-40, 40),
	LightEmission = 0, LightInfluence = 1,
}

local function scaleSeq(seq: NumberSequence, k: number): NumberSequence
	local keys = {}
	for i, kp in seq.Keypoints do
		keys[i] = NumberSequenceKeypoint.new(kp.Time, kp.Value * k, kp.Envelope * k)
	end
	return NumberSequence.new(keys)
end

local Shockwave = {}

function Shockwave.play(position: Vector3, normal: Vector3, radius: number)
	local k = radius / 7
	local flat = VfxKit.surface(position + normal * 0.1, normal) -- 0.1 stud lift avoids z-fighting
	local ringAtt = VfxKit.attachment(flat)
	local dustAtt = VfxKit.attachment(flat * CFrame.Angles(math.rad(90), 0, 0)) -- +Y now in the ground plane
	local ring = VfxKit.emitter(ringAtt, RING)
	ring.Size = scaleSeq(ring.Size, k)
	local dust = VfxKit.emitter(dustAtt, DUST)
	dust.Speed = NumberRange.new(14 * k, 20 * k)
	dust.Size = scaleSeq(dust.Size, math.clamp(k, 0.6, 2))
	task.spawn(function()
		task.wait() -- new emitters need a frame before Emit
		ring:Emit(1)
		VfxKit.emit(dust, 18)
		task.wait(0.06)
		ring:Emit(1) -- echo ring
	end)
	VfxKit.destroyAfter(ringAtt, 1.2)
	VfxKit.destroyAfter(dustAtt, 1.2)
end

return Shockwave
```

Mesh variant: when the ring edge must match a damage radius exactly or must wrap uneven ground, use a flat ring MeshPart and tween `Size` and `Transparency` as in Technique - Mesh-based VFX (planned). Meshes cost a draw call each but no overdraw surprises from particle limits.

## Pitfalls
- If dust sprays in a vertical fan instead of along the ground, the SpreadAngle component is the other one: use `Vector2.new(360, 0)`.
- On slopes pass the real surface normal from the raycast, or the ring clips into the hill.
- A ring quad bigger than about 40 studs covers most of a phone screen with a transparent quad. For large AoE use a decal or mesh instead.
- Particle rings ignore terrain bumps; they are flat quads.

## Verify in Studio
Not run. Check the ring lies flat on a floor and on a 30 degree ramp, that the final ring edge sits at `radius`, and which SpreadAngle component produces the horizontal circle.

Related: [[Pattern - VfxKit emitter spec builder]], [[Recipe - Impact stack]], Technique - Attack telegraphs (planned), [[Recipe - Explosion]], [[Recipe - Waterfall]]
