---
title: Recipe - Rune magic circle
type: recipe
region: vfx
status: docs-read
verified: 2026-12-11
sources: ["Tools/data/roblox_api.json (Studio 0.750 API dump)", https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/ParticleEmitter.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Beam.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/TweenService.yaml]
tags: [vfx, rune, magic, circle, surfacegui, brain/vfx]
---
# Recipe - Rune magic circle

**Use when:** a spell, summon, checkpoint or buff zone needs a glowing circle on the ground with rotating layers, rising motes and a pulse when cast.

## Key facts
- Unlit image on the ground: a `SurfaceGui` (Face Top) on an invisible flat part. `SurfaceGui.LightInfluence` defaults to 0 (ignores scene light) and `SurfaceGui.Brightness` (default 1) pushes it over the bloom threshold. A plain Decal is lit by the scene and goes dark at night.
- `ImageLabel.Rotation`, `ImageTransparency` and `SurfaceGui.Brightness` are numbers, so TweenService animates them. A repeat count of -1 loops forever.
- Emitter on a BasePart spawns inside the part volume; `Shape = Disc` keeps motes inside the circle. Disc is a BasePart-parent shape feature; do not rely on shapes under an Attachment.
- Soft light column: one Beam from the centre to a point above, `FaceCamera = true`, width equal to the circle diameter, transparency fading upward.
- Layers and motion (starting values): outer ring image 360 degrees per 14 s clockwise, inner glyph image 360 per 9 s counter-clockwise, motes Rate 12, column beam static, pulse on cast.

## Values
| Layer | Settings |
|---|---|
| outer image | ring with tick marks, white on transparent, 512 px; ImageColor3 theme colour; spin 14 s |
| inner image | glyphs or star, 512 px, drawn inside 70% of the canvas; spin -9 s |
| motes | Rate 12, Lifetime 1 to 1.6, Speed 1.5 to 3, SpreadAngle 5,5, Size 0:0, 0.2:0.25, 1:0, Transparency 0:0, 0.7:0.2, 1:1, LightEmission 1, LightInfluence 0, Acceleration 0,1,0, Shape Disc, texture soft dot |
| column Beam | Width0 = Width1 = 2R, height 3, Transparency 0:0.6, 1:1, LightEmission 1, LightInfluence 0, Segments 2, TextureSpeed 0 |
| cast pulse | flat ring particle Size 0:R, 1:2.6R over 0.3 s; motes Emit 16; Brightness 6 back to 2.5 in 0.3 s; PointLight 4 to 0 in 0.3 s |

## Code
ModuleScript `RuneVfx` in ReplicatedStorage, client only.

```lua
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local Workspace = game:GetService("Workspace")
local VfxKit = require(ReplicatedStorage:WaitForChild("VfxKit"))
local ns = VfxKit.ns

local TEX = { outer = "", inner = "", softDot = "", ring = "" } -- owned asset ids

local function image(gui: SurfaceGui, id: string, color: Color3, spinSeconds: number, dir: number)
	local img = Instance.new("ImageLabel")
	img.Size = UDim2.fromScale(1, 1)
	img.BackgroundTransparency = 1
	img.Image = id
	img.ImageColor3 = color
	img.ImageTransparency = 1
	img.Parent = gui
	local info = TweenInfo.new(spinSeconds, Enum.EasingStyle.Linear, Enum.EasingDirection.In, -1)
	local spin = TweenService:Create(img, info, { Rotation = 360 * dir })
	spin:Play()
	return img, spin
end

local Rune = {}

function Rune.spawn(position: Vector3, normal: Vector3, radius: number, color: Color3)
	local part = Instance.new("Part")
	part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch = true, false, false, false
	part.CastShadow, part.Transparency = false, 1
	part.Size = Vector3.new(radius * 2, 0.05, radius * 2)
	part.CFrame = VfxKit.surface(position + normal * 0.05, normal)
	part.Parent = Workspace

	local gui = Instance.new("SurfaceGui")
	gui.Face = Enum.NormalId.Top
	gui.CanvasSize = Vector2.new(512, 512)
	gui.LightInfluence = 0
	gui.Brightness = 2.5
	gui.Parent = part
	local outer, spinA = image(gui, TEX.outer, color, 14, 1)
	local inner, spinB = image(gui, TEX.inner, color, 9, -1)
	VfxKit.tween(outer, 0.25, { ImageTransparency = 0 })
	VfxKit.tween(inner, 0.35, { ImageTransparency = 0.1 })

	local motes = VfxKit.emitter(part, {
		Texture = TEX.softDot,
		Rate = 12, Lifetime = NumberRange.new(1, 1.6), Speed = NumberRange.new(1.5, 3),
		SpreadAngle = Vector2.new(5, 5),
		Size = ns({ { 0, 0 }, { 0.2, 0.25 }, { 1, 0 } }),
		Transparency = ns({ { 0, 0 }, { 0.7, 0.2 }, { 1, 1 } }),
		Color = ColorSequence.new(Color3.new(1, 1, 1), color),
		Acceleration = Vector3.new(0, 1, 0),
		Shape = Enum.ParticleEmitterShape.Disc,
		LightEmission = 1, LightInfluence = 0,
	})
	motes.Enabled = true

	local a0 = VfxKit.attachment(part.CFrame, part)
	local a1 = VfxKit.attachment(part.CFrame * CFrame.new(0, 3, 0), part)
	local column = Instance.new("Beam")
	column.Attachment0, column.Attachment1 = a0, a1
	column.Width0, column.Width1 = radius * 2, radius * 2
	column.FaceCamera, column.Segments, column.TextureSpeed = true, 2, 0
	column.Color = ColorSequence.new(color)
	column.Transparency = ns({ { 0, 0.6 }, { 1, 1 } })
	column.LightEmission, column.LightInfluence = 1, 0
	column.Parent = part

	local pulse = VfxKit.emitter(a0, {
		Texture = TEX.ring,
		Lifetime = NumberRange.new(0.3), Speed = NumberRange.new(0.01),
		Size = ns({ { 0, radius }, { 1, radius * 2.6 } }),
		Transparency = ns({ { 0, 0.1 }, { 1, 1 } }),
		Color = ColorSequence.new(color),
		Orientation = Enum.ParticleOrientation.VelocityPerpendicular,
		LightEmission = 1, LightInfluence = 0,
	})

	local handle = {}
	function handle.cast()
		pulse:Emit(1)
		VfxKit.emit(motes, 16)
		gui.Brightness = 6
		VfxKit.tween(gui, 0.3, { Brightness = 2.5 })
		VfxKit.lightPulse(a0, color, 4, radius * 3, 0.3)
	end
	function handle.destroy()
		motes.Enabled = false
		column.Enabled = false
		VfxKit.tween(outer, 0.3, { ImageTransparency = 1 })
		VfxKit.tween(inner, 0.3, { ImageTransparency = 1 })
		task.delay(1.8, function() -- lets the last motes finish
			spinA:Cancel()
			spinB:Cancel()
			part:Destroy()
		end)
	end
	return handle
end

return Rune
```
Usage: `local rune = Rune.spawn(pos, Vector3.yAxis, 6, Color3.fromRGB(120, 200, 255))`, then `rune.cast()` at the cast frame and `rune.destroy()` when the spell ends.

## Pitfalls
- Looping tweens keep running until cancelled; `destroy` must cancel both spins.
- Inner art that reaches the canvas corners visibly clips while rotating. Keep rotating art inside the inscribed circle.
- A SurfaceGui canvas over 512 px on many circles wastes memory; 256 is enough below 8 studs radius.
- The column Beam is a camera-facing card: from directly above it collapses to a line. For top-down cameras drop the column and raise mote Rate instead.
- Brightness above about 3 with bloom on turns coloured runes white. See Guide - Glow done right (planned).

## Verify in Studio
Not run. Check that the SurfaceGui draws on a part with Transparency 1, that both images rotate about the centre, that motes stay inside the disc, and how the circle looks at ClockTime 0 and 14.

Related: [[Pattern - VfxKit emitter spec builder]], Technique - Attack telegraphs (planned), [[Recipe - Heal buff aura and level-up burst]], [[TweenService and easing - reference]], [[Technique - Pulsing glow]]
