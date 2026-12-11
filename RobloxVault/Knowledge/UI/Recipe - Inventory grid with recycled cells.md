---
title: Recipe - Inventory grid with recycled cells
type: recipe
region: ui
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/ui/scrolling-frames.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/ScrollingFrame.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/ui/grid-table-layouts.md, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [inventory, scrollingframe, virtual-list, grid, performance, brain/ui]
---
# Recipe - Inventory grid with recycled cells

**Use when:** an inventory, pet list or leaderboard can hold more than about 100 entries.

## Key facts
- `ScrollingFrame` defaults from the dump: `CanvasSize {0,0},{2,0}`, `AutomaticCanvasSize None`, `ScrollBarThickness 12`, `ScrollingDirection XY`, `ElasticBehavior WhenScrollable`.
- For short lists use a `UIGridLayout` plus `AutomaticCanvasSize = Y` and `CanvasSize = UDim2.new()`; the engine sizes the canvas.
- For long lists every cell is several instances that the engine must lay out. Recycling keeps only the visible rows (plus one spare row each side) and repositions them while scrolling. 2,000 items with 5 columns and 6 visible rows need 40 cells, not 2,000.
- A recycled grid cannot use UIGridLayout (it would lay out only existing cells). Position cells by arithmetic and set `CanvasSize` to the full virtual height.
- Scroll signal: `GetPropertyChangedSignal("CanvasPosition")`. Window size: `AbsoluteWindowSize` (excludes the scroll bar).
- Gamepad selection scrolls a ScrollingFrame to the selected object automatically (recall); recycled cells change identity as they scroll, so selection needs care (see Pitfalls).

## Values (starting values)
| Setting | Value |
|---|---|
| Cell | 96 px desktop, 80 px phone, square; 8 px gap |
| Columns | `floor((width + gap) / (cell + gap))`, minimum 3 |
| Scroll bar | thickness 8 on desktop, 4 on touch; `ScrollingDirection = Y` |
| Sort | equipped first, then rarity descending, then name |
| Empty state | icon, one line of text and a button to the shop; never a blank panel |

## Code
ModuleScript `ReplicatedStorage/UI/VirtualGrid` (client).
```lua
local VirtualGrid = {}
VirtualGrid.__index = VirtualGrid

export type Config = {
	scroller: ScrollingFrame,
	template: GuiObject,          -- one cell, kept out of the scroller
	cell: number,
	gap: number,
	render: (cell: GuiObject, item: any, index: number) -> (),
}

function VirtualGrid.new(config: Config)
	local self = setmetatable({}, VirtualGrid)
	self.config = config
	self.items = {} :: { any }
	self.pool = {} :: { GuiObject }
	self.shown = {} :: { [number]: GuiObject } -- item index -> cell
	self.columns = 1

	local scroller = config.scroller
	scroller.ScrollingDirection = Enum.ScrollingDirection.Y
	scroller.AutomaticCanvasSize = Enum.AutomaticSize.None
	scroller:GetPropertyChangedSignal("CanvasPosition"):Connect(function() self:refresh() end)
	scroller:GetPropertyChangedSignal("AbsoluteWindowSize"):Connect(function() self:layout() end)
	return self
end

function VirtualGrid:setItems(items: { any })
	self.items = items
	self:layout()
end

function VirtualGrid:layout()
	local c = self.config
	local width = c.scroller.AbsoluteWindowSize.X
	local stride = c.cell + c.gap
	self.columns = math.max(1, math.floor((width + c.gap) / stride))
	local rows = math.ceil(#self.items / self.columns)
	c.scroller.CanvasSize = UDim2.fromOffset(0, math.max(0, rows * stride - c.gap))
	-- everything visible is stale after a relayout
	for index, cell in self.shown do
		cell.Visible = false
		table.insert(self.pool, cell)
		self.shown[index] = nil
	end
	self:refresh()
end

function VirtualGrid:refresh()
	local c = self.config
	local stride = c.cell + c.gap
	local top = c.scroller.CanvasPosition.Y
	local height = c.scroller.AbsoluteWindowSize.Y
	local firstRow = math.max(0, math.floor(top / stride) - 1)
	local lastRow = math.floor((top + height) / stride) + 1
	local first = firstRow * self.columns + 1
	local last = math.min(#self.items, (lastRow + 1) * self.columns)

	for index, cell in self.shown do
		if index < first or index > last then
			cell.Visible = false
			table.insert(self.pool, cell)
			self.shown[index] = nil
		end
	end
	for index = first, last do
		if not self.shown[index] then
			local cell = table.remove(self.pool)
			if not cell then
				cell = c.template:Clone()
				cell.Size = UDim2.fromOffset(c.cell, c.cell)
				cell.Parent = c.scroller
			end
			local row = (index - 1) // self.columns
			local column = (index - 1) % self.columns
			cell.Position = UDim2.fromOffset(column * stride, row * stride)
			cell.Name = "Cell" .. index
			cell:SetAttribute("Index", index)
			c.render(cell, self.items[index], index)
			cell.Visible = true
			self.shown[index] = cell
		end
	end
end

return VirtualGrid
```
Usage in the inventory screen:
```lua
local grid = VirtualGrid.new({
	scroller = panel.Scroller,
	template = script.Cell,
	cell = 96, gap = 8,
	render = function(cell, item)
		(cell :: any).Icon.Image = item.icon
		(cell :: any).Count.Text = if item.count > 1 then "x" .. item.count else ""
		(cell :: any).Border.Color = Theme.rarity[item.rarity]
	end,
})
ctx.store.observe("Inventory", function(list) grid:setItems(list) end)

-- one connection per cell at clone time is fine; read the index from the attribute
-- cell.Activated:Connect(function() select(grid.items[cell:GetAttribute("Index")]) end)
```

## Pitfalls
- Connecting `Activated` inside `render` adds a new connection each time a cell is reused. Connect once when the cell is cloned and look the item up by the `Index` attribute.
- Leftover state: `render` must set every visual (count, border, equipped tick, lock) each time, including clearing them.
- Gamepad: if the selected cell scrolls out and is recycled, selection jumps to another item. Keep the selected index in your own state and re-select `shown[index]` after `refresh`, or keep that one cell out of the pool.
- Images load on first show; reuse can flash the old icon. Set `Image` first and hide the icon until `IsLoaded` if the flash is visible.
- Do not animate cells with UIScale inside a UIGridLayout version of this grid; see [[Pattern - UI motion library]].
- `CanvasSize` in Offset means a UIScale above the scroller changes the visible row count; recompute on `AbsoluteWindowSize` (done).

## Verify in Studio
Not run. Fill with 5,000 fake items, fling-scroll on a phone emulator and watch for blank rows (raise the spare rows to 2 if seen); check that gamepad selection scrolls the frame.

Related: [[Reference - UI layout objects and constraints]], Reference - UI performance (planned), [[Example - Gamepad inventory]], [[Reference - Gamepad and keyboard UI navigation]]
