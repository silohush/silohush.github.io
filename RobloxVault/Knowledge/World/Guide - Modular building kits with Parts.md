---
title: Guide - Modular building kits with Parts
type: guide
region: world
status: docs-read
verified: 2026-12-11
sources: [Tools/data/roblox_api.json (Studio 0.750 API dump), https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/tutorials/use-case-tutorials/modeling/assemble-modular-environments.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/tutorials/curriculums/environmental-art/develop-polished-assets.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/studio/pivot-tools.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/PVInstance.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Model.yaml]
tags: [modular, kit, grid, pivot, snapping, brain/world]
---
# Guide - Modular building kits with Parts

**Use when:** building walls, floors, trims and props as reusable modules that snap together, by hand or from a generator.

## Key facts
- Every object moves and rotates about its pivot. Default pivot is the bounding-box centre; modules with centre pivots stop aligning as soon as one is rotated (docs example: a 10 x 10 x 1 wall moved in 5-stud steps misses by half its thickness after a 90° turn).
- Roblox's sample kits use a 5-stud grid, pivots at a consistent lower corner (or a logical attach point for trims and doors), every piece at least one grid unit in size, and all sizes multiples of the smallest piece.
- Pivot API: `PVInstance:GetPivot()`, `PVInstance:PivotTo(cframe)`; `BasePart.PivotOffset` (pivot relative to the part); `Model.WorldPivot` (used when no `PrimaryPart`); with a `PrimaryPart`, the model pivot is that part's pivot. Clearing `PrimaryPart` resets the pivot to the bounding-box centre.
- `Model:ScaleTo(factor)` scales about the pivot.
- This vault's generators use 4-stud cells; the numbers below keep to powers of two (starting value).

## Rules (starting value)
| Item | Number |
|---|---|
| Base grid | 4 studs. Sub-grid 1 for trims, super-grid 16 for rooms and plots |
| Module footprints | 4, 8, 16 only; never 6 or 10 |
| Wall | 8 or 16 long, 12 or 16 tall, 1 thick |
| Wall placement | wall's inner face on the grid line, thickness pointing outward, so interior sizes stay on-grid |
| Floor tile | 8 x 1 x 8 or 16 x 1 x 16, top face at Y = level height |
| Level height | 16 floor to floor (12 clear + 4 structure) |
| Door module | wall 8 long with opening 6 x 8 high, or 16 long with opening 8 x 10 |
| Window | opening 4 x 4, sill 4 up |
| Stair module | 8 wide, rises 16 over 32 run (26.6°), built as one wedge for collision plus visual steps |
| Trim | 0.5 to 1 thick, covers seams: base, cap, corner post (1 x 1 x height) |
| Pivot | bottom, at the corner that sits on the grid intersection, +X along the wall's length; props: bottom centre |
| Rotation | 90° steps only for structure |
| Kit size | 5 to 10 structural modules + 3 to 5 trims per biome |

Corner rule: with walls offset outward, two walls meeting at a corner leave a 1 x 1 gap; the corner post fills it. Posts also hide z-fighting and give silhouette rhythm every 8 or 16 studs.

## Code
```lua
-- ModuleScript in ServerStorage: place kit modules on a 4-stud grid
local ServerStorage = game:GetService("ServerStorage")
local Kit = {}
local GRID = 4
local modules = ServerStorage:WaitForChild("Kit")  -- Models with pivot at bottom grid corner

-- gx, gz: grid coordinates; level: floor index; quarterTurns: 0..3 about Y
function Kit.place(name: string, gx: number, gz: number, level: number, quarterTurns: number, parent: Instance): Model
	local model = (modules:FindFirstChild(name) :: Model):Clone()
	local cf = CFrame.new(gx * GRID, level * 16, gz * GRID) * CFrame.Angles(0, quarterTurns * math.pi / 2, 0)
	model:PivotTo(cf)
	model.Parent = parent
	return model
end

-- Makes a simple module from one Part and puts the pivot at its bottom corner.
function Kit.makeWall(length: number, height: number): Model
	local model = Instance.new("Model")
	local part = Instance.new("Part")
	part.Anchored = true
	part.Size = Vector3.new(length, height, 1)
	part.CFrame = CFrame.new(length / 2, height / 2, 0.5)  -- occupies x 0..length, y 0..height, z 0..1
	part.Parent = model
	model.WorldPivot = CFrame.new(0, 0, 0)               -- bottom corner, no PrimaryPart set
	model.Name = `Wall_{length}x{height}`
	return model
end

return Kit
```

## Pitfalls
- Setting `PrimaryPart` after tuning `WorldPivot` replaces the pivot with that part's pivot. Either set `PrimaryPart` first and then `PivotOffset` on it, or leave `PrimaryPart` unset.
- Coplanar faces from overlapping modules flicker (z-fighting). Offsetting walls outward and capping with trims avoids overlap; never fix by nudging 0.01.
- Mixed grids (a 5-stud kit in a 4-stud generator) never line up. Convert the kit or the generator.
- Many small parts per module multiply fast: a 6-part wall used 400 times is 2,400 parts. Keep structural modules at 1 to 4 parts and put detail in trims used sparingly.
- Non-uniform resizing of a Model is not supported by `ScaleTo`; build each size as its own module.

## Verify in Studio
Not run. Place four walls in a square with all four rotations and confirm corners meet with exactly a post-sized gap; check `WorldPivot` survives cloning.

Related: [[World building basics]], [[Guide - Studio building toolkit and solid modelling]], [[Technique - Fast building in code]], [[Guide - Set dressing]]
