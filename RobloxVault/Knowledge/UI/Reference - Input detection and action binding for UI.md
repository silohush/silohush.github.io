---
title: Reference - Input detection and action binding for UI
type: reference
region: ui
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/UserInputService.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/PreferredInput.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/ContextActionService.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/ContextActionPriority.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/InputContext.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/InputAction.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/InputBinding.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/InputActionLabel.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/input/index.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/input/input-action-system.md]
tags: [input, preferredinput, contextactionservice, input-action-system, hints, brain/ui]
---
# Reference - Input detection and action binding for UI

**Use when:** UI must change with the device (hints, layout, touch buttons) or a key must open, close or drive a menu.

## Key facts
- `UserInputService.PreferredInput` (read-only `Enum.PreferredInput`): `KeyboardAndMouse` 0, `Gamepad` 1, `Touch` 2, `MicroGamepad` 3 (remote-style pad without a thumbstick). It follows connected devices and the most recent use. This is the documented way to pick a UI mode; listen with `GetPropertyChangedSignal("PreferredInput")`.
- `TouchEnabled` is not an "is mobile" test (touch laptops exist; a phone can have a gamepad). `GetLastInputType()` and `LastInputTypeChanged` flip between MouseMovement and Keyboard constantly and return odd values (`TextInput`, `Focus`); keep them for special cases only.
- `UserInputService.InputBegan(input, gameProcessedEvent)`: `gameProcessedEvent` is true when UI or a TextBox already used the input. Always return early on it for gameplay keys.
- Hints: an `InputActionLabel` (GuiObject) pointed at an InputAction shows the right key or pad glyph and updates itself. Manual route: `UserInputService:GetImageForKeyCode(keyCode)` (Xbox or PlayStation art) and `:GetStringForKeyCode(keyCode)` (layout-aware; returns `ButtonCross` on PlayStation for `ButtonA`).
- **ContextActionService**: the class page now says `BindAction` and related binding methods are not recommended for new work and are planned for deprecation; use the Input Action System. Existing facts still hold: `BindAction(name, fn, createTouchButton, ...inputs)`, `BindActionAtPriority(name, fn, createTouchButton, priority, ...inputs)`, the handler returns `Enum.ContextActionResult.Sink` (default) or `Pass`, priorities `Enum.ContextActionPriority.Low` 1000, `Medium` 2000 (default), `High` 3000, touch button via `GetButton`, `SetTitle`, `SetImage`, `SetPosition`.
- **Input Action System** (instances, usually in a Folder in ReplicatedStorage):
  - `InputContext`: `Enabled`, `Priority` (higher runs first), `Sink` (true stops lower-priority contexts receiving the same input). Nested contexts have no effect.
  - `InputAction`: `Type` (`Enum.InputActionType.Bool`, `Direction1D`, `Direction2D`, `Direction3D`, `ViewportPosition`), `Enabled`, events `Pressed`, `Released` (Bool only), `StateChanged(value)`, method `GetState()`.
  - `InputBinding` (child of an action): `KeyCode`, `UIButton` (a GuiButton that drives a Bool action: the cross-platform touch button), `PrimaryModifier`, `SecondaryModifier`, `Up/Down/Left/Right` for composite directions.

## How to do it
LocalScript in StarterPlayerScripts. A menu context that takes B and Backspace while a menu is open and blocks the gameplay context below it.
```lua
local Players = game:GetService("Players")
local UserInputService = game:GetService("UserInputService")

local playerGui = Players.LocalPlayer:WaitForChild("PlayerGui")

local menuContext = Instance.new("InputContext")
menuContext.Name = "MenuContext"
menuContext.Priority = 3000 -- above gameplay (2000 in the docs' example)
menuContext.Sink = true
menuContext.Enabled = false

local back = Instance.new("InputAction")
back.Name = "MenuBack"
back.Type = Enum.InputActionType.Bool
back.Parent = menuContext

for _, key in { Enum.KeyCode.ButtonB, Enum.KeyCode.Backspace } do
	local binding = Instance.new("InputBinding")
	binding.KeyCode = key
	binding.Parent = back
end
menuContext.Parent = playerGui

back.Pressed:Connect(function()
	script:SetAttribute("BackRequested", os.clock()) -- or call your menu stack's Pop()
end)

-- call from the menu stack
local function setMenuOpen(open: boolean)
	menuContext.Enabled = open
end

-- device-aware hint text
local function hintFor(action: string): string
	local p = UserInputService.PreferredInput
	if p == Enum.PreferredInput.Touch then
		return "Tap to " .. action
	elseif p == Enum.PreferredInput.Gamepad then
		return UserInputService:GetStringForKeyCode(Enum.KeyCode.ButtonA) .. " to " .. action
	end
	return "Click to " .. action
end
```
A touch-only action button: create the ImageButton in a ScreenGui, add an `InputBinding` with `UIButton = thatButton`, and show the button only while `PreferredInput == Touch`.

## Pitfalls
- Escape belongs to the Roblox menu; do not design "Esc closes my shop".
- Keys bound while a TextBox is focused still arrive with `gameProcessedEvent = true`; ignore them.
- Forgetting to disable the menu context leaves B dead in gameplay.
- CAS touch buttons live in a core-created frame near the jump button; they ignore your style and safe-area plan.
- Showing keyboard hints on a phone with a paired gamepad is the classic bug; drive all hints from PreferredInput.

## Verify in Studio
Not run. The Input Action System is newer than this vault's other notes: confirm that contexts parented under PlayerGui are active (the guide uses ReplicatedStorage), and that `Sink` blocks default character controls only when `Workspace.PlayerScriptsUseInputActionSystem` is on.

Related: [[Reference - Gamepad and keyboard UI navigation]], [[Reference - Buttons and GuiButton input]], [[Guide - Mobile-first UI rules]]
