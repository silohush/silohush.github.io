---
region: ui
evidence: docs-read
title: UI styling classes - reference
type: reference
domain: ui
tags: [uigradient, uistroke, uicorner, imagelabel, 9-slice, uilistlayout, uigridlayout, canvasgroup, roblox-docs, brain/occipital]
difficulty: intermediate
roblox_verified: 2026-12
tested_in_studio: false
sources: [https://create.roblox.com/docs/reference/engine/classes/UIGradient, https://create.roblox.com/docs/reference/engine/classes/UIStroke, https://create.roblox.com/docs/reference/engine/classes/UICorner, https://create.roblox.com/docs/reference/engine/classes/UIAspectRatioConstraint, https://create.roblox.com/docs/reference/engine/classes/ImageLabel, https://create.roblox.com/docs/reference/engine/classes/UIListLayout, https://create.roblox.com/docs/reference/engine/classes/UIGridLayout, https://create.roblox.com/docs/reference/engine/classes/CanvasGroup]
related: [[Recipe - Gradient role tags]], [[Pattern - Themed shop template]]
---

# UI styling classes - reference

## UIGradient
Applies a colour and transparency gradient to the parent GuiObject.
| Property | Meaning |
|---|---|
| Color (ColorSequence) | Blend along the gradient. Keep under 6 stops. |
| Transparency (NumberSequence) | Opacity along the gradient; envelopes ignored |
| Rotation | Clockwise degrees from left-to-right |
| Offset (Vector2) | Translation as a fraction of the parent's AbsoluteSize; (1,0) moves one width right |
| Scale | Default 1; below 1 compresses and tiles per TileMode; clamped to 0.001 minimum |
| Type | Linear, Radial, Elliptical, Conical |
| TileMode | What fills the rest when Scale is below 1 |
| Enabled | |
Works on Frame, TextLabel, TextButton, ImageLabel, ImageButton, ViewportFrame. Not on ScrollingFrame or TextBox. Does not affect descendants. Animate Offset or Rotation instead of rebuilding Color or Transparency each frame. Avoid on text that also uses TextStrokeColor3.

## UIStroke
| Property | Meaning |
|---|---|
| Thickness | Pixels by default (StrokeSizingMode) |
| Color, Transparency, Enabled | Colour (a UIGradient child makes a gradient stroke), opacity independent of the parent, switch |
| ApplyStrokeMode | Contextual or Border (on text objects, stroke the border instead of the glyphs) |
| BorderStrokePosition | Center, Inner, Outer |
| BorderOffset | UDim extra offset |
| LineJoinMode | Round (default), Bevel, Miter |
| ZIndex | Order among sibling strokes; equal order undefined |
Some properties need the Improved UIStrokes beta. Tweening Thickness on text is expensive and can flicker.

## UICorner
`CornerRadius` (UDim) sets all four corners; individual radii need the New UI Capabilities beta. If the radius exceeds half the smaller side, the shape becomes a pill. Not usable on ScrollingFrame. For non-round decorative borders the docs point to 9-slice.

## UIAspectRatioConstraint
`AspectRatio` width to height, default 1, must be above 0. `AspectType`: FitWithinMaxSize or ScaleWithParentSize. Overrides a layout's sizing. AspectRatio 1 stops a square image stretching.

## ImageLabel (9-slice and sprites)
| Property | Meaning |
|---|---|
| ScaleType | Stretch (default), Tile, Slice |
| SliceCenter (Rect) | 9-slice boundaries when ScaleType is Slice; sample `Rect.new(30, 30, 34, 34)` |
| SliceScale | Default 1.0; scales the slice edges |
| ResampleMode | Smoothing by default; Pixelated keeps sharp pixels |
| ImageRectOffset / ImageRectSize | Sprite-sheet crop in pixels; size 0 shows the whole image |
| TileSize | Default (1,0,1,0) |
| ImageColor3 / ImageTransparency | Tint and opacity |
Transparent pixels become black after upload; use alpha blending for scaled images.

## UIListLayout
Rows or columns. `HorizontalFlex` / `VerticalFlex` (None, Fill, SpaceAround, SpaceBetween, SpaceEvenly), `ItemLineAlignment` (Automatic, Start, Center, End, Stretch), `Padding`, `Wraps`. Flex has extra cost. Siblings' Position and Rotation are ignored.

## UIGridLayout
`CellSize` default (0,100),(0,100); `CellPadding` default (0,5),(0,5); `FillDirectionMaxCells`; `StartCorner`. All cells equal size; a UISizeConstraint with a larger MinSize can span cells.

## CanvasGroup
`GroupColor3`, `GroupTransparency` apply to the flattened group. Needs ZIndexBehavior Sibling for the flattening. Always clips descendants. Uses extra texture memory; keep sizes static.

## Not stated
Many defaults (stroke thickness and colour, gradient offset and rotation, corner radii). Set values explicitly.

## Check
Open a test ScreenGui at phone and desktop sizes and compare.
