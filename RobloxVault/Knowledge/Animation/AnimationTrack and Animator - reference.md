---
region: animation
evidence: docs-read
title: AnimationTrack and Animator - reference
type: reference
domain: animation
tags: [animationtrack, animator, markers, speed, priority, roblox-docs, brain/cerebellum]
difficulty: intermediate
roblox_verified: 2026-12
tested_in_studio: false
sources: [https://create.roblox.com/docs/reference/engine/classes/AnimationTrack, https://create.roblox.com/docs/reference/engine/classes/Animator, https://create.roblox.com/docs/animation/events, https://create.roblox.com/docs/reference/engine/enums/AnimationPriority]
related: [[Recipe - Retime a clip to gameplay length]], [[Recipe - Paired attacker and victim with hit marker]], [[Animation Editor and publishing - reference]]
---

# AnimationTrack and Animator - reference

## Use when
Playing, retiming, blending or syncing anything to an animation.

## Load and play
`Animator:LoadAnimation(animation): AnimationTrack`. Humanoid rigs use the Animator under the Humanoid; non-humanoid rigs use an AnimationController with a child Animator. Also: `GetPlayingAnimationTracks()`, `GetTrackByAnimationId(id)` (may return nil), event `AnimationPlayed(track)`.

## AnimationTrack members
| Member | Signature or type | Default / note |
|---|---|---|
| Play | `Play(fadeTime, weight, speed)` | 0.1 / 1 / 1 |
| Stop | `Stop(fadeTime)` | 0.1 |
| AdjustSpeed | `AdjustSpeed(speed)` | 1 |
| AdjustWeight | `AdjustWeight(weight, fadeTime)` | 1 / 0.1 |
| GetMarkerReachedSignal | `(name: string): RBXScriptSignal` | Fires for a named animation event |
| GetTimeOfKeyframe | `(keyframeName): number` | Use then set TimePosition |
| Length | number, read-only | Unit not stated; samples treat it as seconds |
| TimePosition | number | Unit not stated |
| Speed | number, read-only | Set via AdjustSpeed |
| Looped | boolean | |
| Priority | Enum.AnimationPriority | |
| WeightCurrent / WeightTarget | number, read-only | Poll to detect a finished blend |
| IsPlaying | boolean | |
| Events | `DidLoop`, `Ended` | `Ended` fires when the animation is completely finished affecting the world (after fade out) |
| Deprecated | `KeyframeReached`, `Stopped` | Use markers and Ended instead |
| Parameters | `SetParameter`, `GetParameter`, `GetParameterDefaults` | No description on the page |

## AnimationPriority
Idle 0, Movement 1, Action 2, Action2 3, Action3 4, Action4 5, Core 1000. The Animation Editor docs list priority highest to lowest as Action4, Action3, Action2, Action, Movement, Idle, Core. The enum page has no per-member description; confirm Core's behaviour in Studio.

## Animation events (markers)
Create in the Animation Editor: timeline settings icon, "Show Animation Events"; scrub to the frame; "Edit Animation Events"; "+ Add Event"; name; optional Parameter string; Save. Copy and paste markers by right-click.

```lua
local track = animator:LoadAnimation(anim)
track:GetMarkerReachedSignal("FootStep"):Connect(function(paramString)
	print(paramString)
end)
track:Play()
```
The parameter string arrives as the callback argument and can be parsed.

## Not stated by these pages
Max simultaneous tracks, animation length limit, frame rate, keyframe count limit, ownership rules for animation assets.

## Pitfalls
- `KeyframeReached` and `Stopped` are deprecated.
- Connect the marker signal before `Play()` (good practice; the page does not say it is required).

## Check
Print the marker's parameter and the track's TimePosition when it fires; compare with the frame in the editor.
