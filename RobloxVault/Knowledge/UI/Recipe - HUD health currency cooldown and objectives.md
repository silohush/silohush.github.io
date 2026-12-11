---
title: Recipe - HUD health currency cooldown and objectives
type: recipe
region: ui
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/UIGradient.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/GradientType.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/GradientTileMode.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Humanoid.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/includes/ui/default-ui.md, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [hud, health-bar, cooldown, currency, objectives, brain/ui]
---
# Recipe - HUD health currency cooldown and objectives

**Use when:** building the always-on gameplay overlay.

## Key facts
- Hide the default bar first: `StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.Health, false)`.
- `Humanoid.HealthChanged(health)` fires on change (not when healing while already at or above MaxHealth). The Humanoid is replaced on respawn: rebind on `CharacterAdded`, and keep the HUD gui `ResetOnSpawn = false`.
- `UIGradient.Type = Enum.GradientType.Conical` sweeps clockwise around the centre; for Conical, `Scale` controls the angular sweep and `TileMode = Clamp` (default) fills the rest with the end value. Animating `Scale`, `Offset` or `Rotation` is cheap; rebuilding `Transparency` or `Color` every frame is what the docs warn against.
- UICorner does not clip children. A fill inside a rounded bar needs the bar to be a CanvasGroup, or the fill needs its own UICorner.
- Non-interactive HUD labels keep `Active = false` so touches reach the thumbstick underneath.

## Layout per platform (starting values)
| Element | AnchorPoint, Position | Phone | Desktop and TV |
|---|---|---|---|
| Health bar | (0,0), `{0,12},{0,8}` | 180 x 18 | 260 x 24; many PC games use bottom-centre |
| Currency pills | (1,0), `{1,-12},{0,8}`, vertical list, 6 px gap | 120 x 30 each | 160 x 36 |
| Objective tracker | (1,0), `{1,-12},{0,120}` | 190 wide, 3 rows max | 260 wide |
| Ability buttons | touch: arc left of the jump button; else (0.5,1), `{0.5,0},{1,-16}` | 64 px | 56 px with key hints |
| Toast area | (0.5,1), `{0.5,0},{1,-96}` | 300 wide | 380 wide |

## Code
ModuleScript required by the HUD screen (client).
```lua
local TweenService = game:GetService("TweenService")
local RunService = game:GetService("RunService")

local Hud = {}

-- Bar (Frame, ClipsDescendants) > Ghost (Frame) > Fill (Frame); both sized by X scale
function Hud.bindHealth(humanoid: Humanoid, fill: Frame, ghost: Frame): () -> ()
	local token, last = 0, 1
	local function fraction(): number
		return math.clamp(humanoid.Health / math.max(humanoid.MaxHealth, 1), 0, 1)
	end
	local function update()
		local f = fraction()
		token += 1
		local mine = token
		TweenService:Create(fill, TweenInfo.new(0.1), { Size = UDim2.fromScale(f, 1) }):Play()
		if f < last then
			-- damage: the ghost holds for 0.4 s after the latest hit, then drains
			task.delay(0.4, function()
				if mine == token and ghost.Parent then
					TweenService:Create(ghost, TweenInfo.new(0.3, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
						{ Size = UDim2.fromScale(f, 1) }):Play()
				end
			end)
		else
			ghost.Size = UDim2.fromScale(f, 1)
		end
		last = f
	end
	local a = humanoid.HealthChanged:Connect(update)
	local b = humanoid:GetPropertyChangedSignal("MaxHealth"):Connect(update)
	update()
	return function()
		a:Disconnect()
		b:Disconnect()
	end
end

-- Cooldown: a dark circular overlay above the ability icon with a conical gradient.
function Hud.makeCooldown(overlay: Frame): (seconds: number) -> ()
	overlay.BackgroundColor3 = Color3.new(0, 0, 0)
	overlay.BackgroundTransparency = 0
	overlay.Visible = false
	local gradient = Instance.new("UIGradient")
	gradient.Type = Enum.GradientType.Conical
	gradient.Rotation = -90 -- start at 12 o'clock (check)
	gradient.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.35),
		NumberSequenceKeypoint.new(0.999, 0.35),
		NumberSequenceKeypoint.new(1, 1), -- clamp value: fully clear outside the sweep
	})
	gradient.Parent = overlay

	local run = 0
	return function(seconds: number)
		run += 1
		local mine, start = run, os.clock()
		overlay.Visible = true
		local conn: RBXScriptConnection
		conn = RunService.Heartbeat:Connect(function()
			local left = 1 - (os.clock() - start) / seconds
			if left <= 0 or mine ~= run then
				conn:Disconnect()
				if mine == run then overlay.Visible = false end
				return
			end
			gradient.Scale = math.max(left, 0.001) -- shaded wedge shrinks as time passes
		end)
	end
end

return Hud
```
Currency pill: observe the store and animate with the motion library.
```lua
-- inside the HUD screen's Init(ctx)
local previous = 0
ctx.store.observe("Coins", function(coins: number)
	Motion.countTo(coinLabel, previous, coins, Format.short) -- Format.short: see the typography note
	if coins > previous then Motion.pop(coinPill) end
	previous = coins
end)
```
Objective tracker: a Frame with `AutomaticSize = Y`, UIListLayout (vertical, 4 px), rows of 24 px with a tick ImageLabel and a TextLabel (`TextTruncate = AtEnd`). Show at most three rows; on completion tint green, wait 1 s, then remove the row.

## Pitfalls
- The conical `Scale` wedge is derived from the property docs and has not been seen running. Fallback that always works: a bottom-anchored overlay Frame whose `Size.Y.Scale` is the remaining fraction, inside a CanvasGroup with a UICorner, plus a seconds label.
- Cooldown timing must come from the server (send end time, compare with `Workspace:GetServerTimeNow()`), never from the client's own click.
- Updating every label every frame defeats the ScreenGui cache. Update on events; throttle timers to 10 Hz. See Reference - UI performance (planned).
- Count-up on large jumps can lag behind the real value; always end on the exact number (the motion module does).
- Red health alone fails colour-blind players: add a number or icon.

## Verify in Studio
Not run. First check the conical gradient wedge (direction, start angle, hard edge), then ghost timing under rapid hits.

Related: [[Pattern - UI motion library]], [[Guide - Mobile-first UI rules]], Reference - Core GUI control and PlayerGui replication (planned), Guide - Typography and number formatting (planned)
