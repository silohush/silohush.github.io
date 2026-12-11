---
title: Reference - Luau math Random and vector
type: reference
region: luau
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/libraries/math.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/datatypes/Random.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/libraries/vector.yaml, https://luau.org/syntax/]
tags: [luau, math, random, vector, noise, brain/luau]
---
# Reference - Luau math Random and vector

**Use when:** clamping, remapping, rounding, rolling loot, generating noise, or doing vector maths in hot code.

## Key facts
- All numbers are 64-bit doubles; integers are exact up to 2^53. `//` is floor division, `%` takes the sign of the divisor (`-7 % 3` is 2), `math.fmod` takes the sign of the dividend (`math.fmod(-7, 3)` is -1), `^` is power.
- `math.clamp(x, min, max)`: inclusive; throws if `max < min`.
- `math.lerp(a, b, t)`: `a + (b - a) * t`; `t` is not clamped.
- `math.map(x, inMin, inMax, outMin, outMax)`: linear remap, not clamped.
- `math.round(x)`: nearest integer, halves away from zero (`0.5` to 1, `-0.5` to -1). `math.floor` toward minus infinity, `math.ceil` toward plus infinity.
- `math.sign(x)`: -1, 0 or 1.
- `math.noise(x, y?, z?)`: deterministic Perlin noise. Missing arguments are 0. Returns 0 at all-integer coordinates, usually stays within about -0.9 to 0.9, can exceed -1..1 (clamp if the range matters), and repeats every 256 units on each axis. There is no seed: offset the inputs instead.
- Constants: `math.pi`, `math.tau` (2π), `math.huge`, `math.e`, `math.phi`, `math.sqrt2`, `math.nan`. Checks: `math.isnan`, `math.isinf`, `math.isfinite`.
- Angles are radians everywhere. `math.rad(deg)`, `math.deg(rad)`, `math.atan2(y, x)`.
- `math.random()` gives `[0, 1)`; `math.random(m)` gives an integer `1..m`; `math.random(m, n)` gives `m..n` inclusive; an empty range throws `interval is empty`. One global generator (32-bit PCG) shared by every script on that side, seeded with `math.randomseed`.
- `Random.new(seed?)` is an independent generator. `:NextInteger(min, max)` inclusive; `:NextNumber()` in 0..1; `:NextNumber(min, max)`; `:NextUnitVector()` uniform random direction; `:Shuffle(tbl)` in place; `:Clone()` copies the state. Same seed, same sequence.
- `vector` library (native 3-component, 32-bit float vectors): `vector.create(x, y, z?)`, `vector.zero`, `vector.one`, `vector.magnitude`, `vector.normalize`, `vector.dot`, `vector.cross`, `vector.angle(a, b, axis?)`, `vector.lerp(a, b, alpha)`, `vector.floor`, `vector.ceil`, `vector.abs`, `vector.sign`, `vector.clamp(v, min, max)`, `vector.min(...)`, `vector.max(...)`. Components read as `.x .y .z` or `.X .Y .Z`; vectors are immutable. `vector.normalize` of a zero vector yields NaN components.
- In Roblox, `Vector3` is backed by the native vector type, so `vector.*` functions accept `Vector3` values (recall; the vector page does not state this). `Vector3` methods (`:Dot`, `:Cross`, `.Unit`, `.Magnitude`) remain the readable default.

## How to do it
Pure Luau plus `Random`/`Vector3`; ModuleScript in `ReplicatedStorage/Shared/MathUtil`.
```lua
--!strict
local MathUtil = {}

-- Round to a step: snap(13.4, 5) -> 15, snap(0.126, 0.01) -> 0.13
function MathUtil.snap(value: number, step: number): number
	return math.round(value / step) * step
end

-- Remap with clamping: health 0..100 to a bar width 0..300
function MathUtil.mapClamped(x: number, inMin: number, inMax: number, outMin: number, outMax: number): number
	local alpha = math.clamp((x - inMin) / (inMax - inMin), 0, 1)
	return math.lerp(outMin, outMax, alpha)
end

-- Frame-rate independent smoothing toward a target.
-- speed is "fraction of the gap closed per second" in exponential terms (starting value: 10).
function MathUtil.smooth(current: number, target: number, speed: number, dt: number): number
	return math.lerp(current, target, 1 - math.exp(-speed * dt))
end

-- Wrap an angle into -pi..pi (shortest turn).
function MathUtil.wrapAngle(radians: number): number
	return (radians + math.pi) % math.tau - math.pi
end

-- Fractal noise in roughly -1..1 for terrain heights. seed shifts the sample window.
function MathUtil.fbm(x: number, z: number, seed: number, octaves: number): number
	local total, amplitude, frequency, norm = 0, 1, 1, 0
	for _ = 1, octaves do
		total += math.noise(x * frequency + seed, z * frequency - seed, seed * 0.37) * amplitude
		norm += amplitude
		amplitude *= 0.5
		frequency *= 2
	end
	return math.clamp(total / norm, -1, 1)
end

-- Weighted pick with its own generator: reproducible and isolated from other scripts.
export type Weighted<T> = { item: T, weight: number }

function MathUtil.pickWeighted<T>(rng: Random, entries: { Weighted<T> }): T
	local total = 0
	for _, entry in entries do
		total += entry.weight
	end
	local roll = rng:NextNumber() * total
	for _, entry in entries do
		roll -= entry.weight
		if roll < 0 then
			return entry.item
		end
	end
	return entries[#entries].item -- floating point edge
end

-- Random point inside a horizontal disc of the given radius (uniform by area).
function MathUtil.pointInDisc(rng: Random, center: Vector3, radius: number): Vector3
	local angle = rng:NextNumber(0, math.tau)
	local distance = radius * math.sqrt(rng:NextNumber())
	return center + Vector3.new(math.cos(angle) * distance, 0, math.sin(angle) * distance)
end

return MathUtil
```
Usage in a server Script:
```lua
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local MathUtil = require(ReplicatedStorage.Shared.MathUtil)

local lootRng = Random.new() -- pass a number to make drops reproducible in tests
local drop = MathUtil.pickWeighted(lootRng, {
	{ item = "Common", weight = 80 },
	{ item = "Rare", weight = 18 },
	{ item = "Epic", weight = 2 },
})
print(drop, MathUtil.snap(13.4, 5), MathUtil.mapClamped(150, 0, 100, 0, 300)) --> ? 15 300
```

## Pitfalls
- `math.noise` at integer coordinates is always 0. Scale inputs (multiply by 0.01 to 0.1) so samples fall between integers.
- `x == 0/0` is never true. Test NaN with `x ~= x` or `math.isnan(x)`.
- `math.random` is shared: another script calling `math.randomseed` changes your sequence. Use `Random.new` per system.
- Loot rolls and anything with value must happen on the server. A client-side roll is a client-side choice.
- `lerp(current, target, 0.1)` per frame is frame-rate dependent. Use the `smooth` form with `dt`.
- `math.floor(x + 0.5)` and `math.round(x)` differ for negative halves (`-0.5` gives 0 and -1).
- Comparing floats with `==` after arithmetic fails (`0.1 + 0.2 ~= 0.3`). Compare with a tolerance.

## Verify in Studio
`math.round`, `sign`, `clamp` errors, `%` and `fmod` signs, `math.noise(1.158, 5.723)` (0.4839753210544586, matching the documented value), `math.random` range errors and `vector.create`/`magnitude` were executed in the standalone Luau CLI. `Random` and `Vector3` are Roblox types and were not run. Check `pickWeighted` distribution with 10,000 rolls on first use.

Related: [[Recipe - CFrame and Vector3 cookbook]], [[Checklist - Luau performance idioms]], [[TweenService and easing - reference]]
