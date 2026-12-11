---
title: Recipe - Cave generation with cellular automata
type: recipe
region: world
status: assumption
verified: 2026-12-11
sources: [Tools/data/roblox_api.json (Studio 0.750 API dump), https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/datatypes/Random.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/BasePart.yaml]
tags: [cave, cellular-automata, procedural, flood-fill, blockout, brain/world]
---
# Recipe - Cave generation with cellular automata

**Use when:** an organic cave or island outline is needed from a seed, in Luau at runtime or to mirror `Tools/map_blockout.py cave`.

## Key facts
- The algorithm is engine-independent; only the build step touches Roblox API (`Instance.new("Part")`, `Size`, `CFrame`, `Anchored`).
- Parameters match the vault generator: grid 64 x 48 cells, cell 4 studs (256 x 192 studs), initial wall chance 0.46, 5 smoothing steps, rule "wall if 5 or more of 8 neighbours are wall, floor if 3 or fewer, else unchanged", border always wall. All (starting value).
- Wall chance 0.40 gives open caverns, 0.50 gives tight tunnels and many disconnected pockets. Below 4 steps walls stay noisy; above 6 nothing changes.
- Connectivity: flood fill, keep the largest floor region, fill the rest. Reject the seed if the kept region is under 35% of cells.
- Minimum passage 8 studs = 2 cells. After generation, widen any 1-cell passage on the route (the Python tool does this as a repair loop).

## Code
```lua
-- ModuleScript in ServerStorage. grid[y][x] = true means floor.
local Cave = {}
local DIRS = { {1, 0}, {-1, 0}, {0, 1}, {0, -1} }

function Cave.generate(seed: number, w: number, h: number, wallChance: number, steps: number)
	local rng = Random.new(seed)
	local g = table.create(h)
	for y = 1, h do
		g[y] = table.create(w)
		for x = 1, w do
			local border = x == 1 or y == 1 or x == w or y == h
			g[y][x] = not border and rng:NextNumber() > wallChance
		end
	end
	for _ = 1, steps do
		local nxt = table.create(h)
		for y = 1, h do
			nxt[y] = table.create(w)
			for x = 1, w do
				local walls = 0
				for dy = -1, 1 do
					for dx = -1, 1 do
						if dx ~= 0 or dy ~= 0 then
							local row = g[y + dy]
							if not row or not row[x + dx] then walls += 1 end  -- outside counts as wall
						end
					end
				end
				local border = x == 1 or y == 1 or x == w or y == h
				nxt[y][x] = not border and (if walls >= 5 then false elseif walls <= 3 then true else g[y][x])
			end
		end
		g = nxt
	end
	return g
end

-- Breadth-first distances from (sx, sy); returns dist[y][x] (nil = unreachable) and the farthest cell.
function Cave.flood(g, sx: number, sy: number)
	local dist = {}
	for y = 1, #g do dist[y] = {} end
	dist[sy][sx] = 0
	local queue, head = { {sx, sy} }, 1
	local far = { sx, sy }
	while head <= #queue do
		local x, y = queue[head][1], queue[head][2]
		head += 1
		if dist[y][x] > dist[far[2]][far[1]] then far = { x, y } end
		for _, d in DIRS do
			local nx, ny = x + d[1], y + d[2]
			if g[ny] and g[ny][nx] and dist[ny][nx] == nil then
				dist[ny][nx] = dist[y][x] + 1
				table.insert(queue, { nx, ny })
			end
		end
	end
	return dist, far, #queue
end

-- Keeps only the largest connected floor region. Returns its cell count.
function Cave.keepLargest(g): number
	local seen, best, bestDist = {}, 0, nil
	for y = 1, #g do
		for x = 1, #g[y] do
			if g[y][x] and not (seen[y] and seen[y][x]) then
				local dist, _, count = Cave.flood(g, x, y)
				for yy, row in dist do
					seen[yy] = seen[yy] or {}
					for xx in row do seen[yy][xx] = true end
				end
				if count > best then best, bestDist = count, dist end
			end
		end
	end
	for y = 1, #g do
		for x = 1, #g[y] do
			g[y][x] = bestDist ~= nil and bestDist[y][x] ~= nil
		end
	end
	return best
end

-- Builds one floor slab and merged wall strips (runs along X). cell in studs.
function Cave.build(g, cell: number, wallHeight: number, parent: Instance)
	local h, w = #g, #g[1]
	local function part(size: Vector3, pos: Vector3, color: Color3)
		local p = Instance.new("Part")
		p.Anchored = true
		p.Size = size
		p.CFrame = CFrame.new(pos)
		p.Color = color
		p.Material = Enum.Material.SmoothPlastic
		p.Parent = parent
	end
	part(Vector3.new(w * cell, 1, h * cell), Vector3.new(w * cell / 2, -0.5, h * cell / 2), Color3.fromRGB(150, 150, 150))
	for y = 1, h do
		local x = 1
		while x <= w do
			if g[y][x] then x += 1 continue end
			local start = x
			while x <= w and not g[y][x] do x += 1 end
			local run = x - start
			part(Vector3.new(run * cell, wallHeight, cell),
				Vector3.new((start - 1 + run / 2) * cell, wallHeight / 2, (y - 0.5) * cell), Color3.fromRGB(90, 90, 96))
		end
	end
end

return Cave
```
Usage: `local g = Cave.generate(4, 64, 48, 0.46, 5); local floorCells = Cave.keepLargest(g)`. Entrance: choose the floor cell nearest a chosen map edge as spawn, flood from it, and put the goal at the returned farthest cell. Route length in studs = farthest distance x cell.

## Values
- Wall height 16 studs (above jump apex, camera room). Add a ceiling only if the cave is dark; otherwise leave open for the camera.
- Accept a seed when: floor ratio 35% to 55%, spawn-to-goal route 150 to 400 studs, landmarks every 150 studs or less along the route.
- Expected wall parts for 64 x 48: 300 to 600 strips.

## Pitfalls
- Diagonal-only connections count as blocked here (4-neighbour flood), which is correct for a character 4 studs wide.
- Run-merged strips overlap nothing, but strips in adjacent rows share faces; that is fine for anchored parts.
- A 1-cell (4-stud) passage passes the flood fill and still traps wide avatars; run a clearance check.
- Large grids in a single frame freeze the server; add `task.wait()` every few rows above 128 x 128.

## Verify in Studio
The Luau has not been run. The Python twin (`Tools/map_blockout.py`) has been run and verified for reachability only. Check the generated cave from the default camera: wall height, stuck pockets, and whether the grid's y axis maps to world Z as intended.

Related: [[Workflow - Map blockout]], [[Recipe - Dungeon rooms and corridors]], [[Technique - Procedural generation with noise]], [[Technique - Fast building in code]]
