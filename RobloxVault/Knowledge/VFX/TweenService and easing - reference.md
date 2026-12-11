---
region: vfx
evidence: docs-read
title: TweenService and easing - reference
type: reference
domain: animation
tags: [tweenservice, tweeninfo, easing, playbackstate, vfx, brain/occipital]
difficulty: beginner
roblox_verified: 2026-12
tested_in_studio: false
sources: [https://create.roblox.com/docs/reference/engine/classes/TweenService, https://create.roblox.com/docs/reference/engine/datatypes/TweenInfo, https://create.roblox.com/docs/reference/engine/classes/TweenBase, https://create.roblox.com/docs/reference/engine/enums/EasingStyle, https://create.roblox.com/docs/reference/engine/enums/PlaybackState]
related: [[Technique - Pulsing glow]], [[Particle performance rules]]
---

# TweenService and easing - reference

## Use when
Any timed change of a property: pulses, fades, scale-ups, ring expansions, UI motion.

## API
`TweenService:Create(instance, tweenInfo, propertyTable): Tween`

`TweenInfo.new(time, easingStyle, easingDirection, repeatCount, reverses, delayTime)`

| # | Parameter | Default |
|---|---|---|
| 1 | time | 1 |
| 2 | easingStyle | Enum.EasingStyle.Quad |
| 3 | easingDirection | Enum.EasingDirection.Out |
| 4 | repeatCount | 0 (negative loops forever) |
| 5 | reverses | false |
| 6 | delayTime | 0 |

EasingStyle members: Linear, Sine, Back, Quad, Quart, Quint, Bounce, Elastic, Exponential, Circular, Cubic. The docs give names only, no per-style descriptions.

Tween methods: `Play()`, `Pause()`, `Cancel()`. `Cancel()` resets the tween's variables.

Event: `Completed(playbackState)`. PlaybackState members: Begin, Delayed, Playing, Paused, Completed, Cancelled.

## Pitfall
`Completed` can fire after `Cancel()`. Check the argument before running completion logic:

```lua
tween.Completed:Connect(function(state)
	if state == Enum.PlaybackState.Completed then
		-- safe to continue
	end
end)
```

## Not stated by the docs
What each EasingStyle looks like. Learn it by playing them in Studio; record findings in a separate note.

## Check
Create a part, tween Size with each style at time 1, and watch.
