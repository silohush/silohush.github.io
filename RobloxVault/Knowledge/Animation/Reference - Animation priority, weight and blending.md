---
title: Reference - Animation priority, weight and blending
type: reference
region: animation
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/AnimationPriority.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AnimationTrack.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Animator.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AnimationClip.yaml, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [priority, blending, weight, fade, animationtrack, brain/animation]
---
# Reference - Animation priority, weight and blending

**Use when:** two or more tracks play at once (locomotion blends, upper-body overrides, crossfades).

## Key facts
- Blending is solved **per joint**. Tracks are visited from highest to lowest priority while the summed weight for that joint is below 1.0. Once the sum reaches 1.0, lower priorities are ignored for that joint.
- Same priority: tracks mix in proportion to their weights (normalised if the sum is over 1).
- A joint a track does not key is not affected by that track. This is what makes upper-body overrides work.
- Order, highest first: Action4, Action3, Action2, Action, Movement, Idle, Core. Roblox default and catalog character animations play at **Core**; Idle to Action4 are for the game.
- `track.Priority` and `track.Looped` start from the clip's saved values and can be overwritten per track.
- `Play(fadeTime = 0.1, weight = 1, speed = 1)`: weight rises from 0 to `weight` over `fadeTime`.
- `Stop(fadeTime = 0.1)`: weight falls to 0 over `fadeTime`, whatever it was. After `Stop`, further `Stop` or `AdjustWeight` calls do not behave until `Play` is called again.
- `AdjustWeight(weight = 1, fadeTime = 0.1)`, `AdjustSpeed(speed = 1)`. Speed 0 pauses, negative plays backwards. Real duration = `Length / Speed`.
- `WeightCurrent` moves toward `WeightTarget`; compare with a tolerance, never `==`.
- `Looped`: a change during playback applies after the current pass finishes. Reverse playback loops correctly.
- `TimePosition` (seconds) can only be set while the track is playing. Freeze a pose: `Play()`, set `TimePosition`, `AdjustSpeed(0)`.
- `Length` is 0 until the clip has loaded.
- `Animator:GetPlayingAnimationTracks()` includes tracks that are still fading out.
- Track cap per Animator: 256 (recall, from the engine warning text; not on the pages read).

## How to do it
Layering plan that needs no manual crossfade code:
| Layer | Priority | Notes |
|---|---|---|
| Idle loop | Idle | always playing at weight 1 |
| Walk and run loops | Movement | always playing; weights sum to 0 when standing, 1 when moving |
| Upper-body hold | Action | keys arms only |
| Attacks, hit reactions | Action2 | full body or upper body |
| Death, cutscene | Action4 | full body |

Because lower priorities fill whatever weight is left, raising the Movement weights from 0 to 1 fades idle out for free.

```lua
-- LocalScript (StarterCharacterScripts). walk and run are loaded, looped, Movement priority.
local WALK_SPEED, RUN_SPEED = 8, 16 -- studs/s each clip was authored for
local MIN = 0.001 -- many controllers avoid an exact 0 weight (recall)

local function blendLocomotion(walk: AnimationTrack, run: AnimationTrack, speed: number)
	if speed < 0.5 then
		walk:AdjustWeight(MIN, 0.2)
		run:AdjustWeight(MIN, 0.2)
		return
	end
	local alpha = math.clamp((speed - WALK_SPEED) / (RUN_SPEED - WALK_SPEED), 0, 1)
	walk:AdjustWeight(math.max(1 - alpha, MIN), 0.15)
	run:AdjustWeight(math.max(alpha, MIN), 0.15)
	-- keep both cycles the same real duration so feet stay in phase
	if walk.Length > 0 and run.Length > 0 then
		local authored = WALK_SPEED + (RUN_SPEED - WALK_SPEED) * alpha
		local period = (walk.Length + (run.Length - walk.Length) * alpha) * authored / speed
		walk:AdjustSpeed(walk.Length / period)
		run:AdjustSpeed(run.Length / period)
	end
end
```
Start both loops once with `walk:Play(0, MIN)` and `run:Play(0, MIN)` and never stop them while the character lives.

## Pitfalls
- Two same-priority tracks keying the same joint average their poses: two idle layers at weight 1 each give half amplitude. Split joints between layers or use different priorities.
- A key at identity still counts as a key and blocks lower priorities on that joint.
- `Stop(0)` on joints whose `Motor.MaxVelocity` is 0 can freeze them in place (docs warning).
- Calling `Play()` on a playing track restarts it. Guard with `IsPlaying`.
- Fading a walk and a run that are out of phase gives a limp. Author both to start on the same foot and match periods as above.
- Do not poll `Length` right after `LoadAnimation`; wait until it is above 0.

## Verify in Studio
Not run. Check: idle shows through when Movement weights are near 0; weight exactly 0 versus 0.001; the 256 track warning; whether the phase stays locked after many speed changes (if not, resync `run.TimePosition`).

Related: [[AnimationTrack and Animator - reference]], Pattern - Animation controller module (planned), [[Recipe - Tool and weapon holds]], Reference - Animation graphs and track parameters (planned)
