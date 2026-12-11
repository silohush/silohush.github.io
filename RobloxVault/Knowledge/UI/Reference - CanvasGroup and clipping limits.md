---
title: Reference - CanvasGroup and clipping limits
type: reference
region: ui
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/CanvasGroup.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/GuiObject.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/UICorner.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/ui/frames.md, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [canvasgroup, clipping, uicorner, fade, masks, brain/ui]
---
# Reference - CanvasGroup and clipping limits

**Use when:** fading a whole panel, cutting children to a rounded shape, or working out why something is not clipped.

## Key facts
**ClipsDescendants** (any GuiObject)
- Clips children to the object's **rectangle**. It ignores `UICorner`: children poke out past rounded corners.
- It does not work on a rotated object or under rotated ancestors unless `StarterGui.ClipsDescendantsSupportsRotation` is on (check the property's current state in Studio; recall).
- ScrollingFrame always clips its canvas the same rectangular way.

**CanvasGroup** (a Frame that draws its descendants into one texture, then draws that texture)
- `GroupTransparency` fades everything inside as one image: no dark overlaps where children stack. `GroupColor3` tints the whole group.
- It **always** clips descendants to its bounds, and the clip follows its `UICorner`. This is the way to get rounded clipping (image inside a rounded card, a fill inside a rounded bar).
- The docs require `ZIndexBehavior = Sibling` on the containing gui.
- It costs texture memory. Quality and total memory follow the client's graphics quality level; over the cap the group renders **blank**. The docs advise keeping groups small and not resizing them constantly (each size change reallocates).
- Children are redrawn into the texture when they change, so a group whose contents animate every frame costs more than plain frames.

**What clips what**
| Need | Tool |
|---|---|
| Rectangular cut | `ClipsDescendants = true` |
| Rounded cut | CanvasGroup + UICorner |
| Fade a panel with text, images and strokes | CanvasGroup `GroupTransparency` |
| Circle avatar | ImageLabel with its own UICorner `(0.5, 0)` (rounds the image itself, no group needed) |
| Rotated cut | CanvasGroup (rotate the group itself) or a pre-cut image |
| Progress fill in a pill | fill Frame with the same UICorner, or CanvasGroup wrapper |
| Arbitrary mask shape | not available; bake the shape into the image, or cover with a 9-slice frame that has a transparent hole |

## Values (starting values)
- Panel fade: `GroupTransparency` 1 to 0 in 0.15 s; scale on a UIScale child, see [[Pattern - UI motion library]].
- Budget: at most 3 visible CanvasGroups on phones, none larger than the screen, none inside scrolling lists (one per cell multiplies memory).
- Overshoot room: 8 px of UIPadding inside any clipped parent whose children bounce.

## How to do it
Client code: wrap an existing panel in a CanvasGroup only while it fades, so the texture cost exists for a quarter of a second.
```lua
local TweenService = game:GetService("TweenService")

local function fadeOutAndHide(panel: GuiObject, duration: number)
	local group = Instance.new("CanvasGroup")
	group.Name = "FadeGroup"
	group.BackgroundTransparency = 1
	group.AnchorPoint = panel.AnchorPoint
	group.Position = panel.Position
	group.Size = panel.Size
	group.ZIndex = panel.ZIndex
	group.LayoutOrder = panel.LayoutOrder
	group.Parent = panel.Parent

	local oldAnchor, oldPosition, oldSize = panel.AnchorPoint, panel.Position, panel.Size
	panel.AnchorPoint = Vector2.zero
	panel.Position = UDim2.new()
	panel.Size = UDim2.fromScale(1, 1)
	panel.Parent = group

	local tween = TweenService:Create(group, TweenInfo.new(duration), { GroupTransparency = 1 })
	tween.Completed:Once(function()
		panel.Visible = false
		panel.AnchorPoint, panel.Position, panel.Size = oldAnchor, oldPosition, oldSize
		panel.Parent = group.Parent
		group:Destroy()
	end)
	tween:Play()
end

-- rounded image card: the group clips the art to the corner radius
local function roundedCard(size: UDim2, radius: number, image: string): CanvasGroup
	local card = Instance.new("CanvasGroup")
	card.Size = size
	card.BackgroundColor3 = Color3.fromRGB(32, 36, 48)
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0, radius)
	corner.Parent = card
	local art = Instance.new("ImageLabel")
	art.Size = UDim2.fromScale(1, 0.6)
	art.BackgroundTransparency = 1
	art.ScaleType = Enum.ScaleType.Crop
	art.Image = image
	art.Parent = card
	return card
end
```

## Pitfalls
- A UIStroke on a CanvasGroup is drawn outside its bounds, so the group's own clip can cut an `Outer` stroke of its children at the edge; use `BorderStrokePosition = Inner` on children touching the edge, or pad.
- Drop shadows and glows that extend past the panel are clipped by a CanvasGroup. Put the shadow image outside the group as a sibling.
- Reparenting a panel (as in `fadeOutAndHide`) retriggers layout and breaks references held by UIListLayout order if `LayoutOrder` is not copied; simpler is to build important panels as CanvasGroups from the start.
- Text inside a scaled CanvasGroup can look soft because it is drawn at texture resolution, then scaled. Scale with UIScale inside the group, or avoid scale above 1.
- A blank panel on low-end phones usually means the CanvasGroup memory cap; test at graphics quality 1.
- Without a CanvasGroup, tweening `BackgroundTransparency` on a parent does not fade children; each descendant needs its own property tween (and UIStroke `Transparency`).

## Verify in Studio
Not run. Check rounded clipping, the quality-level-1 behaviour on a phone, and whether a child's outer stroke is cut at the group edge.

Related: [[Pattern - UI motion library]], [[Reference - UIStroke UIGradient UICorner details]], Reference - UI performance (planned), [[UI styling classes - reference]]
