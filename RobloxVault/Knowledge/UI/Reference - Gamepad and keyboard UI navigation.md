---
title: Reference - Gamepad and keyboard UI navigation
type: reference
region: ui
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/GuiService.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/GuiObject.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/GuiBase2d.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/SelectionBehavior.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/PlayerGui.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/input/gamepad.md, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [gamepad, navigation, selection, focus, console, brain/ui]
---
# Reference - Gamepad and keyboard UI navigation

**Use when:** a menu must work with a controller or keyboard only (console, handhelds, TV remotes).

## Key facts
- `GuiService.SelectedObject`: the focused GuiObject. Set it to start navigation, set nil to leave UI mode. It can reset to nil if the object goes off screen.
- `GuiService.GuiNavigationEnabled`: master switch for default controller navigation. `GuiService.AutoSelectGuiEnabled`: when true, the gamepad Select button or the Backslash key picks a selected object automatically; when false you must set SelectedObject yourself.
- `GuiService:Select(parent)`: picks, among selectable, visible, on-screen descendants of `parent` (PlayerGui or below), the one with the smallest `SelectionOrder`.
- Per object: `Selectable`, `SelectionOrder` (default 0; only affects the first pick, not directions), `NextSelectionUp`, `NextSelectionDown`, `NextSelectionLeft`, `NextSelectionRight` (explicit neighbours; a target that is not Selectable is skipped), `SelectionImageObject` (custom focus ring, size it in Scale). `PlayerGui.SelectionImageObject` replaces the ring everywhere.
- Groups: `GuiBase2d.SelectionGroup = true` enables `SelectionBehaviorUp`, `Down`, `Left`, `Right` with `Enum.SelectionBehavior.Escape` (default: prefer the group, leave if nothing fits) or `Stop` (never leave in that direction). Stop on all four sides is a focus trap.
- Events: `GuiObject.SelectionGained`, `SelectionLost`; `GuiBase2d.SelectionChanged(amISelected, previous, new)` bubbles to ancestors.
- Gamepad convention from the docs: `ButtonA` accepts, `ButtonB` cancels. Activated fires for A on the selected button.
- `UIPageLayout.GamepadInputEnabled` (default true) overrides NextSelection on its pages. `StarterGui.VirtualCursorMode` controls the gamepad virtual cursor (not scriptable).
- Without explicit neighbours the engine picks by geometry; that usually works in grids and fails in mixed layouts.

## How to do it
ModuleScript in ReplicatedStorage. Open a menu, trap focus, select the first item only when the player is on a gamepad, restore on close.
```lua
local GuiService = game:GetService("GuiService")
local UserInputService = game:GetService("UserInputService")

local Focus = {}
local stack: { GuiObject? } = {}

local function usesGamepad(): boolean
	local p = UserInputService.PreferredInput
	return p == Enum.PreferredInput.Gamepad or p == Enum.PreferredInput.MicroGamepad
end

function Focus.trap(root: GuiObject)
	root.SelectionGroup = true
	root.SelectionBehaviorUp = Enum.SelectionBehavior.Stop
	root.SelectionBehaviorDown = Enum.SelectionBehavior.Stop
	root.SelectionBehaviorLeft = Enum.SelectionBehavior.Stop
	root.SelectionBehaviorRight = Enum.SelectionBehavior.Stop
end

function Focus.open(root: GuiObject, first: GuiObject?)
	table.insert(stack, GuiService.SelectedObject or false :: any)
	Focus.trap(root)
	if usesGamepad() then
		if first then
			GuiService.SelectedObject = first
		else
			GuiService:Select(root)
		end
	end
end

function Focus.close()
	local previous = table.remove(stack)
	GuiService.SelectedObject = if previous and previous:IsDescendantOf(game) then previous else nil
end

-- link a grid of buttons: cells[row][column]
function Focus.linkGrid(cells: { { GuiObject } })
	for r, row in cells do
		for c, cell in row do
			cell.Selectable = true
			cell.NextSelectionLeft = row[c - 1]
			cell.NextSelectionRight = row[c + 1]
			cell.NextSelectionUp = cells[r - 1] and cells[r - 1][math.min(c, #cells[r - 1])]
			cell.NextSelectionDown = cells[r + 1] and cells[r + 1][math.min(c, #cells[r + 1])]
		end
	end
end

-- when the player picks up a controller while a menu is open
function Focus.watch(getOpenRoot: () -> GuiObject?)
	UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(function()
		local root = getOpenRoot()
		if root and usesGamepad() and GuiService.SelectedObject == nil then
			GuiService:Select(root)
		elseif not usesGamepad() then
			GuiService.SelectedObject = nil
		end
	end)
end

return Focus
```
Bind cancel separately: ButtonB closes the top menu (see [[Reference - Input detection and action binding for UI]]).

## Corrections for Tools/ui_build.py
- The spec's `focusable`, `focus` and `focus_start` are checked by ui_check but never emitted. Emit `Selectable = <focusable>` on every element (false on decorative buttons), `NextSelectionUp/Down/Left/Right = made[...]` from `focus`, `SelectionGroup` with Stop on the panel, and return `made[focus_start]` so the opener can set `GuiService.SelectedObject`.
- Emit a `SelectionImageObject` in the style's accent colour; the default ring is easy to miss on bright cartoon panels.

## Pitfalls
- Setting SelectedObject for mouse or touch players shows a focus ring and hijacks WASD and thumbstick; gate on PreferredInput.
- Hidden menus must have `Visible = false` or `Selectable = false`, or focus wanders into them.
- Closing a menu without restoring focus leaves the player unable to move until they press B.
- Scrolling lists: the selected object must be on screen; ScrollingFrame follows selection, recycled cells may not (see [[Recipe - Inventory grid with recycled cells]]).

## Verify in Studio
Not run. Use the Controller Emulator: reach every control with the D-pad only, open and close each menu twice, confirm focus returns.

Related: [[Reference - Buttons and GuiButton input]], Checklist - UI QA across devices (planned), [[Workflow - UI spec check]]
