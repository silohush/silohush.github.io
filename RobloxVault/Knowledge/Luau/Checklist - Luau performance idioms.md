---
title: Checklist - Luau performance idioms
type: checklist
region: luau
status: docs-read
verified: 2026-12-11
sources: [https://luau.org/performance/, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/luau/native-code-gen.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/RunService.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/RenderPriority.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/libraries/table.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Instance.yaml]
tags: [luau, performance, runservice, native, optimization, brain/luau]
---
# Checklist - Luau performance idioms

**Use when:** writing code that runs every frame, per entity, or over thousands of elements. Measure first; most scripts never need any of this.

## Key facts
Per-frame events (RunService), in frame order
| Event | Side | Argument | Use for |
|---|---|---|---|
| `PreRender` | client only | `deltaTimeRender` | Camera, first-person arms, visuals that must match this frame. Rendering waits for these handlers; keep them tiny. Replaces `RenderStepped`. |
| `PreAnimation` | both | `deltaTimeSim` | Adjusting animation playback before animations step. |
| `PreSimulation` | both | `deltaTimeSim` | Setting velocities and forces just before physics. Replaces `Stepped` (which passes `time, deltaTime`). |
| `PostSimulation` | both | `deltaTimeSim` | Reading or correcting physics results. |
| `Heartbeat` | both | `deltaTime` | General game logic at end of frame; where `task.wait` threads resume. Default choice. |
- `RenderStepped` and `Stepped` still fire; the docs call them superseded and say to use `PreRender` and `PreSimulation` for new work.
- `RunService:BindToRenderStep(name, priority, fn)` (client only) orders render-step callbacks by priority; lower runs first. `Enum.RenderPriority`: `First` 0, `Input` 100, `Camera` 200, `Character` 300, `Last` 2000. Pass `.Value`. Remove with `UnbindFromRenderStep(name)`.

Language level (luau.org performance notes)
- Built-in calls such as `math.max(a, b)` are fast-called when written directly or through a local alias. Method-style calls on strings (`s:byte()`) do not get that path; `string.byte(s)` does.
- `getfenv`, `setfenv` and `loadstring` switch off these optimisations for the script. Never use them.
- `obj:Method()` is optimised for both tables and Instances. Avoid `obj.Method(obj)`.
- `t.field` with a constant name is inline-cached. Generalized `for k, v in t` is as fast as `pairs`/`ipairs`; `for i = 1, #t do local v = t[i]` is slightly slower.
- Allocation is the main cost in hot loops: new tables, closures that capture changing variables, and string concatenation create garbage that the incremental collector then has to process. Closures with no upvalues (or only constant module-level ones) are cached and free.
- `Vector3` is a native value type in Luau (no heap allocation per value) (recall for Roblox specifically; luau.org describes the native vector type). `CFrame`, `Color3`, `UDim2` are allocated objects (recall).
- `table.create(n)` pre-sizes an array; `table.clear(t)` empties it but keeps capacity for reuse.

Engine level
- Every property read or write on an Instance crosses into the engine. Read once into a local, write only when the value changed.
- `FindFirstChild` is about 20% slower than dot access and about 8 times slower than a stored reference (Instance docs). Cache references outside loops.
- Property writes on the server replicate. Cosmetic per-frame motion belongs on clients.

Native code generation
- `--!native` at the top compiles the script's functions to machine code; `@native` before a function does it for one function. Behaviour is identical, only speed changes.
- Supported for server scripts and for client scripts on Android only (docs footnote), so on other clients the comment is ignored.
- Helps numeric code, table maths and `buffer` work. Does not help code dominated by engine API calls.
- Annotate parameter types, especially `Vector3`, or the compiled code assumes tables and runs slower.
- Costs: compile time at startup, extra memory, and a total native-code size limit per experience; past the limit the rest runs interpreted. `debug.dumpcodesize()` (command bar, server view) prints the usage. Breakpoints disable native execution for the function.
- `--!optimize 2` requests the compiler's higher optimisation level (function inlining, loop unrolling, constant folding of built-ins per luau.org's level-2 notes). The comment form and which level Studio or live servers use by default are recall, unchecked.

## How to do it
LocalScript in `StarterPlayerScripts`: bob 200 anchored coins with no per-frame allocation and no repeated lookups.
```lua
--!native
local CollectionService = game:GetService("CollectionService")
local RunService = game:GetService("RunService")

local BOB_HEIGHT = 0.5
local BOB_SPEED = 2
local SPIN_SPEED = math.rad(90)

-- struct-of-arrays: parallel arrays instead of one table per coin
local parts: { BasePart } = table.create(256)
local baseCFrames: { CFrame } = table.create(256)
local phases: { number } = table.create(256)
local count = 0

local function addCoin(instance: Instance)
	if not instance:IsA("BasePart") then
		return
	end
	count += 1
	parts[count] = instance
	baseCFrames[count] = instance.CFrame
	phases[count] = count * 0.37
end

local function removeCoin(instance: Instance)
	local index = table.find(parts, instance :: any)
	if not index then
		return
	end
	-- swap-remove keeps the arrays dense in O(1)
	parts[index], baseCFrames[index], phases[index] = parts[count], baseCFrames[count], phases[count]
	parts[count], baseCFrames[count], phases[count] = nil, nil, nil
	count -= 1
end

for _, coin in CollectionService:GetTagged("Coin") do
	addCoin(coin)
end
CollectionService:GetInstanceAddedSignal("Coin"):Connect(addCoin)
CollectionService:GetInstanceRemovedSignal("Coin"):Connect(removeCoin)

local elapsed = 0
local cframes: { CFrame } = table.create(256) -- reused every frame

RunService.PreRender:Connect(function(dt: number)
	elapsed += dt
	local spin = CFrame.Angles(0, elapsed * SPIN_SPEED, 0) -- one rotation shared by all coins
	for index = 1, count do
		local offset = math.sin(elapsed * BOB_SPEED + phases[index]) * BOB_HEIGHT
		cframes[index] = baseCFrames[index] * spin + Vector3.new(0, offset, 0)
	end
	for index = count + 1, #cframes do
		cframes[index] = nil
	end
	-- one engine call for all parts instead of one property write each
	Workspace:BulkMoveTo(parts, cframes, Enum.BulkMoveMode.FireCFrameChanged)
end)
```
String building and timing:
```lua
-- O(n) join instead of O(n^2) repeated concatenation
local pieces = table.create(1000)
for index = 1, 1000 do
	pieces[index] = `row {index}`
end
local text = table.concat(pieces, "\n")

-- Measure before and after changing anything
local start = os.clock()
for _ = 1, 100_000 do
	local _ = math.sqrt(12345)
end
print(`{(os.clock() - start) * 1000} ms`, #text)

-- Label a section so it shows up in the MicroProfiler
debug.profilebegin("CoinBob")
-- work here
debug.profileend()
```

## Checklist
- [ ] Is this code actually hot? Confirm with the Script Profiler or MicroProfiler before optimising.
- [ ] One connection per system, looping over a list, not one connection per object.
- [ ] No `FindFirstChild`, `GetChildren`, `GetDescendants`, `GetTagged` or `GetPlayers` inside per-frame loops when a cached list works.
- [ ] No table, closure or string created per element per frame.
- [ ] Per-frame visuals on the client; server ticks at a lower rate (10 to 20 Hz, starting value) with an accumulator.
- [ ] `PreRender` only for things that must be frame-exact; everything else on `Heartbeat`.
- [ ] Work that can wait is spread over frames with a time budget (about 1 to 2 ms per frame, starting value).
- [ ] `--!native` only on measured numeric hot spots, with typed parameters.
- [ ] Mobile check: half the entity count still holds 30 FPS on a low-end phone (starting target).

## Pitfalls
- Localising everything (`local insert = table.insert`) is an old Lua habit; in Luau direct built-in calls are already fast. Cache engine lookups (services, instances, property values), not library functions.
- Micro-optimising Luau while one `GetDescendants()` per frame on Workspace dominates the profile.
- `PreRender` handlers that yield or do heavy work lower the frame rate directly.
- Using `dt` from the wrong event: `PreRender` gives render delta, simulation events give simulation delta.
- `BulkMoveTo` skips some change signals depending on the mode and is for anchored or independently moved parts; do not use it on welded assemblies you expect physics to drive.

## Verify in Studio
Not run in Studio. The coin example was only syntax-checked; confirm `Workspace:BulkMoveTo` behaviour and measure with the MicroProfiler (Ctrl+F6 in Studio, recall) before and after `--!native`.

Related: [[Pitfalls - Memory leaks in Roblox Luau]], Guide - Parallel Luau with Actors (planned), Guide - Debugging Luau in Studio (planned), [[Particle performance rules]]
