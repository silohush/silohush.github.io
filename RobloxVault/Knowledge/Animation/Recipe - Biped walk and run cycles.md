---
title: Recipe - Biped walk and run cycles
type: recipe
region: animation
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Humanoid.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AnimationTrack.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/animation/editor.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/animation/events.md, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [walk, run, locomotion, foot-slide, cycle, brain/animation]
---
# Recipe - Biped walk and run cycles

**Use when:** authoring or retiming an R15 walk or run so the feet do not slide at a given `WalkSpeed`.

## Key facts
- `Humanoid.WalkSpeed` is studs per second, default 16. `Humanoid.Running(speed)` reports the current speed and fires with 0 on stopping.
- 16 studs/s is fast for a 5 stud character: at that speed only a run reads correctly. A believable walk needs about 6 to 9 studs/s.
- Clips are in place; the Humanoid moves the root. No slide means: while a foot is planted it travels backward relative to the root at exactly the root speed.
- Loop seam is not interpolated: the last keyframe must equal the first.
- Angles and cycle lengths below are starting values. Leg length 2.0 studs (hip to sole) is recall for a block rig.

## Values
No-slide formula (same one `Tools/anim_check.py` uses):
```
sweep  = 2 * legLength * sin(hipSwing)     -- studs a planted foot covers
period = sweep / (speed * duty)            -- seconds per full cycle
speed  = sweep / (period * duty)           -- speed a finished clip was made for
```
`duty` is the fraction of the cycle each foot is on the ground: walk 0.6, jog 0.45, run 0.35, sprint 0.3.

| Gait | Speed | Duty | Period (frames) | Hip swing each way |
|---|---|---|---|---|
| Stroll | 6 | 0.62 | 0.50 s (15) | 28 |
| Walk | 8 | 0.60 | 0.40 s (12) | 29 |
| Jog | 12 | 0.45 | 0.42 s (13) | 35 |
| Run | 16 | 0.35 | 0.50 s (15) | 44 |
| Sprint | 24 | 0.30 | 0.42 s (13) | 49 |

Walk poses, right leg leading (mirror for the second half; degrees on X unless noted):
| Pose | Cycle % | R upper leg | R lower leg | L upper leg | L lower leg | Root Y (studs) | Notes |
|---|---|---|---|---|---|---|---|
| Contact | 0 | +29 | -5 | -29 | -15 | -0.05 | heel strikes, right foot +15. Arms opposite: R upper arm -20, L +20 |
| Down | 12 | +20 | -25 | -25 | -45 | -0.15 | lowest point, weight on the right leg |
| Pass | 25 | 0 | -5 | +15 | -65 | 0 | left knee swings through, arms vertical |
| Up | 37 | -15 | -5 | +30 | -35 | +0.08 | highest point, push off the right toe (right foot -20) |
| Contact (mirror) | 50 | -29 | -15 | +29 | -5 | -0.05 | |

Extras: UpperTorso lean -3 (walk) to -15 (run); torso Y twist opposite to hips 5 to 8; LowerTorso Z roll 2 to 3 toward the lifted leg; elbows +15 walk, +80 run; head counter-rotates half of the torso twist. Run: add a flight phase (both feet off the ground about 30 percent of the cycle), root bob 0.25 studs, forearms pump.

## How to do it
1. Pick the target speed, choose duty, compute period and swing from the formula. Round the period to whole frames at 30 fps.
2. Block contact, down, pass, up for one side, mirror for the other, copy the first keyframe to the end.
3. Add markers named `FootStep` on both contact frames (value `L` or `R`) for sounds.
4. Run `python3 Tools/anim_check.py` style checks (see [[Workflow - Animation playback checks]]) or measure in Studio.
5. At runtime scale playback so the clip follows the real speed:

```lua
-- LocalScript in StarterCharacterScripts
local character = script.Parent
local humanoid = character:WaitForChild("Humanoid") :: Humanoid
local animator = humanoid:WaitForChild("Animator") :: Animator

local AUTHORED_SPEED = 8 -- studs/s from the formula for this clip
local animation = Instance.new("Animation")
animation.AnimationId = "rbxassetid://0"
local walk = animator:LoadAnimation(animation)
walk.Looped = true
walk.Priority = Enum.AnimationPriority.Movement

humanoid.Running:Connect(function(speed: number)
	if speed > 0.5 then
		if not walk.IsPlaying then
			walk:Play(0.15)
		end
		walk:AdjustSpeed(speed / AUTHORED_SPEED)
	else
		walk:Stop(0.2)
	end
end)
```

## Pitfalls
- Stretching one clip far beyond its speed looks wrong: keep `speed / AUTHORED_SPEED` between about 0.7 and 1.4, then blend to another clip.
- Avatar scale changes leg length. With retargeting off, feet slide on tall or short avatars; scale `AUTHORED_SPEED` by leg length.
- A root bob keyed on LowerTorso moves the body, not the HumanoidRootPart; keep it under 0.3 studs or the camera subject looks detached from the body.
- For the vault pose tool set `"grounded": false, "fit_root": false` on cycles and give `root` offsets yourself; its root fit assumes feet stay at the rest position.
- Mobile thumbsticks give speeds below WalkSpeed; always drive playback from the reported speed.

## Verify in Studio
Not run. Put a checker floor under the character, walk in a straight line and watch a planted foot against one tile; measure leg length on the real rig and recompute the table.

Related: [[Workflow - Animation playback checks]], [[Example - Walk cycles]], [[Reference - Animation priority, weight and blending]], [[Recipe - Quadruped gaits and slither]]
