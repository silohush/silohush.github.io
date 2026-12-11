---
title: Reference - UIStroke UIGradient UICorner details
type: reference
region: ui
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/ui/appearance-modifiers.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/UIStroke.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/UIGradient.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/UICorner.yaml, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [uistroke, uigradient, uicorner, outline, styling, brain/ui]
---
# Reference - UIStroke UIGradient UICorner details

**Use when:** styling panels, buttons and text with outlines, gradients and rounded corners. Extends [[UI styling classes - reference]] with exact defaults and limits.

## Key facts
**UIStroke** (defaults from the dump)
| Property | Default | Notes |
|---|---|---|
| `Thickness` | 1 | pixels, or relative when `StrokeSizingMode = ScaledSize` (relative to font size on text) |
| `Color`, `Transparency` | black, 0 | transparency is independent of the parent's |
| `ApplyStrokeMode` | Contextual | on a text object it outlines the glyphs; `Border` outlines the box. Two strokes (one of each) may sit on one label |
| `BorderStrokePosition` | Outer | `Center`, `Inner`; plus `BorderOffset` (UDim) |
| `LineJoinMode` | Round | `Bevel`, `Miter` |
| `StrokeSizingMode` | FixedSize | `ScaledSize` keeps the outline proportional under scaling |
| `ZIndex` | 1 | orders sibling strokes; equal values have undefined order |
- A UIGradient child of the UIStroke colours the stroke separately from the fill.
- Docs warning: do not tween `Thickness` on text strokes (glyphs are regenerated per size).

**UIGradient**
- `Color` (ColorSequence), `Transparency` (NumberSequence), `Rotation` (degrees), `Offset` (fraction of the parent size, may be negative), `Scale` (default 1), `Type` (`Linear` default, `Radial`, `Elliptical`, `Conical`), `TileMode` (`Clamp` default, `Repeat`, `Mirror`).
- The gradient is multiplied with the parent's own colour (recall): set `BackgroundColor3` (and `ImageColor3`) to white or the result is darker.
- Supported parents per the class page: Frame, TextLabel, TextButton, ImageLabel, ImageButton, Path2D, ViewportFrame. ScrollingFrame and TextBox are listed as not supported. It never applies to descendants.
- Radial radius is (width + height) / 4; `Rotation` has no effect on Radial. Conical sweeps clockwise; `Scale` below 1 shortens the sweep.
- Docs performance notes: keep colour stops few (6 or fewer per the class page), animate `Offset` and `Rotation` instead of rebuilding `Color`, and do not combine a gradient with `TextStrokeColor3` text strokes.
- On a TextLabel or TextButton the gradient also colours the **text** (recall, widely relied on; see [[Recipe - Gradient role tags]]).

**UICorner**
- `CornerRadius` default `(0, 8)`. Scale is a fraction of the **shorter** side: 0.5 or more gives a pill or circle. Offset is pixels.
- Per-corner: `TopLeftRadius`, `TopRightRadius`, `BottomRightRadius`, `BottomLeftRadius` (in the dump for Studio 0.750 and in the guide).
- Rounds the object's own background, image and stroke. It does not clip children; see [[Reference - CanvasGroup and clipping limits]].

## Values (starting values)
| Element | Radius | Stroke | Gradient |
|---|---|---|---|
| Panel | 16 px | 3 px, darker shade of the fill, Outer | vertical (Rotation 90), top 100 percent to bottom 85 percent brightness |
| Card | 12 px | 2 px | none, or rarity tint at the bottom third |
| Button | 10 px, or pill 0.5 scale | 2 to 3 px | Rotation 90, light to dark by 12 percent |
| Text heading | n/a | 2 to 3 px Contextual, LineJoin Round | optional 2-stop vertical |
| Body text | n/a | none, or 1.5 px on busy backgrounds | none |
Nested radius rule: inner radius = outer radius minus the padding between them (16 px panel, 8 px padding, 8 px card corners).

## How to do it
Client or builder code.
```lua
local function style(target: GuiObject, radius: number, strokeColor: Color3?, strokeWidth: number?)
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0, radius)
	corner.Parent = target
	if strokeColor then
		local stroke = Instance.new("UIStroke")
		stroke.Color = strokeColor
		stroke.Thickness = strokeWidth or 2
		stroke.ApplyStrokeMode = Enum.ApplyStrokeMode.Border -- explicit: target may be a TextButton
		stroke.LineJoinMode = Enum.LineJoinMode.Round
		stroke.Parent = target
	end
end

local function verticalGradient(target: GuiObject, top: Color3, bottom: Color3): UIGradient
	target.BackgroundColor3 = Color3.new(1, 1, 1) -- the gradient multiplies this
	local gradient = Instance.new("UIGradient")
	gradient.Rotation = 90
	gradient.Color = ColorSequence.new(top, bottom)
	gradient.Parent = target
	return gradient
end

-- gradient button with clean white text: text lives in a child label so the gradient cannot tint it
local function gradientButton(text: string, top: Color3, bottom: Color3): TextButton
	local button = Instance.new("TextButton")
	button.Text = ""
	button.AutoButtonColor = false
	style(button, 10, bottom:Lerp(Color3.new(0, 0, 0), 0.4), 2)
	verticalGradient(button, top, bottom)

	local label = Instance.new("TextLabel")
	label.BackgroundTransparency = 1
	label.Size = UDim2.fromScale(1, 1)
	label.Text = text
	label.TextColor3 = Color3.new(1, 1, 1)
	label.Parent = button
	local outline = Instance.new("UIStroke")
	outline.Thickness = 2
	outline.Color = Color3.fromRGB(20, 20, 30)
	outline.Parent = label -- Contextual: outlines the glyphs
	return button
end

-- shine sweep: animate Offset, never rebuild the sequence
local function shine(gradient: UIGradient)
	gradient.Offset = Vector2.new(-1, 0)
	game:GetService("TweenService"):Create(gradient, TweenInfo.new(0.6), { Offset = Vector2.new(1, 0) }):Play()
end
```

## Corrections for Tools/ui_build.py
- Text outlines are emitted with `TextStrokeTransparency` and `TextStrokeColor3`: a fixed hairline that the docs say not to mix with gradients. Emit a `UIStroke` child of the text object (Thickness from the spec, `LineJoinMode = Round`).
- A gradient placed on a TextButton or TextLabel tints its text. For any element with both `gradient` and `text`, emit the text as a child TextLabel as in `gradientButton`.
- An element with `gradient`, `text` and `text_stroke` gets a UIGradient and `TextStrokeColor3` on the same object, the exact pairing the UIGradient page warns about.
- Already right, keep: the builder sets `BackgroundColor3` to white under a gradient and `ApplyStrokeMode = Border` on box strokes.
- Strokes and radii are fixed pixels in Luau but scale with the viewport in the mock. Either emit a UIScale (see [[Reference - UDim2 scale offset and responsive layout]]) or set `StrokeSizingMode = ScaledSize` and Scale radii.

## Pitfalls
- A stroke is drawn outside the object by default, so it is not part of `AbsoluteSize` and gets cut by a clipping parent. Use Inner, or pad the parent by the thickness.
- Two UIGradients on one object: only one applies (recall).
- UICorner on a ScrollingFrame does not round the scrolled content.
- Heavy text strokes (above about 4 px at 20 px text) fill the letter counters; scale the stroke with the text size (about 8 to 10 percent).

## Verify in Studio
Not run. Confirm the text-tint behaviour of gradients, that per-corner radii are live in the current release, and the look of `ScaledSize` strokes.

Related: [[UI styling classes - reference]], [[Recipe - Gradient role tags]], [[Reference - CanvasGroup and clipping limits]], Reference - Five UI style kits (planned)
