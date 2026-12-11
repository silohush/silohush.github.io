---
region: vfx
evidence: docs-read
title: Technique - Pulsing glow
type: recipe
domain: vfx
tags: [pulse, tween, glow, highlight, draft, brain/occipital]
difficulty: beginner
roblox_verified: 2026-12
tested_in_studio: false
sources: [https://create.roblox.com/docs/reference/engine/classes/TweenService, https://create.roblox.com/docs/reference/engine/datatypes/TweenInfo, https://create.roblox.com/docs/reference/engine/classes/Highlight]
related: [[TweenService and easing - reference]], [[Technique - Crystal glow]]
---

# Technique - Pulsing glow

## Status
The API usage is from the official docs. Timing and transparency values are mine (untested): tune by eye.

## Use when
A looping glow pulse on a Highlight (crystals, pickups, rarity indicators).

## Code
```lua
local TweenService = game:GetService("TweenService")

local function pulse(highlight: Highlight)
	highlight.FillTransparency = 0.6
	local info = TweenInfo.new(1.2, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true)
	local tween = TweenService:Create(highlight, info, { FillTransparency = 0.3 })
	tween:Play()
	return tween
end
```
`repeatCount -1` loops forever and `reverses true` makes it breathe. Call `tween:Cancel()` and `highlight:Destroy()` when the object is removed.

## Variations
- Faster alert pulse: time 0.5.
- Light pulse on a PointLight: tween Brightness between two values.

## Pitfalls
- A forever-looping tween keeps running after the object is gone if you hold a reference. Cancel it on cleanup.
- Many pulsing objects at once: share one timer instead of one tween each (not benchmarked).

## Check
The pulse should be readable from the far side of a lobby and not distract during play.
