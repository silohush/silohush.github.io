---
title: Recipe - Dungeon rooms and corridors
type: recipe
region: world
status: assumption
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/datatypes/Random.yaml]
tags: [dungeon, rooms, corridors, mst, procedural, brain/world]
---
# Recipe - Dungeon rooms and corridors

**Use when:** a seeded dungeon, crypt or facility layout is needed: rectangular rooms joined by corridors, guaranteed connected, with a few loops.

## Key facts
- Pure algorithm; the grid it returns feeds the same builder as the cave recipe (`Cave.build`).
- Method: random room placement with rejection, minimum spanning tree (Prim) over room centres for guaranteed connectivity, then extra edges for loops, then L-shaped corridors.
- BSP alternative: split the rectangle recursively until leaves are 16 to 24 cells, put one room per leaf with a 2-cell margin, connect sibling leaves. BSP fills space evenly; random placement gives more irregular gaps. Both need the MST or sibling links to stay connected.
- All numbers (starting value), matched to `Tools/map_blockout.py dungeon` where it has them.

## Values
| Parameter | Value |
|---|---|
| Grid, cell | 64 x 48 cells, 4 studs (256 x 192 studs) |
| Room count | 9 (try up to 6 x count placements) |
| Room size | 7 to 13 cells wide, 6 to 10 deep (28 to 52 by 24 to 40 studs) |
| Gap between rooms | 2 cells or more |
| Corridor width | 3 cells (12 studs): two players pass |
| Extra loop edges | 15% of room count, minimum 1, shortest unused edges first |
| Wall height | 16 studs; door openings are the corridor width |
| Spawn, goal | spawn in the room nearest a corner; goal in the room farthest by path |
| Room roles | 1 spawn, 1 goal or boss (largest room), 1 or 2 treasure (dead-end rooms), rest combat or puzzle |

## Code
```lua
-- ModuleScript in ServerStorage. Returns grid[y][x] (true = floor) and the room list.
local Dungeon = {}

type Room = { x: number, y: number, w: number, h: number, cx: number, cy: number }

function Dungeon.generate(seed: number, w: number, h: number, roomCount: number)
	local rng = Random.new(seed)
	local g = table.create(h)
	for y = 1, h do g[y] = table.create(w, false) end
	local rooms: {Room} = {}

	for _ = 1, roomCount * 6 do
		if #rooms >= roomCount then break end
		local rw, rh = rng:NextInteger(7, 13), rng:NextInteger(6, 10)
		local rx, ry = rng:NextInteger(3, w - rw - 2), rng:NextInteger(3, h - rh - 2)
		local free = true
		for _, r in rooms do
			if rx < r.x + r.w + 2 and r.x < rx + rw + 2 and ry < r.y + r.h + 2 and r.y < ry + rh + 2 then
				free = false
				break
			end
		end
		if free then
			table.insert(rooms, { x = rx, y = ry, w = rw, h = rh, cx = rx + rw // 2, cy = ry + rh // 2 })
			for y = ry, ry + rh - 1 do
				for x = rx, rx + rw - 1 do g[y][x] = true end
			end
		end
	end

	local function dist(a: Room, b: Room): number
		return math.abs(a.cx - b.cx) + math.abs(a.cy - b.cy)
	end
	local function carve(x0: number, y0: number, x1: number, y1: number)
		for y = math.max(math.min(y0, y1) - 1, 2), math.min(math.max(y0, y1) + 1, h - 1) do
			for x = math.max(math.min(x0, x1) - 1, 2), math.min(math.max(x0, x1) + 1, w - 1) do
				g[y][x] = true
			end
		end
	end
	local function connect(a: Room, b: Room)
		carve(a.cx, a.cy, b.cx, a.cy)  -- horizontal leg, 3 cells wide
		carve(b.cx, a.cy, b.cx, b.cy)  -- vertical leg
	end

	-- Prim's minimum spanning tree
	local inTree = { [1] = true }
	local used: {[string]: boolean} = {}
	for _ = 2, #rooms do
		local bestA, bestB, bestD = 0, 0, math.huge
		for a in inTree do
			for b = 1, #rooms do
				if not inTree[b] and dist(rooms[a], rooms[b]) < bestD then
					bestA, bestB, bestD = a, b, dist(rooms[a], rooms[b])
				end
			end
		end
		inTree[bestB] = true
		used[math.min(bestA, bestB) .. "-" .. math.max(bestA, bestB)] = true
		connect(rooms[bestA], rooms[bestB])
	end

	-- loops: shortest edges not already in the tree
	local extra = {}
	for a = 1, #rooms do
		for b = a + 1, #rooms do
			if not used[a .. "-" .. b] then table.insert(extra, { a, b, dist(rooms[a], rooms[b]) }) end
		end
	end
	table.sort(extra, function(p, q) return p[3] < q[3] end)
	for i = 1, math.min(#extra, math.max(1, math.round(#rooms * 0.15))) do
		connect(rooms[extra[i][1]], rooms[extra[i][2]])
	end
	return g, rooms
end

return Dungeon
```
Build with the cave builder: `Cave.build(grid, 4, 16, mapFolder)`; place the SpawnLocation at `Vector3.new((room.cx - 0.5) * 4, 1, (room.cy - 0.5) * 4)`.

## Pitfalls
- Corridors here cut straight through any room in their way. That adds accidental doors; acceptable for blockout, but check room roles (a "dead-end treasure room" may gain a second exit).
- With a small grid, fewer rooms than requested fit; always use `#rooms`, never `roomCount`, after generation.
- The MST alone produces a tree: every wrong turn is a dead end and backtracking doubles travel. Keep at least one loop.
- Room sizes under 6 cells (24 studs) feel cramped with the third-person camera and leave no space for cover.
- Seeds must be stored with the layout so art built on top can be regenerated.

## Verify in Studio
The Luau has not been run. Check that every room is reachable (flood fill from spawn should cover all room centres), corridor width against two avatars side by side, and that wall strips do not exceed a few hundred parts.

Related: [[Recipe - Cave generation with cellular automata]], [[Workflow - Map blockout]], [[Guide - Level design principles for Roblox maps]]
