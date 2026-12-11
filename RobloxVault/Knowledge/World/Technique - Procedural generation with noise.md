---
title: Technique - Procedural generation with noise
type: technique
region: world
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/libraries/math.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/datatypes/Random.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/BasePart.yaml]
tags: [noise, procedural, heightmap, biome, seed, brain/world]
---
# Technique - Procedural generation with noise

**Use when:** a map needs seeded, repeatable height, biome or density variation without hand placement.

## Key facts
- `math.noise(x, y?, z?)` is Perlin noise. Missing arguments are 0. Same inputs always give the same output: it has no seed.
- Output is mostly within -1 to 1 but can exceed it; in practice about -0.9 to 0.9. Clamp when the range matters.
- At integer `x, y, z` the result is exactly 0. Always scale coordinates to fractions.
- Period is 256 on each axis: `noise(x)` equals `noise(x + 256)`. Keep `mapSize * frequency` well under 256.
- Seeding: add a per-seed offset to the coordinates, or use the third argument as the seed axis. Take offsets from `Random.new(seed)`; `NextNumber(min, max)` and `NextInteger(min, max)` are deterministic per seed.
- Design numbers below are (starting value).

## How to do it
1. **Domain scale.** `frequency = 1 / featureSize`. Hills: feature 120 to 200 studs. Rock clumps: 30 to 60. Biome regions: 300 to 600.
2. **Octaves (fBm).** Sum 3 to 5 octaves; each octave doubles frequency (lacunarity 2) and halves amplitude (gain 0.5). Divide by the amplitude sum to stay in -1 to 1. More than 5 octaves adds cost and no visible detail at 4-stud cells.
3. **Shape the result.** Remap to 0..1, then apply a curve: `h^2` flattens valleys (walkable floor), `1 - |n|` gives ridges, `math.floor(h * steps) / steps` gives terraces that suit block styles.
4. **Height map to parts.** One anchored Part per grid column, top at the height, bottom at a fixed base. Cell 8 studs for backdrop, 4 for playable ground. 128 x 128 cells = 16,384 parts: too many. Merge runs of equal height along one axis into single parts (terraced heights make runs long).
5. **Biome mask.** Sample a second, lower-frequency noise with a different offset as "moisture". Biome = lookup on (height, moisture). Blend edges by picking the neighbour biome with probability equal to distance from the threshold.
6. **Playability.** Flatten around spawn and routes: multiply height by `smoothstep(distanceToPath / falloff)` with falloff 24 to 40 studs.

## Code
```lua
-- ModuleScript in ServerStorage. Returns a height grid and biome grid; building is separate.
local Noise = {}

function Noise.fbm(x: number, z: number, seedZ: number, octaves: number): number
	local sum, amp, freq, norm = 0, 1, 1, 0
	for _ = 1, octaves do
		sum += amp * math.noise(x * freq, z * freq, seedZ)
		norm += amp
		amp *= 0.5
		freq *= 2
	end
	return math.clamp(sum / norm, -1, 1)
end

-- cells: grid size; cell: studs per cell; returns heights[z][x] in studs and biomes[z][x] names
function Noise.generate(seed: number, cells: number, cell: number)
	local rng = Random.new(seed)
	local ox, oz = rng:NextNumber(-64, 64), rng:NextNumber(-64, 64)
	local seedH, seedM = rng:NextNumber(1, 99) + 0.37, rng:NextNumber(101, 199) + 0.37
	local heights, biomes = table.create(cells), table.create(cells)
	for iz = 1, cells do
		heights[iz], biomes[iz] = table.create(cells), table.create(cells)
		for ix = 1, cells do
			local wx, wz = ix * cell, iz * cell
			local h = Noise.fbm(wx / 160 + ox, wz / 160 + oz, seedH, 4) * 0.5 + 0.5
			h = h * h                                  -- flatten lowlands
			local terraced = math.floor(h * 8) * 6       -- 8 steps of 6 studs, 0..48
			local m = Noise.fbm(wx / 420 + oz, wz / 420 + ox, seedM, 2) * 0.5 + 0.5
			heights[iz][ix] = terraced
			biomes[iz][ix] = if terraced >= 36 then "peak"
				elseif m > 0.55 then "forest"
				elseif m < 0.4 then "barren"
				else "meadow"
		end
	end
	return heights, biomes
end

return Noise
```
Build step: for each row, walk `ix` and extend a run while height and biome match, then create one Part `Vector3.new(runLength * cell, height + 8, cell)` (see [[Technique - Fast building in code]]).

## Pitfalls
- Sampling at integer world coordinates with frequency 1 returns a flat 0 map.
- Using `math.random` without a seed makes maps unrepeatable; always pass a `Random` object down.
- Offsets beyond a few thousand lose float precision in noise input; keep offsets small.
- Terrace steps larger than the jump apex (6.37 studs at defaults) create unclimbable walls; steps of 6 are jumpable only just. Use 4 for casual maps or add ramps.
- Generating on the client and server separately with the same seed is fine for decoration, but collision must exist on the server.

## Verify in Studio
Not run. Check part count after run-merging, that no playable step exceeds the jump apex, and that two runs with the same seed produce identical grids.

Related: [[Reference - Terrain API and noise hills]], [[Technique - Prop scattering rules]], [[Recipe - Cave generation with cellular automata]]
