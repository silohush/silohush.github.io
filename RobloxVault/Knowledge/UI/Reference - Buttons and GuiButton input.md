---
title: Reference - Buttons and GuiButton input
type: reference
region: ui
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/GuiButton.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/GuiObject.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/GuiState.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/InputSink.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/ui/buttons.md, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [buttons, activated, input, guistate, cross-platform, brain/ui]
---
# Reference - Buttons and GuiButton input

**Use when:** wiring any TextButton or ImageButton, or deciding which element eats a click.

## Key facts
- `GuiButton.Activated(inputObject, clickCount)` is the cross-platform click: left mouse press and release over the button, touch release, or gamepad A (cross) while the button is selected. Client only. Use it for every button.
- `MouseButton1Click`, `MouseButton1Down`, `MouseButton1Up`, `MouseButton2Click` are documented as mouse events. Do not build touch or gamepad UI on them.
- `SecondaryActivated(inputObject)`: right click, touch long press, gamepad R3, or Alt+Enter in keyboard navigation. Use for context menus and "inspect".
- `AutoButtonColor`: engine darkens the button on hover and press. No effect on an ImageButton with an Image set, nor when HoverImage or PressedImage is set.
- `GuiObject.GuiState` (read-only `Enum.GuiState`): `Idle`, `Hover`, `Press`, `NonInteractable`. One property change signal covers mouse, touch and gamepad for custom states.
- `Interactable = false`: button cannot be pressed and GuiState stays NonInteractable. Use it for disabled and "owned" states instead of disconnecting events.
- `Active`: on a button, decides whether Activated fires; on other objects, whether input is sunk before reaching the 3D world (ClickDetector, DragDetector).
- `InputSink` (`Enum.InputSink`): `None` (default for non-buttons), `Activate` (default for buttons: sinks press and release, lets hover pass), `All`. Documented as the finer successor to Active. InputBegan, InputChanged and InputEnded fire regardless.
- `Modal = true` on a visible button frees the mouse in first person or shift lock (it stays unlocked unless right mouse is held). Needed for menus in first-person games.
- `Selectable`: can the gamepad cursor land here. See [[Reference - Gamepad and keyboard UI navigation]].
- `HoverHapticEffect`, `PressHapticEffect`: assign a HapticEffect (`Enum.HapticEffectType.UIHover`, `UIClick`).
- A UICorner clips input to the rounded shape, not just the picture.

## How to do it
ModuleScript in ReplicatedStorage. One function gives a button a click handler, a debounce, and state callbacks.
```lua
local Button = {}

export type States = {
	idle: (() -> ())?, hover: (() -> ())?, press: (() -> ())?, disabled: (() -> ())?,
}

function Button.bind(button: GuiButton, onActivate: () -> (), states: States?, cooldown: number?): () -> ()
	local busy = false
	local conns = {}
	button.AutoButtonColor = states == nil -- custom states replace the engine tint

	table.insert(conns, button.Activated:Connect(function()
		if busy then return end
		busy = true
		local ok, err = pcall(onActivate)
		if not ok then warn(err) end
		task.delay(cooldown or 0.15, function() -- starting value, stops double taps
			busy = false
		end)
	end))

	if states then
		local function refresh()
			local s = button.GuiState
			local f = if s == Enum.GuiState.Press then states.press
				elseif s == Enum.GuiState.Hover then states.hover
				elseif s == Enum.GuiState.NonInteractable then states.disabled
				else states.idle
			if f then f() end
		end
		table.insert(conns, button:GetPropertyChangedSignal("GuiState"):Connect(refresh))
		refresh()
	end

	return function() -- call to unbind
		for _, c in conns do c:Disconnect() end
	end
end

return Button
```
Whole-card targets: make the card the TextButton with `Text = ""`, put labels inside as non-Active children. Children that are not Active do not block the parent's click.

## Corrections for Tools/ui_build.py
- It emits buttons but never an Activated connection or a state style; add a `made[id].Activated` hook list and the GuiState pattern above (press scale from [[Pattern - UI motion library]]).
- The full-screen `root` is a plain Frame, so taps beside the panel fall through to the game and the camera. A modal needs a backdrop with `Active = true` (or `InputSink = All`).
- A nested price button inside a card button sinks the press; keep one target per card as the star shop spec already does.
- Disabled or owned items should set `Interactable = false`, not just change colour.

## Pitfalls
- Connecting both Activated and MouseButton1Click fires twice on desktop.
- An invisible frame with Active true above a button silently eats clicks; check sibling order and DisplayOrder first when "the button does nothing".
- Hover never happens on touch; never hide information behind hover alone.
- The server must validate whatever the button asks for. See [[Secure remotes checklist]].

## Verify in Studio
Not run. Confirm GuiState reports Hover for the gamepad-selected button and that Activated respects `Interactable` on a touch device.

Related: [[Reference - Gamepad and keyboard UI navigation]], [[Reference - Input detection and action binding for UI]], [[Pattern - UI motion library]]
