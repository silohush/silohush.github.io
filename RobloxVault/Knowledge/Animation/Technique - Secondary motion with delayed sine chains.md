---
title: Technique - Secondary motion with delayed sine chains
type: technique
region: animation
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Bone.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Motor6D.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Animator.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/RunService.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/TweenService.yaml, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [secondary-motion, tail, wings, sine, creature, brain/animation]
---
# Technique - Secondary motion with delayed sine chains

**Use when:** tails, wings, ears, antennae, fins or tentacles should move without hand-keyed clips.

## Key facts
- A chain is a list of joints from base to tip: `Bone`s of a skinned mesh, or `Motor6D` / `AnimationConstraint` joints of a part rig. All three expose `Transform` (CFrame, default identity, not replicated).
- Write `Transform` in `RunService.PreSimulation`. If an Animator also drives the joint this frame, multiply (`offset * Transform`); if nothing else drives it, assign the absolute value.
- `Bone.Transform` moves only the look of a skinned mesh, not collisions.
- Not replicated: run the driver on every client that can see the creature.
- All amplitudes, frequencies and phase steps below are starting values.

## Values
Formula for link `i` (0 at the base), time `t` in seconds:
```
angle_i = A * (1 + g * i) * sin(2*pi*f*t - i*phi) + sway * (i + 1) / n
```
`A` base amplitude, `g` growth per link, `f` frequency in Hz, `phi` phase lag per link in radians, `sway` an extra angle from body motion, `n` link count. A positive `phi` makes the wave travel from base to tip. One full wave spans `2*pi / phi` links.

| Part | Links | Axis | A (deg) | g | f (Hz) | phi (rad) | Notes |
|---|---|---|---|---|---|---|---|
| Cat or dragon tail, idle | 4 to 8 | Y (side to side) | 4 | 0.5 | 0.4 to 0.7 | 0.6 | add a second chain on X at 0.6 x f for a lazy figure eight |
| Tail, running | 4 to 8 | Y | 8 | 0.4 | stride frequency | 0.8 | lock `f` to 1 / walk period |
| Happy wag | 3 to 5 | Y | 20 | 0.3 | 3 to 5 | 0.5 | |
| Wing flap (per side) | 2 to 3 | Z | 35 to 50 | 0.2 | bird 4 to 8, dragon 0.7 to 1.2 | 0.6 | mirror the sign for the other wing; downstroke faster than upstroke |
| Ears | 1 to 2 | X | 2 | 0 | 0.3 | 0.4 | mostly `sway` from acceleration; flick: 25 degrees for 3 frames at random |
| Antenna, tentacle | 5 to 10 | X and Z | 6 | 0.3 | 0.5 to 1 | 0.5 | two chains with frequencies in a 1 to 1.3 ratio |
| Fish body | 4 to 6 | Y | 6 | 0.6 | 1 to 3 (scales with speed) | 0.9 | head counter-rotates 30 percent |

Body-driven sway: `sway = -k * yawRate` (tail swings out on turns, `k` 0.05 to 0.15 s) smoothed over 0.2 to 0.3 s; plus `-k2 * forwardAcceleration` on the pitch axis for ears and antennae.

Asymmetric flap: replace `sin(x)` by `sin(x - 0.35 * sin(x))`. With positive angle meaning wing up, the fall from peak to trough (downstroke) then takes about 40 percent of the cycle and the upstroke 60.

## Code
ModuleScript in ReplicatedStorage; drive it from a LocalScript.
```lua
local TweenService = game:GetService("TweenService")

export type Link = Bone | Motor6D | AnimationConstraint
export type Config = {
	amplitude: number, -- degrees at the base
	growth: number,    -- extra amplitude per link (0.5 = +50 percent each)
	frequency: number, -- Hz
	phaseStep: number, -- radians per link
	axis: Vector3,     -- unit axis in joint space
	additive: boolean, -- true when an Animator also keys these links
}

local SineChain = {}
SineChain.__index = SineChain

function SineChain.new(links: {Link}, config: Config)
	return setmetatable({links = links, config = config, phase = 0, sway = 0, swayVelocity = 0}, SineChain)
end

-- swayTarget: radians from body motion (0 when unused)
function SineChain:Step(dt: number, swayTarget: number)
	local config: Config = self.config
	self.phase = (self.phase + dt * config.frequency * 2 * math.pi) % (2 * math.pi)
	self.sway, self.swayVelocity = TweenService:SmoothDamp(self.sway, swayTarget, self.swayVelocity, 0.25, nil, dt)
	local count = #self.links
	for index, link in self.links do
		local i = index - 1
		local amplitude = math.rad(config.amplitude) * (1 + config.growth * i)
		local angle = amplitude * math.sin(self.phase - i * config.phaseStep) + self.sway * index / count
		local offset = CFrame.fromAxisAngle(config.axis, angle)
		if config.additive then
			link.Transform = offset * link.Transform
		else
			link.Transform = offset
		end
	end
end

return SineChain
```
Usage (LocalScript, for a creature model with bones `Tail1` to `Tail5` under its mesh):
```lua
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local SineChain = require(ReplicatedStorage:WaitForChild("SineChain"))

local creature = workspace:WaitForChild("Drake")
local body = creature.PrimaryPart :: BasePart
local links = {}
for i = 1, 5 do
	table.insert(links, creature:FindFirstChild("Tail" .. i, true))
end
local tail = SineChain.new(links, {amplitude = 4, growth = 0.5, frequency = 0.5,
	phaseStep = 0.6, axis = Vector3.yAxis, additive = false})

RunService.PreSimulation:Connect(function(dt)
	local camera = workspace.CurrentCamera
	if (camera.CFrame.Position - body.Position).Magnitude > 150 then return end -- skip far creatures
	tail:Step(dt, -0.1 * body.AssemblyAngularVelocity.Y)
end)
```

## Pitfalls
- `additive = true` on links no Animator rewrites makes the angle accumulate and the tail spins. `additive = false` on links a clip also keys discards the clip.
- Advancing phase with `time * frequency` jumps when frequency changes; accumulate phase as above.
- Same phase on every creature makes a herd move in unison. Start `phase` at a random value.
- Large `A * (1 + g * i)` at the tip folds the mesh; keep each link under about 35 degrees.
- Per-frame Luau over hundreds of links is costly on phones: cull by distance, update distant chains every second frame, cap links at 8.
- Anchored creatures have zero assembly velocity; compute sway from the change in CFrame between frames instead.

## Verify in Studio
Not run. Check on a real skinned mesh: axis choice per bone orientation (imported bones rarely align with world axes), whether the Animator resets unkeyed bones each frame (decides `additive`), and cost with 20 creatures on a phone profile.

Related: [[Technique - Procedural joint animation in code]], [[Recipe - Quadruped gaits and slither]], [[Guide - Custom rigs, AnimationController and skinned meshes]], Reference - Animation performance and memory (planned)
