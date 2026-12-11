---
title: Reference - UDim2 scale offset and responsive layout
type: reference
region: ui
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/datatypes/UDim2.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/GuiObject.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/AutomaticSize.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/ui/position-and-size.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/ui/size-modifiers.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/projects/cross-platform.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/GuiService.yaml]
tags: [udim2, layout, responsive, anchorpoint, viewport, brain/ui]
---
# Reference - UDim2 scale offset and responsive layout

**Use when:** deciding Position, Size and AnchorPoint for any element, or making one layout work from a 390 px tall phone to a TV.

## Key facts
- `UDim2` = X and Y `UDim`; each is `Scale` (fraction of the parent's size on that axis) plus `Offset` (logical pixels). Final pixels = `parent * Scale + Offset`.
- Constructors: `UDim2.new(xS, xO, yS, yO)`, `UDim2.new(UDim, UDim)`, `UDim2.fromScale(x, y)`, `UDim2.fromOffset(x, y)`. `a:Lerp(b, alpha)` interpolates.
- `AnchorPoint` (Vector2, default 0,0 = top-left) is a fraction of the object's own size; Position places that point, and size changes grow away from it. `Rotation` always turns about the centre, never the anchor.
- `SizeConstraint`: `RelativeXY` (default), `RelativeXX` (Y scale uses parent width), `RelativeYY` (X scale uses parent height). Prefer UIAspectRatioConstraint, see [[Reference - UI layout objects and constraints]].
- `AutomaticSize`: `None`, `X`, `Y`, `XY`. Size becomes the minimum; the object grows to fit children or text, up to what the parent allows, and grows away from the AnchorPoint. Text grows on Y only with `TextWrapped = true`. ScrollingFrame uses `AutomaticCanvasSize` instead. The docs advise against AutomaticSize and TextScaled on the same label.
- Read-only results: `AbsoluteSize`, `AbsolutePosition`, `AbsoluteRotation`.
- `GuiService.ViewportDisplaySize` returns `Enum.DisplaySize.Small` (most phones, tablets, handhelds), `Medium` (laptops, monitors), `Large` (TVs). Use it, not pixel guesses, to switch layouts. Listen with `GetPropertyChangedSignal`.
- Docs do not publish pixel sizes per device. Typical logical sizes (recall, use as test sizes): phone landscape 667x375, 812x375, 844x390; small phone 568x320; tablet 1024x768, 1180x820; laptop 1366x768; desktop and console 1920x1080.

## Rules
1. Position with Scale and an AnchorPoint that matches the screen edge: top-right HUD = `AnchorPoint (1,0)`, `Position (1,-12, 0,12)`.
2. Size containers with Scale, then clamp with UISizeConstraint (a 0.75 wide panel is huge on a 4K TV).
3. Use Offset for things that must not shrink: padding, stroke, gaps, minimum touch size.
4. Lock shape with UIAspectRatioConstraint; never rely on two Scale values giving a square.
5. Either pure Scale with constraints, or a fixed-pixel panel plus one UIScale (code below). Do not mix inside one panel.
6. With a UIScale fit to a phone (factor about 0.54 at 844x390 from a 1280x720 design), a button must be at least `44 / 0.54 = 82 px` in the reference design to stay touchable. See [[Guide - Mobile-first UI rules]].

## Code
LocalScript in StarterPlayerScripts. Tag each panel's `UIScale` with `AutoScale`; panels are authored in Offset at 1280x720.
```lua
local CollectionService = game:GetService("CollectionService")
local Workspace = game:GetService("Workspace")

local REF = Vector2.new(1280, 720)
local MIN_SCALE, MAX_SCALE = 0.5, 2 -- starting values

local function factor(): number
	local cam = Workspace.CurrentCamera
	local vp = if cam then cam.ViewportSize else REF
	return math.clamp(math.min(vp.X / REF.X, vp.Y / REF.Y), MIN_SCALE, MAX_SCALE)
end

local function apply()
	local k = factor()
	for _, s in CollectionService:GetTagged("AutoScale") do
		if s:IsA("UIScale") then
			s.Scale = k
		end
	end
end

local sizeConn: RBXScriptConnection?
local function hook()
	if sizeConn then sizeConn:Disconnect() end
	local cam = Workspace.CurrentCamera
	if cam then
		sizeConn = cam:GetPropertyChangedSignal("ViewportSize"):Connect(apply)
	end
	apply()
end

CollectionService:GetInstanceAddedSignal("AutoScale"):Connect(apply)
Workspace:GetPropertyChangedSignal("CurrentCamera"):Connect(hook)
hook()
```

## Pitfalls
- UIScale multiplies the parent's AbsoluteSize, so a Scale-sized full-screen frame with UIScale 1.5 overflows the screen. Put UIScale only on Offset-sized panels.
- Offset-only layouts look tiny on TV and overflow on phones; Scale-only layouts squash text and strokes.
- `AutomaticSize` re-measures when children change; avoid it on containers that update every frame.
- A layout object (UIListLayout and friends) overrides Position, and sometimes Size, of siblings.

## Verify in Studio
Nothing here was run. Check the typical viewport sizes against the Device Simulator list, and confirm `Camera.ViewportSize` versus `ScreenGui.AbsoluteSize` on a notched phone before trusting the factor.

Related: [[Reference - ScreenGui properties and safe-area insets]], [[Reference - UI layout objects and constraints]], [[Guide - Mobile-first UI rules]], [[Workflow - UI spec check]]
