---
title: Recipe - Explosion
type: recipe
region: vfx
status: docs-read
verified: 2026-12-11
sources: ["Tools/data/roblox_api.json (Studio 0.750 API dump)", https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/ParticleEmitter.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/effects/particle-emitters.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Explosion.yaml]
tags: [vfx, explosion, flipbook, smoke, debris, brain/vfx]
---
# Recipe - Explosion

**Use when:** a bomb, barrel or boss attack needs a full explosion: flash, fireball, smoke, debris, embers, ground ring, light and camera shake.

## Key facts
- Timeline (starting values, radius 10 studs):

| ms | Layer | Emit | Lives |
|---|---|---|---|
| 0 | flash + PointLight (Brightness 8, Range 30, 350 ms) | 1 | 100 ms |
| 0 | fireball (flipbook) | 5 | 500 to 700 ms |
| 0 | debris | 12 | 0.8 to 1.3 s |
| 0 | ground ring and dust ([[Recipe - Shockwave ground ring]]) | 2 + 18 | 0.35 to 0.9 s |
| 30 | embers | 20 | 0.8 to 1.6 s |
| 60 | smoke column | 8 | 1.6 to 2.4 s |
| 0 | camera shake by distance | - | about 600 ms |

- Flipbook: `FlipbookLayout = Grid4x4` is 16 frames. With `FlipbookMode = OneShot` the frame rate comes from the particle Lifetime and `FlipbookFramerate` is ignored, so every fireball finishes its animation exactly as it dies.
- Clients low on memory switch flipbooks off (docs). The fireball must still look acceptable as a static puff: keep the Size and Color curves doing most of the work.
- Bright layers sit in front (`ZOffset` 1 flash, 0.5 fireball, 0.3 embers), smoke behind (-1) so the dark smoke frames the fire.
- The engine `Explosion` instance applies force and breaks joints on the server (`BlastRadius` 0 to 100). Set `Explosion.Visible = false` there and play this recipe on clients.
- Peak at scale 1: 46 particles here plus 20 from the ring recipe.

## Code
ModuleScript `ExplosionVfx` in ReplicatedStorage, client only.

```lua
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local VfxKit = require(ReplicatedStorage:WaitForChild("VfxKit"))
local Shockwave = require(ReplicatedStorage:WaitForChild("ShockwaveVfx"))
local CameraFx = require(ReplicatedStorage:WaitForChild("CameraFx"))
local ns, cs = VfxKit.ns, VfxKit.cs

local TEX = { softDot = "", fireSheet = "", puff = "", chip = "" } -- owned asset ids
local rgb = Color3.fromRGB

local LAYERS = {
	flash = { count = 1, props = {
		Texture = TEX.softDot, Lifetime = NumberRange.new(0.1), Speed = NumberRange.new(0),
		Size = ns({ { 0, 6 }, { 1, 14 } }), Transparency = ns({ { 0, 0.1 }, { 1, 1 } }),
		Color = ColorSequence.new(rgb(255, 245, 220)),
		LightEmission = 1, LightInfluence = 0, ZOffset = 1,
	} },
	fireball = { count = 5, props = {
		Texture = TEX.fireSheet, -- 4x4 sheet of a rolling fire puff, 1024 px, padded frames
		FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4,
		FlipbookMode = Enum.ParticleFlipbookMode.OneShot,
		Lifetime = NumberRange.new(0.5, 0.7), Speed = NumberRange.new(2, 6),
		SpreadAngle = Vector2.new(180, 180),
		Size = ns({ { 0, 3 }, { 0.3, 7 }, { 1, 9 } }),
		Transparency = ns({ { 0, 0 }, { 0.6, 0.1 }, { 1, 1 } }),
		Color = cs({ { 0, rgb(255, 240, 200) }, { 0.35, rgb(255, 150, 50) }, { 1, rgb(90, 40, 30) } }),
		Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-30, 30),
		Drag = 2, LightEmission = 0.7, LightInfluence = 0, ZOffset = 0.5,
	} },
	debris = { count = 12, props = {
		Texture = TEX.chip, -- small angular rock chip
		Lifetime = NumberRange.new(0.8, 1.3), Speed = NumberRange.new(30, 55),
		SpreadAngle = Vector2.new(70, 70),
		Size = ns({ { 0, 0.4, 0.15 }, { 0.8, 0.4, 0.15 }, { 1, 0 } }),
		Transparency = ns({ { 0, 0 }, { 0.9, 0 }, { 1, 1 } }),
		Color = ColorSequence.new(rgb(70, 62, 55)),
		Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-360, 360),
		Drag = 0.5, Acceleration = Vector3.new(0, -90, 0),
		LightEmission = 0, LightInfluence = 1,
	} },
	embers = { count = 20, delay = 0.03, props = {
		Texture = TEX.softDot,
		Lifetime = NumberRange.new(0.8, 1.6), Speed = NumberRange.new(10, 28),
		SpreadAngle = Vector2.new(90, 90),
		Size = ns({ { 0, 0.25 }, { 1, 0 } }),
		Transparency = ns({ { 0, 0 }, { 0.8, 0.2 }, { 1, 1 } }),
		Color = cs({ { 0, rgb(255, 200, 90) }, { 1, rgb(255, 90, 20) } }),
		Drag = 2, Acceleration = Vector3.new(0, -12, 0),
		LightEmission = 1, LightInfluence = 0, ZOffset = 0.3,
	} },
	smoke = { count = 8, delay = 0.06, props = {
		Texture = TEX.puff,
		Lifetime = NumberRange.new(1.6, 2.4), Speed = NumberRange.new(4, 9),
		SpreadAngle = Vector2.new(25, 25),
		Size = ns({ { 0, 3 }, { 1, 9, 1 } }),
		Transparency = ns({ { 0, 0.3 }, { 0.5, 0.55 }, { 1, 1 } }),
		Color = cs({ { 0, rgb(60, 55, 50) }, { 1, rgb(110, 105, 100) } }),
		Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-25, 25),
		Drag = 1.5, Acceleration = Vector3.new(0, 3, 0),
		LightEmission = 0, LightInfluence = 1, ZOffset = -1,
	} },
}

local Explosion = {}
Explosion.LAYERS = LAYERS

function Explosion.play(position: Vector3, tier: string?)
	local up = Vector3.yAxis
	local att = VfxKit.oneShot(VfxKit.surface(position, up), LAYERS, 3)
	Shockwave.play(position, up, 10)
	if tier ~= "low" then
		VfxKit.lightPulse(att, Color3.fromRGB(255, 170, 80), 8, 30, 0.35)
	end
	CameraFx.shakeFrom(position, 0.8, 60) -- trauma 0.8 at the centre, none past 60 studs
end

return Explosion
```

## Pitfalls
- Do not parent the effect to the exploding object; it is usually destroyed in the same frame and takes the particles with it. Use a world attachment as above.
- Big additive fireballs on a bright sky clip to white. The colour ramp must end dark and `LightEmission` should stay below 1 for the fireball.
- Smoke with `LightInfluence = 0` glows at night. Smoke and debris always take scene light.
- Several explosions in one frame multiply overdraw; cap concurrent explosions per client (2 low, 4 mid, 6 high as starting values) and drop smoke first.
- The flipbook sheet must match the layout (see [[Technique - Flipbook particles and texture design]]) or `FlipbookIncompatible` reports an error and the texture shows as one static image.

## Verify in Studio
Not run. Check the order reads flash, fire, then smoke; that the fireball animation completes once; the look with flipbooks unavailable (set `FlipbookLayout = None`); and frame time with four explosions at once at Editor Quality Level 1.

Related: [[Pattern - VfxKit emitter spec builder]], [[Recipe - Shockwave ground ring]], [[Technique - Camera shake and hit-stop]], [[Recipe - Fire torch and brazier]], [[Recipe - Smoke dust and fog puffs]]
