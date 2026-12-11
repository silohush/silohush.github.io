---
title: Recipe - Quadruped gaits and slither
type: recipe
region: animation
status: assumption
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Bone.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AnimationTrack.yaml, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [quadruped, gait, creature, snake, footfall, brain/animation]
---
# Recipe - Quadruped gaits and slither

**Use when:** animating four-legged creatures or snakes, by hand or procedurally.

## Key facts
- Gait content here is animation craft and maths, not Roblox documentation; every number is a starting value. The only engine facts used: clips are played through `AnimationTrack` (speed via `AdjustSpeed`), joints are driven through `Transform` in `RunService.PreSimulation`.
- A gait is defined by its period, its duty (fraction of the period each foot is planted) and a phase offset per foot (when in the cycle that foot lands).
- No-slide rule, identical to bipeds and to `Tools/anim_check.py`: `speed = stride / (duty * period)`, where `stride` is the distance a planted foot travels backward relative to the body.
- Feet: LH left hind, LF left fore, RH right hind, RF right fore.

## Values
| Gait | Beats | Landing order and phase offsets | Duty | Period | Body |
|---|---|---|---|---|---|
| Walk | 4 | LH 0, LF 0.25, RH 0.5, RF 0.75 | 0.60 to 0.75 | 0.7 to 1.0 s | always 2 or 3 feet down; hips and shoulders roll opposite ways 3 to 5 degrees; bob twice per cycle, 2 to 3 percent of leg length; head nods once per fore step |
| Trot | 2 | LH + RF 0, RH + LF 0.5 (diagonal pairs) | 0.40 to 0.50 | 0.45 to 0.6 s | spine stays level; bob twice per cycle, 5 to 8 percent of leg length; short suspension when duty is under 0.5 |
| Pace | 2 | LH + LF 0, RH + RF 0.5 (same-side pairs) | 0.45 to 0.55 | 0.5 to 0.7 s | body rocks side to side; camels, giraffes, robots |
| Canter (left lead) | 3 | RH 0, LH + RF 0.3, LF 0.6, then airborne | 0.35 to 0.45 | 0.45 to 0.55 s | pitch rocks once per cycle, 4 to 6 degrees |
| Gallop (transverse) | 4 | LH 0, RH 0.1, LF 0.5, RF 0.6 | 0.20 to 0.30 | 0.35 to 0.5 s | spine flexes and extends once per cycle; pitch 6 to 10 degrees; one or two airborne phases |
| Bound, hop | 2 | LH + RH 0, LF + RF 0.5 | 0.30 | 0.3 to 0.45 s | rabbits, small fast creatures |

Worked speeds: walk with stride 2.4, duty 0.65, period 0.8 gives 4.6 studs/s; trot 3.0, 0.45, 0.5 gives 13.3; gallop 3.6, 0.30, 0.45 gives 26.7. The vault generator's defaults (stride 2.4, period 0.8, duty 0.6) give 5.0.

Swing phase: lift the foot 15 to 25 percent of leg length, peak at mid swing; ease the horizontal travel (slow at lift-off and landing). Hind feet land in or near the print of the fore foot on the same side.

Slither (lateral undulation), `N` segments per wave, heading swing `H` degrees:
```
jointYaw_i(t) = 2 * H * sin(pi / N) * sin(2*pi*(t / T - i / N))
```
With H = 40 and N = 8 each joint swings 30.6 degrees. The wave must travel **backward** along the body (phase grows toward the tail). Forward speed without slip equals the wave speed along the path, `arc length of one wave / T`. Sidewinding and rearing need hand-keyed clips.

## Code
ModuleScript in ReplicatedStorage: foot targets for procedural legs, or sample it at 30 fps to block a clip.
```lua
local Gait = {}

export type GaitDef = {period: number, duty: number, stride: number, lift: number, offsets: {[string]: number}}

Gait.Walk = {period = 0.8, duty = 0.65, stride = 2.4, lift = 0.5,
	offsets = {LH = 0, LF = 0.25, RH = 0.5, RF = 0.75}} :: GaitDef
Gait.Trot = {period = 0.5, duty = 0.45, stride = 3.0, lift = 0.7,
	offsets = {LH = 0, RF = 0, RH = 0.5, LF = 0.5}} :: GaitDef
Gait.Gallop = {period = 0.45, duty = 0.3, stride = 3.6, lift = 0.9,
	offsets = {LH = 0, RH = 0.1, LF = 0.5, RF = 0.6}} :: GaitDef

function Gait.speed(def: GaitDef): number
	return def.stride / (def.duty * def.period)
end

-- Returns forward offset (studs, + is ahead of the hip), height above ground, planted flag.
function Gait.foot(def: GaitDef, footName: string, t: number): (number, number, boolean)
	local u = (t / def.period - def.offsets[footName]) % 1
	if u < def.duty then
		return def.stride / 2 - def.stride * (u / def.duty), 0, true
	end
	local s = (u - def.duty) / (1 - def.duty)
	local forward = -def.stride / 2 + def.stride * (0.5 - 0.5 * math.cos(math.pi * s))
	return forward, def.lift * math.sin(math.pi * s), false
end

-- Yaw in radians for slither joint i (1 = neck) at time t.
function Gait.slitherYaw(i: number, t: number, period: number, segmentsPerWave: number, headingDegrees: number): number
	local amplitude = 2 * math.rad(headingDegrees) * math.sin(math.pi / segmentsPerWave)
	return amplitude * math.sin(2 * math.pi * (t / period - i / segmentsPerWave))
end

return Gait
```
Feed `Gait.foot` into an `IKControl` target per leg (Type Position, ChainRoot the upper leg, EndEffector the foot), or write `slitherYaw` to each spine `Bone.Transform` as `CFrame.Angles(0, yaw, 0)`.

## How to do it
1. Choose the gait from the speed the creature moves at in game; compute stride from the no-slide rule and check it is under about 1.2 times leg length.
2. Block one foot's cycle, copy it to the others with the phase offsets, then add body bob, roll and head counter-motion.
3. Check with `python3 Tools/anim_check.py gen-walk clip.json --legs 4` and `check` ([[Workflow - Animation playback checks]]).
4. At runtime `track:AdjustSpeed(actualSpeed / Gait.speed(def))`; switch gait (crossfade 0.2 to 0.3 s) rather than stretching one clip beyond 0.7 to 1.4 times.

## Pitfalls
- Walk offsets of 0, 0.5, 0.25, 0.75 in the wrong order give a pace or a trot. Keep the order hind, same-side fore, other hind, other fore.
- Snakes driven by a sine alone slide: the body should pass through the points the head passed. For gameplay snakes record the head path and place each segment at a fixed arc distance behind it.
- A galloping spine that does not flex reads as a rocking horse.
- Changing gait at a random phase pops; switch when a hind foot lands.
- Procedural legs on many creatures cost four raycasts each per frame; fall back to baked clips beyond 60 to 80 studs.

## Verify in Studio
Not run. Sample `Gait.foot` for all four feet and confirm at least two feet are planted at every time in Walk; measure slide on a checker floor; tune lift and bob per creature.

Related: [[Recipe - Biped walk and run cycles]], [[Workflow - Animation playback checks]], [[Example - Walk cycles]], [[Technique - Secondary motion with delayed sine chains]], [[Reference - IKControl]]
