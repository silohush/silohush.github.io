---
title: Reference - Terrain API and noise hills
type: reference
region: world
status: docs-read
verified: 2026-12-11
sources: [Tools/data/roblox_api.json (Studio 0.750 API dump), https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Terrain.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/datatypes/Region3.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/parts/terrain.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/libraries/math.yaml]
tags: [terrain, voxels, noise, water, generation, brain/world]
---
# Reference - Terrain API and noise hills

**Use when:** a script must create or edit smooth terrain: hills, water, craters, material swaps.

## Key facts
- `Workspace.Terrain` is the single Terrain instance. Voxels are 4 studs. `MaxExtents` spans cells -32000 to 32000 per axis (world -128,000 to 128,000 studs).
- Fill methods (overwrite what is inside, full occupancy):
  - `FillBlock(cframe: CFrame, size: Vector3, material)`: oriented box.
  - `FillBall(center: Vector3, radius: number, material)`.
  - `FillCylinder(cframe: CFrame, height: number, radius: number, material)`.
  - `FillWedge(cframe: CFrame, size: Vector3, material)`: same orientation as a WedgePart.
  - `FillRegion(region: Region3, resolution, material)`: axis-aligned; resolution must be exactly 4; region must be grid-aligned.
- `ReplaceMaterial(region, 4, sourceMaterial, targetMaterial)`: find and replace; region min and max must be multiples of 4.
- `ReadVoxels(region, 4)` returns `materials, occupancies` (3D arrays, occupancy 0 to 1). `WriteVoxels(region, 4, materials, occupancy)` needs arrays that exactly match the region size in voxels. Limit 4,194,304 voxels per call. Arrays index `[x][y][z]` and carry a `.Size` Vector3 (recall).
- `ReadVoxelChannels` / `WriteVoxelChannels` use channel names `SolidMaterial` (or `SolidMaterialIndex`), `SolidOccupancy`, `LiquidOccupancy`.
- Align any region with `Region3:ExpandToGrid(4)`.
- Erase with `Enum.Material.Air`. `Terrain:Clear()` removes everything.
- Water: `WaterColor` (default 0.05, 0.33, 0.36), `WaterTransparency` (0.3), `WaterReflectance` (1), `WaterWaveSize` (0.15, range 0 to 1), `WaterWaveSpeed` (10, range 0 to 100).
- Grass: `Terrain.Decoration = true` adds animated blades on `Grass` only; `GrassLength` 0.1 to 1 (default 0.7).
- Colours: `Terrain:SetMaterialColor(material, color)` / `GetMaterialColor(material)`. The `MaterialColors` property itself is not scriptable. Water colour is `WaterColor`, not SetMaterialColor.
- Material slots 2 to 63 for custom terrain materials: `SetMaterialSlot(slotIndex, baseMaterial, materialVariantName, color)`, written through the `SolidMaterialIndex` channel.

## Code
```lua
-- Script in ServerScriptService (or command bar). Rolling hills, 512 x 512 studs.
local Workspace = game:GetService("Workspace")
local terrain = Workspace.Terrain

local SEED = 42
local SIZE = 512          -- studs, multiple of 4
local CELL = 4
local BASE_Y = 0          -- lowest ground level
local AMPLITUDE = 48      -- studs between lowest and highest ground
local SCALE = 1 / 160     -- one hill about every 160 studs
local WATER_Y = 14

local function fbm(x: number, z: number): number
	local sum, amp, freq, norm = 0, 1, 1, 0
	for octave = 1, 4 do
		sum += amp * math.noise(x * SCALE * freq, z * SCALE * freq, SEED + octave * 17.3)
		norm += amp
		amp *= 0.5
		freq *= 2
	end
	return math.clamp(sum / norm, -1, 1) * 0.5 + 0.5  -- 0..1
end

terrain:Clear()
for ix = 0, SIZE / CELL - 1 do
	for iz = 0, SIZE / CELL - 1 do
		local x = -SIZE / 2 + (ix + 0.5) * CELL
		local z = -SIZE / 2 + (iz + 0.5) * CELL
		local h = math.max(CELL, math.round(fbm(x, z) * AMPLITUDE / CELL) * CELL)
		local top = BASE_Y + h
		local material = if top < WATER_Y + 4 then Enum.Material.Sand
			elseif top > BASE_Y + AMPLITUDE * 0.75 then Enum.Material.Rock
			else Enum.Material.Grass
		terrain:FillBlock(CFrame.new(x, BASE_Y + h / 2, z), Vector3.new(CELL, h, CELL), material)
		if top < WATER_Y then
			terrain:FillBlock(CFrame.new(x, (top + WATER_Y) / 2, z), Vector3.new(CELL, WATER_Y - top, CELL), Enum.Material.Water)
		end
	end
	if ix % 16 == 0 then task.wait() end  -- 16,384 columns: yield to avoid a long freeze
end
terrain.WaterTransparency = 0.4
terrain.WaterWaveSize = 0.1
terrain.Decoration = true
```

## Pitfalls
- `math.noise` returns 0 at integer coordinates and repeats every 256 units; always multiply world position by a small scale and keep scaled coordinates under 256.
- `FillRegion`, `ReadVoxels`, `WriteVoxels`, `ReplaceMaterial` error on a misaligned region or a resolution other than 4.
- Heights quantised to 4 studs look terraced; for smooth slopes write fractional occupancy with `WriteVoxels` instead of full blocks.
- Terrain replicates and streams by region; generating a huge terrain at runtime on the server sends all of it to joining clients. Prefer generating in Studio (command bar) and saving.
- Characters swim in terrain water (`Enum.HumanoidStateType.Swimming`); a decorative pond deeper than 4 studs changes movement.

## Verify in Studio
Not run. On first use check: generation time, that water columns do not leave air gaps at shore cells, and the voxel array index order before relying on WriteVoxels.

Related: [[Technique - Procedural generation with noise]], [[Reference - Materials MaterialVariant and part colour]], [[Recipe - Biome kits]]
