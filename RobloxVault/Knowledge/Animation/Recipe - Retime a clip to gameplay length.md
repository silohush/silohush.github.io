---
region: animation
evidence: docs-read
title: Recipe - Retime a clip to gameplay length
type: recipe
domain: animation
tags: [retime, speed, adjustspeed, markers, combat, draft, brain/cerebellum]
difficulty: intermediate
roblox_verified: 2026-12
tested_in_studio: false
sources: [https://create.roblox.com/docs/reference/engine/classes/AnimationTrack]
related: [[AnimationTrack and Animator - reference]], [[Recipe - Paired attacker and victim with hit marker]]
---

# Recipe - Retime a clip to gameplay length

## Status
API from the official docs. The arithmetic and the Length-before-loaded caution are mine/derived; test in Studio.

## Reference
A clip viewer showed `Soul_BerserkRush`, 5.17 s, "stretch to 0.62s: speed 8.34". The speed is Length divided by the target: 5.17 / 0.62 = 8.34.

## Use when
A long source clip must play in a short gameplay window (dash, rush, quick attack).

## Code
```lua
local function playFitted(animator: Animator, animation: Animation, targetSeconds: number): AnimationTrack
	local track = animator:LoadAnimation(animation)
	track:Play()
	track:AdjustSpeed(track.Length / targetSeconds)
	return track
end
```

## Marker timing after retiming
A marker at time `t` in the source fires at `t / speed` real seconds. A hit marker at 1.417 s with speed 8.34 fires at about 0.17 s.

## Pitfalls
- `Length` is read-only and its unit is not stated by the docs; the sample treats it as seconds. If it reads 0, the animation may not be loaded yet (unverified here); check `track.Length > 0` before dividing.
- Speeds above about 5x can look like a teleport; check pose clarity at the key frames.
- Weapon trails and VFX tied to time must use the retimed schedule.

## Check
Record the result and compare with the source at the hit marker.
