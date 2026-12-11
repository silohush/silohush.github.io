---
title: Recipe - Idle variations
type: recipe
region: animation
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AnimationTrack.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/AnimationPriority.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/animation/using.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/animation/editor.md, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [idle, breathing, loop, variation, brain/animation]
---
# Recipe - Idle variations

**Use when:** a character or NPC stands still and must look alive without drawing attention.

## Key facts
- Idle clips belong at `Enum.AnimationPriority.Idle` (above the Core defaults, below Movement).
- Loop seam is not interpolated: copy the first keyframe to the end.
- Same-priority tracks that key the same joint are averaged by weight, so layered idles lose amplitude unless they key different joints.
- The default `Animate` script already supports weighted idle variants (`idle.Animation1`, `idle.Animation2`, each with a `Weight` value).
- `DidLoop` fires after each pass of a looped track: a cheap place to roll for a variation.
- Amplitudes and lengths below are starting values.

## Values
| Layer | Joints keyed | Amplitude | Length | Notes |
|---|---|---|---|---|
| Breathing (base loop) | UpperTorso X, both upper arms Z, Head X | torso -2 to -3 degrees on inhale, arms 2 outward, head +1.5 to counter | 2.4 to 3.6 s (calm), 1.2 to 1.6 s (tired) | inhale 45 percent of the loop, exhale 55; CubicV2 InOut |
| Weight shift | LowerTorso position X and Z roll, upper legs, feet | hips 0.08 to 0.12 studs sideways, roll 2 to 3 degrees, knee of the free leg -8 | 6 to 9 s | hold each side 2 to 3 s, shift over 0.6 to 0.8 s; feet must not move |
| Look around (one-shot) | Head Y and X, UpperTorso Y | head 25 to 35 degrees yaw, torso 8 to 10, eyes or head lead by 2 frames | 2.5 to 4 s total | turn 0.3 s, hold 1 to 1.5 s, return 0.4 s |
| Fidget (one-shot) | one arm chain, Head | scratch, check hand, shrug: 30 to 60 degree arm moves | 1.5 to 3 s | play every 8 to 20 s at random |
| Creature idle | spine chain, tail, ears | chest scale or pitch 2 to 4 degrees | 1.5 to 4 s by size | large creatures breathe slower |

Rules of thumb: the base loop moves no joint more than 4 degrees and no part more than 0.12 studs; keep the feet planted (check with the pose tool's foot drift metric, limit 0.15 studs); pick loop lengths that are not multiples of each other (3.0 and 7.0, not 3.0 and 6.0) so the combination repeats rarely. The vault's example `IdleBreathe` is a 2 s loop.

## How to do it
Base loop always on, variations as one-shots one priority step higher so they fully own their joints while they play. LocalScript in StarterCharacterScripts (use a server Script with the same body for NPCs):
```lua
local character = script.Parent
local humanoid = character:WaitForChild("Humanoid") :: Humanoid
local animator = humanoid:WaitForChild("Animator") :: Animator

local function load(id: string, priority: Enum.AnimationPriority, looped: boolean): AnimationTrack
	local animation = Instance.new("Animation")
	animation.AnimationId = id
	local track = animator:LoadAnimation(animation)
	track.Priority = priority
	track.Looped = looped
	return track
end

local base = load("rbxassetid://0", Enum.AnimationPriority.Idle, true)
local variations = {
	{track = load("rbxassetid://0", Enum.AnimationPriority.Movement, false), weight = 6}, -- look around
	{track = load("rbxassetid://0", Enum.AnimationPriority.Movement, false), weight = 3}, -- weight shift
	{track = load("rbxassetid://0", Enum.AnimationPriority.Movement, false), weight = 1}, -- fidget
}
local rng = Random.new()
local moving = false
local nextVariation = os.clock() + rng:NextNumber(6, 12)

local function pick(): AnimationTrack
	local total = 0
	for _, v in variations do total += v.weight end
	local roll = rng:NextNumber(0, total)
	for _, v in variations do
		roll -= v.weight
		if roll <= 0 then return v.track end
	end
	return variations[1].track
end

humanoid.Running:Connect(function(speed: number)
	moving = speed > 0.5
	if moving then
		for _, v in variations do
			if v.track.IsPlaying then v.track:Stop(0.15) end
		end
	end
end)

base:Play(0.3)
base.DidLoop:Connect(function()
	if moving or os.clock() < nextVariation then return end
	nextVariation = os.clock() + rng:NextNumber(8, 20)
	pick():Play(0.3)
end)
```
The variations sit at Movement priority here only because this script has no walk track; in a full controller keep the walk and run at Movement and stop the variations as soon as locomotion weight rises (see Pattern - Animation controller module (planned)).

## Pitfalls
- Every NPC running the same loop in phase looks robotic: start each with `track.TimePosition = rng:NextNumber(0, track.Length)` after `Play` (Length must be above 0) and vary speed by 0.9 to 1.1.
- Breathing that lifts the whole root makes the feet float. Rotate the torso instead of raising the hips.
- A variation that ends in a pose different from the base loop pops; end on the base pose and fade 0.3 s.
- Head look-around fights procedural look-at. Disable one while the other runs.
- Idle on the server for dozens of NPCs costs replication and evaluation; see the performance note.

## Verify in Studio
Not run. Watch 60 seconds at gameplay distance: no visible loop point, no foot drift, variations never cut off a walk start.

Related: [[Reference - Animation priority, weight and blending]], [[Guide - Default Animate script and replacing default animations]], [[Example - R15 clips]], [[Technique - Procedural joint animation in code]]
