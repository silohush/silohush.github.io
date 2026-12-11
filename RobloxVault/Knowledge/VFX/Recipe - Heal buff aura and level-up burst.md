---
title: Recipe - Heal buff aura and level-up burst
type: recipe
region: vfx
status: docs-read
verified: 2026-12-11
sources: ["Tools/data/roblox_api.json (Studio 0.750 API dump)", https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/ParticleEmitter.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/effects/particle-emitters.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Trail.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Beam.yaml]
tags: [vfx, heal, buff, levelup, aura, brain/vfx]
---
# Recipe - Heal buff aura and level-up burst

**Use when:** a character is healed or buffed (soft, rising, looping) or levels up (a one-second celebration: ring, spirals, light column, star fountain).

## Key facts
- An emitter parented to a BasePart spawns inside that part. With `Shape = Cylinder` and `ShapeStyle = Surface`, motes appear on a cylinder around the root part. Shapes need a BasePart parent; Sphere and Cylinder do not display correctly under an Attachment (docs).
- With a shape, `Speed` moves particles in or out of the shape (`ShapeInOut`), so the upward drift comes from `Acceleration`, not Speed.
- `LockedToPart = true` keeps aura particles with a running character.
- Rising spiral: two Trails on a small invisible rotor part that is rotated and raised by code each frame. No particles needed.
- Light column: a camera-facing Beam from the feet to 12 studs up; tween `Width0` and `Width1`.
- Colour language (starting values): heal green 120,255,160; shield or mana blue 110,190,255; damage buff orange 255,170,60; level-up gold 255,215,90. Always pair with white highlights.
- Level-up timeline: 0 ms ground ring + spirals + column in; 150 ms star fountain; 400 ms chest flash and light; 500 ms column out; done at 1.3 s. About 30 particles.

## Values
| Layer | Settings |
|---|---|
| heal motes (loop) | Rate 14, Lifetime 0.9 to 1.4, Speed 0.5 to 1, Acceleration 0,7,0, Size 0:0, 0.2:0.35, 1:0, Transparency 0:0, 0.7:0.2, 1:1, LightEmission 1, LightInfluence 0, LockedToPart true, Shape Cylinder, ShapeStyle Surface, texture plus sign or soft dot |
| ground ring | Emit 1, Lifetime 0.4, Speed 0.01, Size 0:2, 1:10, Transparency 0:0, 1:1, Orientation VelocityPerpendicular, LightEmission 1, texture thin ring |
| spiral Trails x2 | radius 2.2, attachment gap 0.4, Lifetime 0.5, WidthScale 0:1, 1:0, Transparency 0:0, 1:1, LightEmission 1, FaceCamera true; rotor rises 5.5 studs and turns twice in 0.8 s |
| column Beam | height 12, width 0 to 4 in 0.1 s, hold, 4 to 0 over 0.4 s from 500 ms, Transparency 0:0.2, 1:1, LightEmission 1, FaceCamera true |
| star fountain | Emit 20 at 150 ms, Lifetime 0.8 to 1.2, Speed 12 to 20, SpreadAngle 25,25, Acceleration 0,-20,0, Size 0:0.5, 1:0, RotSpeed -180 to 180, LightEmission 1, texture 4-point star |

## Code
ModuleScript `AuraVfx` in ReplicatedStorage, client only.

```lua
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")
local VfxKit = require(ReplicatedStorage:WaitForChild("VfxKit"))
local ns = VfxKit.ns
local TEX = { mote = "", ring = "", star = "" }
local WHITE = Color3.new(1, 1, 1)

local function spiral(root: BasePart, color: Color3, duration: number, turns: number, radius: number)
	local rotor = Instance.new("Part")
	rotor.Anchored, rotor.CanCollide, rotor.CanQuery, rotor.CanTouch = true, false, false, false
	rotor.Transparency, rotor.Size = 1, Vector3.one
	rotor.CFrame = CFrame.new(root.Position - Vector3.new(0, 2.5, 0))
	rotor.Parent = Workspace
	local trails = {}
	for side = 0, 1 do
		local x, z = math.cos(side * math.pi) * radius, math.sin(side * math.pi) * radius
		local a0, a1 = Instance.new("Attachment"), Instance.new("Attachment")
		a0.Position, a1.Position = Vector3.new(x, 0.2, z), Vector3.new(x, -0.2, z)
		a0.Parent, a1.Parent = rotor, rotor
		local t = Instance.new("Trail")
		t.Attachment0, t.Attachment1 = a0, a1
		t.Lifetime, t.MinLength, t.FaceCamera = 0.5, 0.05, true
		t.WidthScale = ns({ { 0, 1 }, { 1, 0 } })
		t.Transparency = ns({ { 0, 0 }, { 1, 1 } })
		t.Color = ColorSequence.new(WHITE, color)
		t.LightEmission, t.LightInfluence = 1, 0
		t.Parent = rotor
		table.insert(trails, t)
	end
	local start = os.clock()
	local conn: RBXScriptConnection
	conn = RunService.PreRender:Connect(function()
		local alpha = (os.clock() - start) / duration
		if alpha >= 1 or not root.Parent then
			conn:Disconnect()
			for _, t in trails do t.Enabled = false end
			VfxKit.destroyAfter(rotor, 0.6)
			return
		end
		rotor.CFrame = CFrame.new(root.Position + Vector3.new(0, -2.5 + 5.5 * alpha, 0))
			* CFrame.Angles(0, alpha * turns * 2 * math.pi, 0)
	end)
end

local Aura = {}

-- Looping heal or buff aura. Returns a stop function.
function Aura.start(character: Model, color: Color3): () -> ()
	local root = character:WaitForChild("HumanoidRootPart") :: BasePart
	local motes = VfxKit.emitter(root, {
		Texture = TEX.mote, Enabled = true, Rate = 14,
		Lifetime = NumberRange.new(0.9, 1.4), Speed = NumberRange.new(0.5, 1),
		Acceleration = Vector3.new(0, 7, 0),
		Size = ns({ { 0, 0 }, { 0.2, 0.35 }, { 1, 0 } }),
		Transparency = ns({ { 0, 0 }, { 0.7, 0.2 }, { 1, 1 } }),
		Color = ColorSequence.new(WHITE, color),
		Shape = Enum.ParticleEmitterShape.Cylinder, ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface,
		LockedToPart = true, LightEmission = 1, LightInfluence = 0,
	})
	return function()
		motes.Enabled = false
		VfxKit.destroyAfter(motes, 1.5)
	end
end

function Aura.levelUp(character: Model, color: Color3)
	local root = character:WaitForChild("HumanoidRootPart") :: BasePart
	local feet = VfxKit.attachment(root.CFrame * CFrame.new(0, -2.9, 0), root)
	local top = VfxKit.attachment(root.CFrame * CFrame.new(0, 9, 0), root)

	local ring = VfxKit.emitter(feet, {
		Texture = TEX.ring, Lifetime = NumberRange.new(0.4), Speed = NumberRange.new(0.01),
		Size = ns({ { 0, 2 }, { 1, 10 } }), Transparency = ns({ { 0, 0 }, { 1, 1 } }),
		Color = ColorSequence.new(color), Orientation = Enum.ParticleOrientation.VelocityPerpendicular,
		LightEmission = 1, LightInfluence = 0,
	})
	local stars = VfxKit.emitter(feet, {
		Texture = TEX.star, Lifetime = NumberRange.new(0.8, 1.2), Speed = NumberRange.new(12, 20),
		SpreadAngle = Vector2.new(25, 25), Acceleration = Vector3.new(0, -20, 0),
		Size = ns({ { 0, 0.5 }, { 1, 0 } }), Transparency = ns({ { 0, 0 }, { 0.8, 0 }, { 1, 1 } }),
		Color = ColorSequence.new(WHITE, color),
		Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-180, 180),
		LightEmission = 1, LightInfluence = 0,
	})
	local column = Instance.new("Beam")
	column.Attachment0, column.Attachment1 = feet, top
	column.Width0, column.Width1 = 0, 0
	column.FaceCamera, column.Segments, column.TextureSpeed = true, 2, 0
	column.Color = ColorSequence.new(color)
	column.Transparency = ns({ { 0, 0.2 }, { 1, 1 } })
	column.LightEmission, column.LightInfluence = 1, 0
	column.Parent = feet

	spiral(root, color, 0.8, 2, 2.2)
	VfxKit.tween(column, 0.1, { Width0 = 4, Width1 = 4 })
	task.spawn(function()
		task.wait() -- new emitters need a frame
		ring:Emit(1)
		task.wait(0.15)
		VfxKit.emit(stars, 20)
		task.wait(0.25)
		VfxKit.lightPulse(feet, color, 5, 16, 0.4)
		task.wait(0.1)
		VfxKit.tween(column, 0.4, { Width0 = 0, Width1 = 0 }, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
	end)
	VfxKit.destroyAfter(feet, 2)
	VfxKit.destroyAfter(top, 2)
end

return Aura
```

## Pitfalls
- Root part height differs by rig scale; -2.9 studs suits a default R15 character. Raycast down for exact feet on scaled avatars.
- An aura on every player multiplies cost. Loop Rate 14 is about 17 live particles each; halve the Rate on low tier and hide auras beyond 80 studs.
- A looping aura must be stopped on death and respawn; connect `Humanoid.Died` and call the stop function.
- The ring is not `LockedToPart`, so it stays where the level-up happened while the player runs on. That is intended; the column and stars follow the root.
- Play the level-up for the local player immediately and for others from the replicated event; do not create it on the server.

## Verify in Studio
Not run. Check motes wrap the body rather than a box, the spiral makes two clean turns without a streak from the origin, and the column reads from a top-down camera (it is a camera-facing card).

Related: [[Pattern - VfxKit emitter spec builder]], [[Technique - Character aura]], [[Recipe - Rune magic circle]], [[Recipe - Rarity tiers and egg hatch reveal]], [[Recipe - Pet halo]]
