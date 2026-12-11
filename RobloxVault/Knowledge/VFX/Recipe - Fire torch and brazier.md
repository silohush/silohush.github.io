---
title: Recipe - Fire torch and brazier
type: recipe
region: vfx
status: docs-read
verified: 2026-12-11
sources: ["Tools/data/roblox_api.json (Studio 0.750 API dump)", https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/ParticleEmitter.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/environment/global-wind.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/libraries/math.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Lighting.yaml]
tags: [vfx, fire, torch, light, flicker, brain/vfx]
---
# Recipe - Fire torch and brazier

**Use when:** a map needs torches, braziers or campfires: looping flame, embers, smoke and a flickering light, cheap enough to place dozens.

## Key facts
- The stock `Fire` and `Smoke` instances exist and follow wind by default, but the docs recommend ParticleEmitter for detailed work. Fire.Size range is 2 to 30, Heat -25 to 25.
- Wind: an emitter follows `Workspace.GlobalWind` only when `WindAffectsDrag = true` and `Drag > 0`.
- `math.noise(x, y, z)` returns smooth values, in practice about -0.9 to 0.9, always 0 at integer coordinates, and repeats every 256 units. Use a fractional per-light seed.
- Point light range is clamped to 120 studs (docs, on `Lighting.ExtendLightRangeTo120`). `Light.Shadows` is the costly switch; keep it off for flicker lights.
- Budget per torch at scale 1: flame 12 + core 3 + embers 7 + smoke 10 = about 32 live particles (Rate times longest Lifetime). Low tier: flame and core only, about 15.

## Values
Torch: emitters on one Attachment at the wick, +Y up. Brazier: put the same emitters in a 2 x 0.5 x 2 invisible part, multiply flame and core Rate by 1.7 and all Size values by 1.8.

| Layer | Rate | Lifetime | Speed | Spread | Size (t:v) | Transparency | Color (RGB) | LE / LI | Other |
|---|---|---|---|---|---|---|---|---|---|
| flame | 18 | 0.5 to 0.8 | 3 to 5 | 8,8 | 0:1.1, 0.4:0.9, 1:0.1 | 0:0.3, 0.2:0, 0.7:0.3, 1:1 | 255,235,170 to 255,150,40 at 0.4 to 200,50,20 | 0.9 / 0 | Acceleration 0,2,0, Rotation 0 to 360, RotSpeed -60 to 60, ZOffset 0.2, texture soft flame puff |
| core | 8 | 0.3 to 0.45 | 2 to 3 | 4,4 | 0:0.6, 1:0 | 0:0, 1:1 | 255,250,220 to 255,200,90 | 1 / 0 | ZOffset 0.4, texture soft dot |
| embers | 5 | 1 to 1.8 | 4 to 7 | 20,20 | 0:0.12, 1:0 | 0:0, 0.8:0, 1:1 | 255,190,80 to 255,80,20 | 1 / 0 | Drag 1, WindAffectsDrag true, Acceleration 0,3,0 |
| smoke | 4 | 2 to 3 | 2 to 3 | 10,10 | 0:0.8, 1:3 | 0:1, 0.2:0.7, 1:1 | 70,65,60 | 0 / 1 | Drag 0.5, WindAffectsDrag true, RotSpeed -20 to 20, ZOffset -0.5, texture soft puff |
| PointLight | - | - | - | - | - | - | 255,170,90 | - | Brightness 1.6, Range 16, Shadows false, tag `FlickerLight` |

## Code
Build one torch (client, or author the same values in Studio and skip this):

```lua
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local VfxKit = require(ReplicatedStorage:WaitForChild("VfxKit"))
local ns, cs = VfxKit.ns, VfxKit.cs
local rgb = Color3.fromRGB
local TEX = { flame = "", softDot = "", puff = "" }

local function buildTorch(wick: Attachment, tier: string)
	VfxKit.emitter(wick, {
		Name = "Flame", Texture = TEX.flame, Enabled = true, Rate = 18,
		Lifetime = NumberRange.new(0.5, 0.8), Speed = NumberRange.new(3, 5), SpreadAngle = Vector2.new(8, 8),
		Size = ns({ { 0, 1.1 }, { 0.4, 0.9 }, { 1, 0.1 } }),
		Transparency = ns({ { 0, 0.3 }, { 0.2, 0 }, { 0.7, 0.3 }, { 1, 1 } }),
		Color = cs({ { 0, rgb(255, 235, 170) }, { 0.4, rgb(255, 150, 40) }, { 1, rgb(200, 50, 20) } }),
		Acceleration = Vector3.new(0, 2, 0), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-60, 60),
		LightEmission = 0.9, LightInfluence = 0, ZOffset = 0.2,
	})
	VfxKit.emitter(wick, {
		Name = "Core", Texture = TEX.softDot, Enabled = true, Rate = 8,
		Lifetime = NumberRange.new(0.3, 0.45), Speed = NumberRange.new(2, 3), SpreadAngle = Vector2.new(4, 4),
		Size = ns({ { 0, 0.6 }, { 1, 0 } }), Transparency = ns({ { 0, 0 }, { 1, 1 } }),
		Color = ColorSequence.new(rgb(255, 250, 220), rgb(255, 200, 90)),
		LightEmission = 1, LightInfluence = 0, ZOffset = 0.4,
	})
	if tier == "low" then
		return
	end
	VfxKit.emitter(wick, {
		Name = "Embers", Texture = TEX.softDot, Enabled = true, Rate = 5,
		Lifetime = NumberRange.new(1, 1.8), Speed = NumberRange.new(4, 7), SpreadAngle = Vector2.new(20, 20),
		Size = ns({ { 0, 0.12 }, { 1, 0 } }), Transparency = ns({ { 0, 0 }, { 0.8, 0 }, { 1, 1 } }),
		Color = ColorSequence.new(rgb(255, 190, 80), rgb(255, 80, 20)),
		Drag = 1, WindAffectsDrag = true, Acceleration = Vector3.new(0, 3, 0),
		LightEmission = 1, LightInfluence = 0,
	})
	VfxKit.emitter(wick, {
		Name = "Smoke", Texture = TEX.puff, Enabled = true, Rate = 4,
		Lifetime = NumberRange.new(2, 3), Speed = NumberRange.new(2, 3), SpreadAngle = Vector2.new(10, 10),
		Size = ns({ { 0, 0.8 }, { 1, 3 } }), Transparency = ns({ { 0, 1 }, { 0.2, 0.7 }, { 1, 1 } }),
		Color = ColorSequence.new(rgb(70, 65, 60)),
		Drag = 0.5, WindAffectsDrag = true, RotSpeed = NumberRange.new(-20, 20),
		LightEmission = 0, LightInfluence = 1, ZOffset = -0.5,
	})
end
```

Flicker for every light tagged `FlickerLight`. LocalScript in StarterPlayerScripts:

```lua
local CollectionService = game:GetService("CollectionService")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local TAG, MAX_DISTANCE, STEP = "FlickerLight", 90, 0.05 -- 20 updates per second
local lights: { [Light]: { base: number, seed: number } } = {}

local function add(inst: Instance)
	if inst:IsA("Light") then
		lights[inst] = { base = inst.Brightness, seed = math.random() * 100 + 0.37 }
	end
end
for _, inst in CollectionService:GetTagged(TAG) do add(inst) end
CollectionService:GetInstanceAddedSignal(TAG):Connect(add)
CollectionService:GetInstanceRemovedSignal(TAG):Connect(function(inst) lights[inst] = nil end)

local acc = 0
RunService.Heartbeat:Connect(function(dt: number)
	acc += dt
	if acc < STEP then return end
	acc = 0
	local t = os.clock()
	local camPos = Workspace.CurrentCamera.CFrame.Position
	for light, info in lights do
		local parent = light.Parent
		if not parent then continue end
		local pos = if parent:IsA("Attachment") then parent.WorldPosition else (parent :: BasePart).Position
		local near = (pos - camPos).Magnitude < MAX_DISTANCE
		light.Enabled = near
		if near then
			-- slow sway plus fast jitter, about +-30 percent total
			local n = 0.22 * math.noise(t * 6, info.seed) + 0.08 * math.noise(t * 23, info.seed)
			light.Brightness = info.base * (1 + n)
		end
	end
end)
```

## Pitfalls
- Flicker on the server replicates a property change per light per tick to every player. Run it on clients only.
- Flicker amplitude above about 35 percent reads as a strobe and is uncomfortable; keep it subtle.
- With StreamingEnabled, lights stream in and out; the tag signals handle that. Do not cache lights at startup only.
- Many overlapping lights cost more than the particles. See Reference - Light sources and mobile light budget (planned).
- A flame texture with a hard edge shows popping as particles spawn. Use the transparency ramp that starts at 0.3 and soft-edged art.

## Verify in Studio
Not run. Place 30 torches: check frame time at Editor Quality Level 1, that flames lean with `Workspace.GlobalWind` only via embers and smoke, and that flicker looks like fire, not a strobe.

Related: [[Pattern - VfxKit emitter spec builder]], [[Recipe - Smoke dust and fog puffs]], Reference - Light sources and mobile light budget (planned), [[Recipe - Explosion]], [[Particle performance rules]]
