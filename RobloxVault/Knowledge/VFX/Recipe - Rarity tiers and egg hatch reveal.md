---
title: Recipe - Rarity tiers and egg hatch reveal
type: recipe
region: vfx
status: docs-read
verified: 2026-12-11
sources: ["Tools/data/roblox_api.json (Studio 0.750 API dump)", https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Model.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/TweenService.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/production/publishing/accessibility.md]
tags: [vfx, rarity, egg, reveal, timeline, brain/vfx]
---
# Recipe - Rarity tiers and egg hatch reveal

**Use when:** pets, items or loot need a consistent rarity look from common to mythic, and an egg or chest opening needs a timed reveal that scales with the tier.

## Key facts
- Escalation rule: each tier adds one new kind of motion, not just more particles. Players read "something new is moving" faster than "30% more sparkles".
- Do not rely on colour alone (over 5% of people have some colour blindness, per the accessibility guide): tiers also differ by layer count, motion and a text label.
- Tier table (starting values; layers refer to [[Recipe - Pet halo]]):

| Tier | Colour RGB | Idle layers | Motion added | Live particles | Reveal stars / shake / screen flash |
|---|---|---|---|---|---|
| common | 200,200,200 | none | none | 0 | 8 / 0 / no |
| uncommon | 90,220,110 | sparkles Rate 2 | twinkle | 2 | 12 / 0 / no |
| rare | 70,150,255 | + ground ring | slow ring spin 20 deg/s | 6 | 16 / 0.15 / no |
| epic | 180,90,255 | + orbit sprite | orbit 120 deg/s | 9 | 24 / 0.3 / no |
| legendary | 255,200,60 | + rising motes Rate 5, light column | vertical rise, column pulse every 3 s | 16 | 32 / 0.45 / yes 0.15 s |
| mythic | 255,70,120 with hue cycling | + second counter-rotating orbit, real orbiters with trails | counter-rotation, colour cycle 6 s, trails | 24 | 40 / 0.6 / yes 0.15 s |

- Reveal timeline (seconds): 0.0 to 1.2 wobble grows from 6 to 14 degrees at 7 Hz with the tier-colour ground glow fading in; 1.2 crack beat (FOV punch -3, 80 ms pause); 1.28 burst (flash, shell shards, ring, star fountain, light, shake); 1.28 to 1.58 pet scales 0.2 to 1 with Back Out; 1.6 halo attaches and name pops; 2.4 control returns. Allow skip after 0.5 s.
- `Model:ScaleTo(factor)` scales a model about its pivot relative to its original size. `TweenService:GetValue(alpha, style, direction)` returns an eased alpha for manual loops.

## Code
ModuleScript `RevealVfx` in ReplicatedStorage, client only. `Reveal.play` yields about 1.7 s; call it inside `task.spawn`.

```lua
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Workspace = game:GetService("Workspace")
local VfxKit = require(ReplicatedStorage:WaitForChild("VfxKit"))
local Shockwave = require(ReplicatedStorage:WaitForChild("ShockwaveVfx"))
local CameraFx = require(ReplicatedStorage:WaitForChild("CameraFx"))
local PetHalo = require(ReplicatedStorage:WaitForChild("PetHaloVfx"))
local ns = VfxKit.ns
local rgb = Color3.fromRGB
local TEX = { softDot = "", star = "", chip = "" }
local WHITE = Color3.new(1, 1, 1)

local RARITY = {
	common = { color = rgb(200, 200, 200), stars = 8, shake = 0, flash = false },
	uncommon = { color = rgb(90, 220, 110), stars = 12, shake = 0, flash = false },
	rare = { color = rgb(70, 150, 255), stars = 16, shake = 0.15, flash = false },
	epic = { color = rgb(180, 90, 255), stars = 24, shake = 0.3, flash = false },
	legendary = { color = rgb(255, 200, 60), stars = 32, shake = 0.45, flash = true },
	mythic = { color = rgb(255, 70, 120), stars = 40, shake = 0.6, flash = true },
}

local function burstLayers(info)
	return {
		flash = { count = 1, props = {
			Texture = TEX.softDot, Lifetime = NumberRange.new(0.1), Speed = NumberRange.new(0),
			Size = ns({ { 0, 3 }, { 1, 9 } }), Transparency = ns({ { 0, 0.1 }, { 1, 1 } }),
			Color = ColorSequence.new(WHITE), LightEmission = 1, LightInfluence = 0, ZOffset = 1,
		} },
		shell = { count = 14, props = {
			Texture = TEX.chip, -- angular shell fragment
			Lifetime = NumberRange.new(0.7, 1.1), Speed = NumberRange.new(14, 26), SpreadAngle = Vector2.new(90, 90),
			Size = ns({ { 0, 0.5, 0.15 }, { 0.8, 0.5 }, { 1, 0 } }), Transparency = ns({ { 0, 0 }, { 0.9, 0 }, { 1, 1 } }),
			Color = ColorSequence.new(rgb(240, 235, 225)),
			Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-300, 300),
			Acceleration = Vector3.new(0, -60, 0), LightEmission = 0, LightInfluence = 1,
		} },
		stars = { count = info.stars, delay = 0.03, props = {
			Texture = TEX.star, -- 4-point star
			Lifetime = NumberRange.new(0.7, 1.2), Speed = NumberRange.new(10, 22), SpreadAngle = Vector2.new(60, 60),
			Size = ns({ { 0, 0.55 }, { 1, 0 } }), Transparency = ns({ { 0, 0 }, { 0.8, 0 }, { 1, 1 } }),
			Color = ColorSequence.new(WHITE, info.color),
			Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-180, 180),
			Drag = 1.5, Acceleration = Vector3.new(0, -15, 0), LightEmission = 1, LightInfluence = 0, ZOffset = 0.5,
		} },
	}
end

local Reveal = {}
Reveal.RARITY = RARITY

function Reveal.play(egg: Model, pet: Model, tier: string)
	local info = RARITY[tier] or RARITY.common
	local base = egg:GetPivot()
	local _, size = egg:GetBoundingBox()
	local floor = base.Position - Vector3.new(0, size.Y / 2, 0)

	-- 1. anticipation: 1.2 s wobble that grows
	local t0 = os.clock()
	while os.clock() - t0 < 1.2 do
		local t = os.clock() - t0
		local amp = 6 + 8 * (t / 1.2)
		egg:PivotTo(base * CFrame.Angles(0, 0, math.rad(amp * math.sin(t * 2 * math.pi * 7))))
		RunService.PreRender:Wait()
	end
	egg:PivotTo(base)

	-- 2. crack beat
	CameraFx.fovPunch(-3, 0.05, 0.2)
	task.wait(0.08)

	-- 3. burst
	VfxKit.oneShot(CFrame.new(base.Position), burstLayers(info), 2)
	Shockwave.play(floor, Vector3.yAxis, 6)
	if info.flash then
		CameraFx.flash(WHITE, 0.5, 0.15)
	end
	if info.shake > 0 then
		CameraFx.shake(info.shake)
	end
	egg:Destroy()

	-- 4. pet scales in over 0.3 s
	pet:PivotTo(base)
	pet:ScaleTo(0.2)
	pet.Parent = Workspace
	local s0 = os.clock()
	repeat
		local alpha = math.min((os.clock() - s0) / 0.3, 1)
		local eased = TweenService:GetValue(alpha, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
		pet:ScaleTo(0.2 + 0.8 * eased)
		RunService.PreRender:Wait()
	until alpha >= 1
	pet:ScaleTo(1)

	-- 5. idle halo by tier
	local root = pet.PrimaryPart
	if root and tier ~= "common" then
		PetHalo.attach(root, info.color, if tier == "uncommon" then "low" else "high")
		if tier == "mythic" then
			PetHalo.attachOrbiters(root, info.color, 3, 2.2)
		end
	end
end

return Reveal
```
Mythic hue cycling: every 0.2 s set each halo emitter's `Color` to `ColorSequence.new(Color3.fromHSV((os.clock() / 6) % 1, 0.7, 1))`; sequences cannot be tweened.

## Pitfalls
- The server rolls the result and tells the client the tier; the client only plays the show. Never roll or grant on the client.
- If paid, disclose the odds in the UI before purchase; the reveal must not imply better odds than the real ones.
- A reveal that cannot be skipped becomes a chore by the tenth egg. Provide skip and a multi-open fast mode (burst only, 0.4 s each).
- Screen flash and shake must respect reduced motion; `CameraFx` handles that centrally.
- `ScaleTo` every frame on a large rig is not free; it is fine for one pet for 0.3 s, not for crowds.
- Showing the tier colour in the glow at 0.8 s spoils the surprise deliberately; if suspense matters more, keep the glow white until the burst.

## Verify in Studio
Not run. Check the wobble pivots about the egg base, the pet does not flash at full size for a frame before scaling, the six tiers are distinguishable in a greyscale screenshot, and total time is about 2.4 s.

Related: [[Recipe - Pet halo]], [[Technique - Camera shake and hit-stop]], [[Recipe - Shockwave ground ring]], [[Recipe - Heal buff aura and level-up burst]], [[Pattern - VfxKit emitter spec builder]]
