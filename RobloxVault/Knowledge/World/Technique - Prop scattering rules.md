---
title: Technique - Prop scattering rules
type: technique
region: world
status: docs-read
verified: 2026-12-11
sources: [Tools/data/roblox_api.json (Studio 0.750 API dump), https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/WorldRoot.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/datatypes/RaycastParams.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/datatypes/Random.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Model.yaml]
tags: [scatter, props, poisson, placement, procedural, brain/world]
---
# Technique - Prop scattering rules

**Use when:** placing trees, rocks, crystals or clutter by rule so the result looks natural and never blocks play.

## Key facts
- Uniform random placement clumps and overlaps. Poisson-disc sampling guarantees a minimum distance and fills evenly.
- `Workspace:Raycast(origin, direction, params)` returns `RaycastResult` with `Position`, `Normal`, `Instance`, `Material`, or nil. Slope angle = `math.deg(math.acos(result.Normal.Y))`.
- `Workspace:GetPartBoundsInBox(cframe, size, overlapParams)` returns parts whose bounding boxes overlap the box.
- `Model:ScaleTo(factor)` scales around the pivot; `PVInstance:PivotTo(cframe)` moves the model by its pivot. Put template pivots at the base centre.
- `RaycastParams.FilterDescendantsInstances` with `FilterType` still works; newer `IncludeInstances` / `ExcludeInstances` allow mixed filters.

## Rules (starting value)
| Rule | Number |
|---|---|
| Min distance, large props (trees, spires) | 12 to 16 studs |
| Min distance, medium (rocks, bushes) | 6 to 9 |
| Ground scatter (pebbles, tufts) | 2 to 4, no collision |
| Density per 100 x 100 studs | sparse 4 to 8, normal 10 to 20, dense 25 to 40 large+medium |
| Lane and path clearance | lane half-width + prop radius + 1.5 |
| Clearance around spawns, doors, interactives | 12 studs |
| Scale variation | 0.8 to 1.35, same factor on all axes |
| Yaw | full 0 to 360°; tilt up to 4° for organic, 0 for man-made |
| Max slope for placement | 30° trees, 50° rocks |
| Clusters | groups of 3: one large, one medium, one small within 0.6 x min distance; odd counts read as natural |
| Density gradient | lowest next to paths, highest at the edge of the playable area |

## Code
```lua
-- ModuleScript in ServerStorage. Bridson Poisson-disc in a width x depth rectangle (studs).
local Scatter = {}

function Scatter.poisson(width: number, depth: number, minDist: number, rng: Random, tries: number?): {Vector2}
	local cell = minDist / math.sqrt(2)
	local cols, rows = math.ceil(width / cell), math.ceil(depth / cell)
	local grid = table.create(cols * rows, 0)
	local samples: {Vector2}, active: {number} = {}, {}
	local function fits(x: number, z: number): boolean
		if x < 0 or z < 0 or x >= width or z >= depth then return false end
		local cx, cz = math.floor(x / cell), math.floor(z / cell)
		for gz = math.max(cz - 2, 0), math.min(cz + 2, rows - 1) do
			for gx = math.max(cx - 2, 0), math.min(cx + 2, cols - 1) do
				local index = grid[gz * cols + gx + 1]
				if index ~= 0 then
					local p = samples[index]
					if (p.X - x) ^ 2 + (p.Y - z) ^ 2 < minDist * minDist then return false end
				end
			end
		end
		return true
	end
	local function add(x: number, z: number)
		table.insert(samples, Vector2.new(x, z))
		grid[math.floor(z / cell) * cols + math.floor(x / cell) + 1] = #samples
		table.insert(active, #samples)
	end
	add(rng:NextNumber() * width * 0.999, rng:NextNumber() * depth * 0.999)
	while #active > 0 do
		local slot = rng:NextInteger(1, #active)
		local origin = samples[active[slot]]
		local placed = false
		for _ = 1, tries or 30 do
			local angle = rng:NextNumber(0, 2 * math.pi)
			local radius = rng:NextNumber(minDist, 2 * minDist)
			local x, z = origin.X + math.cos(angle) * radius, origin.Y + math.sin(angle) * radius
			if fits(x, z) then
				add(x, z)
				placed = true
				break
			end
		end
		if not placed then
			active[slot] = active[#active]
			active[#active] = nil
		end
	end
	return samples
end

-- Places clones of `template` on `ground`, skipping blocked, steep or occupied spots.
function Scatter.place(template: Model, points: {Vector2}, origin: Vector3, ground: Instance, parent: Instance,
	rng: Random, isBlocked: (Vector3) -> boolean, maxSlopeDeg: number)
	local Workspace = game:GetService("Workspace")
	local rayParams = RaycastParams.new()
	rayParams.FilterType = Enum.RaycastFilterType.Include
	rayParams.FilterDescendantsInstances = { ground }
	local overlap = OverlapParams.new()
	overlap.FilterType = Enum.RaycastFilterType.Include
	overlap.FilterDescendantsInstances = { parent }
	local size = template:GetExtentsSize()
	for _, p in points do
		local top = origin + Vector3.new(p.X, 200, p.Y)
		local hit = Workspace:Raycast(top, Vector3.new(0, -400, 0), rayParams)
		if not hit or isBlocked(hit.Position) then continue end
		if math.deg(math.acos(math.clamp(hit.Normal.Y, -1, 1))) > maxSlopeDeg then continue end
		local scale = rng:NextNumber(0.8, 1.35)
		local cf = CFrame.new(hit.Position) * CFrame.Angles(0, rng:NextNumber(0, 2 * math.pi), 0)
		if #Workspace:GetPartBoundsInBox(cf + Vector3.new(0, size.Y * scale / 2, 0), size * scale, overlap) > 0 then continue end
		local clone = template:Clone()
		clone:ScaleTo(scale)
		clone:PivotTo(cf)
		clone.Parent = parent
	end
end

return Scatter
```
`isBlocked` is the game's own test, for example `function(pos) return math.abs(pos.X) < laneHalf + 6 end`.

## Pitfalls
- Decoration with `CanQuery = false` is invisible to the overlap test; run the overlap check against the folder before switching queries off, or keep a list of placed footprints.
- Scaling a prop whose pivot is at its centre sinks or floats it. Fix the template pivot.
- Sinking: push organic props 0.2 to 0.5 studs into the ground so no gap shows on slopes.
- Scattering on the client only saves replication but gives no server collision; do that only for non-colliding scatter.
- Per-prop random scale breaks instancing only if meshes differ; scaled copies of one mesh still batch.

## Verify in Studio
Not run. Check sample count against the density table, that no prop intrudes on lanes, and props on slopes do not float.

Related: [[Guide - Set dressing]], [[Technique - Procedural generation with noise]], [[Recipe - Lane and runway maps]], [[Workflow - Runway biome map]]
