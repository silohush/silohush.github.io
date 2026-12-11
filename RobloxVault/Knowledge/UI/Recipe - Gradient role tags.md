---
region: ui
evidence: docs-read
title: Recipe - Gradient role tags with light sweep
type: recipe
domain: ui
tags: [uigradient, uistroke, chat-tags, sweep, draft, brain/occipital]
difficulty: beginner
roblox_verified: 2026-12
tested_in_studio: false
sources: [https://create.roblox.com/docs/reference/engine/classes/UIGradient, https://create.roblox.com/docs/reference/engine/classes/UIStroke, https://create.roblox.com/docs/reference/engine/classes/TweenService]
related: [[UI styling classes - reference]], [[TweenService and easing - reference]]
---

# Recipe - Gradient role tags

## Status
API facts are official. Colours and timings are mine (untested).

## Reference
Your clip shows bracketed tags [OWNER] red, [CO-OWNER] purple, [MODERATOR] blue, [SUPPORTER] green, [VIP] gold. Each letter has a metallic vertical gradient (light top, dark bottom) and a bright highlight sweeping across over time.

## Build
1. TextLabel, bold rounded font, `TextColor3 = white`, `BackgroundTransparency = 1`.
2. UIGradient: Rotation 90 (top to bottom), Color from a light tint to the role colour to a dark shade (3 to 5 stops).
3. UIStroke: thin, dark, Contextual. Test the gradient and stroke together; the docs warn against UIGradient with TextStrokeColor3.
4. Sweep: a second gradient is not allowed on the same object, so animate Offset on one gradient that has a white highlight stop, tweening Offset from (-1,0) to (1,0) with repeat.

```lua
local TweenService = game:GetService("TweenService")

local function styleTag(label: TextLabel, light: Color3, base: Color3, dark: Color3)
	local g = Instance.new("UIGradient")
	g.Rotation = 90
	g.Color = ColorSequence.new({
		ColorSequenceKeypoint.new(0, light),
		ColorSequenceKeypoint.new(0.5, base),
		ColorSequenceKeypoint.new(1, dark),
	})
	g.Parent = label
	return g
end

local function sweep(g: UIGradient)
	g.Rotation = 20
	g.Offset = Vector2.new(-1, 0)
	local info = TweenInfo.new(2.2, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, false, 0.6)
	local t = TweenService:Create(g, info, { Offset = Vector2.new(1, 0) })
	t:Play()
	return t
end
```

## Pitfalls
- Looping tween keeps running if the label is destroyed; cancel on cleanup.
- Do not tween Color each frame; the docs say to animate Offset or Rotation.

## Check
Look at the tags at chat size on a phone; the gradient must still read.
