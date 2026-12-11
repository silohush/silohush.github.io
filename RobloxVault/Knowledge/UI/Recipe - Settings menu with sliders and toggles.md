---
title: Recipe - Settings menu with sliders and toggles
type: recipe
region: ui
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/ui/ui-drag-detectors.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/UIDragDetector.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/SoundGroup.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/production/publishing/accessibility.md, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [settings, slider, toggle, uidragdetector, gamepad, brain/ui]
---
# Recipe - Settings menu with sliders and toggles

**Use when:** building the options screen: volume sliders, toggles, quality choice.

## Key facts
- `UIDragDetector` (child of the object to drag) is the supported way to drag UI; `GuiObject.Draggable` is deprecated. For a slider the docs use `DragStyle = TranslateLine`, `ResponseStyle = Scale` and `BoundingUI = container`, then read `handle.Position.X.Scale`. Defaults: `DragAxis (1, 0)`, `ResponseStyle Offset`, `DragStyle TranslatePlane`.
- Events `DragStart`, `DragContinue`, `DragEnd` pass the input position. The detector works with mouse and touch, and with gamepad selection (speed from `SelectionModeDragSpeed`, default `{0,300},{0,300}` per second).
- The accessibility guide asks for separate volume controls per sound category. Route sounds through `SoundGroup` objects and set `SoundGroup.Volume` (0 to 1 is the useful range; default 0.5).
- Client graphics quality is the player's own Roblox setting; a game cannot set it. Offer your own toggles instead (particles, shadows on your effects, camera shake).
- Settings are per player: apply on the client at once, send to the server on close, save with the player's data.

## Values (starting values)
| Item | Value |
|---|---|
| Row | 56 px tall: label left (40 percent), control right |
| Slider track | 8 px thick, 200 to 320 px long; hit area 44 px tall |
| Handle | 28 px circle (44 px invisible hit area on touch) |
| Slider step | 0.05 for drag, 0.1 per gamepad or arrow press |
| Toggle | 52 x 28 pill, 22 px knob, 0.12 s slide; green on, grey off, plus a tick or "On/Off" text |
| Sections | Audio, Controls, Graphics, Accessibility; each a scroll section, not separate screens |

## Code
ModuleScript `ReplicatedStorage/UI/Controls` (client). Slider hierarchy: `Track` (TextButton, 44 px tall, transparent) > `Rail` (Frame, inset by half the handle width each side) > `Fill`, `Handle`.
```lua
local GuiService = game:GetService("GuiService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local Controls = {}

function Controls.slider(track: TextButton, value: number, step: number, onChanged: (number) -> ())
	local rail = track:FindFirstChild("Rail") :: Frame
	local fill = rail:FindFirstChild("Fill") :: Frame
	local handle = rail:FindFirstChild("Handle") :: GuiObject
	handle.AnchorPoint = Vector2.new(0.5, 0.5)

	local function set(v: number, fromDrag: boolean?)
		v = math.clamp(math.round(v / step) * step, 0, 1)
		fill.Size = UDim2.fromScale(v, 1)
		if not fromDrag then handle.Position = UDim2.fromScale(v, 0.5) end
		if v ~= value then
			value = v
			onChanged(v)
		end
	end

	local drag = Instance.new("UIDragDetector")
	drag.DragStyle = Enum.UIDragDetectorDragStyle.TranslateLine
	drag.ResponseStyle = Enum.UIDragDetectorResponseStyle.Scale
	drag.BoundingUI = track -- the whole handle stays inside the track, so its centre spans the rail
	drag.Parent = handle
	drag.DragContinue:Connect(function() set(handle.Position.X.Scale, true) end)
	drag.DragEnd:Connect(function() set(handle.Position.X.Scale) end) -- snap to the step

	-- tap or click anywhere on the track
	track.InputBegan:Connect(function(input)
		local t = input.UserInputType
		if t == Enum.UserInputType.MouseButton1 or t == Enum.UserInputType.Touch then
			set((input.Position.X - rail.AbsolutePosition.X) / rail.AbsoluteSize.X)
		end
	end)

	-- gamepad and keyboard: left and right change the value instead of moving focus
	track.Selectable = true
	track.NextSelectionLeft, track.NextSelectionRight = track, track
	UserInputService.InputBegan:Connect(function(input)
		if GuiService.SelectedObject ~= track then return end
		local key = input.KeyCode
		if key == Enum.KeyCode.DPadLeft or key == Enum.KeyCode.Left then
			set(value - 0.1)
		elseif key == Enum.KeyCode.DPadRight or key == Enum.KeyCode.Right then
			set(value + 0.1)
		end
	end)

	local start = value
	value = -1 -- force the first set to fire onChanged
	set(start)
	return set
end

function Controls.toggle(button: GuiButton, on: boolean, onChanged: (boolean) -> ())
	local knob = button:FindFirstChild("Knob") :: GuiObject
	local function render(animated: boolean)
		local goal = {
			Position = UDim2.new(if on then 1 else 0, if on then -25 else 3, 0.5, 0),
		}
		TweenService:Create(knob, TweenInfo.new(if animated then 0.12 else 0), goal):Play()
		button.BackgroundColor3 = if on then Color3.fromRGB(46, 204, 113) else Color3.fromRGB(110, 116, 128)
	end
	knob.AnchorPoint = Vector2.new(0, 0.5)
	render(false)
	button.Activated:Connect(function()
		on = not on
		render(true)
		onChanged(on)
	end)
end

return Controls
```
Wiring in the settings screen:
```lua
local SoundService = game:GetService("SoundService")
local music = SoundService:WaitForChild("Music") :: SoundGroup

Controls.slider(panel.MusicRow.Track, saved.music or 0.5, 0.05, function(v)
	music.Volume = v
	pending.music = v
end)
Controls.toggle(panel.ShakeRow.Toggle, saved.shake ~= false, function(on)
	pending.shake = on
end)
-- on close: Remotes.SaveSettings:FireServer(pending); the server validates types and ranges
```

## Pitfalls
- The thumbstick is not handled above; D-pad and arrows are. Add `InputChanged` for `Thumbstick1` with a repeat timer if testers expect it.
- Blocking `NextSelectionLeft/Right` only works if rows are stacked vertically; Up and Down must still lead out of the slider.
- Do not save on every `DragContinue`; save on close or `DragEnd`.
- Server must clamp: a client can send volume 9999 or a string.
- Colour is not the only state cue for toggles: move the knob and show a tick.
- The connection on `UserInputService.InputBegan` lives forever here; disconnect it if the settings screen is destroyed.

## Verify in Studio
Not run. Confirm the handle centre really spans rail 0 to 1 with `BoundingUI = track` (bounding behaviour `Automatic`), and how the detector reacts to gamepad selection before relying on it.

Related: Pattern - Drag and drop and tooltips (planned), Guide - UI accessibility and localisation (planned), [[Reference - Gamepad and keyboard UI navigation]], [[Sound design checklist]]
