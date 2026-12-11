---
title: Pattern - UI motion library
type: pattern
region: ui
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/ui/animation.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/ui/size-modifiers.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/production/publishing/accessibility.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/TweenService.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/GuiService.yaml, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [motion, tween, uiscale, juice, reduced-motion, brain/ui]
---
# Pattern - UI motion library

**Use when:** any panel opens, any button is pressed, any number changes. One module, one set of timings, one reduced-motion switch.

## Key facts
- Animate a `UIScale` child, not Size: it scales the object with its children, strokes and corners, and does not fight Scale-based sizes. The docs suggest it for hover growth.
- Fading a whole panel needs a `CanvasGroup` (`GroupTransparency`); otherwise every descendant needs its own transparency tween. See [[Reference - CanvasGroup and clipping limits]].
- `GuiService.ReducedMotionEnabled` mirrors the player's Reduce Motion setting. The docs suggest tween time 0, or a fade in place of movement.
- `TweenService:GetValue(alpha, style, direction)` gives eased alpha for hand-run loops. Easing reference: [[TweenService and easing - reference]].
- Do not tween `UIStroke.Thickness` on text or rebuild gradients per frame (docs warn about cost).

## Values (starting values)
| Motion | Property | From to | Time, easing |
|---|---|---|---|
| Open | UIScale.Scale | 0.8 to 1 | 0.25 s Back Out |
| Open fade | GroupTransparency | 1 to 0 | 0.15 s Quad Out |
| Close | Scale, fade | 1 to 0.9, 0 to 1 | 0.15 s Quad In |
| Hover | Scale | 1.05 | 0.10 s Quad Out |
| Press | Scale | 0.94 | 0.06 s Quad Out |
| Release | Scale | 1 | 0.14 s Back Out |
| Pop (value changed) | Scale | 1.25 then 1 | 0.08 s then 0.18 s Back Out |
| Shake | Position offset | 8 px, decays | 0.25 s |
| Count-up | text | old to new | 0.3 to 1.2 s Quad Out |
| Stagger | Scale 0 to 1 per item | 0.04 s apart, capped 0.4 s | 0.2 s Back Out |

## Code
ModuleScript `ReplicatedStorage/UI/Motion`.
```lua
local GuiService = game:GetService("GuiService")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Motion = {}
Motion.userReduced = false -- your own settings toggle

local active: { [Instance]: Tween } = setmetatable({}, { __mode = "k" }) :: any
local shaking: { [GuiObject]: boolean } = setmetatable({}, { __mode = "k" }) :: any
local counters: { [TextLabel]: number } = setmetatable({}, { __mode = "k" }) :: any

function Motion.reduced(): boolean
	return Motion.userReduced or GuiService.ReducedMotionEnabled
end

local function info(t: number, style: Enum.EasingStyle?, dir: Enum.EasingDirection?): TweenInfo
	return TweenInfo.new(t, style or Enum.EasingStyle.Quad, dir or Enum.EasingDirection.Out)
end

-- movement tweens snap when motion is reduced; fades keep their time
local function play(target: Instance, ti: TweenInfo, goal: { [string]: any }, isFade: boolean?): Tween
	local old = active[target]
	if old then old:Cancel() end
	if Motion.reduced() and not isFade then ti = TweenInfo.new(0) end
	local tween = TweenService:Create(target, ti, goal)
	active[target] = tween
	tween:Play()
	return tween
end

local function scaleOf(gui: GuiObject): UIScale
	local s = gui:FindFirstChild("MotionScale") :: UIScale?
	if not s then
		s = Instance.new("UIScale")
		s.Name = "MotionScale"
		s.Parent = gui
	end
	return s :: UIScale
end

function Motion.open(panel: GuiObject)
	local s = scaleOf(panel)
	s.Scale = if Motion.reduced() then 1 else 0.8
	panel.Visible = true
	play(s, info(0.25, Enum.EasingStyle.Back), { Scale = 1 })
	if panel:IsA("CanvasGroup") then
		panel.GroupTransparency = 1
		play(panel, info(0.15), { GroupTransparency = 0 }, true)
	end
end

function Motion.close(panel: GuiObject, done: (() -> ())?)
	local last = play(scaleOf(panel), info(0.15, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Scale = 0.9 })
	if panel:IsA("CanvasGroup") then
		last = play(panel, info(0.15), { GroupTransparency = 1 }, true)
	end
	last.Completed:Once(function(state)
		if state == Enum.PlaybackState.Completed then
			panel.Visible = false
			if done then done() end
		end
	end)
end

function Motion.button(button: GuiButton): RBXScriptConnection
	local s = scaleOf(button)
	return button:GetPropertyChangedSignal("GuiState"):Connect(function()
		local state = button.GuiState
		if state == Enum.GuiState.Press then
			play(s, info(0.06), { Scale = 0.94 })
		elseif state == Enum.GuiState.Hover then
			play(s, info(0.10), { Scale = 1.05 })
		else
			play(s, info(0.14, Enum.EasingStyle.Back), { Scale = 1 })
		end
	end)
end

function Motion.pop(gui: GuiObject)
	local s = scaleOf(gui)
	if Motion.reduced() then return end
	local up = play(s, info(0.08), { Scale = 1.25 })
	up.Completed:Once(function(state)
		if state == Enum.PlaybackState.Completed then
			play(s, info(0.18, Enum.EasingStyle.Back), { Scale = 1 })
		end
	end)
end

function Motion.shake(gui: GuiObject, magnitude: number?, duration: number?)
	if Motion.reduced() or shaking[gui] then return end
	shaking[gui] = true
	local mag, dur, home, start = magnitude or 8, duration or 0.25, gui.Position, os.clock()
	local conn: RBXScriptConnection
	conn = RunService.Heartbeat:Connect(function()
		local a = (os.clock() - start) / dur
		if a >= 1 or gui.Parent == nil then
			conn:Disconnect()
			gui.Position = home
			shaking[gui] = nil
			return
		end
		local m = mag * (1 - a)
		gui.Position = home + UDim2.fromOffset((math.random() * 2 - 1) * m, (math.random() * 2 - 1) * m)
	end)
end

function Motion.countTo(label: TextLabel, from: number, to: number, format: ((number) -> string)?, duration: number?)
	local id = (counters[label] or 0) + 1
	counters[label] = id
	local fmt = format or tostring
	if Motion.reduced() or from == to then
		label.Text = fmt(to)
		return
	end
	local dur = duration or math.clamp(math.abs(to - from) / 200, 0.3, 1.2)
	local start, shown = os.clock(), nil
	task.spawn(function()
		while counters[label] == id do
			local a = math.min((os.clock() - start) / dur, 1)
			local eased = TweenService:GetValue(a, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
			local value = math.floor(from + (to - from) * eased + 0.5)
			if value ~= shown then
				shown = value
				label.Text = fmt(value)
			end
			if a >= 1 then break end
			RunService.Heartbeat:Wait()
		end
	end)
end

function Motion.stagger(items: { GuiObject }, step: number?)
	for i, item in items do
		local s = scaleOf(item)
		if Motion.reduced() then
			s.Scale = 1
			continue
		end
		s.Scale = 0
		task.delay(math.min((i - 1) * (step or 0.04), 0.4), function()
			play(s, info(0.2, Enum.EasingStyle.Back), { Scale = 1 })
		end)
	end
end

return Motion
```

## Pitfalls
- A UIScale on a direct child of a UIListLayout or UIGridLayout changes the measured size and can nudge siblings; put the visible content in an inner frame and scale that.
- Back and Elastic overshoot past 1; inside a `ClipsDescendants` or CanvasGroup parent the overshoot is cut off. Leave a few pixels of padding.
- Always cancel the previous tween on the same instance (done in `play`); two tweens on one property flicker.
- Closing then opening quickly: `Completed` fires with `Cancelled`, which is why `close` checks the state before hiding.
- Looping tweens (`RepeatCount = -1`) must be cancelled when the screen closes.

## Verify in Studio
Not run. Check the feel of each timing on a 60 Hz phone, that `TweenInfo.new(0)` completes on the next frame, and that Reduce Motion in the Roblox menu flips `ReducedMotionEnabled` live.

Related: [[TweenService and easing - reference]], [[Pattern - UI controller architecture]], Guide - UI accessibility and localisation (planned), [[Reference - Buttons and GuiButton input]]
