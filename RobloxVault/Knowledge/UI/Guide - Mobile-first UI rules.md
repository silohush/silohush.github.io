---
title: Guide - Mobile-first UI rules
type: guide
region: ui
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/ui/position-and-size.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/input/mobile.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/includes/ui/default-ui.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/includes/ui/screen-insets.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/GuiService.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/production/publishing/adaptive-design.md]
tags: [mobile, touch, thumb-zone, safe-area, hud, brain/ui]
---
# Guide - Mobile-first UI rules

**Use when:** laying out any HUD or menu. Design the phone layout first, then widen it for desktop and TV.

## Key facts
- The docs state that the majority of Roblox sessions are on mobile, and that the default orientation is landscape (`Enum.ScreenOrientation.LandscapeSensor`).
- Default touch controls occupy the **bottom-left** (thumbstick) and **bottom-right** (jump) corners. The docs call these reserved zones: no important info or buttons there.
- Players hold the phone with two thumbs near those corners. A button 40 percent down from the top is reachable on a phone and close to unreachable on a tablet, so the docs recommend placing custom buttons **relative to the jump button**, found with `playerGui:FindFirstChild("JumpButton", true)`.
- `GuiService.TouchControlsEnabled = false` hides the thumbstick and jump button (cutscenes, full-screen menus).
- Show contextual buttons only when needed (proximity prompt style) instead of permanent HUD buttons.
- Safe areas: `ScreenInsets = CoreUISafeInsets` keeps content clear of the notch and the top bar. See [[Reference - ScreenGui properties and safe-area insets]].

## Values
Roblox publishes no touch-size number. The following are this vault's numbers.
| Rule | Value | Basis |
|---|---|---|
| Minimum touch target | 44 x 44 px | platform guidelines (44 pt iOS, 48 dp Android); what `Tools/ui_check.py` enforces |
| Primary action (buy, play, claim) | 56 to 72 px tall | starting value |
| Gap between two targets | 8 px minimum, 12 preferred | starting value |
| Close button | 44 px, top-right of the panel, inside the panel | starting value |
| Body text on phone | 14 px minimum, 16 preferred; engine floor is 9 | docs floor plus starting value |
| Phone viewport to plan for | 844 x 390 and 667 x 375 logical px | recall |
| Notch inset in landscape | about 47 px on one side, 21 px home bar | recall, what the star shop spec uses |
| Jump button | 70 px when the short screen side is 500 or less, else 120 px; about 95 px from the right and 90 px from the bottom on phones | recall of the default PlayerScripts, check |
| Thumbstick zone | left 40 percent of width, lower two thirds of height | recall of DynamicThumbstick, check |

Layout rules for landscape:
1. HUD map: top-left under the top bar = health or level; top-right = currencies; right edge above the jump button = ability buttons in an arc; left edge, vertically centred = menu shortcuts (shop, pets, settings); top-centre = objective or timer; bottom-centre = toasts.
2. Nothing interactive in the bottom-left 40 x 66 percent or within 24 px of the jump button.
3. Menus use 90 percent or more of the safe height on phones; one column of tabs at the side, never a second row of tiny tabs.
4. Lists scroll vertically only; no horizontal scroll inside a vertical one.
5. The whole card is the target, not the price pill (the star shop build failed at 28 to 31 px until this was done).
6. Do not rely on hover, right click or keyboard hints.
7. Hide the HUD shortcuts while a menu is open so thumbs cannot hit them by accident.

## Code
LocalScript in StarterPlayerScripts: put an ability button to the left of the jump button, as the docs recommend, with a fallback when the button is missing.
```lua
local Players = game:GetService("Players")
local UserInputService = game:GetService("UserInputService")

local playerGui = Players.LocalPlayer:WaitForChild("PlayerGui")

local function findJumpButton(timeout: number): GuiObject?
	local deadline = os.clock() + timeout
	while os.clock() < deadline do
		local jump = playerGui:FindFirstChild("JumpButton", true)
		if jump and jump:IsA("GuiObject") and jump.AbsoluteSize.X > 0 then
			return jump
		end
		task.wait(0.25)
	end
	return nil
end

local function placeNearJump(button: GuiObject, gap: number)
	if UserInputService.PreferredInput ~= Enum.PreferredInput.Touch then return end
	local jump = findJumpButton(10)
	button.AnchorPoint = Vector2.new(1, 1)
	if jump then
		local size = math.max(44, math.floor(jump.AbsoluteSize.X * 0.8))
		button.Size = UDim2.fromOffset(size, size)
		-- parent to the same container so both share one coordinate space
		button.Position = jump.Position + UDim2.fromOffset(-gap, jump.Size.Y.Offset)
		button.Parent = jump.Parent
	else
		button.Size = UDim2.fromOffset(64, 64)
		button.Position = UDim2.new(1, -190, 1, -40) -- fallback, starting value
	end
end
```

## Corrections for Tools/ui_check.py and ui_build.py
- Add a reserved-zone check for HUD specs on touch viewports: flag interactive elements intersecting the bottom-left 40 x 66 percent or the jump rectangle.
- The 44 px minimum must hold **after** any UIScale; check `size * scale`, see [[Reference - UDim2 scale offset and responsive layout]].
- The TV safe margin `[96, 96, 54, 54]` (5 percent) is an assumption, not a Roblox figure.

## Pitfalls
- Tablets are `DisplaySize.Small` too, but thumbs reach far less of the screen; keep actions near the corners.
- Parenting into the touch gui means your button disappears when touch controls are disabled or rebuilt on respawn; re-run placement on CharacterAdded.
- A full-width bottom bar blocks the thumbstick zone.

## Verify in Studio
Not run. Measure the jump button and thumbstick frame in the Device Simulator on a phone and a tablet and replace the recall values above.

Related: [[Reference - ScreenGui properties and safe-area insets]], [[Recipe - HUD health currency cooldown and objectives]], Checklist - UI QA across devices (planned), [[Workflow - UI spec check]]
