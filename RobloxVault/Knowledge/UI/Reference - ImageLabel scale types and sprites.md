---
title: Reference - ImageLabel scale types and sprites
type: reference
region: ui
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/ImageLabel.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/ScaleType.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/ResamplerMode.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/ui/9-slice.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/ui/labels.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/art/modeling/texture-specifications.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/projects/assets/index.md, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [imagelabel, 9-slice, spritesheet, icons, scaletype, brain/ui]
---
# Reference - ImageLabel scale types and sprites

**Use when:** showing icons, panel art, sprite sheets or pixel art in ImageLabel or ImageButton.

## Key facts
- `Image` (ContentId string, `rbxassetid://123`) and `ImageContent` (Content; also accepts an EditableImage). `IsLoaded` is read-only; images rejected by moderation never load.
- `ImageColor3` (default white) multiplies the image; author icons white on transparent and tint in code. `ImageTransparency` default 0.
- `ScaleType` (`Enum.ScaleType`): `Stretch` 0 (default), `Slice` 1, `Tile` 2, `Fit` 3 (whole image inside, keeps ratio), `Crop` 4 (fills, cuts overflow).
- 9-slice: `ScaleType = Slice`, `SliceCenter = Rect.new(left, top, right, bottom)` in source pixels (the stretchable centre; default 0,0,0,0), `SliceScale` default 1 (scales the border thickness). Corners never scale, edges stretch on one axis, centre on both.
- Tile: `TileSize` default `{1,0},{1,0}`; tiling starts at the top-left.
- Sprite sheets: `ImageRectOffset` (top-left of the crop, pixels) and `ImageRectSize` (crop size; 0 on either axis shows the whole image). Docs recommend sheets so many small icons load as one asset.
- `ResampleMode`: `Enum.ResamplerMode.Default` (bilinear) or `Pixelated` (nearest neighbour, for pixel art).
- ImageButton adds `HoverImage` and `PressedImage`.
- Upload formats: png, jpg, tga, bmp. The texture spec page gives 4096x4096 as the engine maximum; assets stream at lower resolution first.
- Transparent pixels turn black on upload, so scaled images show a dark fringe unless the colour is bled under the alpha edge.
- Thumbnails without upload: `rbxthumb://type=AvatarHeadShot&id=<userId>&w=150&h=150`; `type=Asset` supports 150x150 and 420x420, `type=GamePass` 150x150.

## Icon authoring rules (starting values)
1. White glyph, transparent background, square canvas, 4 px empty margin.
2. Draw at twice the largest on-screen size: a 48 px icon is a 96 px cell.
3. Pack one sheet per screen, cells on a fixed grid (96 or 128), sheet no larger than 1024x1024.
4. Bleed the glyph colour 2 px into the transparent area before export.
5. 9-slice panels: keep corner radius and border inside a 24 to 32 px margin of a 96 px source so SliceCenter is `Rect.new(32, 32, 64, 64)`.

## Code
Client helpers (ModuleScript in ReplicatedStorage).
```lua
local Images = {}

-- sprite cell from a sheet laid out on a fixed grid, index starts at 0
function Images.sprite(label: ImageLabel | ImageButton, sheet: string, cell: number, index: number, columns: number)
	label.Image = sheet
	label.ImageRectSize = Vector2.new(cell, cell)
	label.ImageRectOffset = Vector2.new((index % columns) * cell, (index // columns) * cell)
	label.ScaleType = Enum.ScaleType.Fit
	label.BackgroundTransparency = 1
end

-- 9-slice panel; margin is the border size in source pixels
function Images.slice(label: ImageLabel | ImageButton, asset: string, sourceSize: number, margin: number, borderScale: number?)
	label.Image = asset
	label.ScaleType = Enum.ScaleType.Slice
	label.SliceCenter = Rect.new(margin, margin, sourceSize - margin, sourceSize - margin)
	label.SliceScale = borderScale or 1
	label.BackgroundTransparency = 1
end

function Images.pixelArt(label: ImageLabel | ImageButton)
	label.ResampleMode = Enum.ResamplerMode.Pixelated
	label.ScaleType = Enum.ScaleType.Fit
end

return Images
```

## Pitfalls
- The enum is `ResamplerMode`, the property is `ResampleMode`.
- `Stretch` on a non-square label distorts icons; use `Fit` or a UIAspectRatioConstraint.
- SliceScale 1 on a phone can make a 32 px border eat a 40 px button; lower SliceScale with the UI scale factor.
- A 1024 sheet that shows one 64 px icon still costs the whole texture in memory. Do not put rarely used art on an always-loaded sheet.
- `AutoButtonColor` does nothing on an ImageButton that has an Image; supply HoverImage and PressedImage or tint ImageColor3 yourself (see [[Reference - Buttons and GuiButton input]]).
- Text baked into images is not captured by auto-translation.

## Verify in Studio
Not run. Confirm the actual stored resolution of an uploaded 2048 px UI image and whether bleed is still needed for images uploaded through the current Asset Manager.

Related: [[UI styling classes - reference]], Reference - UI performance (planned), Reference - Five UI style kits (planned)
