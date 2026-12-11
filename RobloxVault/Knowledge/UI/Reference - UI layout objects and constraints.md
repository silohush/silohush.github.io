---
title: Reference - UI layout objects and constraints
type: reference
region: ui
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/UIListLayout.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/UIFlexItem.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/UIGridLayout.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/UITableLayout.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/UIPageLayout.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/UIPadding.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/UISizeConstraint.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/UIAspectRatioConstraint.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/UIScale.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/UIGridStyleLayout.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/ui/list-flex-layouts.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/ui/size-modifiers.md]
tags: [layout, uilistlayout, flex, uigridlayout, constraints, brain/ui]
---
# Reference - UI layout objects and constraints

**Use when:** arranging siblings in rows, grids, tables or pages, or clamping size and shape.

## Key facts
Shared by all layouts (`UIGridStyleLayout`): `FillDirection`, `HorizontalAlignment`, `VerticalAlignment`, `SortOrder` (`Name` 0, `LayoutOrder` 2; `Custom` is deprecated), read-only `AbsoluteContentSize`. Layouts act on their **siblings**; put one per container.

**UIListLayout**: `Padding` (UDim, gap between items only), `Wraps`, `HorizontalFlex`, `VerticalFlex` (`Enum.UIFlexAlignment`: `None`, `Fill`, `SpaceAround`, `SpaceBetween`, `SpaceEvenly`), `ItemLineAlignment` (`Automatic`, `Start`, `Center`, `End`, `Stretch`). Overrides sibling Position and Rotation; Size is kept unless flex is on. Flex mode turns on when a flex property is not None, ItemLineAlignment is not Automatic, Wraps is true, or any sibling has a UIFlexItem; it costs extra layout time.

**UIFlexItem** (child of one list item): `FlexMode` (`Enum.UIFlexMode`: `None`, `Grow` 1:0, `Shrink` 0:1, `Fill` 1:1, `Custom`), `GrowRatio`, `ShrinkRatio` (used with Custom), `ItemLineAlignment`.

**UIGridLayout**: `CellSize` (UDim2), `CellPadding` (UDim2), `FillDirectionMaxCells` (0 = no limit), `StartCorner` (`TopLeft`, `TopRight`, `BottomLeft`, `BottomRight`), read-only `AbsoluteCellCount`, `AbsoluteCellSize`. Controls Size and Position. All cells equal; a child UISizeConstraint with a larger MinSize spans cells.

**UITableLayout**: siblings are rows, their children are cells. `FillEmptySpaceColumns`, `FillEmptySpaceRows`, `MajorAxis` (`RowMajor`, `ColumnMajor`), `Padding` (UDim2). Without the fill flags each cell takes the parent's size and the table overflows.

**UIPageLayout**: `Animated`, `Circular`, `CurrentPage` (read-only), `EasingStyle`, `EasingDirection`, `TweenTime`, `Padding`, `GamepadInputEnabled`, `ScrollWheelInputEnabled`, `TouchInputEnabled` (all three default true). Methods `JumpTo(page)`, `JumpToIndex(i)`, `Next()`, `Previous()`; events `PageEnter`, `PageLeave`, `Stopped`.

**UIPadding**: `PaddingTop`, `PaddingBottom`, `PaddingLeft`, `PaddingRight` (UDim, Scale is relative to the parent's size).

**UISizeConstraint**: `MinSize`, `MaxSize` (Vector2 pixels). **UIAspectRatioConstraint**: `AspectRatio` (width / height, default 1), `AspectType` (`FitWithinMaxSize` default, `ScaleWithParentSize`), `DominantAxis` (`Width`, `Height`). Both constraints **override** a layout's sizing. **UITextSizeConstraint**: `MinTextSize`, `MaxTextSize`; docs say never below 9. **UIScale**: `Scale` multiplies AbsoluteSize of the parent and everything inside it, including UIStroke and UICorner.

## How to do it
A tab bar that fills its width, and a row with one flexible item. Runs anywhere UI is built on the client.
```lua
local function tabBar(parent: GuiObject, names: { string }): { TextButton }
	local list = Instance.new("UIListLayout")
	list.FillDirection = Enum.FillDirection.Horizontal
	list.SortOrder = Enum.SortOrder.LayoutOrder
	list.Padding = UDim.new(0, 8)
	list.HorizontalFlex = Enum.UIFlexAlignment.Fill -- tabs share the width equally
	list.Parent = parent
	local tabs = {}
	for i, name in names do
		local b = Instance.new("TextButton")
		b.Name = name
		b.Text = name
		b.LayoutOrder = i
		b.Size = UDim2.new(0, 120, 1, 0) -- basis; Fill overrides the width
		b.Parent = parent
		tabs[i] = b
	end
	return tabs
end

-- label | flexible bar | value: only the middle item stretches
local function makeFlexible(item: GuiObject)
	local flex = Instance.new("UIFlexItem")
	flex.FlexMode = Enum.UIFlexMode.Fill
	flex.Parent = item
end

-- responsive grid: 4 columns on small screens, 6 otherwise, square cells
local function gridFor(container: GuiObject, columns: number): UIGridLayout
	local grid = Instance.new("UIGridLayout")
	local gap = 8
	grid.CellPadding = UDim2.fromOffset(gap, gap)
	grid.CellSize = UDim2.new(1 / columns, -gap, 0, 96)
	grid.SortOrder = Enum.SortOrder.LayoutOrder
	grid.Parent = container
	local ratio = Instance.new("UIAspectRatioConstraint")
	ratio.AspectRatio = 1
	ratio.Parent = grid -- a constraint under the grid applies to every cell
	return grid
end
```

## Pitfalls
- To reverse order, negate LayoutOrder; there is no reverse flag.
- UIListLayout.Padding is not padding around the list. Add UIPadding.
- Grid with Scale CellSize inside a ScrollingFrame scales with CanvasSize, not the window; use Offset height or compute from `AbsoluteWindowSize` (see [[Recipe - Inventory grid with recycled cells]]).
- Flex plus Wraps recalculates on every add or remove; use a grid when items must align in both axes.
- UIScale on a child of a layout changes its measured size and can shove siblings.

## Verify in Studio
Not run. Confirm that a UIAspectRatioConstraint parented to a UIGridLayout shapes the cells (documented as "respects constraints placed with it") and what `FillDirectionMaxCells = 0` does.

Related: [[Reference - UDim2 scale offset and responsive layout]], [[UI styling classes - reference]], [[Recipe - Inventory grid with recycled cells]]
