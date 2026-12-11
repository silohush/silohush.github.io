---
title: Recipe - Lightning and electric arcs
type: recipe
region: vfx
status: docs-read
verified: 2026-12-11
sources: ["Tools/data/roblox_api.json (Studio 0.750 API dump)", https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Beam.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Attachment.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/datatypes/Random.yaml]
tags: [vfx, lightning, beam, electric, procedural, brain/vfx]
---
# Recipe - Lightning and electric arcs

**Use when:** a lightning strike, chain-lightning spell or a looping electric arc between two points needs a jagged, flickering bolt.

## Key facts
- A bolt is a chain of straight Beams between attachments. Jitter comes from moving the interior attachments every 30 to 50 ms; nothing is tweened.
- Beam defaults (API dump): Segments 10, Transparency 0.5, Width 1, FaceCamera false, TextureSpeed 1, LightEmission 0. Set `Segments = 1` for straight pieces, `Transparency = 0`, `FaceCamera = true`.
- `Beam.Brightness` (default 1, range 0 to 10000) scales emitted light when LightInfluence is below 1; 3 pushes the bolt over the bloom threshold.
- Jitter envelope: offset times `sin(alpha * pi)` so both ends stay pinned to their targets.
- Timing (starting values): strike life 0.25 s, re-jitter every 0.04 s (6 shapes), width holds for the first third then shrinks to 0. Looping arcs re-roll every 0.3 s.
- Cost per bolt: `segments + 1` attachments and `2 * segments` beams (glow + core). 8 segments is 16 beams. Low tier: 5 segments, glow only, no branches.
- Beams and attachments must both be under Workspace to draw.

## Values
| Piece | Settings |
|---|---|
| glow beam | Width 0.5 (main), Color theme (for example 130,190,255), Transparency 0, LightEmission 1, LightInfluence 0, Brightness 3, FaceCamera true, Segments 1, ZOffset 0 |
| core beam | Width 0.18, Color white, same otherwise, ZOffset 0.05 |
| jitter | 1.2 studs at the middle for a 20 stud bolt; scale with length times 0.06 |
| branch | starts at a random interior node, length 30% of the bolt, direction bent 25 to 45 degrees, 3 segments, width 45%, life 70% |
| flash | PointLight at the strike end: Brightness 10, Range 24, 0.15 s |

## Code
ModuleScript `LightningVfx` in ReplicatedStorage, client only.

```lua
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local VfxKit = require(ReplicatedStorage:WaitForChild("VfxKit"))

local rng = Random.new()
local WHITE = Color3.new(1, 1, 1)

local function beam(a0: Attachment, a1: Attachment, width: number, color: Color3, z: number): Beam
	local b = Instance.new("Beam")
	b.Attachment0, b.Attachment1 = a0, a1
	b.Width0, b.Width1 = width, width
	b.Segments, b.FaceCamera, b.TextureSpeed = 1, true, 0
	b.Color = ColorSequence.new(color)
	b.Transparency = NumberSequence.new(0)
	b.LightEmission, b.LightInfluence, b.Brightness = 1, 0, 3
	b.ZOffset = z
	b.Parent = a0
	return b
end

export type Options = { segments: number?, jitter: number?, width: number?, life: number?,
	color: Color3?, branches: number?, core: boolean? }

local Lightning = {}

function Lightning.bolt(from: Vector3, to: Vector3, opts: Options?)
	local o: Options = opts or {}
	local segments = o.segments or 8
	local length = (to - from).Magnitude
	local jitter = o.jitter or length * 0.06
	local width = o.width or 0.5
	local life = o.life or 0.25
	local color = o.color or Color3.fromRGB(130, 190, 255)

	local dir = (to - from).Unit
	local right = dir:Cross(Vector3.yAxis)
	if right.Magnitude < 0.01 then
		right = dir:Cross(Vector3.xAxis)
	end
	right = right.Unit
	local up = right:Cross(dir)

	local nodes, beams = {}, {}
	for i = 0, segments do
		nodes[i + 1] = VfxKit.attachment(CFrame.new(from:Lerp(to, i / segments)))
	end
	for i = 1, segments do
		table.insert(beams, { beam(nodes[i], nodes[i + 1], width, color, 0), 1 })
		if o.core ~= false then
			table.insert(beams, { beam(nodes[i], nodes[i + 1], width * 0.36, WHITE, 0.05), 0.36 })
		end
	end

	local function rejitter()
		for i = 2, segments do -- interior nodes only
			local alpha = (i - 1) / segments
			local offset = (right * rng:NextNumber(-1, 1) + up * rng:NextNumber(-1, 1))
				* jitter * math.sin(alpha * math.pi)
			nodes[i].WorldPosition = from:Lerp(to, alpha) + offset
		end
	end

	for _ = 1, o.branches or 0 do
		local alpha = rng:NextInteger(2, segments - 1) / segments
		local start = from:Lerp(to, alpha)
		local bend = (dir + (right * rng:NextNumber(-1, 1) + up * rng:NextNumber(-1, 1)) * 0.7).Unit
		Lightning.bolt(start, start + bend * length * 0.3,
			{ segments = 3, jitter = jitter * 0.5, width = width * 0.45, life = life * 0.7, color = color, core = false })
	end

	task.spawn(function()
		local elapsed = 0
		while elapsed < life do
			rejitter()
			local w = math.clamp(1.5 * (1 - elapsed / life), 0, 1) -- full width for the first third
			for _, entry in beams do
				local b, scale = entry[1], entry[2]
				b.Width0, b.Width1 = width * scale * w, width * scale * w
			end
			elapsed += task.wait(0.04)
		end
		for _, n in nodes do
			n:Destroy() -- beams are parented to nodes
		end
	end)
end

-- Sky strike with flash at the ground point.
function Lightning.strike(target: Vector3, height: number)
	Lightning.bolt(target + Vector3.new(rng:NextNumber(-8, 8), height, rng:NextNumber(-8, 8)), target,
		{ segments = 10, width = 0.9, branches = 2 })
	local att = VfxKit.attachment(CFrame.new(target + Vector3.yAxis))
	VfxKit.lightPulse(att, Color3.fromRGB(190, 220, 255), 10, 24, 0.15)
	VfxKit.destroyAfter(att, 0.3)
end

-- Looping arc between two moving attachments. Returns a stop function.
function Lightning.arcLoop(a0: Attachment, a1: Attachment, opts: Options?): () -> ()
	local running = true
	task.spawn(function()
		while running and a0.Parent and a1.Parent do
			local o: Options = table.clone(opts or {})
			o.life = 0.3
			o.width = o.width or 0.25
			Lightning.bolt(a0.WorldPosition, a1.WorldPosition, o)
			task.wait(0.3)
		end
	end)
	return function()
		running = false
	end
end

return Lightning
```
Add impact sparks at the end point with [[Recipe - Impact stack]] and a screen flash from [[Technique - Camera shake and hit-stop]] for strikes near the player.

## Pitfalls
- Creating 16 beams per bolt is fine for a strike, wasteful for a loop on 20 coils. For permanent arcs build the chain once and only call the jitter step.
- Full-screen white flashes more than three times a second are a photosensitivity risk (WCAG guidance, recall). Rate-limit sky strikes and skip the screen flash when the player has reduced motion on.
- `FaceCamera = false` beams vanish edge-on; lightning needs `FaceCamera = true`.
- Branch recursion must pass `branches = 0` (as above, by omission) or it fans out forever.
- A looping arc whose endpoints are destroyed must stop: the loop checks `Parent`.

## Verify in Studio
Not run. Check that ends stay pinned, that the shape changes about 6 times in 0.25 s without looking like a sine wave, bloom strength at Brightness 3, and beam count in the Explorer returns to zero after a strike.

Related: [[Pattern - VfxKit emitter spec builder]], [[Beam and Trail - property reference]], [[Recipe - Laser beam]], [[Technique - Camera shake and hit-stop]], Guide - Glow done right (planned)
